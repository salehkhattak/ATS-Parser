from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.application import Application, ApplicationNote
from app.models.base import utc_now
from app.models.user import User
from app.schemas.job import (
    ApplicationCreateRequest,
    ApplicationNoteResponse,
    ApplicationResponse,
    ApplicationUpdateRequest,
)

router = APIRouter(prefix="/applications", tags=["Applications"])


def _serialize_application(app_row: Application) -> ApplicationResponse:
    return ApplicationResponse(
        id=app_row.id,
        job_id=app_row.job_id,
        resume_version_id=app_row.resume_version_id,
        company_name=app_row.company_name,
        job_title=app_row.job_title,
        job_url=app_row.job_url,
        location=app_row.location,
        status=app_row.status,
        applied_at=app_row.applied_at,
        next_interview_at=app_row.next_interview_at,
        status_history=app_row.status_history or [],
        notes=[ApplicationNoteResponse.model_validate(n) for n in (app_row.notes or [])],
        created_at=app_row.created_at,
        updated_at=app_row.updated_at,
    )


@router.get("", response_model=list[ApplicationResponse])
def list_applications(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[ApplicationResponse]:
    rows = (
        db.query(Application)
        .options(joinedload(Application.notes))
        .filter(Application.user_id == current_user.id)
        .order_by(Application.updated_at.desc())
        .all()
    )
    return [_serialize_application(row) for row in rows]


@router.post("", response_model=ApplicationResponse, status_code=status.HTTP_201_CREATED)
def create_application(
    payload: ApplicationCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ApplicationResponse:
    now_iso = utc_now().isoformat()
    app_row = Application(
        user_id=current_user.id,
        job_id=payload.job_id,
        resume_version_id=payload.resume_version_id,
        company_name=payload.company_name.strip(),
        job_title=payload.job_title.strip(),
        job_url=payload.job_url,
        location=payload.location,
        status=payload.status,
        applied_at=payload.applied_at,
        next_interview_at=payload.next_interview_at,
        status_history=[{"status": payload.status, "timestamp": now_iso}],
    )
    db.add(app_row)
    db.flush()

    if payload.initial_note and payload.initial_note.strip():
        db.add(
            ApplicationNote(
                application_id=app_row.id,
                user_id=current_user.id,
                content=payload.initial_note.strip(),
            )
        )
    db.commit()
    db.refresh(app_row)
    return _serialize_application(app_row)


@router.patch("/{application_id}", response_model=ApplicationResponse)
def update_application(
    application_id: str,
    payload: ApplicationUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ApplicationResponse:
    app_row = (
        db.query(Application)
        .options(joinedload(Application.notes))
        .filter(Application.id == application_id, Application.user_id == current_user.id)
        .first()
    )
    if app_row is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Application not found."
        )

    updates = payload.model_dump(exclude_unset=True)
    if "status" in updates and updates["status"] and updates["status"] != app_row.status:
        history = list(app_row.status_history or [])
        history.append({"status": updates["status"], "timestamp": utc_now().isoformat()})
        app_row.status_history = history

    for key, value in updates.items():
        setattr(app_row, key, value)

    db.commit()
    db.refresh(app_row)
    return _serialize_application(app_row)


@router.delete("/{application_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_application(
    application_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> None:
    app_row = (
        db.query(Application)
        .filter(Application.id == application_id, Application.user_id == current_user.id)
        .first()
    )
    if app_row is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Application not found."
        )
    db.delete(app_row)
    db.commit()
