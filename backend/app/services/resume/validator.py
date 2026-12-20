import hashlib
import io
import re
import zipfile
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from fastapi import HTTPException, status

from app.core.config import get_settings

ALLOWED_EXTENSIONS = {".pdf", ".docx"}
ALLOWED_CONTENT_TYPES = {
    "application/pdf",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "application/octet-stream",
}
MAX_UNCOMPRESSED_DOCX_BYTES = 50 * 1024 * 1024  # 50 MB zip-bomb ceiling
DANGEROUS_PDF_ACTION_RE = re.compile(
    rb"/S\s*/(?:JavaScript|Launch|RichMedia)\b|/(?:JavaScript|RichMedia)\s*(?:<<|\(|\[|\d)",
)


@dataclass(frozen=True)
class ValidatedUpload:
    sanitized_filename: str
    file_format: Literal["pdf", "docx"]
    content_type: str
    file_size_bytes: int
    sha256_hex: str
    raw_bytes: bytes


def sanitize_filename(filename: str) -> str:
    base_name = Path(filename or "resume.pdf").name
    cleaned = re.sub(r"[^A-Za-z0-9._\- ]+", "_", base_name).strip()
    return cleaned[:180] or "resume"


def validate_resume_upload(
    filename: str | None,
    content_type: str | None,
    raw_bytes: bytes,
) -> ValidatedUpload:
    settings = get_settings()
    if not filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file must have a valid filename.",
        )

    safe_name = sanitize_filename(filename)
    ext = Path(safe_name).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unsupported file format. Only PDF (.pdf) and Word (.docx) resumes are allowed.",
        )

    size = len(raw_bytes)
    if size == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file is empty.",
        )
    if size > settings.max_upload_size_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File exceeds the maximum allowed size of {settings.max_upload_size_mb} MB.",
        )

    if content_type and content_type.lower().split(";")[0].strip() not in ALLOWED_CONTENT_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Disallowed MIME content-type: {content_type}.",
        )

    if ext == ".pdf":
        _validate_pdf_bytes(raw_bytes)
        normalized_format: Literal["pdf", "docx"] = "pdf"
        canonical_mime = "application/pdf"
    else:
        _validate_docx_bytes(raw_bytes)
        normalized_format = "docx"
        canonical_mime = (
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        )

    sha256_hex = hashlib.sha256(raw_bytes).hexdigest()
    return ValidatedUpload(
        sanitized_filename=safe_name,
        file_format=normalized_format,
        content_type=canonical_mime,
        file_size_bytes=size,
        sha256_hex=sha256_hex,
        raw_bytes=raw_bytes,
    )


def _validate_pdf_bytes(raw_bytes: bytes) -> None:
    if b"%PDF-" not in raw_bytes[:1024]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid PDF file signature (magic bytes mismatch).",
        )
    if DANGEROUS_PDF_ACTION_RE.search(raw_bytes):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Rejected PDF containing active scripting or launch actions.",
        )


def _validate_docx_bytes(raw_bytes: bytes) -> None:
    if not raw_bytes.startswith(b"PK\x03\x04"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid DOCX archive signature (magic bytes mismatch).",
        )
    try:
        with zipfile.ZipFile(io.BytesIO(raw_bytes)) as archive:
            names = set(archive.namelist())
            if "[Content_Types].xml" not in names or "word/document.xml" not in names:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Invalid DOCX structure: missing required OOXML document parts.",
                )
            for name in names:
                lower_name = name.lower()
                if "vbaproject.bin" in lower_name or lower_name.endswith(".bin"):
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="Macro-enabled or binary-embedded Office files are not permitted.",
                    )

            total_uncompressed = sum(info.file_size for info in archive.infolist())
            if total_uncompressed > MAX_UNCOMPRESSED_DOCX_BYTES:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="DOCX uncompressed payload exceeds safety threshold.",
                )

            # Guard against XML external entity (XXE) declarations inside core XML parts
            for xml_name in ("[Content_Types].xml", "word/document.xml"):
                xml_head = archive.read(xml_name)[:4096]
                if b"<!ENTITY" in xml_head.upper() or b"<!DOCTYPE" in xml_head.upper():
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="Rejected DOCX containing unsafe XML DTD/ENTITY declarations.",
                    )
    except HTTPException:
        raise
    except zipfile.BadZipFile as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Corrupted DOCX archive.",
        ) from exc
