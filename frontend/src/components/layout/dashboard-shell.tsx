"use client";

import React, { useState } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  Briefcase, FileText, Kanban, LayoutDashboard, LogOut, Menu, Settings,
  Sparkles, Target, Upload, X,
} from "lucide-react";
import { useAuth } from "@/lib/auth-context";
import { cn } from "@/lib/utils";
import { Brand } from "@/components/layout/brand";

const NAV_ITEMS = [
  { label: "Overview", href: "/dashboard", icon: LayoutDashboard },
  { label: "Resume Analyzer", href: "/dashboard/resumes", icon: FileText },
  { label: "Job Discovery", href: "/dashboard/jobs", icon: Briefcase },
  { label: "Job Match", href: "/dashboard/matches", icon: Target },
  { label: "Resume Improver", href: "/dashboard/improver", icon: Sparkles },
  { label: "Applications Tracker", href: "/dashboard/applications", icon: Kanban },
  { label: "Profile & Settings", href: "/dashboard/settings", icon: Settings },
];

export function DashboardShell({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const { user, logout } = useAuth();
  const [mobileOpen, setMobileOpen] = useState(false);
  const activeItem = NAV_ITEMS.find(({ href }) =>
    href === "/dashboard" ? pathname === href : pathname === href || pathname.startsWith(href + "/")
  );

  const sidebar = (
    <>
      <div className="flex h-[76px] items-center justify-between border-b-2 border-[#29251f] px-5">
        <Brand />
        <button type="button" onClick={() => setMobileOpen(false)} className="rounded-full p-2 lg:hidden" aria-label="Close navigation"><X size={20} /></button>
      </div>
      <div className="retro-checker h-3" />
      <nav aria-label="Workspace navigation" className="flex-1 space-y-1.5 px-3 py-5">
        <p className="px-3 pb-2 font-mono text-[11px] font-bold uppercase tracking-[.18em] text-slate-400">Workspace</p>
        {NAV_ITEMS.map(({ label, href, icon: Icon }) => {
          const active = activeItem?.href === href;
          return (
            <Link key={href} href={href} onClick={() => setMobileOpen(false)}
              aria-current={active ? "page" : undefined}
              className={cn("flex items-center gap-3 rounded-xl border-2 px-3 py-2.5 text-sm font-bold transition-colors",
                active ? "border-[#29251f] bg-[#e5aa37] text-[#29251f]" : "border-transparent text-slate-300 hover:border-slate-700 hover:bg-navy-850")}>
              <Icon size={18} className="shrink-0" /> {label}
            </Link>
          );
        })}
      </nav>
      <div className="border-t-2 border-[#29251f] p-4">
        <div className="mb-3 truncate">
          <div className="truncate font-bold">{user?.full_name}</div>
          <div className="truncate text-xs text-slate-400">{user?.email}</div>
        </div>
        <button type="button" onClick={logout} className="flex w-full items-center gap-2 rounded-full border-2 border-[#29251f] px-4 py-2 text-sm font-bold hover:bg-navy-800">
          <LogOut size={16} /> Sign out
        </button>
      </div>
    </>
  );

  return (
    <div className="min-h-screen bg-navy-950 text-slate-100">
      <aside className="fixed inset-y-0 left-0 hidden w-64 flex-col border-r-2 border-[#29251f] bg-[#fff6e4] lg:flex">{sidebar}</aside>
      {mobileOpen && (
        <div className="fixed inset-0 z-50 lg:hidden">
          <button type="button" aria-label="Close navigation" onClick={() => setMobileOpen(false)} className="absolute inset-0 bg-[#29251f]/60" />
          <aside className="absolute inset-y-0 left-0 flex w-64 flex-col border-r-2 border-[#29251f] bg-[#fff6e4]">{sidebar}</aside>
        </div>
      )}
      <div className="flex min-h-screen flex-col lg:pl-64">
        <header className="sticky top-0 z-20 flex min-h-[76px] items-center justify-between gap-3 border-b-2 border-[#29251f] bg-[#fff6e4] px-4 sm:px-8">
          <div className="flex items-center gap-3">
            <button type="button" aria-label="Open navigation" onClick={() => setMobileOpen(true)} className="rounded-full border-2 border-[#29251f] p-2 lg:hidden"><Menu size={20} /></button>
            <div>
              <div className="font-mono text-[10px] font-bold uppercase tracking-[.18em] text-[#a52d1d]">TalentLens workspace</div>
              <div className="retro-display text-2xl">{activeItem?.label ?? "Workspace"}</div>
            </div>
          </div>
          <Link href="/dashboard/resumes" className="retro-sticker inline-flex items-center gap-2 rounded-full bg-[#c83a24] px-4 py-2.5 text-sm font-bold text-[#fff6e4]">
            <Upload size={16} /> <span className="hidden sm:inline">Upload resume</span><span className="sm:hidden">Upload</span>
          </Link>
        </header>
        <main className="flex-1 px-4 py-7 sm:px-8 sm:py-9">
          <div className="mx-auto max-w-7xl">{children}</div>
        </main>
      </div>
    </div>
  );
}
