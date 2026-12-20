import json
import re
from dataclasses import dataclass

from app.schemas.resume import (
    CertificationItem,
    ContactInfoSchema,
    EducationItem,
    ProjectItem,
    StructuredResumeProfile,
    WorkExperienceItem,
)
from app.services.ai.provider import ai_gateway
from app.services.resume.parser import BULLET_LINE_RE, QUANTIFIED_RE, ParsedDocument

TECHNICAL_SKILL_TAXONOMY: dict[str, str] = {
    "python": "Python",
    "typescript": "TypeScript",
    "javascript": "JavaScript",
    "java": "Java",
    "c++": "C++",
    "c#": "C#",
    "golang": "Go",
    "rust": "Rust",
    "sql": "SQL",
    "bash": "Bash",
    "powershell": "PowerShell",
    "r": "R",
    "scala": "Scala",
    "kotlin": "Kotlin",
    "swift": "Swift",
    "php": "PHP",
    "ruby": "Ruby",
    "react": "React",
    "next.js": "Next.js",
    "nextjs": "Next.js",
    "vue": "Vue.js",
    "angular": "Angular",
    "tailwind": "Tailwind CSS",
    "tailwindcss": "Tailwind CSS",
    "html": "HTML5",
    "css": "CSS3",
    "node.js": "Node.js",
    "nodejs": "Node.js",
    "express": "Express.js",
    "fastapi": "FastAPI",
    "django": "Django",
    "flask": "Flask",
    "spring boot": "Spring Boot",
    "graphql": "GraphQL",
    "rest api": "REST APIs",
    "rest apis": "REST APIs",
    "grpc": "gRPC",
    "microservices": "Microservices",
    "postgresql": "PostgreSQL",
    "postgres": "PostgreSQL",
    "mysql": "MySQL",
    "mongodb": "MongoDB",
    "redis": "Redis",
    "elasticsearch": "Elasticsearch",
    "dynamodb": "DynamoDB",
    "snowflake": "Snowflake",
    "pgvector": "pgvector",
    "sqlalchemy": "SQLAlchemy",
    "pydantic": "Pydantic",
    "aws": "AWS",
    "amazon web services": "AWS",
    "gcp": "GCP",
    "google cloud": "GCP",
    "azure": "Azure",
    "kubernetes": "Kubernetes",
    "k8s": "Kubernetes",
    "machine learning": "Machine Learning",
    "deep learning": "Deep Learning",
    "nlp": "NLP",
    "llm": "LLMs",
    "llms": "LLMs",
    "rag": "RAG",
    "pytorch": "PyTorch",
    "tensorflow": "TensorFlow",
    "scikit-learn": "scikit-learn",
    "pandas": "Pandas",
    "numpy": "NumPy",
    "spark": "Apache Spark",
    "kafka": "Apache Kafka",
    "celery": "Celery",
    "system design": "System Design",
    "ci/cd": "CI/CD",
    "devsecops": "DevSecOps",
    "devops": "DevOps",
    "mlops": "MLOps",
    "oauth": "OAuth 2.0",
    "jwt": "JWT",
}

TOOLS_TAXONOMY: dict[str, str] = {
    "docker": "Docker",
    "terraform": "Terraform",
    "ansible": "Ansible",
    "helm": "Helm",
    "jenkins": "Jenkins",
    "github actions": "GitHub Actions",
    "gitlab ci": "GitLab CI",
    "circleci": "CircleCI",
    "git": "Git",
    "github": "GitHub",
    "gitlab": "GitLab",
    "jira": "Jira",
    "confluence": "Confluence",
    "linux": "Linux",
    "nginx": "Nginx",
    "prometheus": "Prometheus",
    "grafana": "Grafana",
    "datadog": "Datadog",
    "sentry": "Sentry",
    "postman": "Postman",
    "figma": "Figma",
    "tableau": "Tableau",
    "power bi": "Power BI",
    "airflow": "Apache Airflow",
    "dbt": "dbt",
    "minio": "MinIO",
    "s3": "Amazon S3",
    "alembic": "Alembic",
    "pytest": "Pytest",
    "playwright": "Playwright",
    "cypress": "Cypress",
}

GENERAL_SKILL_TAXONOMY: dict[str, str] = {
    "agile": "Agile / Scrum",
    "scrum": "Agile / Scrum",
    "cross-functional": "Cross-Functional Collaboration",
    "leadership": "Technical Leadership",
    "mentoring": "Mentorship",
    "mentored": "Mentorship",
    "project management": "Project Management",
    "product strategy": "Product Strategy",
    "stakeholder": "Stakeholder Communication",
    "troubleshooting": "Troubleshooting",
    "code review": "Code Review",
    "testing": "Automated Testing",
    "security": "Application Security",
    "documentation": "Technical Documentation",
}

EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}\b")
PHONE_RE = re.compile(r"(?:\+\d{1,3}[\s.\-]?)?(?:\(\d{2,4}\)[\s.\-]?|\d{2,4}[\s.\-])\d{3,4}[\s.\-]?\d{3,4}")
LINKEDIN_RE = re.compile(r"(?:https?://)?(?:www\.)?linkedin\.com/in/[A-Za-z0-9\-_%]+/?", re.IGNORECASE)
GITHUB_RE = re.compile(r"(?:https?://)?(?:www\.)?github\.com/[A-Za-z0-9\-_.]+/?", re.IGNORECASE)
URL_RE = re.compile(r"https?://[A-Za-z0-9.\-_/~:?#\[\]@!$&'()*+,;=%]+", re.IGNORECASE)
DATE_RANGE_RE = re.compile(
    r"((?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)[a-z]*\.?\s+\d{4}|\d{1,2}/\d{4}|\b(?:19|20)\d{2}\b)"
    r"\s*(?:[-–—]|to)\s*"
    r"((?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)[a-z]*\.?\s+\d{4}|\d{1,2}/\d{4}|\b(?:19|20)\d{2}\b|Present|Current|Now)",
    re.IGNORECASE,
)
DEGREE_KEYWORDS_RE = re.compile(
    r"\b(Bachelor|Master|B\.?S\.?|M\.?S\.?|B\.?Tech|M\.?Tech|B\.?E\.?|M\.?B\.?A\.?|Ph\.?D\.?|Associate|Diploma|Computer Science|Software Engineering|Information Technology|Data Science|Engineering)\b",
    re.IGNORECASE,
)


@dataclass
class NormalizedSkillRecord:
    skill_name: str
    normalized_name: str
    category: str  # technical | tool | general
    evidenced_in_experience: bool


@dataclass
class ExtractionResult:
    profile: StructuredResumeProfile
    skills: list[NormalizedSkillRecord]
    extraction_method: str


def extract_structured_resume(parsed_doc: ParsedDocument) -> ExtractionResult:
    schema_hint = json.dumps(StructuredResumeProfile.model_json_schema(), indent=2)
    system_prompt = (
        "You are a precision ATS Resume Structured Extraction Engine.\n"
        "Extract factual candidate details from the provided resume text and return ONLY a valid "
        "JSON object matching the exact fields of the StructuredResumeProfile schema below.\n\n"
        f"SCHEMA:\n{schema_hint}\n\n"
        "STRICT GROUNDING RULES:\n"
        "1. NEVER invent, guess, or extrapolate employers, titles, dates, degrees, metrics, or skills.\n"
        "2. If a scalar field is absent, return null. If a list field has no items, return [].\n"
        "3. Separate programming languages/frameworks/cloud/databases into `technical_skills`, "
        "operational platforms/CI/containers/dev tools into `tools_and_technologies`, and domain/soft "
        "competencies into `skills`.\n"
        "4. Include internships under `work_experience`."
    )
    user_prompt = (
        f"DETECTED HYPERLINKS: {parsed_doc.hyperlinks}\n\n"
        f"RESUME TEXT:\n{parsed_doc.raw_text[:24000]}"
    )

    llm_json, method = ai_gateway.generate_structured_json(
        system_prompt=system_prompt,
        user_prompt=user_prompt,
    )

    heuristic_profile = _heuristic_extract(parsed_doc)

    if llm_json is not None:
        try:
            validated = StructuredResumeProfile.model_validate(llm_json)
            merged = _merge_and_ground_profile(validated, heuristic_profile, parsed_doc)
            skills = _build_skill_records(merged, parsed_doc)
            return ExtractionResult(profile=merged, skills=skills, extraction_method=method)
        except Exception:
            pass

    skills = _build_skill_records(heuristic_profile, parsed_doc)
    return ExtractionResult(
        profile=heuristic_profile,
        skills=skills,
        extraction_method="heuristic",
    )


def _heuristic_extract(parsed_doc: ParsedDocument) -> StructuredResumeProfile:
    raw_text = parsed_doc.raw_text
    all_sources_text = f"{raw_text}\n" + "\n".join(parsed_doc.hyperlinks)

    email_match = EMAIL_RE.search(all_sources_text)
    phone_match = PHONE_RE.search(raw_text)
    linkedin_match = LINKEDIN_RE.search(all_sources_text)
    github_match = GITHUB_RE.search(all_sources_text)

    portfolio_url: str | None = None
    for url in URL_RE.findall(all_sources_text):
        lower_u = url.lower()
        if "linkedin.com" not in lower_u and "github.com" not in lower_u and "mailto:" not in lower_u:
            portfolio_url = url.rstrip(".,;)")
            break

    header_lines = parsed_doc.sections.get("Header", [])
    full_name = _extract_candidate_name(header_lines, raw_text)
    location = _extract_location(header_lines)

    contact = ContactInfoSchema(
        email=email_match.group(0) if email_match else None,
        phone=phone_match.group(0).strip() if phone_match else None,
        location=location,
        linkedin_url=_normalize_url(linkedin_match.group(0)) if linkedin_match else None,
        github_url=_normalize_url(github_match.group(0)) if github_match else None,
        portfolio_url=portfolio_url,
    )

    summary_lines = parsed_doc.sections.get("Summary", [])
    professional_summary = " ".join(summary_lines).strip() or None

    tech_skills, tools, general_skills = _scan_taxonomy_skills(raw_text)
    # Also parse explicit comma/pipe separated tokens in Skills section
    for skill_line in parsed_doc.sections.get("Skills", []):
        cleaned_line = re.sub(r"^[A-Za-z &/]+:\s*", "", skill_line)
        for token in re.split(r"[,|•·;/]", cleaned_line):
            tok = token.strip().strip("-•*.")
            if 2 <= len(tok) <= 38 and not tok.isdigit():
                lower_tok = tok.lower()
                if lower_tok in TOOLS_TAXONOMY:
                    if TOOLS_TAXONOMY[lower_tok] not in tools:
                        tools.append(TOOLS_TAXONOMY[lower_tok])
                elif lower_tok in TECHNICAL_SKILL_TAXONOMY:
                    if TECHNICAL_SKILL_TAXONOMY[lower_tok] not in tech_skills:
                        tech_skills.append(TECHNICAL_SKILL_TAXONOMY[lower_tok])
                elif tok not in tech_skills and tok not in tools and tok not in general_skills:
                    tech_skills.append(tok)

    work_experience = _extract_work_experience(parsed_doc.sections.get("Experience", []))
    education = _extract_education(parsed_doc.sections.get("Education", []))
    certifications = _extract_certifications(parsed_doc.sections.get("Certifications", []))
    projects = _extract_projects(parsed_doc.sections.get("Projects", []))

    achievements = list(parsed_doc.sections.get("Achievements", []))
    for bullet in parsed_doc.bullets:
        if QUANTIFIED_RE.search(bullet) and bullet not in achievements:
            achievements.append(bullet)

    est_years = _estimate_experience_years(raw_text, work_experience)

    return StructuredResumeProfile(
        full_name=full_name,
        contact_info=contact,
        professional_summary=professional_summary,
        skills=general_skills[:25],
        technical_skills=tech_skills[:40],
        tools_and_technologies=tools[:35],
        work_experience=work_experience,
        education=education,
        certifications=certifications,
        projects=projects,
        achievements=achievements[:15],
        estimated_total_experience_years=est_years,
    )


def _normalize_url(url: str) -> str:
    cleaned = url.strip().rstrip(".,;)")
    if not cleaned.lower().startswith("http"):
        return f"https://{cleaned}"
    return cleaned


def _extract_candidate_name(header_lines: list[str], raw_text: str) -> str | None:
    candidates = header_lines[:5] if header_lines else raw_text.splitlines()[:5]
    for line in candidates:
        stripped = line.strip()
        if not stripped or "@" in stripped or "http" in stripped.lower():
            continue
        if any(ch.isdigit() for ch in stripped):
            continue
        # Remove pipe/contact suffixes if on single line
        first_segment = re.split(r"[|•·,]", stripped)[0].strip()
        words = first_segment.split()
        if 2 <= len(words) <= 4 and all(re.match(r"^[A-Za-z.'\-]+$", w) for w in words):
            return " ".join(w.capitalize() if w.isupper() else w for w in words)
    return None


def _extract_location(header_lines: list[str]) -> str | None:
    city_state_re = re.compile(
        r"\b([A-Z][a-zA-Z.\s]{2,24},\s*(?:[A-Z]{2}|[A-Z][a-zA-Z\s]{2,20}))\b"
    )
    for line in header_lines[:6]:
        match = city_state_re.search(line)
        if match:
            candidate = match.group(1).strip()
            if "@" not in candidate and "linkedin" not in candidate.lower():
                return candidate
    return None


def _scan_taxonomy_skills(text: str) -> tuple[list[str], list[str], list[str]]:
    lowered = text.lower()
    tech: list[str] = []
    tools: list[str] = []
    general: list[str] = []

    for key, canonical in TECHNICAL_SKILL_TAXONOMY.items():
        pattern = r"(?<![a-z0-9])" + re.escape(key) + r"(?![a-z0-9])"
        if re.search(pattern, lowered) and canonical not in tech:
            tech.append(canonical)

    for key, canonical in TOOLS_TAXONOMY.items():
        pattern = r"(?<![a-z0-9])" + re.escape(key) + r"(?![a-z0-9])"
        if re.search(pattern, lowered) and canonical not in tools:
            tools.append(canonical)

    for key, canonical in GENERAL_SKILL_TAXONOMY.items():
        pattern = r"(?<![a-z0-9])" + re.escape(key) + r"(?![a-z0-9])"
        if re.search(pattern, lowered) and canonical not in general:
            general.append(canonical)

    return tech, tools, general


def _extract_work_experience(lines: list[str]) -> list[WorkExperienceItem]:
    if not lines:
        return []

    items: list[WorkExperienceItem] = []
    current: WorkExperienceItem | None = None

    for line in lines:
        bullet_match = BULLET_LINE_RE.match(line)
        date_match = DATE_RANGE_RE.search(line)

        if date_match and not bullet_match:
            if current is not None:
                items.append(current)
            start_d, end_d = date_match.group(1).strip(), date_match.group(2).strip()
            is_curr = end_d.lower() in {"present", "current", "now"}
            header_part = line[: date_match.start()].strip(" |–—-•,")
            title, company = _split_role_company(header_part)
            current = WorkExperienceItem(
                title=title or (header_part or "Role"),
                company=company,
                start_date=start_d,
                end_date=end_d,
                is_current=is_curr,
                bullets=[],
            )
        elif bullet_match:
            bullet_text = bullet_match.group(1).strip()
            if current is None:
                current = WorkExperienceItem(title="Experience", bullets=[])
            current.bullets.append(bullet_text)
        else:
            if current is None:
                title, company = _split_role_company(line)
                current = WorkExperienceItem(title=title or line, company=company, bullets=[])
            elif not current.company and len(line.split()) <= 8:
                current.company = line.strip()
            elif len(line.split()) >= 7:
                current.bullets.append(line.strip())

    if current is not None:
        items.append(current)

    for item in items:
        combined_bullets = " ".join(item.bullets)
        tech, tools, _ = _scan_taxonomy_skills(combined_bullets)
        item.technologies = list(dict.fromkeys(tech + tools))[:15]

    return items[:12]


def _split_role_company(header: str) -> tuple[str | None, str | None]:
    if not header:
        return None, None
    for sep in (" at ", " @ ", " | ", " — ", " – ", " - "):
        if sep in header:
            parts = [p.strip() for p in header.split(sep, 1)]
            return parts[0] or None, parts[1] or None
    return header.strip(), None


def _extract_education(lines: list[str]) -> list[EducationItem]:
    if not lines:
        return []
    items: list[EducationItem] = []
    current: EducationItem | None = None

    for line in lines:
        cleaned = BULLET_LINE_RE.sub(r"\1", line).strip()
        if DEGREE_KEYWORDS_RE.search(cleaned) or "university" in cleaned.lower() or "college" in cleaned.lower() or "institute" in cleaned.lower():
            if current is not None:
                items.append(current)
            year_match = re.search(r"\b(19|20)\d{2}\b", cleaned)
            gpa_match = re.search(r"GPA[:\s]*([0-9.]+(?:/[0-9.]+)?)", cleaned, re.IGNORECASE)
            if "university" in cleaned.lower() or "college" in cleaned.lower() or "institute" in cleaned.lower():
                current = EducationItem(
                    institution=cleaned,
                    graduation_date=year_match.group(0) if year_match else None,
                    gpa=gpa_match.group(1) if gpa_match else None,
                )
            else:
                current = EducationItem(
                    degree=cleaned,
                    graduation_date=year_match.group(0) if year_match else None,
                    gpa=gpa_match.group(1) if gpa_match else None,
                )
        elif current is not None:
            if current.degree is None and DEGREE_KEYWORDS_RE.search(cleaned):
                current.degree = cleaned
            elif current.institution is None:
                current.institution = cleaned
            else:
                current.details.append(cleaned)

    if current is not None:
        items.append(current)
    return items[:6]


def _extract_certifications(lines: list[str]) -> list[CertificationItem]:
    certs: list[CertificationItem] = []
    for line in lines:
        cleaned = BULLET_LINE_RE.sub(r"\1", line).strip()
        if len(cleaned) >= 3:
            parts = [p.strip() for p in re.split(r"[|–—\-]", cleaned, maxsplit=1)]
            certs.append(
                CertificationItem(
                    name=parts[0],
                    issuer=parts[1] if len(parts) > 1 else None,
                )
            )
    return certs[:12]


def _extract_projects(lines: list[str]) -> list[ProjectItem]:
    if not lines:
        return []
    projects: list[ProjectItem] = []
    current: ProjectItem | None = None

    for line in lines:
        bullet_match = BULLET_LINE_RE.match(line)
        if not bullet_match and len(line.split()) <= 10:
            if current is not None:
                projects.append(current)
            url_m = URL_RE.search(line)
            title_clean = URL_RE.sub("", line).strip(" |–—-:")
            current = ProjectItem(
                name=title_clean or "Project",
                url=url_m.group(0) if url_m else None,
                bullets=[],
            )
        else:
            b_text = bullet_match.group(1).strip() if bullet_match else line.strip()
            if current is None:
                current = ProjectItem(name="Selected Project", bullets=[])
            current.bullets.append(b_text)

    if current is not None:
        projects.append(current)

    for proj in projects:
        joined = f"{proj.name} {' '.join(proj.bullets)}"
        tech, tools, _ = _scan_taxonomy_skills(joined)
        proj.technologies = list(dict.fromkeys(tech + tools))[:12]
        if proj.bullets and not proj.description:
            proj.description = proj.bullets[0]

    return projects[:10]


def _estimate_experience_years(raw_text: str, experiences: list[WorkExperienceItem]) -> float | None:
    explicit = re.search(
        r"\b(\d{1,2})\+?\s*years?\s+of\s+(?:professional\s+|relevant\s+)?experience\b",
        raw_text,
        re.IGNORECASE,
    )
    if explicit:
        return float(explicit.group(1))
    years_found = [int(y) for y in re.findall(r"\b((?:19|20)\d{2})\b", " ".join(
        f"{e.start_date or ''} {e.end_date or ''}" for e in experiences
    ))]
    if years_found:
        span = max(years_found) - min(years_found)
        return float(max(1, min(span, 40)))
    return None


def _merge_and_ground_profile(
    llm_profile: StructuredResumeProfile,
    heuristic_profile: StructuredResumeProfile,
    parsed_doc: ParsedDocument,
) -> StructuredResumeProfile:
    """Ensures contact links found in metadata aren't dropped and blocks ungrounded skills."""
    raw_lower = parsed_doc.raw_text.lower()

    contact = llm_profile.contact_info
    h_contact = heuristic_profile.contact_info
    merged_contact = ContactInfoSchema(
        email=contact.email or h_contact.email,
        phone=contact.phone or h_contact.phone,
        location=contact.location or h_contact.location,
        linkedin_url=contact.linkedin_url or h_contact.linkedin_url,
        github_url=contact.github_url or h_contact.github_url,
        portfolio_url=contact.portfolio_url or h_contact.portfolio_url,
    )

    def ground_list(items: list[str], fallback: list[str]) -> list[str]:
        grounded = [s.strip() for s in items if s and s.strip() and s.strip().lower() in raw_lower]
        for fb in fallback:
            if fb.lower() not in {g.lower() for g in grounded}:
                grounded.append(fb)
        return grounded

    return StructuredResumeProfile(
        full_name=llm_profile.full_name or heuristic_profile.full_name,
        contact_info=merged_contact,
        professional_summary=llm_profile.professional_summary or heuristic_profile.professional_summary,
        skills=ground_list(llm_profile.skills, heuristic_profile.skills),
        technical_skills=ground_list(llm_profile.technical_skills, heuristic_profile.technical_skills),
        tools_and_technologies=ground_list(
            llm_profile.tools_and_technologies, heuristic_profile.tools_and_technologies
        ),
        work_experience=llm_profile.work_experience or heuristic_profile.work_experience,
        education=llm_profile.education or heuristic_profile.education,
        certifications=llm_profile.certifications or heuristic_profile.certifications,
        projects=llm_profile.projects or heuristic_profile.projects,
        achievements=llm_profile.achievements or heuristic_profile.achievements,
        estimated_total_experience_years=(
            llm_profile.estimated_total_experience_years
            or heuristic_profile.estimated_total_experience_years
        ),
    )


def _build_skill_records(
    profile: StructuredResumeProfile, parsed_doc: ParsedDocument
) -> list[NormalizedSkillRecord]:
    experience_corpus = " ".join(
        [
            " ".join(exp.bullets) + " " + " ".join(exp.technologies)
            for exp in profile.work_experience
        ]
        + [
            " ".join(proj.bullets) + " " + " ".join(proj.technologies) + " " + (proj.description or "")
            for proj in profile.projects
        ]
    ).lower()

    records: list[NormalizedSkillRecord] = []
    seen: set[str] = set()

    for category, skill_list in (
        ("technical", profile.technical_skills),
        ("tool", profile.tools_and_technologies),
        ("general", profile.skills),
    ):
        for name in skill_list:
            cleaned = name.strip()
            norm = cleaned.lower()
            if not cleaned or norm in seen:
                continue
            seen.add(norm)
            evidenced = bool(norm in experience_corpus)
            records.append(
                NormalizedSkillRecord(
                    skill_name=cleaned[:120],
                    normalized_name=norm[:120],
                    category=category,
                    evidenced_in_experience=evidenced,
                )
            )
    return records
