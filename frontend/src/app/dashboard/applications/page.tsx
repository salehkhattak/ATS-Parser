"use client";

import React, { useCallback, useEffect, useState } from "react";
import { ExternalLink, Kanban, Loader2, Plus, Trash2 } from "lucide-react";
import { api } from "@/lib/api";
import type { ApplicationItem } from "@/types/api";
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

const STATUS_OPTIONS = [
  "interested",
  "saved",
  "applied",
  "assessment",
  "interview",
  "rejected",
  "offer",
] as const;

export default function ApplicationsTrackerPage() {
  const [items, setItems] = useState<ApplicationItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [companyName, setCompanyName] = useState("");
  const [jobTitle, setJobTitle] = useState("");
  const [location, setLocation] = useState("");
  const [jobUrl, setJobUrl] = useState("");
  const [status, setStatus] = useState<string>("applied");
  const [submitting, setSubmitting] = useState(false);

  const loadApplications = useCallback(async () => {
    try {
      const list = await api.applications.list();
      setItems(list);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadApplications();
  }, [loadApplications]);

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!companyName.trim() || !jobTitle.trim()) return;
    setSubmitting(true);
    try {
      await api.applications.create({
        company_name: companyName.trim(),
        job_title: jobTitle.trim(),
        location: location.trim() || null,
        job_url: jobUrl.trim() || null,
        status,
        applied_at: status === "applied" ? new Date().toISOString() : null,
      });
      setCompanyName("");
      setJobTitle("");
      setLocation("");
      setJobUrl("");
      await loadApplications();
    } finally {
      setSubmitting(false);
    }
  };

  const handleStatusChange = async (id: string, nextStatus: string) => {
    await api.applications.update(id, { status: nextStatus });
    await loadApplications();
  };

  const handleDelete = async (id: string) => {
    await api.applications.delete(id);
    await loadApplications();
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight text-slate-50">
          Applications Tracker
        </h1>
        <p className="mt-1 text-sm text-slate-400">
          Track career opportunities across all 7 hiring stages with status audit history.
        </p>
      </div>

      {/* Stage Counters */}
      <div className="grid grid-cols-2 gap-3 sm:grid-cols-4 lg:grid-cols-7">
        {STATUS_OPTIONS.map((st) => {
          const count = items.filter((i) => i.status === st).length;
          return (
            <Card key={st}>
              <CardContent className="p-3.5">
                <div className="text-[11px] font-medium capitalize text-slate-400">
                  {st}
                </div>
                <div className="mt-1 font-mono text-xl font-bold text-slate-100">
                  {count}
                </div>
              </CardContent>
            </Card>
          );
        })}
      </div>

      {/* Quick Add Application */}
      <Card>
        <CardHeader className="pb-3">
          <CardTitle className="text-base">Track Opportunity</CardTitle>
          <CardDescription className="text-xs">
            Log an opportunity manually or track jobs directly from Job Discovery.
          </CardDescription>
        </CardHeader>
        <CardContent>
          <form
            onSubmit={handleCreate}
            className="grid gap-3 sm:grid-cols-2 lg:grid-cols-6"
          >
            <Input
              placeholder="Company name *"
              required
              value={companyName}
              onChange={(e) => setCompanyName(e.target.value)}
            />
            <Input
              placeholder="Job title *"
              required
              value={jobTitle}
              onChange={(e) => setJobTitle(e.target.value)}
            />
            <Input
              placeholder="Location (e.g., Remote)"
              value={location}
              onChange={(e) => setLocation(e.target.value)}
            />
            <Input
              placeholder="Application URL"
              value={jobUrl}
              onChange={(e) => setJobUrl(e.target.value)}
            />
            <select
              value={status}
              onChange={(e) => setStatus(e.target.value)}
              className="flex h-10 w-full rounded-lg border border-slate-800 bg-navy-950/90 px-3 text-sm capitalize text-slate-100"
            >
              {STATUS_OPTIONS.map((st) => (
                <option key={st} value={st} className="capitalize">
                  {st}
                </option>
              ))}
            </select>
            <Button type="submit" disabled={submitting}>
              <Plus className="h-4 w-4" />
              Add
            </Button>
          </form>
        </CardContent>
      </Card>

      {/* Applications List */}
      {loading ? (
        <div className="flex items-center gap-2 py-10 text-sm text-slate-400">
          <Loader2 className="h-4 w-4 animate-spin text-sky-400" />
          <span>Loading applications...</span>
        </div>
      ) : items.length === 0 ? (
        <Card className="border-dashed">
          <CardContent className="py-12 text-center">
            <Kanban className="mx-auto h-8 w-8 text-slate-600" />
            <p className="mt-2 text-sm font-medium text-slate-200">
              No tracked applications yet
            </p>
            <p className="mt-1 text-xs text-slate-400">
              Add your first application above to monitor funnel progress.
            </p>
          </CardContent>
        </Card>
      ) : (
        <div className="grid gap-3">
          {items.map((app) => (
            <Card key={app.id}>
              <CardContent className="flex flex-col gap-3 p-4 sm:flex-row sm:items-center sm:justify-between">
                <div>
                  <div className="flex flex-wrap items-center gap-2">
                    <span className="text-sm font-semibold text-slate-100">
                      {app.job_title}
                    </span>
                    <span className="text-xs font-medium text-sky-400">
                      @ {app.company_name}
                    </span>
                    {app.location && (
                      <Badge variant="neutral">{app.location}</Badge>
                    )}
                  </div>
                  <div className="mt-1 text-xs text-slate-500">
                    Updated {formatDate(app.updated_at)}
                  </div>
                </div>

                <div className="flex flex-wrap items-center gap-2.5">
                  {app.job_url && (
                    <a href={app.job_url} target="_blank" rel="noreferrer">
                      <Button variant="ghost" size="sm">
                        Listing
                        <ExternalLink className="h-3.5 w-3.5" />
                      </Button>
                    </a>
                  )}
                  <select
                    value={app.status}
                    onChange={(e) =>
                      handleStatusChange(app.id, e.target.value)
                    }
                    className="h-9 rounded-lg border border-slate-700 bg-navy-950 px-3 text-xs font-medium capitalize text-slate-100"
                  >
                    {STATUS_OPTIONS.map((st) => (
                      <option key={st} value={st} className="capitalize">
                        {st}
                      </option>
                    ))}
                  </select>
                  <Button
                    variant="destructive"
                    size="icon"
                    onClick={() => handleDelete(app.id)}
                  >
                    <Trash2 className="h-4 w-4" />
                  </Button>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}
