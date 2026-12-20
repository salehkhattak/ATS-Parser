"use client";

import React, { useEffect, useState } from "react";
import {
  Briefcase,
  ExternalLink,
  Globe,
  Loader2,
  Search,
  ShieldCheck,
} from "lucide-react";
import { api } from "@/lib/api";
import type { JobCardItem, JobSourceItem } from "@/types/api";
import { formatDate } from "@/lib/utils";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";

export default function JobDiscoveryPage() {
  const [sources, setSources] = useState<JobSourceItem[]>([]);
  const [jobs, setJobs] = useState<JobCardItem[]>([]);
  const [query, setQuery] = useState("");
  const [workplace, setWorkplace] = useState("");
  const [selectedSource, setSelectedSource] = useState("");
  const [loading, setLoading] = useState(true);

  const loadJobs = async () => {
    setLoading(true);
    try {
      const params = new URLSearchParams();
      if (query.trim()) params.set("q", query.trim());
      if (workplace) params.set("workplace_type", workplace);
      if (selectedSource) params.set("source", selectedSource);
      const [sourceList, jobResp] = await Promise.all([
        api.jobs.sources(),
        api.jobs.list(params),
      ]);
      setSources(sourceList);
      setJobs(jobResp.items);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void loadJobs();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight text-slate-50">
          Job Discovery
        </h1>
        <p className="mt-1 text-sm text-slate-400">
          Search normalized listings collected strictly from authorized job-board APIs and public feeds—never fabricated or scraped.
        </p>
      </div>

      {/* Authorized Provider Registry Bar */}
      <Card>
        <CardHeader className="pb-3">
          <CardTitle className="flex items-center gap-2 text-sm">
            <Globe className="h-4 w-4 text-sky-400" />
            Configured Authorized Job Providers ({sources.length})
          </CardTitle>
          <CardDescription className="text-xs">
            Independent provider adapters normalize listings while preserving original posting dates vs. system collection timestamps.
          </CardDescription>
        </CardHeader>
        <CardContent className="flex flex-wrap gap-2">
          {sources.map((src) => (
            <Badge
              key={src.id}
              variant={src.is_enabled ? "default" : "neutral"}
              className="gap-1.5"
            >
              <span className="h-1.5 w-1.5 rounded-full bg-emerald-400" />
              {src.display_name}
            </Badge>
          ))}
        </CardContent>
      </Card>

      {/* Filter Bar */}
      <Card>
        <CardContent className="grid gap-3 p-4 sm:grid-cols-4">
          <div className="sm:col-span-2">
            <Input
              placeholder="Search title, skill, or keyword..."
              value={query}
              onChange={(e) => setQuery(e.target.value)}
            />
          </div>
          <select
            value={workplace}
            onChange={(e) => setWorkplace(e.target.value)}
            className="flex h-10 w-full rounded-lg border border-slate-800 bg-navy-950/90 px-3 text-sm text-slate-200"
          >
            <option value="">All Workplaces</option>
            <option value="remote">Remote</option>
            <option value="hybrid">Hybrid</option>
            <option value="onsite">Onsite</option>
          </select>
          <div className="flex gap-2">
            <select
              value={selectedSource}
              onChange={(e) => setSelectedSource(e.target.value)}
              className="flex h-10 w-full rounded-lg border border-slate-800 bg-navy-950/90 px-3 text-sm text-slate-200"
            >
              <option value="">All Sources</option>
              {sources.map((s) => (
                <option key={s.provider_key} value={s.provider_key}>
                  {s.provider_key}
                </option>
              ))}
            </select>
            <Button onClick={loadJobs} variant="secondary">
              <Search className="h-4 w-4" />
            </Button>
          </div>
        </CardContent>
      </Card>

      {loading ? (
        <div className="flex items-center gap-2 py-12 text-sm text-slate-400">
          <Loader2 className="h-4 w-4 animate-spin text-sky-400" />
          <span>Querying job index...</span>
        </div>
      ) : jobs.length === 0 ? (
        <Card className="border-dashed">
          <CardContent className="py-14 text-center">
            <Briefcase className="mx-auto h-8 w-8 text-slate-600" />
            <h3 className="mt-3 text-sm font-semibold text-slate-200">
              No ingested job listings in local database yet
            </h3>
            <p className="mx-auto mt-1.5 max-w-lg text-xs leading-relaxed text-slate-400">
              Per platform integrity rules, fake or synthetic job listings are never generated. Connect provider feeds in Phase 3 (Greenhouse, Lever, Ashby, Adzuna, Remotive) to populate live normalized opportunities.
            </p>
            <div className="mt-4 inline-flex items-center gap-1.5 text-xs text-emerald-400">
              <ShieldCheck className="h-4 w-4" />
              <span>100% authentic job data policy enforced</span>
            </div>
          </CardContent>
        </Card>
      ) : (
        <div className="grid gap-4">
          {jobs.map((job) => (
            <Card key={job.id}>
              <CardContent className="flex flex-col gap-4 p-5 sm:flex-row sm:items-center sm:justify-between">
                <div>
                  <div className="flex flex-wrap items-center gap-2">
                    <h3 className="text-base font-semibold text-slate-100">
                      {job.title}
                    </h3>
                    <Badge variant="neutral">{job.source_name}</Badge>
                    {job.workplace_type && (
                      <Badge variant="default" className="capitalize">
                        {job.workplace_type}
                      </Badge>
                    )}
                  </div>
                  <div className="mt-1 text-xs text-slate-400">
                    {job.company_name} • {job.location || "Location unspecified"}
                  </div>
                  <div className="mt-1.5 flex flex-wrap gap-4 font-mono text-[11px] text-slate-500">
                    <span>Posted: {formatDate(job.posted_at)}</span>
                    <span>Collected: {formatDate(job.collected_at)}</span>
                  </div>
                </div>
                <a
                  href={job.application_url}
                  target="_blank"
                  rel="noreferrer"
                >
                  <Button size="sm" variant="secondary">
                    Original Listing
                    <ExternalLink className="h-3.5 w-3.5" />
                  </Button>
                </a>
              </CardContent>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}
