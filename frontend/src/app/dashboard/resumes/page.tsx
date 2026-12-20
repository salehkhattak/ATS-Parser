"use client";

import React, { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import {
  ArrowRight,
  FileText,
  Loader2,
  Star,
  Trash2,
} from "lucide-react";
import { api } from "@/lib/api";
import type { ResumeDetail, ResumeListItem } from "@/types/api";
import { formatBytes, formatDate, scoreBadgeTone } from "@/lib/utils";
import { ResumeUploader } from "@/components/resume/resume-uploader";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";

export default function ResumesPage() {
  const router = useRouter();
  const [resumes, setResumes] = useState<ResumeListItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [busyId, setBusyId] = useState<string | null>(null);

  const loadResumes = useCallback(async () => {
    try {
      const list = await api.resumes.list();
      setResumes(list);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadResumes();
  }, [loadResumes]);

  const handleUploaded = (created: ResumeDetail) => {
    router.push(`/dashboard/resumes/${created.id}`);
  };

  const handleMakePrimary = async (id: string) => {
    setBusyId(id);
    try {
      await api.resumes.update(id, { is_primary: true });
      await loadResumes();
    } finally {
      setBusyId(null);
    }
  };

  const handleDelete = async (id: string, title: string) => {
    if (
      !window.confirm(
        `Permanently delete "${title}" and purge its stored files?`
      )
    ) {
      return;
    }
    setBusyId(id);
    try {
      await api.resumes.delete(id);
      await loadResumes();
    } finally {
      setBusyId(null);
    }
  };

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight text-slate-50">
          Resume Analyzer
        </h1>
        <p className="mt-1 text-sm text-slate-400">
          Upload PDF or DOCX resumes to extract structured candidate profiles and evaluate general ATS parseability across 9 rubric categories.
        </p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Upload & Analyze Resume</CardTitle>
          <CardDescription>
            General ATS readiness is evaluated independently from job-specific matching.
          </CardDescription>
        </CardHeader>
        <CardContent>
          <ResumeUploader onUploaded={handleUploaded} />
        </CardContent>
      </Card>

      <div className="space-y-4">
        <div className="flex items-center justify-between">
          <h2 className="text-base font-semibold text-slate-100">
            Your Resume Library ({resumes.length})
          </h2>
        </div>

        {loading ? (
          <div className="flex items-center gap-2 py-10 text-sm text-slate-400">
            <Loader2 className="h-4 w-4 animate-spin text-sky-400" />
            <span>Loading resumes...</span>
          </div>
        ) : resumes.length === 0 ? (
          <Card className="border-dashed">
            <CardContent className="py-12 text-center">
              <FileText className="mx-auto h-8 w-8 text-slate-600" />
              <h3 className="mt-3 text-sm font-medium text-slate-200">
                No resumes uploaded yet
              </h3>
              <p className="mt-1 text-xs text-slate-400">
                Upload a PDF or DOCX resume above to generate your first 9-category ATS Readiness Report.
              </p>
            </CardContent>
          </Card>
        ) : (
          <div className="grid gap-4">
            {resumes.map((item) => {
              const ver = item.latest_version;
              const score = ver?.ats_score ?? null;
              const tone = scoreBadgeTone(score);
              return (
                <Card
                  key={item.id}
                  className="transition-colors hover:border-slate-700"
                >
                  <CardContent className="flex flex-col gap-4 p-5 sm:flex-row sm:items-center sm:justify-between">
                    <div className="space-y-1.5">
                      <div className="flex flex-wrap items-center gap-2.5">
                        <Link
                          href={`/dashboard/resumes/${item.id}`}
                          className="text-base font-semibold text-slate-100 hover:text-sky-400"
                        >
                          {item.title}
                        </Link>
                        {item.is_primary && (
                          <Badge variant="default" className="gap-1">
                            <Star className="h-3 w-3 fill-sky-400 text-sky-400" />
                            Primary
                          </Badge>
                        )}
                        {ver && (
                          <Badge variant="neutral" className="font-mono uppercase">
                            {ver.file_format} • v{ver.version_number}
                          </Badge>
                        )}
                      </div>

                      {ver && (
                        <div className="flex flex-wrap items-center gap-x-4 gap-y-1 text-xs text-slate-400">
                          <span>{ver.original_filename}</span>
                          <span className="font-mono">
                            {formatBytes(ver.file_size_bytes)}
                          </span>
                          <span>Uploaded {formatDate(ver.created_at)}</span>
                          <span className="font-mono text-slate-500">
                            Engine: {ver.extraction_method}
                          </span>
                        </div>
                      )}
                    </div>

                    <div className="flex flex-wrap items-center gap-3">
                      <div
                        className={`rounded-lg border px-3 py-1.5 text-right ${tone.bg} ${tone.border}`}
                      >
                        <div className="text-[10px] uppercase tracking-wider text-slate-400">
                          ATS Readiness
                        </div>
                        <div className={`font-mono text-base font-bold ${tone.text}`}>
                          {score !== null ? `${score.toFixed(0)} / 100` : "—"}
                        </div>
                      </div>

                      {!item.is_primary && (
                        <Button
                          variant="outline"
                          size="sm"
                          disabled={busyId === item.id}
                          onClick={() => handleMakePrimary(item.id)}
                        >
                          Set Primary
                        </Button>
                      )}

                      <Link href={`/dashboard/resumes/${item.id}`}>
                        <Button variant="secondary" size="sm">
                          View Report
                          <ArrowRight className="h-3.5 w-3.5" />
                        </Button>
                      </Link>

                      <Button
                        variant="destructive"
                        size="icon"
                        title="Delete resume"
                        disabled={busyId === item.id}
                        onClick={() => handleDelete(item.id, item.title)}
                      >
                        <Trash2 className="h-4 w-4" />
                      </Button>
                    </div>
                  </CardContent>
                </Card>
              );
            })}
          </div>
        )}
      </div>
    </div>
  );
}
