"use client";

import React from "react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import type { ATSCategoryScore } from "@/types/api";
import { scoreBadgeTone } from "@/lib/utils";

function barFillForScore(score: number): string {
  if (score >= 80) return "#10B981"; // emerald-500
  if (score >= 60) return "#F59E0B"; // amber-500
  return "#F43F5E"; // rose-500
}

export function OverallScoreGauge({ score }: { score: number }) {
  const clamped = Math.max(0, Math.min(100, score));
  const radius = 56;
  const circumference = 2 * Math.PI * radius;
  const offset = circumference - (clamped / 100) * circumference;
  const tone = scoreBadgeTone(clamped);
  const strokeColor = barFillForScore(clamped);

  return (
    <div className="flex flex-col items-center justify-center">
      <div className="relative flex h-36 w-36 items-center justify-center">
        <svg className="h-36 w-36 -rotate-90 transform" viewBox="0 0 140 140">
          <circle
            cx="70"
            cy="70"
            r={radius}
            fill="transparent"
            stroke="#1E293B"
            strokeWidth="10"
          />
          <circle
            cx="70"
            cy="70"
            r={radius}
            fill="transparent"
            stroke={strokeColor}
            strokeWidth="10"
            strokeLinecap="round"
            strokeDasharray={circumference}
            strokeDashoffset={offset}
            className="transition-all duration-700 ease-out"
          />
        </svg>
        <div className="absolute inset-0 flex flex-col items-center justify-center">
          <span className="font-mono text-3xl font-bold tracking-tight text-slate-50">
            {clamped.toFixed(0)}
          </span>
          <span className="text-[11px] font-medium text-slate-400">/ 100</span>
        </div>
      </div>
      <span
        className={`mt-2 inline-flex items-center rounded-md border px-2.5 py-0.5 text-xs font-medium ${tone.bg} ${tone.text} ${tone.border}`}
      >
        {tone.label}
      </span>
    </div>
  );
}

export function CategoryBarChart({
  categories,
}: {
  categories: ATSCategoryScore[];
}) {
  const chartData = categories.map((c) => ({
    name: c.label.replace(" Completeness", "").replace("Information ", ""),
    fullLabel: c.label,
    score: Number(c.score.toFixed(1)),
  }));

  return (
    <div className="h-72 w-full">
      <ResponsiveContainer width="100%" height="100%">
        <BarChart
          data={chartData}
          layout="vertical"
          margin={{ top: 4, right: 20, left: 10, bottom: 4 }}
        >
          <CartesianGrid
            strokeDasharray="3 3"
            stroke="#1E293B"
            horizontal={false}
          />
          <XAxis
            type="number"
            domain={[0, 100]}
            tick={{ fill: "#94A3B8", fontSize: 11 }}
            axisLine={{ stroke: "#1E293B" }}
            tickLine={false}
          />
          <YAxis
            dataKey="name"
            type="category"
            width={155}
            tick={{ fill: "#CBD5E1", fontSize: 11 }}
            axisLine={false}
            tickLine={false}
          />
          <Tooltip
            cursor={{ fill: "rgba(56, 189, 248, 0.06)" }}
            contentStyle={{
              backgroundColor: "#0C1322",
              borderColor: "#1E293B",
              borderRadius: "0.5rem",
              fontSize: "12px",
              color: "#F8FAFC",
            }}
            formatter={(value: number) => [`${value} / 100`, "Category Score"]}
          />
          <Bar dataKey="score" radius={[0, 5, 5, 0]} barSize={16}>
            {chartData.map((entry, idx) => (
              <Cell key={`cell-${idx}`} fill={barFillForScore(entry.score)} />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
