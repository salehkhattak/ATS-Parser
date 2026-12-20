"use client";

import { useEffect, useState } from "react";
import { Briefcase, ExternalLink, Loader2, Search } from "lucide-react";
import { api } from "@/lib/api";
import type { JobCardItem } from "@/types/api";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent } from "@/components/ui/card";

export default function JobDiscoveryPage() {
  const [jobs, setJobs] = useState<JobCardItem[]>([]);
  const [query, setQuery] = useState("");
  const [recommended, setRecommended] = useState(true);
  const [page, setPage] = useState(1);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const pageSize = 20;

  useEffect(() => {
    let current = true;
    setLoading(true);
    setError("");
    const timer = window.setTimeout(async () => {
      const params = new URLSearchParams({
        recommended: String(recommended), page: String(page), page_size: String(pageSize),
      });
      if (query.trim()) params.set("q", query.trim());
      try {
        const result = await api.jobs.list(params);
        if (current) {
          setJobs(result.items);
          setTotal(result.total);
        }
      } catch {
        if (current) setError("Could not load jobs. Please try again.");
      } finally {
        if (current) setLoading(false);
      }
    }, 300);
    return () => { current = false; window.clearTimeout(timer); };
  }, [query, recommended, page]);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl">Job Discovery</h1>
        <p className="mt-2 text-sm text-slate-400">
          Explore openings ranked using skills and roles from your primary resume.
        </p>
      </div>
      <Card>
        <CardContent className="space-y-4 p-5">
          <div className="relative">
            <Search className="absolute left-3 top-3 h-4 w-4 text-slate-400" />
            <Input aria-label="Search jobs" placeholder="Search role, skill, company or keyword"
              className="pl-10" value={query}
              onChange={(e) => { setQuery(e.target.value); setPage(1); }} />
          </div>
          <div className="flex flex-wrap gap-2">
            <Button variant={recommended ? "default" : "outline"} size="sm"
              onClick={() => { setRecommended(true); setPage(1); }}>For my CV</Button>
            <Button variant={!recommended ? "default" : "outline"} size="sm"
              onClick={() => { setRecommended(false); setPage(1); }}>All jobs</Button>
          </div>
        </CardContent>
      </Card>
      {loading ? <div className="flex items-center gap-2 py-8"><Loader2 className="h-4 w-4 animate-spin" /> Loading jobs...</div>
      : error ? <p role="alert">{error}</p>
      : jobs.length === 0 ? (
        <Card><CardContent className="py-12 text-center">
          <Briefcase className="mx-auto mb-3 h-7 w-7" />
          <p className="font-bold">No matching jobs found</p>
          <p className="mt-2 text-sm text-slate-400">Try a different search, browse all jobs, or upload a resume in Resume Analyzer.</p>
        </CardContent></Card>
      ) : (
        <>
          <p className="text-sm text-slate-400">{total} {recommended ? "potential matches" : "openings"}</p>
          <div className="grid gap-4">
            {jobs.map((job) => (
              <Card key={job.id}>
                <CardContent className="flex flex-col gap-4 p-5 sm:flex-row sm:items-center sm:justify-between">
                  <div>
                    <div className="flex flex-wrap items-center gap-2">
                      <h2 className="text-lg font-bold">{job.title}</h2>
                      {recommended && job.estimated_match_score != null &&
                        <Badge variant="default">{job.estimated_match_score}% estimated fit</Badge>}
                    </div>
                    <p className="mt-1 text-sm text-slate-400">{job.company_name} · {job.location || "Location unspecified"}</p>
                    {!!job.matched_skills?.length && <p className="mt-2 text-xs text-slate-400">
                      Shared skills: {job.matched_skills.join(", ")}
                    </p>}
                  </div>
                  <a href={job.application_url} target="_blank" rel="noreferrer"
                    className="inline-flex shrink-0 items-center gap-2 rounded-full border-2 border-[#29251f] px-4 py-2 text-sm font-bold">
                    View listing <ExternalLink size={15} />
                  </a>
                </CardContent>
              </Card>
            ))}
          </div>
          <div className="flex items-center justify-between gap-3">
            <Button variant="outline" disabled={page <= 1} onClick={() => setPage(page - 1)}>Previous</Button>
            <span className="text-sm">Page {page} of {Math.ceil(total / pageSize)}</span>
            <Button variant="outline" disabled={page * pageSize >= total} onClick={() => setPage(page + 1)}>Next</Button>
          </div>
        </>
      )}
    </div>
  );
}
