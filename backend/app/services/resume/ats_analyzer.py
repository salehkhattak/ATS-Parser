import re
from typing import Literal

from app.schemas.resume import (
    ATSCategoryScore,
    ATSReadinessReport,
    ATSRecommendationItem,
    StructuredResumeProfile,
    WeakSectionItem,
)
from app.services.resume.extractor import NormalizedSkillRecord
from app.services.resume.parser import ParsedDocument

WEAK_PHRASES = (
    "responsible for",
    "duties included",
    "helped with",
    "worked on",
    "assisted in",
    "tasked with",
)
FIRST_PERSON_RE = re.compile(r"\b(i|me|my|myself)\b", re.IGNORECASE)
REPEATED_WORD_RE = re.compile(r"\b([a-z]{3,})\s+\1\b", re.IGNORECASE)
COMMON_MISSPELLINGS: dict[str, str] = {
    "managment": "management",
    "developement": "development",
    "experiance": "experience",
    "responsibilites": "responsibilities",
    "acheived": "achieved",
    "enviroment": "environment",
    "implementaion": "implementation",
    "architechture": "architecture",
    "kubernets": "Kubernetes",
    "postgress": "PostgreSQL",
    "javascipt": "JavaScript",
    "pyhton": "Python",
    "collabaration": "collaboration",
    "optmized": "optimized",
}


def _status_for_score(score: float) -> Literal["strong", "moderate", "needs_attention"]:
    if score >= 80:
        return "strong"
    if score >= 60:
        return "moderate"
    return "needs_attention"


def evaluate_ats_readiness(
    parsed_doc: ParsedDocument,
    profile: StructuredResumeProfile,
    skills: list[NormalizedSkillRecord],
) -> ATSReadinessReport:
    """Computes General ATS Readiness across all 9 required categories (0–100)."""
    diag = parsed_doc.diagnostics
    missing_info: list[str] = []
    weak_sections: list[WeakSectionItem] = []
    recommendations: list[ATSRecommendationItem] = []
    categories: list[ATSCategoryScore] = []

    # 1. Contact Information Completeness (Weight: 10%)
    c_score = 0.0
    c_findings: list[str] = []
    c_recs: list[str] = []
    contact = profile.contact_info

    if profile.full_name:
        c_score += 20
        c_findings.append(f"Candidate name detected ({profile.full_name}).")
    else:
        missing_info.append("Full candidate name at top of document")
        c_recs.append("Place your full name prominently on the first line in plain text.")

    if contact.email:
        c_score += 25
        c_findings.append("Valid email address present.")
    else:
        missing_info.append("Professional email address")
        c_recs.append("Add a professional email address in the main document body.")

    if contact.phone:
        c_score += 20
        c_findings.append("Phone number detected.")
    else:
        missing_info.append("Direct phone number")
        c_recs.append("Include a reachable phone number with country/area code.")

    if contact.location:
        c_score += 15
        c_findings.append(f"Location detected ({contact.location}).")
    else:
        missing_info.append("City / Region location")
        c_recs.append("Add your city and state/country so recruiters can verify location/timezone fit.")

    if contact.linkedin_url or contact.github_url or contact.portfolio_url:
        c_score += 20
        c_findings.append("Professional profile link (LinkedIn/GitHub/Portfolio) included.")
    else:
        missing_info.append("LinkedIn, GitHub, or Portfolio URL")
        c_recs.append("Include a clickable LinkedIn or GitHub profile URL.")

    if diag.header_trapped_contact:
        c_score = max(25.0, c_score - 25.0)
        c_recs.append(
            "Move contact details out of the Word/PDF page header into the main body so legacy ATS parsers do not skip them."
        )
        recommendations.append(
            ATSRecommendationItem(
                priority="high",
                category="contact_completeness",
                title="Relocate header-trapped contact information",
                action="Move your email and phone out of the document header margin into the primary top text block.",
            )
        )

    categories.append(
        ATSCategoryScore(
            key="contact_completeness",
            label="Contact Information Completeness",
            score=round(min(100.0, c_score), 1),
            weight=0.10,
            status=_status_for_score(c_score),
            findings=c_findings,
            recommendations=c_recs,
        )
    )

    # 2. Resume Structure (Weight: 12%)
    struct_score = 100.0
    struct_findings: list[str] = []
    struct_recs: list[str] = []

    if len(diag.detected_sections) >= 4:
        struct_findings.append(
            f"Clear standard section headings identified ({', '.join(diag.detected_sections)})."
        )
    elif len(diag.detected_sections) >= 2:
        struct_score -= 22
        struct_recs.append(
            "Use conventional ATS headings such as 'Professional Summary', 'Work Experience', 'Technical Skills', and 'Education'."
        )
    else:
        struct_score -= 45
        struct_recs.append(
            "Add explicit standard section headings—ATS parsers rely on recognizable headers to segment experience and education."
        )
        weak_sections.append(
            WeakSectionItem(
                section="Document Structure",
                issue="Fewer than 2 standard ATS section headers were detected.",
                severity="high",
                suggestion="Organize content under clear headings: Summary, Experience, Skills, Projects, and Education.",
            )
        )

    if diag.page_count > 3:
        struct_score -= 18
        struct_recs.append(f"Condense your {diag.page_count}-page resume to 1–2 high-impact pages.")
    else:
        struct_findings.append(f"Page length ({diag.page_count} page(s)) fits standard recruiter expectations.")

    dated_roles = sum(1 for exp in profile.work_experience if exp.start_date)
    if profile.work_experience and dated_roles < len(profile.work_experience):
        struct_score -= 15
        struct_recs.append("Include consistent Month YYYY – Month YYYY date ranges on every role.")

    struct_score = max(0.0, min(100.0, struct_score))
    categories.append(
        ATSCategoryScore(
            key="resume_structure",
            label="Resume Structure",
            score=round(struct_score, 1),
            weight=0.12,
            status=_status_for_score(struct_score),
            findings=struct_findings,
            recommendations=struct_recs,
        )
    )

    # 3. Section Completeness (Weight: 12%)
    sec_score = 0.0
    sec_findings: list[str] = []
    sec_recs: list[str] = []

    if profile.professional_summary and len(profile.professional_summary.split()) >= 18:
        sec_score += 20
        sec_findings.append("Focused professional summary present.")
    else:
        missing_info.append("Professional Summary section")
        sec_recs.append("Add a 2–4 line Professional Summary highlighting years of experience and core specialization.")

    if profile.work_experience:
        sec_score += 35
        sec_findings.append(f"{len(profile.work_experience)} work/internship experience entry(ies) extracted.")
    else:
        missing_info.append("Work Experience / Internships section")
        sec_recs.append("Include a dedicated Work Experience or Internships section with chronological roles.")
        weak_sections.append(
            WeakSectionItem(
                section="Work Experience",
                issue="No structured work experience entries were detected.",
                severity="high",
                suggestion="Add roles with Title, Company, Date Range, and 3–5 outcome-driven bullet points.",
            )
        )

    if profile.education:
        sec_score += 20
        sec_findings.append(f"{len(profile.education)} education record(s) found.")
    else:
        missing_info.append("Education section")
        sec_recs.append("Add your degree, institution, and graduation year under an 'Education' heading.")

    if len(skills) >= 5:
        sec_score += 15
        sec_findings.append("Dedicated skills inventory present.")
    else:
        sec_recs.append("Expand your Skills section to list core languages, frameworks, and tools.")

    if profile.projects or profile.certifications:
        sec_score += 10
        sec_findings.append("Supplemental Projects and/or Certifications strengthen credibility.")
    else:
        sec_recs.append("Consider adding relevant Technical Projects or Certifications if applicable.")

    categories.append(
        ATSCategoryScore(
            key="section_completeness",
            label="Section Completeness",
            score=round(min(100.0, sec_score), 1),
            weight=0.12,
            status=_status_for_score(sec_score),
            findings=sec_findings,
            recommendations=sec_recs,
        )
    )

    # 4. Keyword Relevance (Weight: 12%)
    tech_and_tools_count = len(profile.technical_skills) + len(profile.tools_and_technologies)
    kw_score = min(100.0, 30.0 + tech_and_tools_count * 4.5) if tech_and_tools_count > 0 else 20.0
    kw_findings: list[str] = []
    kw_recs: list[str] = []

    if tech_and_tools_count >= 12:
        kw_findings.append(
            f"Strong domain & technical vocabulary ({tech_and_tools_count} recognized technologies/tools)."
        )
    elif tech_and_tools_count >= 5:
        kw_findings.append(f"{tech_and_tools_count} technical/tool keywords identified.")
        kw_recs.append("Spell out exact frameworks, cloud services, and methodologies used in your projects.")
    else:
        kw_recs.append(
            "Low industry keyword density—explicitly name concrete tools, languages, or domain methodologies you have used."
        )
        recommendations.append(
            ATSRecommendationItem(
                priority="high",
                category="keyword_relevance",
                title="Increase concrete technical & domain keyword specificity",
                action="Replace generic terms ('databases', 'cloud') with the exact technologies you used (e.g., PostgreSQL, AWS ECS).",
            )
        )

    categories.append(
        ATSCategoryScore(
            key="keyword_relevance",
            label="Keyword Relevance",
            score=round(kw_score, 1),
            weight=0.12,
            status=_status_for_score(kw_score),
            findings=kw_findings,
            recommendations=kw_recs,
        )
    )

    # 5. Experience Descriptions (Weight: 14%)
    exp_findings: list[str] = []
    exp_recs: list[str] = []
    total_bullets = max(1, diag.bullet_count)
    action_ratio = diag.action_verb_bullet_count / total_bullets if diag.bullet_count > 0 else 0.0
    weak_phrase_hits = sum(
        1 for b in parsed_doc.bullets if any(wp in b.lower() for wp in WEAK_PHRASES)
    )

    if diag.bullet_count == 0:
        exp_score = 25.0
        exp_recs.append("Convert dense experience paragraphs into crisp, scannable bullet points (3–6 per role).")
        weak_sections.append(
            WeakSectionItem(
                section="Experience Descriptions",
                issue="Experience is written without distinct bullet points.",
                severity="high",
                suggestion="Break role descriptions into concise bullets starting with strong past-tense action verbs.",
            )
        )
    else:
        exp_score = 55.0 + min(35.0, action_ratio * 45.0) + (10.0 if diag.bullet_count >= 6 else 0.0)
        exp_score -= min(25.0, weak_phrase_hits * 8.0)
        exp_findings.append(
            f"{diag.action_verb_bullet_count} of {diag.bullet_count} bullets lead with strong action verbs."
        )
        if weak_phrase_hits > 0:
            exp_recs.append(
                f"Replace {weak_phrase_hits} passive phrase(s) ('Responsible for...', 'Helped with...') with direct ownership verbs."
            )
        if action_ratio < 0.5:
            exp_recs.append("Start every experience bullet with a decisive action verb (e.g., Architected, Automated, Reduced).")

    exp_score = max(0.0, min(100.0, exp_score))
    categories.append(
        ATSCategoryScore(
            key="experience_descriptions",
            label="Experience Descriptions",
            score=round(exp_score, 1),
            weight=0.14,
            status=_status_for_score(exp_score),
            findings=exp_findings,
            recommendations=exp_recs,
        )
    )

    # 6. Achievement Quality (Weight: 14%)
    ach_findings: list[str] = []
    ach_recs: list[str] = []
    quant_ratio = diag.quantified_bullet_count / total_bullets if diag.bullet_count > 0 else 0.0

    if diag.quantified_bullet_count == 0:
        ach_score = 30.0
        ach_recs.append(
            "No measurable impact metrics were detected—add percentages, latency/cost savings, scale, or team throughput."
        )
        weak_sections.append(
            WeakSectionItem(
                section="Achievement Impact",
                issue="Bullets describe duties rather than measurable outcomes.",
                severity="high",
                suggestion="Apply the 'Action + System/Context + Measurable Result' formula to top bullets.",
            )
        )
        recommendations.append(
            ATSRecommendationItem(
                priority="high",
                category="achievement_quality",
                title="Add measurable outcomes to experience bullets",
                action="Quantify scope and results (e.g., response-time reduction %, requests/sec, deployment time saved, or users served).",
            )
        )
    else:
        ach_score = min(100.0, 48.0 + quant_ratio * 95.0)
        ach_findings.append(
            f"{diag.quantified_bullet_count} bullet(s) ({int(round(quant_ratio * 100))}%) include quantified outcomes."
        )
        if quant_ratio < 0.40:
            ach_recs.append(
                "Aim to quantify at least 40–50% of your experience bullets with concrete metrics or system scale."
            )
            recommendations.append(
                ATSRecommendationItem(
                    priority="medium",
                    category="achievement_quality",
                    title="Strengthen metric density across roles",
                    action="Add concrete numbers to unquantified bullets so hiring managers can gauge scale.",
                )
            )

    categories.append(
        ATSCategoryScore(
            key="achievement_quality",
            label="Achievement Quality",
            score=round(ach_score, 1),
            weight=0.14,
            status=_status_for_score(ach_score),
            findings=ach_findings,
            recommendations=ach_recs,
        )
    )

    # 7. Skills Presentation (Weight: 10%)
    sk_findings: list[str] = []
    sk_recs: list[str] = []
    evidenced_count = sum(1 for s in skills if s.evidenced_in_experience)
    evidenced_ratio = evidenced_count / len(skills) if skills else 0.0

    if not skills:
        sk_score = 20.0
        sk_recs.append("Create a categorized Technical Skills & Tools section.")
    else:
        sk_score = 50.0 + min(25.0, len(skills) * 1.8) + min(25.0, evidenced_ratio * 35.0)
        sk_findings.append(
            f"{len(skills)} distinct skills extracted; {evidenced_count} corroborated inside experience/project descriptions."
        )
        if evidenced_ratio < 0.45:
            sk_recs.append(
                "Weave your listed skills naturally into Work Experience and Project bullets—ATS engines weight contextual skill usage higher than bare keyword lists."
            )
            recommendations.append(
                ATSRecommendationItem(
                    priority="medium",
                    category="skills_presentation",
                    title="Back listed skills with experience evidence",
                    action="Reference your primary skills inside role or project bullets to demonstrate applied proficiency.",
                )
            )

    categories.append(
        ATSCategoryScore(
            key="skills_presentation",
            label="Skills Presentation",
            score=round(min(100.0, sk_score), 1),
            weight=0.10,
            status=_status_for_score(sk_score),
            findings=sk_findings,
            recommendations=sk_recs,
        )
    )

    # 8. Formatting & Readability (Weight: 8%)
    fmt_score = 100.0
    fmt_findings: list[str] = []
    fmt_recs: list[str] = []

    if diag.image_only_warning:
        fmt_score = 15.0
        fmt_recs.append(
            "Document contains little or no selectable text (likely a scanned image). Export directly from Word/Docs/LaTeX as selectable text."
        )
        weak_sections.append(
            WeakSectionItem(
                section="Document Parseability",
                issue="Minimal machine-readable text detected.",
                severity="high",
                suggestion="Re-export the resume as a text-based PDF or standard single-column DOCX.",
            )
        )
    else:
        if diag.has_multi_column_hazard:
            fmt_score -= 22
            fmt_recs.append(
                "Multi-column layout detected—switch to a clean single-column layout to prevent cross-column line merging in older ATS parsers."
            )
            recommendations.append(
                ATSRecommendationItem(
                    priority="medium",
                    category="formatting_readability",
                    title="Convert multi-column layout to single-column",
                    action="Use a single-column vertical flow so ATS text extractors preserve chronological reading order.",
                )
            )
        else:
            fmt_findings.append("Single-column linear text flow parses cleanly.")

        if diag.has_tables:
            fmt_score -= 15
            fmt_recs.append("Avoid placing core experience or skill sections inside layout tables.")

        if diag.word_count < 180:
            fmt_score -= 20
            fmt_recs.append(f"Word count ({diag.word_count} words) is sparse; target 380–750 words.")
        elif diag.word_count > 1100:
            fmt_score -= 12
            fmt_recs.append(f"Word count ({diag.word_count} words) is dense; tighten verbose bullets.")
        else:
            fmt_findings.append(f"Balanced word density ({diag.word_count} words).")

    fmt_score = max(0.0, min(100.0, fmt_score))
    categories.append(
        ATSCategoryScore(
            key="formatting_readability",
            label="Formatting & Readability",
            score=round(fmt_score, 1),
            weight=0.08,
            status=_status_for_score(fmt_score),
            findings=fmt_findings,
            recommendations=fmt_recs,
        )
    )

    # 9. Spelling & Grammar (Weight: 8%)
    gram_score = 100.0
    gram_findings: list[str] = []
    gram_recs: list[str] = []
    lower_raw = parsed_doc.raw_text.lower()

    typos_found = [
        f"'{wrong}' -> '{right}'"
        for wrong, right in COMMON_MISSPELLINGS.items()
        if re.search(r"\b" + re.escape(wrong) + r"\b", lower_raw)
    ]
    if typos_found:
        gram_score -= min(35.0, len(typos_found) * 12.0)
        gram_recs.append(f"Fix detected spelling errors: {', '.join(typos_found)}.")

    first_person_hits = len(FIRST_PERSON_RE.findall(parsed_doc.raw_text))
    if first_person_hits > 0:
        gram_score -= min(18.0, first_person_hits * 5.0)
        gram_recs.append(
            "Remove first-person pronouns ('I', 'my', 'me')—use implied first-person action bullets instead."
        )

    repeated_words = REPEATED_WORD_RE.findall(parsed_doc.raw_text)
    if repeated_words:
        gram_score -= 10.0
        gram_recs.append(f"Eliminate consecutive duplicate words ({', '.join(set(repeated_words))}).")

    if not typos_found and first_person_hits == 0 and not repeated_words:
        gram_findings.append("Clean professional tone with no common spelling errors or first-person pronouns.")

    gram_score = max(0.0, min(100.0, gram_score))
    categories.append(
        ATSCategoryScore(
            key="spelling_grammar",
            label="Spelling & Grammar",
            score=round(gram_score, 1),
            weight=0.08,
            status=_status_for_score(gram_score),
            findings=gram_findings,
            recommendations=gram_recs,
        )
    )

    overall_score = round(sum(cat.score * cat.weight for cat in categories), 1)
    readiness_level = _status_for_score(overall_score)

    # Supplement top recommendations from lowest scoring categories if fewer than 4 items
    for cat in sorted(categories, key=lambda c: c.score):
        if len(recommendations) >= 6:
            break
        for rec_text in cat.recommendations:
            if not any(r.action == rec_text for r in recommendations):
                recommendations.append(
                    ATSRecommendationItem(
                        priority="high" if cat.score < 60 else "medium",
                        category=cat.key,
                        title=f"Improve {cat.label}",
                        action=rec_text,
                    )
                )
                break

    return ATSReadinessReport(
        overall_score=overall_score,
        readiness_level=readiness_level,
        category_scores=categories,
        missing_information=missing_info,
        weak_sections=weak_sections,
        recommendations=recommendations[:8],
        document_diagnostics=diag,
    )
