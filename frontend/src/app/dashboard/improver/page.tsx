"use client";

import React from "react";
import Link from "next/link";
import { CheckCircle2, FileOutput, ShieldCheck, Sparkles } from "lucide-react";
import { Button } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";

export default function ResumeImproverPage() {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight text-slate-50">
          AI Resume Improver
        </h1>
        <p className="mt-1 text-sm text-slate-400">
          Job-specific bullet rewrites, summary optimization, and PDF/DOCX export strictly grounded in your verified experience.
        </p>
      </div>

      <div className="grid gap-5 md:grid-cols-3">
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="flex items-center gap-2 text-sm">
              <Sparkles className="h-4 w-4 text-sky-400" />
              Before & After Diffs
            </CardTitle>
          </CardHeader>
          <CardContent className="text-xs leading-relaxed text-slate-400">
            Review individual bullet rewrites, summary upgrades, and skills presentation improvements with granular Accept / Reject controls.
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="flex items-center gap-2 text-sm">
              <ShieldCheck className="h-4 w-4 text-emerald-400" />
              Zero Fabrication Policy
            </CardTitle>
          </CardHeader>
          <CardContent className="text-xs leading-relaxed text-slate-400">
            Suggestions never invent employers, credentials, or unconfirmed skills—prompting you with explicit metric placeholders where candidate numbers are needed.
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="flex items-center gap-2 text-sm">
              <FileOutput className="h-4 w-4 text-sky-400" />
              ATS-Clean PDF & DOCX Export
            </CardTitle>
          </CardHeader>
          <CardContent className="text-xs leading-relaxed text-slate-400">
            Export accepted improvements into single-column, machine-readable PDF and DOCX documents (Phase 5 pipeline).
          </CardContent>
        </Card>
      </div>

      <Card>
        <CardHeader>
          <CardTitle className="text-base">
            Start with General ATS Readiness Diagnostics
          </CardTitle>
          <CardDescription>
            Review your immediate 9-category actionable recommendations inside the Resume Analyzer report.
          </CardDescription>
        </CardHeader>
        <CardContent className="flex flex-wrap items-center justify-between gap-4">
          <div className="flex items-center gap-2 text-xs text-slate-300">
            <CheckCircle2 className="h-4 w-4 text-emerald-400" />
            <span>
              Phase 2 general resume recommendations are live now on every uploaded resume report.
            </span>
          </div>
          <Link href="/dashboard/resumes">
            <Button size="sm">View Resume Reports</Button>
          </Link>
        </CardContent>
      </Card>
    </div>
  );
}
