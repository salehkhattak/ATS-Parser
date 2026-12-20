"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import {
  ArrowRight,
  Briefcase,
  FileText,
  Kanban,
  Loader2,
  Sparkles,
  Target,
  Upload,
} from "lucide-react";
import { useAuth } from "@/lib/auth-context";
import { api } from "@/lib/api";
import type {
  ApplicationItem,
  JobSourceItem,
  ResumeDetail,
  ResumeListItem,
} from "@/types/api";
import {
  CategoryBarChart,
  OverallScoreGauge,
} from "@/components/resume/ats-charts";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";

export default function DashboardOverviewPage() {
  const { user } = useAuth();
  const [resumes, setResumes] = useState<ResumeListItem[]>([]);
  const [primaryDetail, setPrimaryDetail] = useState<ResumeDetail | null>(null);
  const [sources, setSources] = useState<JobSourceItem[]>([]);
  const [applications, setApplications] = useState<ApplicationItem[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const loadOverview = async () => {
      try {
        const [resumeList, sourceList, appList] = await Promise.all([
          api.resumes.list(),
          api.jobs.sources().catch(() => []),
          api.applications.list().catch(() => []),
        ]);
        setResumes(resumeList);
        setSources(sourceList);
        setApplications(appList);

        const primary =
          resumeList.find((r) => r.is_primary) || resumeList[0] || null;
        if (primary) {
          const detail = await api.resumes.get(primary.id);
          setPrimaryDetail(detail);
        }
      } finally {
        setLoading(false);
      }
    };
    void loadOverview();
  }, []);

  if (loading) {
    return (
      <div className="flex items-center gap-2.5 py-20 text-sm text-slate-400">
        <Loader2 className="h-4 w-4 animate-spin text-sky-400" />
        <span>Loading workspace telemetry...</span>
      </div>
    );
  }

  const primaryReport = primaryDetail?.current_version?.ats_report ?? null;
  const primaryScore = primaryDetail?.current_version?.ats_score ?? null;

  return (
    <div className="space-y-8">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-semibold tracking-tight text-slate-50">
            Welcome back, {user?.full_name?.split(" ")[0] || "Candidate"}
          </h1>
          <p className="mt-1 text-sm text-slate-400">
            Executive summary of your ATS resume readiness, authorized job feeds, and application pipeline.
          </p>
        </div>
        <Link href="/dashboard/resumes">
          <Button>
            <Upload className="h-4 w-4" />
            Analyze Resume
          </Button>
        </Link>
      </div>

      {/* KPI Strip */}
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <Card>
          <CardContent className="p-5">
            <div className="text-xs font-medium text-slate-400">
              Primary ATS Readiness
            </div>
            <div className="mt-2 flex items-baseline gap-2">
              <span className="font-mono text-2xl font-bold text-slate-50">
                {primaryScore !== null ? `${primaryScore.toFixed(0)}/100` : "—"}
              </span>
              {primaryDetail && (
                <Badge variant="default" className="text-[10px]">
                  v{primaryDetail.current_version?.version_number || 1}
                </Badge>
              )}
            </div>
            <div className="mt-1 truncate text-xs text-slate-500">
              {primaryDetail ? primaryDetail.title : "Upload a resume to begin"}
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-5">
            <div className="text-xs font-medium text-slate-400">
              Resumes Analyzed
            </div>
            <div className="mt-2 font-mono text-2xl font-bold text-slate-50">
              {resumes.length}
            </div>
            <div className="mt-1 text-xs text-slate-500">
              PDF & DOCX structured profiles
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-5">
            <div className="text-xs font-medium text-slate-400">
              Authorized Job Sources
            </div>
            <div className="mt-2 font-mono text-2xl font-bold text-slate-50">
              {sources.filter((s) => s.is_enabled).length}
            </div>
            <div className="mt-1 text-xs text-slate-500">
              Greenhouse, Lever, Ashby, Adzuna, Remotive
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-5">
            <div className="text-xs font-medium text-slate-400">
              Tracked Applications
            </div>
            <div className="mt-2 font-mono text-2xl font-bold text-slate-50">
              {applications.length}
            </div>
            <div className="mt-1 text-xs text-slate-500">
              Across 7 pipeline stages
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Primary Resume Readiness Visualization or Empty Onboarding CTA */}
      {primaryDetail && primaryReport ? (
        <div className="grid gap-6 lg:grid-cols-12">
          <Card className="lg:col-span-4 flex flex-col justify-between">
            <CardHeader>
              <CardTitle className="text-base">
                Active Resume Readiness
              </CardTitle>
              <CardDescription>{primaryDetail.title}</CardDescription>
            </CardHeader>
            <CardContent className="space-y-5">
              <OverallScoreGauge score={primaryReport.overall_score} />
              <Link
                href={`/dashboard/resumes/${primaryDetail.id}`}
                className="block"
              >
                <Button variant="secondary" className="w-full">
                  Inspect Full 9-Category Report
                  <ArrowRight className="h-4 w-4" />
                </Button>
              </Link>
            </CardContent>
          </Card>

          <Card className="lg:col-span-8">
            <CardHeader>
              <CardTitle className="text-base">
                9-Category ATS Parseability & Impact Profile
              </CardTitle>
              <CardDescription>
                General readiness evaluated separately from job-specific compatibility.
              </CardDescription>
            </CardHeader>
            <CardContent>
              <CategoryBarChart categories={primaryReport.category_scores} />
            </CardContent>
          </Card>
        </div>
      ) : (
        <Card className="border-sky-500/25 bg-navy-900">
          <CardContent className="flex flex-col items-start justify-between gap-4 p-6 sm:flex-row sm:items-center">
            <div className="space-y-1">
              <h2 className="text-base font-semibold text-slate-100">
                Upload your first resume to unlock ATS diagnostics
              </h2>
              <p className="text-sm text-slate-400">
                Extract structured candidate JSON, detect layout hazards, and receive 9-category readiness scores in seconds.
              </p>
            </div>
            <Link href="/dashboard/resumes">
              <Button>
                Go to Resume Analyzer
                <ArrowRight className="h-4 w-4" />
              </Button>
            </Link>
          </CardContent>
        </Card>
      )}

      {/* Quick Workspace Module Grid */}
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {[
          {
            title: "Resume Analyzer",
            desc: "Upload PDF/DOCX & view 9-category ATS report.",
            href: "/dashboard/resumes",
            icon: FileText,
          },
          {
            title: "Job Discovery",
            desc: "Search verified listings from official job APIs.",
            href: "/dashboard/jobs",
            icon: Briefcase,
          },
          {
            title: "Job Match & Improver",
            desc: "Transparent 7-dimension compatibility & bullet diffs.",
            href: "/dashboard/matches",
            icon: Target,
          },
          {
            title: "Applications Tracker",
            desc: "Track status from Interested through Offer.",
            href: "/dashboard/applications",
            icon: Kanban,
          },
        ].map((mod) => {
          const Icon = mod.icon;
          return (
            <Link key={mod.href} href={mod.href}>
              <Card className="h-full transition-colors hover:border-slate-700">
                <CardContent className="p-5">
                  <Icon className="h-5 w-5 text-sky-400" />
                  <div className="mt-3 text-sm font-semibold text-slate-100">
                    {mod.title}
                  </div>
                  <p className="mt-1 text-xs text-slate-400">{mod.desc}</p>
                </CardContent>
              </Card>
            </Link>
          );
        })}
      </div>
    </div>
  );
}
