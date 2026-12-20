export interface UserSummary {
  id: string;
  email: string;
  full_name: string;
  is_active: boolean;
  is_verified: boolean;
  created_at: string;
}

export interface UserProfile {
  id: string;
  user_id: string;
  headline: string | null;
  location: string | null;
  phone: string | null;
  linkedin_url: string | null;
  github_url: string | null;
  portfolio_url: string | null;
  target_roles: string[];
  target_locations: string[];
  preferred_workplace: string | null;
  years_of_experience: number | null;
  salary_expectation_min: number | null;
  salary_currency: string;
  updated_at: string;
}

export interface UserMe extends UserSummary {
  profile: UserProfile | null;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
  expires_in: number;
  user: UserSummary;
}

export interface ContactInfo {
  email: string | null;
  phone: string | null;
  location: string | null;
  linkedin_url: string | null;
  github_url: string | null;
  portfolio_url: string | null;
}

export interface WorkExperienceItem {
  company: string | null;
  title: string | null;
  location: string | null;
  start_date: string | null;
  end_date: string | null;
  is_current: boolean;
  bullets: string[];
  technologies: string[];
}

export interface EducationItem {
  institution: string | null;
  degree: string | null;
  field_of_study: string | null;
  graduation_date: string | null;
  gpa: string | null;
  details: string[];
}

export interface CertificationItem {
  name: string;
  issuer: string | null;
  issue_date: string | null;
  credential_id: string | null;
}

export interface ProjectItem {
  name: string;
  role: string | null;
  description: string | null;
  bullets: string[];
  technologies: string[];
  url: string | null;
}

export interface StructuredResumeProfile {
  full_name: string | null;
  contact_info: ContactInfo;
  professional_summary: string | null;
  skills: string[];
  technical_skills: string[];
  work_experience: WorkExperienceItem[];
  education: EducationItem[];
  certifications: CertificationItem[];
  projects: ProjectItem[];
  achievements: string[];
  tools_and_technologies: string[];
  estimated_total_experience_years: number | null;
}

export interface DocumentDiagnostics {
  file_format: "pdf" | "docx";
  page_count: number;
  word_count: number;
  character_count: number;
  bullet_count: number;
  quantified_bullet_count: number;
  action_verb_bullet_count: number;
  detected_sections: string[];
  has_tables: boolean;
  has_multi_column_hazard: boolean;
  header_trapped_contact: boolean;
  image_only_warning: boolean;
  hyperlinks_count: number;
}

export interface ATSCategoryScore {
  key: string;
  label: string;
  score: number;
  weight: number;
  status: "strong" | "moderate" | "needs_attention";
  findings: string[];
  recommendations: string[];
}

export interface WeakSectionItem {
  section: string;
  issue: string;
  severity: "high" | "medium" | "low";
  suggestion: string;
}

export interface ATSRecommendationItem {
  priority: "high" | "medium" | "low";
  category: string;
  title: string;
  action: string;
}

export interface ATSReadinessReport {
  overall_score: number;
  readiness_level: "strong" | "moderate" | "needs_attention";
  disclaimer: string;
  category_scores: ATSCategoryScore[];
  missing_information: string[];
  weak_sections: WeakSectionItem[];
  recommendations: ATSRecommendationItem[];
  document_diagnostics: DocumentDiagnostics;
}

export interface ResumeSkillItem {
  id: string;
  skill_name: string;
  normalized_name: string;
  category: string;
  evidenced_in_experience: boolean;
}

export interface ResumeVersionSummary {
  id: string;
  version_number: number;
  original_filename: string;
  file_format: string;
  file_size_bytes: number;
  ats_score: number | null;
  parse_status: string;
  extraction_method: string;
  created_at: string;
}

export interface ResumeVersionDetail extends ResumeVersionSummary {
  document_diagnostics: DocumentDiagnostics;
  structured_profile: StructuredResumeProfile;
  ats_report: ATSReadinessReport | null;
  skills: ResumeSkillItem[];
}

export interface ResumeListItem {
  id: string;
  title: string;
  is_primary: boolean;
  created_at: string;
  updated_at: string;
  latest_version: ResumeVersionSummary | null;
}

export interface ResumeDetail {
  id: string;
  title: string;
  is_primary: boolean;
  created_at: string;
  updated_at: string;
  current_version: ResumeVersionDetail | null;
  versions: ResumeVersionSummary[];
}

export interface JobSourceItem {
  id: string;
  provider_key: string;
  display_name: string;
  source_type: string;
  is_enabled: boolean;
  rate_limit_per_minute: number;
  last_synced_at: string | null;
  last_error: string | null;
}

export interface JobCardItem {
  id: string;
  external_job_id: string;
  title: string;
  company_name: string;
  company_logo_url: string | null;
  source_key: string;
  source_name: string;
  location: string | null;
  country: string | null;
  workplace_type: string | null;
  employment_type: string | null;
  experience_level: string | null;
  salary_min: number | null;
  salary_max: number | null;
  salary_currency: string | null;
  required_skills: string[];
  original_job_url: string;
  application_url: string;
  posted_at: string | null;
  collected_at: string;
  last_verified_at: string;
  is_saved: boolean;
  estimated_match_score: number | null;
  matched_skills?: string[];
}

export interface ApplicationItem {
  id: string;
  job_id: string | null;
  resume_version_id: string | null;
  company_name: string;
  job_title: string;
  job_url: string | null;
  location: string | null;
  status: string;
  applied_at: string | null;
  next_interview_at: string | null;
  status_history: Array<{ status: string; timestamp: string }>;
  notes: Array<{ id: string; content: string; created_at: string }>;
  created_at: string;
  updated_at: string;
}
