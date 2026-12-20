from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from sqlalchemy.orm import Session, joinedload

from app.api.deps import get_current_user
from app.core.database import get_db
from app.core.logging import logger
from app.models.base import generate_uuid
from app.models.resume import Resume, ResumeSkill, ResumeVersion
from app.models.user import User
from app.schemas.resume import (
    ATSReadinessReport,
    DocumentDiagnostics,
    ResumeDetailResponse,
    ResumeListItemResponse,
    ResumeReportResponse,
    ResumeSkillResponse,
    ResumeUpdateRequest,
    ResumeVersionDetail,
    ResumeVersionSummary,
    StructuredResumeProfile,
)
from app.services.ai.provider import ai_gateway
from app.services.resume.ats_analyzer import evaluate_ats_readiness
from app.services.resume.extractor import extract_structured_resume
from app.services.resume.parser import parse_resume_document
from app.services.resume.validator import validate_resume_upload
from app.services.storage.object_store import storage_service

router = APIRouter(prefix="/resumes", tags=["Resumes & ATS Analyzer"])


def _serialize_version_summary(ver: ResumeVersion) -> ResumeVersionSummary:
    return ResumeVersionSummary(
        id=ver.id,
        version_number=ver.version_number,
        original_filename=ver.original_filename,
        file_format=ver.file_format,
        file_size_bytes=ver.file_size_bytes,
        ats_score=float(ver.ats_score) if ver.ats_score is not None else None,
        parse_status=ver.parse_status,
        extraction_method=ver.extraction_method,
        created_at=ver.created_at,
    )


def _serialize_version_detail(ver: ResumeVersion) -> ResumeVersionDetail:
    return ResumeVersionDetail(
        **_serialize_version_summary(ver).model_dump(),
        document_diagnostics=DocumentDiagnostics.model_validate(ver.document_diagnostics),
        structured_profile=StructuredResumeProfile.model_validate(ver.structured_profile),
        ats_report=(
            ATSReadinessReport.model_validate(ver.ats_report) if ver.ats_report else None
        ),
        skills=[ResumeSkillResponse.model_validate(sk) for sk in (ver.skills or [])],
    )


def _serialize_resume_detail(resume: Resume) -> ResumeDetailResponse:
    versions_sorted = sorted(
        resume.versions or [], key=lambda v: v.version_number, reverse=True
    )
    active_ver = next(
        (v for v in versions_sorted if v.id == resume.current_version_id),
        versions_sorted[0] if versions_sorted else None,
    )
    return ResumeDetailResponse(
        id=resume.id,
        title=resume.title,
        is_primary=resume.is_primary,
        created_at=resume.created_at,
        updated_at=resume.updated_at,
        current_version=_serialize_version_detail(active_ver) if active_ver else None,
        versions=[_serialize_version_summary(v) for v in versions_sorted],
    )


def _get_owned_resume_or_404(resume_id: str, user_id: str, db: Session) -> Resume:
    resume = (
        db.query(Resume)
        .populate_existing()
        .options(joinedload(Resume.versions).joinedload(ResumeVersion.skills))
        .filter(Resume.id == resume_id, Resume.user_id == user_id)
        .first()
    )
    if resume is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume not found.",
        )
    return resume


@router.post(
    "/upload",
    response_model=ResumeDetailResponse,
    status_code=status.HTTP_201_CREATED,
)
async def upload_resume(
    file: UploadFile = File(...),
    title: str | None = Form(default=None),
    is_primary: bool = Form(default=False),
    resume_id: str | None = Form(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ResumeDetailResponse:
    raw_bytes = await file.read()
    validated = validate_resume_upload(file.filename, file.content_type, raw_bytes)

    # 1. Extract document text, sections & layout diagnostics
    parsed_doc = parse_resume_document(validated.raw_bytes, validated.file_format)

    # 2. Extract structured JSON candidate profile & normalized skills
    extraction = extract_structured_resume(parsed_doc)

    # 3. Generate General ATS-Readiness Report (9 categories)
    ats_report = evaluate_ats_readiness(parsed_doc, extraction.profile, extraction.skills)

    # 4. Generate semantic embedding for downstream hybrid job matching
    embedding_vec = ai_gateway.generate_embedding(parsed_doc.raw_text)

    # 5. Store binary safely in S3 / isolated storage
    version_uuid = generate_uuid()
    storage_key = f"resumes/{current_user.id}/{version_uuid}.{validated.file_format}"
    storage_service.put_bytes(storage_key, validated.raw_bytes, validated.content_type)

    # 6. Persist Resume, ResumeVersion, and ResumeSkill rows
    existing_count = db.query(Resume).filter(Resume.user_id == current_user.id).count()
    make_primary = is_primary or existing_count == 0

    if resume_id:
        resume = _get_owned_resume_or_404(resume_id, current_user.id, db)
        next_version_number = (
            max((v.version_number for v in resume.versions), default=0) + 1
        )
        if title and title.strip():
            resume.title = title.strip()[:255]
    else:
        derived_title = (
            title.strip()
            if title and title.strip()
            else Path(validated.sanitized_filename).stem.replace("_", " ").strip()
            or "Uploaded Resume"
        )
        resume = Resume(
            user_id=current_user.id,
            title=derived_title[:255],
            is_primary=make_primary,
        )
        db.add(resume)
        db.flush()
        next_version_number = 1

    if make_primary:
        db.query(Resume).filter(
            Resume.user_id == current_user.id, Resume.id != resume.id
        ).update({"is_primary": False}, synchronize_session=False)
        resume.is_primary = True

    version = ResumeVersion(
        id=version_uuid,
        resume_id=resume.id,
        version_number=next_version_number,
        original_filename=validated.sanitized_filename,
        file_format=validated.file_format,
        file_size_bytes=validated.file_size_bytes,
        file_sha256=validated.sha256_hex,
        storage_key=storage_key,
        raw_text=parsed_doc.raw_text,
        document_diagnostics=parsed_doc.diagnostics.model_dump(),
        structured_profile=extraction.profile.model_dump(),
        ats_score=ats_report.overall_score,
        ats_report=ats_report.model_dump(),
        parse_status="completed",
        extraction_method=extraction.extraction_method,
        embedding=embedding_vec,
    )
    db.add(version)
    db.flush()

    for sk in extraction.skills:
        db.add(
            ResumeSkill(
                resume_version_id=version.id,
                skill_name=sk.skill_name,
                normalized_name=sk.normalized_name,
                category=sk.category,
                evidenced_in_experience=sk.evidenced_in_experience,
            )
        )

    resume.current_version_id = version.id
    db.commit()

    logger.info(
        "Processed resume upload user_id=%s resume_id=%s version=%d format=%s score=%.1f",
        current_user.id,
        resume.id,
        version.version_number,
        validated.file_format,
        ats_report.overall_score,
    )

    refreshed = _get_owned_resume_or_404(resume.id, current_user.id, db)
    return _serialize_resume_detail(refreshed)


@router.get("", response_model=list[ResumeListItemResponse])
def list_resumes(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[ResumeListItemResponse]:
    resumes = (
        db.query(Resume)
        .options(joinedload(Resume.versions))
        .filter(Resume.user_id == current_user.id)
        .order_by(Resume.is_primary.desc(), Resume.updated_at.desc())
        .all()
    )
    items: list[ResumeListItemResponse] = []
    for r in resumes:
        versions_sorted = sorted(r.versions or [], key=lambda v: v.version_number, reverse=True)
        active = next(
            (v for v in versions_sorted if v.id == r.current_version_id),
            versions_sorted[0] if versions_sorted else None,
        )
        items.append(
            ResumeListItemResponse(
                id=r.id,
                title=r.title,
                is_primary=r.is_primary,
                created_at=r.created_at,
                updated_at=r.updated_at,
                latest_version=_serialize_version_summary(active) if active else None,
            )
        )
    return items


@router.get("/{resume_id}", response_model=ResumeDetailResponse)
def get_resume(
    resume_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ResumeDetailResponse:
    resume = _get_owned_resume_or_404(resume_id, current_user.id, db)
    return _serialize_resume_detail(resume)


@router.post("/{resume_id}/analyze", response_model=ResumeDetailResponse)
def reanalyze_resume(
    resume_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ResumeDetailResponse:
    resume = _get_owned_resume_or_404(resume_id, current_user.id, db)
    versions_sorted = sorted(resume.versions or [], key=lambda v: v.version_number, reverse=True)
    active = next(
        (v for v in versions_sorted if v.id == resume.current_version_id),
        versions_sorted[0] if versions_sorted else None,
    )
    if active is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Resume has no uploaded document version to analyze.",
        )

    try:
        raw_bytes = storage_service.get_bytes(active.storage_key)
        file_fmt = "pdf" if active.file_format == "pdf" else "docx"
        parsed_doc = parse_resume_document(raw_bytes, file_fmt)
    except FileNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Stored resume binary could not be located for re-analysis.",
        ) from exc

    extraction = extract_structured_resume(parsed_doc)
    ats_report = evaluate_ats_readiness(parsed_doc, extraction.profile, extraction.skills)
    embedding_vec = ai_gateway.generate_embedding(parsed_doc.raw_text)

    active.raw_text = parsed_doc.raw_text
    active.document_diagnostics = parsed_doc.diagnostics.model_dump()
    active.structured_profile = extraction.profile.model_dump()
    active.ats_score = ats_report.overall_score
    active.ats_report = ats_report.model_dump()
    active.extraction_method = extraction.extraction_method
    active.embedding = embedding_vec
    active.parse_status = "completed"

    db.query(ResumeSkill).filter(ResumeSkill.resume_version_id == active.id).delete(
        synchronize_session=False
    )
    for sk in extraction.skills:
        db.add(
            ResumeSkill(
                resume_version_id=active.id,
                skill_name=sk.skill_name,
                normalized_name=sk.normalized_name,
                category=sk.category,
                evidenced_in_experience=sk.evidenced_in_experience,
            )
        )

    db.commit()
    logger.info("Re-analyzed resume user_id=%s resume_id=%s", current_user.id, resume.id)
    refreshed = _get_owned_resume_or_404(resume.id, current_user.id, db)
    return _serialize_resume_detail(refreshed)


@router.get("/{resume_id}/report", response_model=ResumeReportResponse)
def get_resume_ats_report(
    resume_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ResumeReportResponse:
    resume = _get_owned_resume_or_404(resume_id, current_user.id, db)
    versions_sorted = sorted(resume.versions or [], key=lambda v: v.version_number, reverse=True)
    active = next(
        (v for v in versions_sorted if v.id == resume.current_version_id),
        versions_sorted[0] if versions_sorted else None,
    )
    if active is None or active.ats_report is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="ATS readiness report not found for this resume.",
        )

    return ResumeReportResponse(
        resume_id=resume.id,
        resume_title=resume.title,
        resume_version_id=active.id,
        version_number=active.version_number,
        original_filename=active.original_filename,
        extraction_method=active.extraction_method,
        analyzed_at=active.created_at,
        report=ATSReadinessReport.model_validate(active.ats_report),
    )


@router.patch("/{resume_id}", response_model=ResumeDetailResponse)
def update_resume(
    resume_id: str,
    payload: ResumeUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ResumeDetailResponse:
    resume = _get_owned_resume_or_404(resume_id, current_user.id, db)
    if payload.title is not None:
        resume.title = payload.title.strip()
    if payload.is_primary is True:
        db.query(Resume).filter(
            Resume.user_id == current_user.id, Resume.id != resume.id
        ).update({"is_primary": False}, synchronize_session=False)
        resume.is_primary = True
    elif payload.is_primary is False:
        resume.is_primary = False

    db.commit()
    refreshed = _get_owned_resume_or_404(resume.id, current_user.id, db)
    return _serialize_resume_detail(refreshed)


@router.delete("/{resume_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_resume(
    resume_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> None:
    resume = _get_owned_resume_or_404(resume_id, current_user.id, db)
    was_primary = resume.is_primary
    storage_keys = [v.storage_key for v in (resume.versions or []) if v.storage_key]

    db.delete(resume)
    db.flush()

    if was_primary:
        next_resume = (
            db.query(Resume)
            .filter(Resume.user_id == current_user.id)
            .order_by(Resume.updated_at.desc())
            .first()
        )
        if next_resume is not None:
            next_resume.is_primary = True

    db.commit()

    for key in storage_keys:
        storage_service.delete_object(key)

    logger.info("Deleted resume and purged binaries user_id=%s resume_id=%s", current_user.id, resume_id)
