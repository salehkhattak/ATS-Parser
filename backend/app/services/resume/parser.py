import io
import re
from dataclasses import dataclass, field
from typing import Literal

import pymupdf
from docx import Document
from fastapi import HTTPException, status

from app.schemas.resume import DocumentDiagnostics

SECTION_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    (
        "Summary",
        re.compile(
            r"^(professional\s+summary|executive\s+summary|summary|profile|career\s+objective|objective|about\s+me)\s*:?$",
            re.IGNORECASE,
        ),
    ),
    (
        "Experience",
        re.compile(
            r"^(work\s+experience|professional\s+experience|experience|employment\s+history|employment|work\s+history|career\s+history|internships?)\s*:?$",
            re.IGNORECASE,
        ),
    ),
    (
        "Education",
        re.compile(
            r"^(education|academic\s+background|academics|qualifications|educational\s+qualifications)\s*:?$",
            re.IGNORECASE,
        ),
    ),
    (
        "Skills",
        re.compile(
            r"^(technical\s+skills|core\s+competencies|skills\s*&\s*technologies|skills\s*&\s*tools|key\s+skills|skills|technologies|competencies)\s*:?$",
            re.IGNORECASE,
        ),
    ),
    (
        "Projects",
        re.compile(
            r"^(key\s+projects|selected\s+projects|academic\s+projects|personal\s+projects|projects)\s*:?$",
            re.IGNORECASE,
        ),
    ),
    (
        "Certifications",
        re.compile(
            r"^(certifications?\s*&\s*licenses?|licenses?\s*&\s*certifications?|professional\s+certifications?|certifications?|certificates?)\s*:?$",
            re.IGNORECASE,
        ),
    ),
    (
        "Achievements",
        re.compile(
            r"^(achievements?|honors?\s*&\s*awards?|awards?\s*&\s*achievements?|accomplishments?|publications?)\s*:?$",
            re.IGNORECASE,
        ),
    ),
]

BULLET_LINE_RE = re.compile(r"^\s*(?:[\u2022\u2023\u25E6\u2043\u2219•▪◦●\-–—\*]|\d+\.)\s+(.+)$")
QUANTIFIED_RE = re.compile(
    r"(\b\d+(?:\.\d+)?\s*%|\$\s*\d+|\b\d+(?:,\d{3})+|\b\d+x\b|\b\d+\+\s*(?:users|clients|engineers|services|pipelines|projects|microservices|customers|requests|tb|gb|ms)\b)",
    re.IGNORECASE,
)
STRONG_ACTION_VERBS = {
    "achieved", "architected", "automated", "built", "configured", "consolidated",
    "containerized", "created", "cut", "decreased", "delivered", "deployed", "designed",
    "developed", "directed", "drove", "eliminated", "engineered", "established", "expanded",
    "generated", "hardened", "implemented", "improved", "increased", "integrated", "launched",
    "led", "maintained", "managed", "mentored", "migrated", "modernized", "optimized",
    "orchestrated", "overhauled", "pioneered", "reduced", "refactored", "resolved", "scaled",
    "secured", "simplified", "spearheaded", "standardized", "streamlined", "transformed",
}
EMAIL_OR_PHONE_RE = re.compile(
    r"([A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}|\+?\d[\d\s().\-]{7,}\d)"
)


@dataclass
class ParsedDocument:
    raw_text: str
    sections: dict[str, list[str]]
    bullets: list[str]
    hyperlinks: list[str]
    diagnostics: DocumentDiagnostics
    header_footer_text: str = ""
    extra_notes: list[str] = field(default_factory=list)


def parse_resume_document(
    raw_bytes: bytes, file_format: Literal["pdf", "docx"]
) -> ParsedDocument:
    if file_format == "pdf":
        return _parse_pdf(raw_bytes)
    return _parse_docx(raw_bytes)


def _parse_pdf(raw_bytes: bytes) -> ParsedDocument:
    try:
        doc = pymupdf.open(stream=raw_bytes, filetype="pdf")
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unable to open PDF document. Ensure it is not corrupted.",
        ) from exc

    if doc.is_encrypted:
        doc.close()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password-protected PDFs cannot be parsed by ATS systems. Please upload an unencrypted PDF.",
        )

    page_count = max(1, doc.page_count)
    page_texts: list[str] = []
    hyperlinks: list[str] = []
    header_footer_chunks: list[str] = []
    multi_column_pages = 0
    has_tables = False
    total_images = 0

    for page in doc:
        rect = page.rect
        page_width = max(1.0, rect.width)
        page_height = max(1.0, rect.height)
        total_images += len(page.get_images(full=False))

        for link in page.get_links():
            uri = link.get("uri")
            if uri and isinstance(uri, str):
                hyperlinks.append(uri.strip())

        blocks = page.get_text("blocks")
        text_blocks = [b for b in blocks if len(b) >= 7 and b[6] == 0 and str(b[4]).strip()]
        # Sort blocks top-to-bottom, left-to-right for cleaner reading order
        text_blocks.sort(key=lambda b: (round(b[1] / 12.0), b[0]))

        left_col_blocks = 0
        right_col_blocks = 0
        for b in text_blocks:
            x0, y0, x1, y1, block_text = b[0], b[1], b[2], b[3], str(b[4]).strip()
            if y1 < page_height * 0.07 or y0 > page_height * 0.93:
                header_footer_chunks.append(block_text)
            block_width = x1 - x0
            if block_width < page_width * 0.52:
                if x1 <= page_width * 0.52:
                    left_col_blocks += 1
                elif x0 >= page_width * 0.45:
                    right_col_blocks += 1

        if left_col_blocks >= 3 and right_col_blocks >= 3:
            multi_column_pages += 1

        # Detect table-like grid drawings if PyMuPDF find_tables sees structured tables
        try:
            tables = page.find_tables()
            if tables and len(tables.tables) > 0:
                has_tables = True
        except Exception:
            pass

        page_texts.append(page.get_text("text"))

    doc.close()

    full_text = "\n".join(page_texts).strip()
    header_footer_text = "\n".join(header_footer_chunks)
    # Check if contact info appears only in margin header/footer blocks
    body_without_hf = full_text
    for chunk in header_footer_chunks:
        body_without_hf = body_without_hf.replace(chunk, "", 1)

    header_trapped_contact = bool(
        EMAIL_OR_PHONE_RE.search(header_footer_text)
        and not EMAIL_OR_PHONE_RE.search(body_without_hf)
    )

    return _finalize_parsed_document(
        raw_text=full_text,
        file_format="pdf",
        page_count=page_count,
        hyperlinks=hyperlinks,
        has_tables=has_tables,
        has_multi_column_hazard=multi_column_pages > 0,
        header_trapped_contact=header_trapped_contact,
        header_footer_text=header_footer_text,
        total_images=total_images,
    )


def _parse_docx(raw_bytes: bytes) -> ParsedDocument:
    try:
        doc = Document(io.BytesIO(raw_bytes))
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unable to parse DOCX file.",
        ) from exc

    body_lines: list[str] = []
    for para in doc.paragraphs:
        text = para.text.strip()
        if not text:
            continue
        style_name = (para.style.name if para.style else "") or ""
        if "List" in style_name or "Bullet" in style_name:
            if not BULLET_LINE_RE.match(text):
                text = f"• {text}"
        body_lines.append(text)

    table_lines: list[str] = []
    has_tables = len(doc.tables) > 0
    for table in doc.tables:
        for row in table.rows:
            seen_cells: list[str] = []
            for cell in row.cells:
                cell_text = " ".join(p.text.strip() for p in cell.paragraphs if p.text.strip())
                if cell_text and cell_text not in seen_cells:
                    seen_cells.append(cell_text)
            if seen_cells:
                table_lines.append(" | ".join(seen_cells))

    header_footer_lines: list[str] = []
    for section in doc.sections:
        for hf in (section.header, section.footer):
            if hf is not None:
                for p in hf.paragraphs:
                    if p.text.strip():
                        header_footer_lines.append(p.text.strip())

    hyperlinks: list[str] = []
    try:
        for rel in doc.part.rels.values():
            if "hyperlink" in rel.reltype and getattr(rel, "target_ref", None):
                hyperlinks.append(str(rel.target_ref).strip())
    except Exception:
        pass

    body_text = "\n".join(body_lines + table_lines).strip()
    header_footer_text = "\n".join(header_footer_lines).strip()

    header_trapped_contact = bool(
        EMAIL_OR_PHONE_RE.search(header_footer_text) and not EMAIL_OR_PHONE_RE.search(body_text)
    )

    combined_text = (
        f"{header_footer_text}\n{body_text}".strip() if header_footer_text else body_text
    )
    estimated_pages = max(1, round(max(1, len(combined_text.split())) / 475))

    return _finalize_parsed_document(
        raw_text=combined_text,
        file_format="docx",
        page_count=estimated_pages,
        hyperlinks=hyperlinks,
        has_tables=has_tables,
        has_multi_column_hazard=len(doc.tables) > 0 and len(table_lines) > len(body_lines),
        header_trapped_contact=header_trapped_contact,
        header_footer_text=header_footer_text,
        total_images=0,
    )


def _finalize_parsed_document(
    *,
    raw_text: str,
    file_format: Literal["pdf", "docx"],
    page_count: int,
    hyperlinks: list[str],
    has_tables: bool,
    has_multi_column_hazard: bool,
    header_trapped_contact: bool,
    header_footer_text: str,
    total_images: int,
) -> ParsedDocument:
    normalized_lines = [line.strip() for line in raw_text.splitlines()]
    words = raw_text.split()
    word_count = len(words)

    sections: dict[str, list[str]] = {"Header": []}
    current_section = "Header"
    detected_sections: list[str] = []
    bullets: list[str] = []

    for line in normalized_lines:
        if not line:
            continue
        cleaned_heading = re.sub(r"^[\d.\-–—•*#\s]+", "", line).strip()
        matched_section: str | None = None
        if len(cleaned_heading.split()) <= 5 and len(cleaned_heading) <= 48:
            for canonical_name, pattern in SECTION_PATTERNS:
                if pattern.match(cleaned_heading):
                    matched_section = canonical_name
                    break

        if matched_section:
            current_section = matched_section
            if matched_section not in detected_sections:
                detected_sections.append(matched_section)
            sections.setdefault(current_section, [])
            continue

        sections.setdefault(current_section, []).append(line)
        bullet_match = BULLET_LINE_RE.match(line)
        if bullet_match:
            bullets.append(bullet_match.group(1).strip())

    # If resume used plain newline items in Experience without explicit bullet glyphs, inspect sentences
    if not bullets and "Experience" in sections:
        for exp_line in sections["Experience"]:
            if len(exp_line.split()) >= 7:
                bullets.append(exp_line)

    quantified_count = sum(1 for b in bullets if QUANTIFIED_RE.search(b))
    action_verb_count = 0
    for b in bullets:
        first_word = re.sub(r"[^A-Za-z]", "", b.split()[0]).lower() if b.split() else ""
        if first_word in STRONG_ACTION_VERBS:
            action_verb_count += 1

    image_only_warning = word_count < 25 and (file_format == "pdf" and total_images > 0 or word_count < 10)

    diagnostics = DocumentDiagnostics(
        file_format=file_format,
        page_count=page_count,
        word_count=word_count,
        character_count=len(raw_text),
        bullet_count=len(bullets),
        quantified_bullet_count=quantified_count,
        action_verb_bullet_count=action_verb_count,
        detected_sections=detected_sections,
        has_tables=has_tables,
        has_multi_column_hazard=has_multi_column_hazard,
        header_trapped_contact=header_trapped_contact,
        image_only_warning=image_only_warning,
        hyperlinks_count=len(set(hyperlinks)),
    )

    return ParsedDocument(
        raw_text=raw_text,
        sections=sections,
        bullets=bullets,
        hyperlinks=list(dict.fromkeys(hyperlinks)),
        diagnostics=diagnostics,
        header_footer_text=header_footer_text,
    )
