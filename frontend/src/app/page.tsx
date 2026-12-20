import Link from "next/link";
import {
  ArrowRight,
  CheckCircle2,
  FileSearch,
  Globe,
  Kanban,
  ShieldCheck,
  Sparkles,
  Target,
} from "lucide-react";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";

const CAPABILITIES = [
  {
    icon: FileSearch,
    title: "9-Category ATS Readiness Engine",
    description:
      "Structural PDF & DOCX diagnostics using PyMuPDF and python-docx. Evaluates contact placement, layout hazards, action verbs, and metric density separately from job matching.",
  },
  {
    icon: Globe,
    title: "Authorized Multi-Source Job Aggregation",
    description:
      "Modular adapters for Greenhouse, Lever, Ashby, Adzuna, and Remotive with deduplication, expiration tracking, and clear posting vs. collection timestamps.",
  },
  {
    icon: Target,
    title: "Transparent Hybrid Compatibility Scoring",
    description:
      "Combines exact skill coverage, pgvector semantic similarity, experience relevance, and qualification checks with configurable transparent weights (30/20/15/10/10/10/5).",
  },
  {
    icon: Sparkles,
    title: "Grounded AI Resume Improver",
    description:
      "Before-and-after bullet rewrites and keyword recommendations grounded strictly in your uploaded experience—never inventing employers, skills, or metrics.",
  },
  {
    icon: Kanban,
    title: "7-Stage Career Application Tracker",
    description:
      "Manage opportunities from Interested and Saved through Assessment, Interview, and Offer with chronological notes and pipeline analytics.",
  },
  {
    icon: ShieldCheck,
    title: "Privacy-First Security Architecture",
    description:
      "Row-level data isolation, magic-byte & macro upload defenses, PII-redacted logging, and one-click permanent document deletion from S3 storage.",
  },
];

export default function LandingPage() {
  return (
    <div className="min-h-screen bg-navy-950 text-slate-100 flex flex-col">
      <header className="border-b border-slate-800/80 bg-navy-950/90 backdrop-blur sticky top-0 z-30">
        <div className="mx-auto flex h-16 max-w-7xl items-center justify-between px-6">
          <div className="flex items-center gap-3">
            <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-sky-500/15 border border-sky-400/30 text-sky-400 font-mono font-bold text-sm">
              TL
            </div>
            <span className="text-base font-semibold tracking-tight text-slate-50">
              TalentLens
            </span>
            <Badge variant="neutral" className="hidden sm:inline-flex font-mono text-[11px]">
              v1.0 SaaS
            </Badge>
          </div>
          <div className="flex items-center gap-3">
            <Link href="/login">
              <Button variant="ghost" size="sm">
                Sign in
              </Button>
            </Link>
            <Link href="/register">
              <Button size="sm">
                Get Started
                <ArrowRight className="h-3.5 w-3.5" />
              </Button>
            </Link>
          </div>
        </div>
      </header>

      <main className="flex-1">
        <section className="mx-auto max-w-7xl px-6 pt-20 pb-16">
          <div className="max-w-3xl">
            <Badge variant="default" className="mb-5">
              AI-Powered ATS Resume Analyzer & Job Intelligence Platform
            </Badge>
            <h1 className="text-4xl font-semibold tracking-tight text-slate-50 sm:text-5xl leading-[1.14]">
              Understand how your resume parses, reads, and aligns with real engineering & enterprise roles.
            </h1>
            <p className="mt-5 text-lg text-slate-400 leading-relaxed">
              Upload your PDF or DOCX resume for instant structural diagnostics and 9-category ATS readiness scoring—then compare against verified listings with transparent, evidence-grounded compatibility breakdowns.
            </p>
            <div className="mt-8 flex flex-wrap items-center gap-3.5">
              <Link href="/register">
                <Button size="lg">
                  Analyze Your Resume
                  <ArrowRight className="h-4 w-4" />
                </Button>
              </Link>
              <Link href="/login">
                <Button variant="secondary" size="lg">
                  Sign In to Workspace
                </Button>
              </Link>
            </div>
            <div className="mt-7 flex flex-wrap items-center gap-x-6 gap-y-2 text-xs text-slate-400">
              <span className="inline-flex items-center gap-1.5">
                <CheckCircle2 className="h-3.5 w-3.5 text-emerald-400" />
                PDF & DOCX structural parsing
              </span>
              <span className="inline-flex items-center gap-1.5">
                <CheckCircle2 className="h-3.5 w-3.5 text-emerald-400" />
                Zero fabricated job listings or resume claims
              </span>
              <span className="inline-flex items-center gap-1.5">
                <CheckCircle2 className="h-3.5 w-3.5 text-emerald-400" />
                Transparent estimated compatibility rubric
              </span>
            </div>
          </div>
        </section>

        <section className="border-t border-slate-800/70 bg-navy-900/40 py-16">
          <div className="mx-auto max-w-7xl px-6">
            <div className="mb-10">
              <h2 className="text-xl font-semibold tracking-tight text-slate-100">
                Engineered for Career Precision
              </h2>
              <p className="mt-1.5 text-sm text-slate-400">
                Clean separation between general document parseability and job-specific requirement alignment.
              </p>
            </div>
            <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
              {CAPABILITIES.map((item) => {
                const Icon = item.icon;
                return (
                  <div
                    key={item.title}
                    className="rounded-xl border border-slate-800/80 bg-navy-900/90 p-6 transition-colors hover:border-slate-700"
                  >
                    <div className="mb-4 inline-flex h-9 w-9 items-center justify-center rounded-lg border border-slate-700/80 bg-navy-850 text-sky-400">
                      <Icon className="h-4 w-4" />
                    </div>
                    <h3 className="text-sm font-semibold text-slate-100">
                      {item.title}
                    </h3>
                    <p className="mt-2 text-sm leading-relaxed text-slate-400">
                      {item.description}
                    </p>
                  </div>
                );
              })}
            </div>
          </div>
        </section>
      </main>

      <footer className="border-t border-slate-800/80 bg-navy-950 py-8">
        <div className="mx-auto flex max-w-7xl flex-col sm:flex-row items-center justify-between gap-4 px-6 text-xs text-slate-500">
          <span>TalentLens Career Intelligence Platform</span>
          <span>
            Compatibility scores are transparent analytical estimates—not internal vendor scores of Greenhouse, Lever, or Ashby.
          </span>
        </div>
      </footer>
    </div>
  );
}
