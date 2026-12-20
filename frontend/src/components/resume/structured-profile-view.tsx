"use client";

import React from "react";
import {
  Award,
  Briefcase,
  CheckCircle2,
  Code2,
  ExternalLink,
  FolderGit2,
  GraduationCap,
  Mail,
  MapPin,
  Phone,
  Wrench,
} from "lucide-react";
import type { ResumeSkillItem, StructuredResumeProfile } from "@/types/api";
import { Badge } from "@/components/ui/badge";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";

export function StructuredProfileView({
  profile,
  skills,
}: {
  profile: StructuredResumeProfile;
  skills: ResumeSkillItem[];
}) {
  const evidencedLookup = new Set(
    skills.filter((s) => s.evidenced_in_experience).map((s) => s.normalized_name)
  );

  return (
    <div className="space-y-6">
      {/* Candidate Header & Contact */}
      <Card>
        <CardHeader>
          <div className="flex flex-wrap items-start justify-between gap-4">
            <div>
              <CardTitle className="text-lg">
                {profile.full_name || "Name Not Detected"}
              </CardTitle>
              <CardDescription className="mt-1">
                {profile.estimated_total_experience_years
                  ? `Estimated ${profile.estimated_total_experience_years}+ years of experience`
                  : "Structured candidate identity extracted from document"}
              </CardDescription>
            </div>
            <div className="flex flex-wrap gap-2 text-xs text-slate-300">
              {profile.contact_info.email && (
                <span className="inline-flex items-center gap-1.5 rounded-md border border-slate-800 bg-navy-950 px-2.5 py-1">
                  <Mail className="h-3.5 w-3.5 text-sky-400" />
                  {profile.contact_info.email}
                </span>
              )}
              {profile.contact_info.phone && (
                <span className="inline-flex items-center gap-1.5 rounded-md border border-slate-800 bg-navy-950 px-2.5 py-1">
                  <Phone className="h-3.5 w-3.5 text-sky-400" />
                  {profile.contact_info.phone}
                </span>
              )}
              {profile.contact_info.location && (
                <span className="inline-flex items-center gap-1.5 rounded-md border border-slate-800 bg-navy-950 px-2.5 py-1">
                  <MapPin className="h-3.5 w-3.5 text-sky-400" />
                  {profile.contact_info.location}
                </span>
              )}
            </div>
          </div>
        </CardHeader>
        <CardContent className="space-y-3">
          {profile.professional_summary ? (
            <p className="text-sm leading-relaxed text-slate-300">
              {profile.professional_summary}
            </p>
          ) : (
            <p className="text-xs italic text-slate-500">
              No dedicated Professional Summary section detected.
            </p>
          )}

          <div className="flex flex-wrap gap-3 pt-1 text-xs">
            {profile.contact_info.linkedin_url && (
              <a
                href={profile.contact_info.linkedin_url}
                target="_blank"
                rel="noreferrer"
                className="inline-flex items-center gap-1 text-sky-400 hover:underline"
              >
                LinkedIn <ExternalLink className="h-3 w-3" />
              </a>
            )}
            {profile.contact_info.github_url && (
              <a
                href={profile.contact_info.github_url}
                target="_blank"
                rel="noreferrer"
                className="inline-flex items-center gap-1 text-sky-400 hover:underline"
              >
                GitHub <ExternalLink className="h-3 w-3" />
              </a>
            )}
            {profile.contact_info.portfolio_url && (
              <a
                href={profile.contact_info.portfolio_url}
                target="_blank"
                rel="noreferrer"
                className="inline-flex items-center gap-1 text-sky-400 hover:underline"
              >
                Portfolio <ExternalLink className="h-3 w-3" />
              </a>
            )}
          </div>
        </CardContent>
      </Card>

      {/* Categorized Skills Inventory */}
      <div className="grid gap-5 lg:grid-cols-3">
        <Card>
          <CardHeader className="pb-3">
            <CardTitle className="flex items-center gap-2 text-sm">
              <Code2 className="h-4 w-4 text-sky-400" />
              Technical Skills ({profile.technical_skills.length})
            </CardTitle>
            <CardDescription className="text-xs">
              Checkmark indicates skill is corroborated in experience bullets.
            </CardDescription>
          </CardHeader>
          <CardContent className="flex flex-wrap gap-1.5">
            {profile.technical_skills.length === 0 ? (
              <span className="text-xs text-slate-500">None detected</span>
            ) : (
              profile.technical_skills.map((sk) => {
                const evidenced = evidencedLookup.has(sk.toLowerCase());
                return (
                  <Badge
                    key={sk}
                    variant={evidenced ? "default" : "neutral"}
                    className="gap-1"
                  >
                    {evidenced && <CheckCircle2 className="h-3 w-3" />}
                    {sk}
                  </Badge>
                );
              })
            )}
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="pb-3">
            <CardTitle className="flex items-center gap-2 text-sm">
              <Wrench className="h-4 w-4 text-sky-400" />
              Tools & Technologies ({profile.tools_and_technologies.length})
            </CardTitle>
            <CardDescription className="text-xs">
              Platforms, CI/CD, containers, and developer tooling.
            </CardDescription>
          </CardHeader>
          <CardContent className="flex flex-wrap gap-1.5">
            {profile.tools_and_technologies.length === 0 ? (
              <span className="text-xs text-slate-500">None detected</span>
            ) : (
              profile.tools_and_technologies.map((tool) => {
                const evidenced = evidencedLookup.has(tool.toLowerCase());
                return (
                  <Badge
                    key={tool}
                    variant={evidenced ? "default" : "neutral"}
                    className="gap-1"
                  >
                    {evidenced && <CheckCircle2 className="h-3 w-3" />}
                    {tool}
                  </Badge>
                );
              })
            )}
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="pb-3">
            <CardTitle className="flex items-center gap-2 text-sm">
              <Award className="h-4 w-4 text-sky-400" />
              Domain & Core Skills ({profile.skills.length})
            </CardTitle>
            <CardDescription className="text-xs">
              Engineering practices, leadership, and domain competencies.
            </CardDescription>
          </CardHeader>
          <CardContent className="flex flex-wrap gap-1.5">
            {profile.skills.length === 0 ? (
              <span className="text-xs text-slate-500">None detected</span>
            ) : (
              profile.skills.map((sk) => (
                <Badge key={sk} variant="neutral">
                  {sk}
                </Badge>
              ))
            )}
          </CardContent>
        </Card>
      </div>

      {/* Work Experience */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Briefcase className="h-4 w-4 text-sky-400" />
            Work Experience ({profile.work_experience.length})
          </CardTitle>
        </CardHeader>
        <CardContent className="space-y-5">
          {profile.work_experience.length === 0 ? (
            <p className="text-xs text-slate-500">
              No structured work experience entries extracted.
            </p>
          ) : (
            profile.work_experience.map((exp, idx) => (
              <div
                key={`${exp.title}-${idx}`}
                className="rounded-lg border border-slate-800/80 bg-navy-950/50 p-4"
              >
                <div className="flex flex-wrap items-baseline justify-between gap-2">
                  <div>
                    <h4 className="text-sm font-semibold text-slate-100">
                      {exp.title || "Role"}
                    </h4>
                    {exp.company && (
                      <div className="text-xs font-medium text-sky-400">
                        {exp.company}
                        {exp.location ? ` • ${exp.location}` : ""}
                      </div>
                    )}
                  </div>
                  {(exp.start_date || exp.end_date) && (
                    <span className="font-mono text-xs text-slate-400">
                      {exp.start_date || "?"} – {exp.end_date || "Present"}
                    </span>
                  )}
                </div>
                {exp.bullets.length > 0 && (
                  <ul className="mt-3 space-y-1.5 text-xs leading-relaxed text-slate-300">
                    {exp.bullets.map((b, bIdx) => (
                      <li key={bIdx} className="flex gap-2">
                        <span className="text-sky-400">•</span>
                        <span>{b}</span>
                      </li>
                    ))}
                  </ul>
                )}
                {exp.technologies.length > 0 && (
                  <div className="mt-3 flex flex-wrap gap-1.5">
                    {exp.technologies.map((t) => (
                      <Badge key={t} variant="neutral" className="text-[10px]">
                        {t}
                      </Badge>
                    ))}
                  </div>
                )}
              </div>
            ))
          )}
        </CardContent>
      </Card>

      {/* Projects, Education & Certifications */}
      <div className="grid gap-5 lg:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2 text-sm">
              <FolderGit2 className="h-4 w-4 text-sky-400" />
              Projects ({profile.projects.length})
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-3">
            {profile.projects.length === 0 ? (
              <p className="text-xs text-slate-500">No project entries extracted.</p>
            ) : (
              profile.projects.map((proj, idx) => (
                <div
                  key={`${proj.name}-${idx}`}
                  className="rounded-lg border border-slate-800/80 bg-navy-950/50 p-3.5"
                >
                  <div className="flex items-center justify-between gap-2">
                    <span className="text-xs font-semibold text-slate-100">
                      {proj.name}
                    </span>
                    {proj.url && (
                      <a
                        href={proj.url}
                        target="_blank"
                        rel="noreferrer"
                        className="text-xs text-sky-400 hover:underline"
                      >
                        Link
                      </a>
                    )}
                  </div>
                  {proj.bullets.length > 0 && (
                    <ul className="mt-2 space-y-1 text-xs text-slate-300">
                      {proj.bullets.map((b, i) => (
                        <li key={i}>• {b}</li>
                      ))}
                    </ul>
                  )}
                </div>
              ))
            )}
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2 text-sm">
              <GraduationCap className="h-4 w-4 text-sky-400" />
              Education & Certifications
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="space-y-2.5">
              {profile.education.length === 0 ? (
                <p className="text-xs text-slate-500">No education records extracted.</p>
              ) : (
                profile.education.map((edu, idx) => (
                  <div
                    key={idx}
                    className="rounded-lg border border-slate-800/80 bg-navy-950/50 p-3.5 text-xs"
                  >
                    <div className="font-semibold text-slate-100">
                      {edu.institution || edu.degree || "Education"}
                    </div>
                    {edu.degree && edu.institution && (
                      <div className="mt-0.5 text-slate-300">{edu.degree}</div>
                    )}
                    <div className="mt-1 flex gap-3 font-mono text-[11px] text-slate-400">
                      {edu.graduation_date && <span>Graduated: {edu.graduation_date}</span>}
                      {edu.gpa && <span>GPA: {edu.gpa}</span>}
                    </div>
                  </div>
                ))
              )}
            </div>

            {profile.certifications.length > 0 && (
              <div className="border-t border-slate-800/80 pt-3">
                <div className="mb-2 text-xs font-semibold text-slate-300">
                  Certifications ({profile.certifications.length})
                </div>
                <ul className="space-y-1.5 text-xs text-slate-300">
                  {profile.certifications.map((cert, idx) => (
                    <li key={idx} className="flex items-center justify-between">
                      <span>{cert.name}</span>
                      {cert.issuer && (
                        <span className="text-slate-500">{cert.issuer}</span>
                      )}
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
