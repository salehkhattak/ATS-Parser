"use client";

import React, { useEffect, useState } from "react";
import { CheckCircle2, Loader2, Save, Shield } from "lucide-react";
import { useAuth } from "@/lib/auth-context";
import { api } from "@/lib/api";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";

export default function SettingsPage() {
  const { user, refreshUser } = useAuth();
  const [fullName, setFullName] = useState("");
  const [headline, setHeadline] = useState("");
  const [location, setLocation] = useState("");
  const [phone, setPhone] = useState("");
  const [linkedinUrl, setLinkedinUrl] = useState("");
  const [githubUrl, setGithubUrl] = useState("");
  const [portfolioUrl, setPortfolioUrl] = useState("");
  const [targetRoles, setTargetRoles] = useState("");
  const [targetLocations, setTargetLocations] = useState("");
  const [preferredWorkplace, setPreferredWorkplace] = useState("remote");
  const [yearsOfExperience, setYearsOfExperience] = useState("");
  const [salaryMin, setSalaryMin] = useState("");

  const [saving, setSaving] = useState(false);
  const [savedNotice, setSavedNotice] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!user) return;
    setFullName(user.full_name || "");
    const p = user.profile;
    if (p) {
      setHeadline(p.headline || "");
      setLocation(p.location || "");
      setPhone(p.phone || "");
      setLinkedinUrl(p.linkedin_url || "");
      setGithubUrl(p.github_url || "");
      setPortfolioUrl(p.portfolio_url || "");
      setTargetRoles((p.target_roles || []).join(", "));
      setTargetLocations((p.target_locations || []).join(", "));
      setPreferredWorkplace(p.preferred_workplace || "remote");
      setYearsOfExperience(
        p.years_of_experience !== null && p.years_of_experience !== undefined
          ? String(p.years_of_experience)
          : ""
      );
      setSalaryMin(
        p.salary_expectation_min !== null &&
          p.salary_expectation_min !== undefined
          ? String(p.salary_expectation_min)
          : ""
      );
    }
  }, [user]);

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    setError(null);
    setSavedNotice(false);
    try {
      await api.profile.update({
        full_name: fullName.trim(),
        headline: headline.trim() || null,
        location: location.trim() || null,
        phone: phone.trim() || null,
        linkedin_url: linkedinUrl.trim() || null,
        github_url: githubUrl.trim() || null,
        portfolio_url: portfolioUrl.trim() || null,
        target_roles: targetRoles
          .split(",")
          .map((s) => s.trim())
          .filter(Boolean),
        target_locations: targetLocations
          .split(",")
          .map((s) => s.trim())
          .filter(Boolean),
        preferred_workplace: preferredWorkplace,
        years_of_experience: yearsOfExperience
          ? Number(yearsOfExperience)
          : null,
        salary_expectation_min: salaryMin ? Number(salaryMin) : null,
      });
      await refreshUser();
      setSavedNotice(true);
      setTimeout(() => setSavedNotice(false), 3500);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to save profile.");
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight text-slate-50">
          Profile & Settings
        </h1>
        <p className="mt-1 text-sm text-slate-400">
          Configure your professional identity, target roles, and workplace preferences.
        </p>
      </div>

      <form onSubmit={handleSave} className="space-y-6">
        <Card>
          <CardHeader>
            <CardTitle>Candidate Identity</CardTitle>
            <CardDescription>
              Used across your workspace and profile defaults.
            </CardDescription>
          </CardHeader>
          <CardContent className="grid gap-4 sm:grid-cols-2">
            <div className="space-y-1.5">
              <label className="text-xs font-medium text-slate-300">
                Full Name
              </label>
              <Input
                value={fullName}
                onChange={(e) => setFullName(e.target.value)}
                required
              />
            </div>
            <div className="space-y-1.5">
              <label className="text-xs font-medium text-slate-300">
                Account Email
              </label>
              <Input value={user?.email || ""} disabled />
            </div>
            <div className="space-y-1.5 sm:col-span-2">
              <label className="text-xs font-medium text-slate-300">
                Professional Headline
              </label>
              <Input
                placeholder="Senior Backend & Cloud Infrastructure Engineer"
                value={headline}
                onChange={(e) => setHeadline(e.target.value)}
              />
            </div>
            <div className="space-y-1.5">
              <label className="text-xs font-medium text-slate-300">
                Location
              </label>
              <Input
                placeholder="San Francisco, CA"
                value={location}
                onChange={(e) => setLocation(e.target.value)}
              />
            </div>
            <div className="space-y-1.5">
              <label className="text-xs font-medium text-slate-300">
                Phone
              </label>
              <Input
                placeholder="+1 (415) 555-0148"
                value={phone}
                onChange={(e) => setPhone(e.target.value)}
              />
            </div>
            <div className="space-y-1.5">
              <label className="text-xs font-medium text-slate-300">
                LinkedIn URL
              </label>
              <Input
                placeholder="https://linkedin.com/in/username"
                value={linkedinUrl}
                onChange={(e) => setLinkedinUrl(e.target.value)}
              />
            </div>
            <div className="space-y-1.5">
              <label className="text-xs font-medium text-slate-300">
                GitHub URL
              </label>
              <Input
                placeholder="https://github.com/username"
                value={githubUrl}
                onChange={(e) => setGithubUrl(e.target.value)}
              />
            </div>
            <div className="space-y-1.5 sm:col-span-2">
              <label className="text-xs font-medium text-slate-300">
                Portfolio / Website URL
              </label>
              <Input
                placeholder="https://yourdomain.dev"
                value={portfolioUrl}
                onChange={(e) => setPortfolioUrl(e.target.value)}
              />
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Job Discovery & Matching Preferences</CardTitle>
            <CardDescription>
              Guides job discovery filters and target role alignment.
            </CardDescription>
          </CardHeader>
          <CardContent className="grid gap-4 sm:grid-cols-2">
            <div className="space-y-1.5 sm:col-span-2">
              <label className="text-xs font-medium text-slate-300">
                Target Roles (comma-separated)
              </label>
              <Input
                placeholder="Backend Engineer, Platform Engineer, Site Reliability Engineer"
                value={targetRoles}
                onChange={(e) => setTargetRoles(e.target.value)}
              />
            </div>
            <div className="space-y-1.5 sm:col-span-2">
              <label className="text-xs font-medium text-slate-300">
                Target Locations (comma-separated)
              </label>
              <Input
                placeholder="Remote, San Francisco, New York, London"
                value={targetLocations}
                onChange={(e) => setTargetLocations(e.target.value)}
              />
            </div>
            <div className="space-y-1.5">
              <label className="text-xs font-medium text-slate-300">
                Workplace Preference
              </label>
              <select
                value={preferredWorkplace}
                onChange={(e) => setPreferredWorkplace(e.target.value)}
                className="flex h-10 w-full rounded-lg border border-slate-800 bg-navy-950/90 px-3 py-2 text-sm text-slate-100 focus:outline-none focus:ring-2 focus:ring-sky-500/50"
              >
                <option value="remote">Remote</option>
                <option value="hybrid">Hybrid</option>
                <option value="onsite">Onsite</option>
                <option value="any">Any</option>
              </select>
            </div>
            <div className="space-y-1.5">
              <label className="text-xs font-medium text-slate-300">
                Years of Experience
              </label>
              <Input
                type="number"
                step="0.5"
                min="0"
                max="50"
                placeholder="5.0"
                value={yearsOfExperience}
                onChange={(e) => setYearsOfExperience(e.target.value)}
              />
            </div>
            <div className="space-y-1.5">
              <label className="text-xs font-medium text-slate-300">
                Minimum Target Base Salary (USD)
              </label>
              <Input
                type="number"
                min="0"
                step="5000"
                placeholder="160000"
                value={salaryMin}
                onChange={(e) => setSalaryMin(e.target.value)}
              />
            </div>
          </CardContent>
        </Card>

        {error && (
          <div className="rounded-lg border border-rose-500/30 bg-rose-500/10 px-4 py-2.5 text-xs text-rose-300">
            {error}
          </div>
        )}

        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2 text-xs text-slate-400">
            <Shield className="h-4 w-4 text-sky-400" />
            <span>
              Resumes can be permanently deleted anytime from the Resume Analyzer library.
            </span>
          </div>
          <div className="flex items-center gap-3">
            {savedNotice && (
              <span className="inline-flex items-center gap-1.5 text-xs text-emerald-400">
                <CheckCircle2 className="h-4 w-4" />
                Saved
              </span>
            )}
            <Button type="submit" disabled={saving}>
              {saving ? (
                <>
                  <Loader2 className="h-4 w-4 animate-spin" />
                  Saving...
                </>
              ) : (
                <>
                  <Save className="h-4 w-4" />
                  Save Changes
                </>
              )}
            </Button>
          </div>
        </div>
      </form>
    </div>
  );
}
