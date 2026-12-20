# UI Page Structure, Design System & Implementation Roadmap

## 1. Design System Specification

### Visual Direction
An executive, high-signal dark-navy SaaS interface crafted for clarity, precision, and dense analytical readability—explicitly avoiding generic neon purple/pink AI gradients.

- **Color Tokens**:
  - Canvas Background: `#070B14` (`slate-950` deep navy)
  - Elevated Surface / Cards: `#0D1424` and `#111A2E`
  - Subtle Surface / Hover: `#17223B`
  - Hairline Borders: `#1E293B` (`slate-800/80`)
  - Primary Text: `#F8FAFC` (`slate-50`)
  - Secondary Text: `#94A3B8` (`slate-400`)
  - Muted Metadata: `#64748B` (`slate-500`)
  - Restrained Primary Accent: `#38BDF8` (Crisp Sky/Steel Blue) & `#2563EB` (Royal Cobalt)
  - Semantic Score Palette:
    - Strong (`>= 80`): `#10B981` (Emerald 500)
    - Moderate (`60 - 79`): `#F59E0B` (Amber 500)
    - Needs Attention (`< 60`): `#F43F5E` (Rose 500)
- **Typography**:
  - Sans UI & Headings: `Plus Jakarta Sans` / `Inter` with tight tracking on headers (`tracking-tight`)
  - Numeric Scores, Timestamps & Extracted Tokens: `JetBrains Mono` (`tabular-nums`)

---

## 2. UI Navigation & Page Structure

### Public & Auth Routes
- `/` — **Executive Product Landing**: Clear value proposition, transparent ATS disclaimer, architecture highlights, CTA to Sign In / Create Account.
- `/login` — **Sign In**: Clean split-panel or centered card with validation, error states, and quick demo-account helper for local testing.
- `/register` — **Create Account**: Full name, work/personal email, strong password meter, instant session initialization.

### Authenticated SaaS Workspace (`/dashboard/*`)
Persistent left navigation rail (collapsible on tablet/mobile) featuring the 7 core modules + active primary resume indicator in the top bar:

1. **Overview (`/dashboard`)**
   - KPI summary strip: Primary Resume ATS Readiness Score, Resumes Analyzed, Saved Opportunities, Active Applications.
   - Radar/Bar breakdown of the active resume's 9 ATS categories (Recharts).
   - Top priority resume action items & recent upload history.
   - Quick-launch cards into Resume Analyzer, Job Discovery, and Application Tracker.

2. **Resume Analyzer (`/dashboard/resumes` & `/dashboard/resumes/[id]`)**
   - **Upload & Library View**: Drag-and-drop PDF/DOCX uploader (10 MB limit, format badges, instant multi-stage progress indicator: *Validating -> Parsing Structure -> Extracting Profile -> Scoring ATS Readiness*), plus list of uploaded resumes with version badges, primary toggle, and delete controls.
   - **Detailed ATS Report & Profile Inspector (`/dashboard/resumes/[id]`)**:
     - **Header**: Filename, upload timestamp, extraction engine badge, primary status, Re-analyze & Delete buttons.
     - **Tab 1 — ATS Readiness Report**:
       - Overall Readiness Score radial gauge (`0–100`) + Document Diagnostics card (word count, page count, bullet metrics, layout/table/header warnings).
       - Recharts 9-Category horizontal bar & radar chart.
       - Expandable cards for all 9 categories (*Contact Completeness, Resume Structure, Section Completeness, Keyword Relevance, Experience Descriptions, Achievement Quality, Skills Presentation, Formatting & Readability, Spelling & Grammar*).
       - Missing Information checklist, Weak Sections callouts, and Prioritized Recommendations (`High` / `Medium` / `Low`).
     - **Tab 2 — Structured Candidate Profile**:
       - Clean inspection of all 11 extracted domains: Contact Info, Professional Summary, Technical Skills, Tools & Technologies, General Skills (with *Evidenced in Experience* badges!), Work Experience timeline, Projects, Education, Certifications, and Quantified Achievements.

3. **Job Discovery (`/dashboard/jobs`)**
   - Search bar + multi-facet filter sidebar (Title, Company, Country, Location, Remote/Hybrid/Onsite, Experience Level, Employment Type, Salary Range, Required Skills, Job Source, Posted Date).
   - Provider attribution status bar (Greenhouse, Lever, Ashby, Adzuna, Remotive, Wellfound).
   - Job cards showing company mark, title, location, workplace badge, salary, source attribution, actual `posted_at` vs `collected_at`, estimated match badge, Save button, Details drawer, and direct external Apply link.

4. **Job Match (`/dashboard/matches`)**
   - Resume Version selector + Target Job selector + Transparent Weight Inspector (`30/20/15/10/10/10/5`).
   - Explicit notice: *Estimated Compatibility Score — grounded comparison between your resume and the job description, not an internal vendor ATS score.*
   - 7-dimension breakdown chart, Matching vs Missing Skills matrix, Qualification & Experience Gap analysis, Missing Keywords, and grounded tailoring recommendations.

5. **Resume Improver (`/dashboard/improver`)**
   - Target Job context picker + Resume selector.
   - Side-by-side **Before vs After** diff cards for Experience Bullets, Professional Summary, Skills Grouping, and Missing Sections.
   - Individual **Accept** / **Reject** controls (zero fabricated metrics—uses explicit confirmation placeholders when candidate numbers are needed) + PDF / DOCX export actions.

6. **Applications Tracker (`/dashboard/applications`)**
   - 7-stage pipeline board & table view (`Interested`, `Saved`, `Applied`, `Assessment`, `Interview`, `Rejected`, `Offer`).
   - Application date & interview date tracking, chronological notes drawer, and Recharts funnel/velocity analytics.

7. **Profile & Settings (`/dashboard/settings`)**
   - Career profile & target preferences editor (`headline`, `target_roles`, `target_locations`, `preferred_workplace`, `years_of_experience`, `salary_expectation`, social links).
   - AI Provider & Privacy status panel + resume data management controls.

---

## 3. Incremental 7-Phase Implementation Roadmap

| Phase | Scope | Key Deliverables | Status |
| :--- | :--- | :--- | :--- |
| **Phase 1** | **Project Foundation** | Clean mono-repo architecture, Docker Compose (Postgres+`pgvector`, Redis, MinIO, FastAPI, Celery, Next.js), complete 15-table DB schema & migrations, JWT Auth + Profile APIs, rate limiting, Next.js executive dark-navy design system & 7-module shell. | **Implementing Now** |
| **Phase 2** | **Resume Intelligence** | Secure PDF/DOCX validator, `PyMuPDF` + `python-docx` structural parser, OpenAI/Gemini/Groq + deterministic structured JSON extractor (11 domains), 9-category ATS Readiness Engine, Resume Analyzer UI + Recharts report views + unit/integration tests. | **Implementing Now** |
| **Phase 3** | **Job Ingestion Engine** | Independent `JobProviderAdapter` modules for Greenhouse, Lever, Ashby, Adzuna, Remotive, Wellfound; Celery Beat scheduled sync, rate-limiting/retries, content-hash deduplication, expiration, Job Discovery UI filters. | Planned Next |
| **Phase 4** | **AI Job Matching Engine** | Job requirement extraction, `pgvector` semantic similarity + exact skill/qualification/experience/responsibility/keyword hybrid engine (configurable `30/20/15/10/10/10/5` weights), transparent `MatchExplanation` UI. | Planned |
| **Phase 5** | **AI Resume Improver** | Grounded job-specific bullet rewriter, summary optimizer, before/after diff accept/reject workflow, `ResumeVersion` promotion, clean PDF & DOCX resume exporter. | Planned |
| **Phase 6** | **Application Management** | Saved jobs sync, 7-status Kanban/table Application Tracker, interview calendar timestamps, application notes, conversion funnel analytics on Overview & Tracker. | Planned |
| **Phase 7** | **Production Readiness** | E2E workflow test suite, mocked job adapter regression suite, GitHub Actions CI/CD hardening, production observability/health checks, deployment runbook. | Planned |
