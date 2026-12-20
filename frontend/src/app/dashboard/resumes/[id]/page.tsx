"use client";

import React, { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import {
  AlertTriangle,
  ArrowLeft,
  CheckCircle2,
  FileWarning,
  Info,
  Loader2,
  RefreshCw,
  Star,
  Trash2,
} from "lucide-react";
import { api } from "@/lib/api";
import type { ResumeDetail } from "@/types/api";
import { formatBytes, formatDate } from "@/lib/utils";
import {
  CategoryBarChart,
  OverallScoreGauge,
} from "@/components/resume/ats-charts";
import { StructuredProfileView } from "@/components/resume/structured-profile-view";
import { ResumeUploader } from "@/components/resume/resume-uploader";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Progress } from "@/components/ui/progress";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";

export default function ResumeReportDetailPage() {
  const params = useParams<{ id: string }>();
  const router = useRouter();
  const resumeId = params.id;

  const [resume, setResume] = useState<ResumeDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [reanalyzing, setReanalyzing] = useState(false);
  const [activeTab, setActiveTab] = useState<"report" | "profile" | "versions">(
    "report"
  );
  const [error, setError] = useState<string | null>(null);

  const fetchDetail = useCallback(async () => {
    try {
      setError(null);
      const detail = await api.resumes.get(resumeId);
      setResume(detail);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load resume.");
    } finally {
      setLoading(false);
    }
  }, [resumeId]);

  useEffect(() => {
    void fetchDetail();
  }, [fetchDetail]);

  const handleReanalyze = async () => {
    setReanalyzing(true);
    try {
      const refreshed = await api.resumes.reanalyze(resumeId);
      setResume(refreshed);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Re-analysis failed.");
    } finally {
      setReanalyzing(false);
    }
  };

  const handleDelete = async () => {
    if (
      !resume ||
      !window.confirm(
        `Permanently delete "${resume.title}" and all stored document versions?`
      )
    ) {
      return;
    }
    await api.resumes.delete(resume.id);
    router.push("/dashboard/resumes");
  };

  if (loading) {
    return (
      <div className="flex items-center gap-2.5 py-20 text-sm text-slate-400">
        <Loader2 className="h-4 w-4 animate-spin text-sky-400" />
        <span>Loading ATS readiness report...</span>
      </div>
    );
  }

  if (error || !resume || !resume.current_version) {
    return (
      <div className="space-y-4">
        <Link
          href="/dashboard/resumes"
          className="inline-flex items-center gap-1.5 text-xs text-sky-400 hover:underline"
        >
          <ArrowLeft className="h-3.5 w-3.5" />
          Back to Resume Analyzer
        </Link>
        <Card>
          <CardContent className="py-10 text-center text-sm text-rose-300">
            {error || "Resume version not found."}
          </CardContent>
        </Card>
      </div>
    );
  }

  const ver = resume.current_version;
  const report = ver.ats_report;
  const diag = ver.document_diagnostics;

  return (
    <div className="space-y-6">
      {/* Top Breadcrumb & Actions */}
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <Link
            href="/dashboard/resumes"
            className="mb-2 inline-flex items-center gap-1.5 text-xs text-slate-400 hover:text-sky-400"
          >
            <ArrowLeft className="h-3.5 w-3.5" />
            Resume Library
          </Link>
          <div className="flex flex-wrap items-center gap-2.5">
            <h1 className="text-2xl font-semibold tracking-tight text-slate-50">
              {resume.title}
            </h1>
            {resume.is_primary && (
              <Badge variant="default" className="gap-1">
                <Star className="h-3 w-3 fill-sky-400 text-sky-400" />
                Primary
              </Badge>
            )}
            <Badge variant="neutral" className="font-mono uppercase">
              {ver.file_format} • v{ver.version_number}
            </Badge>
          </div>
          <p className="mt-1 text-xs text-slate-400">
            {ver.original_filename} ({formatBytes(ver.file_size_bytes)}) • Analyzed{" "}
            {formatDate(ver.created_at)} • Extraction engine:{" "}
            <span className="font-mono text-slate-300">{ver.extraction_method}</span>
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2.5">
          <Button
            variant="secondary"
            size="sm"
            onClick={handleReanalyze}
            disabled={reanalyzing}
          >
            <RefreshCw
              className={`h-3.5 w-3.5 ${reanalyzing ? "animate-spin" : ""}`}
            />
            Re-Analyze
          </Button>
          <Button variant="destructive" size="sm" onClick={handleDelete}>
            <Trash2 className="h-3.5 w-3.5" />
            Delete Resume
          </Button>
        </div>
      </div>

      {/* Tab Navigation */}
      <div className="flex gap-2 border-b border-slate-800/90 pb-px">
        {[
          { key: "report", label: "ATS Readiness Report (9 Categories)" },
          { key: "profile", label: "Structured Candidate Profile" },
          {
            key: "versions",
            label: `Versions & Re-Upload (${resume.versions.length})`,
          },
        ].map((tab) => {
          const active = activeTab === tab.key;
          return (
            <button
              key={tab.key}
              type="button"
              onClick={() =>
                setActiveTab(tab.key as "report" | "profile" | "versions")
              }
              className={`border-b-2 px-4 py-2.5 text-xs font-semibold transition-colors ${
                active
                  ? "border-sky-400 text-sky-300"
                  : "border-transparent text-slate-400 hover:text-slate-200"
              }`}
            >
              {tab.label}
            </button>
          );
        })}
      </div>

      {activeTab === "report" && report && (
        <div className="space-y-6">
          {/* Transparent Scoring Disclaimer */}
          <div className="flex items-start gap-2.5 rounded-lg border border-slate-800 bg-navy-900/70 px-4 py-3 text-xs text-slate-400">
            <Info className="mt-0.5 h-4 w-4 shrink-0 text-sky-400" />
            <span>{report.disclaimer}</span>
          </div>

          {/* Score Gauge + 9-Category Chart */}
          <div className="grid gap-6 lg:grid-cols-12">
            <Card className="lg:col-span-4 flex flex-col justify-between">
              <CardHeader>
                <CardTitle>General ATS Readiness</CardTitle>
                <CardDescription>
                  Weighted composite across structure, completeness, impact, and parseability.
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-5">
                <OverallScoreGauge score={report.overall_score} />

                <div className="grid grid-cols-2 gap-2.5 border-t border-slate-800/80 pt-4 text-xs">
                  <div className="rounded-lg bg-navy-950/70 p-2.5">
                    <div className="text-slate-500">Word Count</div>
                    <div className="mt-0.5 font-mono text-sm font-semibold text-slate-100">
                      {diag.word_count}
                    </div>
                  </div>
                  <div className="rounded-lg bg-navy-950/70 p-2.5">
                    <div className="text-slate-500">Page Count</div>
                    <div className="mt-0.5 font-mono text-sm font-semibold text-slate-100">
                      {diag.page_count}
                    </div>
                  </div>
                  <div className="rounded-lg bg-navy-950/70 p-2.5">
                    <div className="text-slate-500">Action Bullets</div>
                    <div className="mt-0.5 font-mono text-sm font-semibold text-slate-100">
                      {diag.action_verb_bullet_count} / {diag.bullet_count}
                    </div>
                  </div>
                  <div className="rounded-lg bg-navy-950/70 p-2.5">
                    <div className="text-slate-500">Quantified Bullets</div>
                    <div className="mt-0.5 font-mono text-sm font-semibold text-slate-100">
                      {diag.quantified_bullet_count} / {diag.bullet_count}
                    </div>
                  </div>
                </div>
              </CardContent>
            </Card>

            <Card className="lg:col-span-8">
              <CardHeader>
                <CardTitle>Category-Wise Score Breakdown</CardTitle>
                <CardDescription>
                  Scores from 0 to 100 across all 9 general ATS evaluation dimensions.
                </CardDescription>
              </CardHeader>
              <CardContent>
                <CategoryBarChart categories={report.category_scores} />
              </CardContent>
            </Card>
          </div>

          {/* Layout Hazard Alerts (if any) */}
          {(diag.has_multi_column_hazard ||
            diag.header_trapped_contact ||
            diag.has_tables ||
            diag.image_only_warning) && (
            <Card className="border-amber-500/30 bg-amber-500/5">
              <CardHeader className="pb-2">
                <CardTitle className="flex items-center gap-2 text-sm text-amber-300">
                  <FileWarning className="h-4 w-4" />
                  Document Parseability & Formatting Warnings
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-1.5 text-xs text-amber-200/90">
                {diag.image_only_warning && (
                  <div>
                    • Minimal selectable text found—scanned or image-based PDFs cannot be indexed by standard ATS parsers.
                  </div>
                )}
                {diag.header_trapped_contact && (
                  <div>
                    • Contact details appear trapped in the page header/footer margin; move them into the main top body block.
                  </div>
                )}
                {diag.has_multi_column_hazard && (
                  <div>
                    • Multi-column layout detected; linear single-column layouts parse more reliably across legacy ATS engines.
                  </div>
                )}
                {diag.has_tables && (
                  <div>
                    • Table structures detected; avoid embedding core experience or skills inside layout tables.
                  </div>
                )}
              </CardContent>
            </Card>
          )}

          {/* Missing Info, Weak Sections & Actionable Recommendations */}
          <div className="grid gap-6 lg:grid-cols-2">
            <Card>
              <CardHeader>
                <CardTitle className="text-sm">
                  Missing Information & Weak Sections
                </CardTitle>
                <CardDescription className="text-xs">
                  Gaps identified during structural extraction.
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                {report.missing_information.length === 0 &&
                report.weak_sections.length === 0 ? (
                  <div className="flex items-center gap-2 text-xs text-emerald-400">
                    <CheckCircle2 className="h-4 w-4" />
                    <span>All core sections and contact fields are present.</span>
                  </div>
                ) : (
                  <>
                    {report.missing_information.length > 0 && (
                      <div>
                        <div className="mb-2 text-xs font-semibold text-slate-300">
                          Missing Elements ({report.missing_information.length})
                        </div>
                        <ul className="space-y-1.5 text-xs text-rose-300">
                          {report.missing_information.map((m, idx) => (
                            <li key={idx} className="flex items-center gap-2">
                              <span className="h-1.5 w-1.5 rounded-full bg-rose-400" />
                              {m}
                            </li>
                          ))}
                        </ul>
                      </div>
                    )}

                    {report.weak_sections.length > 0 && (
                      <div className="space-y-2">
                        <div className="text-xs font-semibold text-slate-300">
                          Weak Sections ({report.weak_sections.length})
                        </div>
                        {report.weak_sections.map((ws, idx) => (
                          <div
                            key={idx}
                            className="rounded-lg border border-amber-500/25 bg-amber-500/5 p-3 text-xs"
                          >
                            <div className="flex items-center justify-between font-semibold text-amber-300">
                              <span>{ws.section}</span>
                              <Badge variant="warning" className="uppercase text-[10px]">
                                {ws.severity}
                              </Badge>
                            </div>
                            <p className="mt-1 text-slate-300">{ws.issue}</p>
                            <p className="mt-1 text-slate-400">
                              Fix: {ws.suggestion}
                            </p>
                          </div>
                        ))}
                      </div>
                    )}
                  </>
                )}
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle className="text-sm">
                  Prioritized Actionable Recommendations
                </CardTitle>
                <CardDescription className="text-xs">
                  Specific steps grounded in your uploaded resume.
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-3">
                {report.recommendations.length === 0 ? (
                  <p className="text-xs text-emerald-400">
                    Your resume meets high general ATS readiness standards.
                  </p>
                ) : (
                  report.recommendations.map((rec, idx) => (
                    <div
                      key={idx}
                      className="rounded-lg border border-slate-800 bg-navy-950/60 p-3.5 text-xs"
                    >
                      <div className="flex items-center justify-between gap-2">
                        <span className="font-semibold text-slate-100">
                          {rec.title}
                        </span>
                        <Badge
                          variant={
                            rec.priority === "high"
                              ? "danger"
                              : rec.priority === "medium"
                              ? "warning"
                              : "neutral"
                          }
                          className="uppercase text-[10px]"
                        >
                          {rec.priority}
                        </Badge>
                      </div>
                      <p className="mt-1.5 leading-relaxed text-slate-400">
                        {rec.action}
                      </p>
                    </div>
                  ))
                )}
              </CardContent>
            </Card>
          </div>

          {/* Detailed 9-Category Diagnostic Grid */}
          <div>
            <h2 className="mb-3 text-base font-semibold text-slate-100">
              Detailed Category Diagnostics
            </h2>
            <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
              {report.category_scores.map((cat) => (
                <Card key={cat.key} className="flex flex-col justify-between">
                  <CardHeader className="pb-3">
                    <div className="flex items-start justify-between gap-2">
                      <CardTitle className="text-sm">{cat.label}</CardTitle>
                      <span className="font-mono text-sm font-bold text-slate-100">
                        {cat.score.toFixed(0)}
                      </span>
                    </div>
                    <Progress
                      value={cat.score}
                      indicatorClassName={
                        cat.score >= 80
                          ? "bg-emerald-400"
                          : cat.score >= 60
                          ? "bg-amber-400"
                          : "bg-rose-400"
                      }
                    />
                  </CardHeader>
                  <CardContent className="space-y-2.5 text-xs">
                    {cat.findings.map((f, i) => (
                      <div
                        key={`f-${i}`}
                        className="flex items-start gap-1.5 text-slate-300"
                      >
                        <CheckCircle2 className="mt-0.5 h-3.5 w-3.5 shrink-0 text-emerald-400" />
                        <span>{f}</span>
                      </div>
                    ))}
                    {cat.recommendations.map((r, i) => (
                      <div
                        key={`r-${i}`}
                        className="flex items-start gap-1.5 text-amber-200/90"
                      >
                        <AlertTriangle className="mt-0.5 h-3.5 w-3.5 shrink-0 text-amber-400" />
                        <span>{r}</span>
                      </div>
                    ))}
                  </CardContent>
                </Card>
              ))}
            </div>
          </div>
        </div>
      )}

      {activeTab === "profile" && (
        <StructuredProfileView
          profile={ver.structured_profile}
          skills={ver.skills}
        />
      )}

      {activeTab === "versions" && (
        <div className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle className="text-base">
                Upload New Revision for &ldquo;{resume.title}&rdquo;
              </CardTitle>
              <CardDescription>
                Uploading a new file preserves version history and updates your active ATS report.
              </CardDescription>
            </CardHeader>
            <CardContent>
              <ResumeUploader
                existingResumeId={resume.id}
                onUploaded={(updated) => {
                  setResume(updated);
                  setActiveTab("report");
                }}
              />
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle className="text-base">Version History</CardTitle>
            </CardHeader>
            <CardContent className="divide-y divide-slate-800/80">
              {resume.versions.map((v) => (
                <div
                  key={v.id}
                  className="flex flex-wrap items-center justify-between gap-3 py-3 text-xs"
                >
                  <div>
                    <span className="font-mono font-semibold text-slate-100">
                      v{v.version_number}
                    </span>
                    <span className="ml-2 text-slate-300">
                      {v.original_filename}
                    </span>
                    <span className="ml-2 text-slate-500">
                      ({formatBytes(v.file_size_bytes)})
                    </span>
                  </div>
                  <div className="flex items-center gap-4">
                    <span className="text-slate-400">
                      {formatDate(v.created_at)}
                    </span>
                    <Badge variant="neutral" className="font-mono">
                      ATS Score:{" "}
                      {v.ats_score !== null ? v.ats_score.toFixed(0) : "—"}
                    </Badge>
                  </div>
                </div>
              ))}
            </CardContent>
          </Card>
        </div>
      )}
    </div>
  );
}
