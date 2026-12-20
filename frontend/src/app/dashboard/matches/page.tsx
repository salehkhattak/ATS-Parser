"use client";

import React from "react";
import Link from "next/link";
import { Info, Sliders, Target } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Progress } from "@/components/ui/progress";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";

const SCORING_WEIGHTS = [
  { label: "Required Skills Match", pct: 30 },
  { label: "Experience Relevance", pct: 20 },
  { label: "Technical Skills Coverage", pct: 15 },
  { label: "Education & Qualifications", pct: 10 },
  { label: "Job Description Keywords", pct: 10 },
  { label: "Responsibilities Alignment", pct: 10 },
  { label: "Preferred Qualifications", pct: 5 },
];

export default function JobMatchesPage() {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight text-slate-50">
          AI Job Matching Engine
        </h1>
        <p className="mt-1 text-sm text-slate-400">
          Hybrid exact-skill, qualification, and pgvector semantic compatibility analysis against real job descriptions.
        </p>
      </div>

      <div className="flex items-start gap-2.5 rounded-lg border border-slate-800 bg-navy-900/80 px-4 py-3 text-xs text-slate-400">
        <Info className="mt-0.5 h-4 w-4 shrink-0 text-sky-400" />
        <span>
          Every compatibility score generated here is an{" "}
          <strong className="text-slate-200">Estimated Compatibility Score</strong>{" "}
          computed by our transparent 7-dimension rubric—never a claim of Greenhouse, Lever, or Ashby internal ranking algorithms.
        </span>
      </div>

      <div className="grid gap-6 lg:grid-cols-12">
        <Card className="lg:col-span-5">
          <CardHeader>
            <CardTitle className="flex items-center gap-2 text-sm">
              <Sliders className="h-4 w-4 text-sky-400" />
              Transparent Scoring Rubric (100%)
            </CardTitle>
            <CardDescription className="text-xs">
              Configurable hybrid weights combining deterministic & semantic signals.
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-3.5">
            {SCORING_WEIGHTS.map((w) => (
              <div key={w.label} className="space-y-1">
                <div className="flex justify-between text-xs">
                  <span className="text-slate-300">{w.label}</span>
                  <span className="font-mono font-semibold text-sky-400">
                    {w.pct}%
                  </span>
                </div>
                <Progress value={w.pct * 3} />
              </div>
            ))}
          </CardContent>
        </Card>

        <Card className="lg:col-span-7 flex flex-col justify-center">
          <CardContent className="py-12 text-center">
            <Target className="mx-auto h-9 w-9 text-sky-400" />
            <h3 className="mt-3 text-base font-semibold text-slate-100">
              Ready for Job-Specific Compatibility Comparisons
            </h3>
            <p className="mx-auto mt-1.5 max-w-md text-xs leading-relaxed text-slate-400">
              First ensure your primary resume is uploaded and analyzed in Resume Analyzer. Once real job feeds are ingested in Phase 3 & Phase 4, select any job to inspect matching skills, missing keywords, qualification gaps, and evidence-grounded scores.
            </p>
            <div className="mt-5 flex justify-center gap-3">
              <Link href="/dashboard/resumes">
                <Button size="sm">Open Resume Analyzer</Button>
              </Link>
              <Link href="/dashboard/jobs">
                <Button size="sm" variant="secondary">
                  Browse Job Discovery
                </Button>
              </Link>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
