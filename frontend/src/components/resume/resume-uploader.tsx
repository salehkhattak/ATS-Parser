"use client";

import React, { useRef, useState } from "react";
import {
  AlertCircle,
  CheckCircle2,
  FileUp,
  Loader2,
  UploadCloud,
} from "lucide-react";
import { api } from "@/lib/api";
import type { ResumeDetail } from "@/types/api";
import { formatBytes } from "@/lib/utils";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";

interface ResumeUploaderProps {
  onUploaded: (resume: ResumeDetail) => void;
  existingResumeId?: string;
}

const MAX_BYTES = 10 * 1024 * 1024;

export function ResumeUploader({
  onUploaded,
  existingResumeId,
}: ResumeUploaderProps) {
  const inputRef = useRef<HTMLInputElement | null>(null);
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [title, setTitle] = useState("");
  const [isPrimary, setIsPrimary] = useState(true);
  const [dragActive, setDragActive] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [stageText, setStageText] = useState("");
  const [error, setError] = useState<string | null>(null);

  const validateAndSelect = (file: File | undefined | null) => {
    setError(null);
    if (!file) return;
    const lower = file.name.toLowerCase();
    if (!lower.endsWith(".pdf") && !lower.endsWith(".docx")) {
      setError("Unsupported file format. Upload a PDF (.pdf) or Word (.docx) resume.");
      return;
    }
    if (file.size > MAX_BYTES) {
      setError("File exceeds the 10 MB upload limit.");
      return;
    }
    setSelectedFile(file);
    if (!title && !existingResumeId) {
      setTitle(file.name.replace(/\.(pdf|docx)$/i, "").replace(/[_-]+/g, " "));
    }
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setDragActive(false);
    const file = e.dataTransfer.files?.[0];
    validateAndSelect(file);
  };

  const handleUpload = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedFile) return;

    setUploading(true);
    setError(null);
    setStageText("Validating document & extracting structure...");

    const stageTimer = setTimeout(() => {
      setStageText("Extracting structured profile & scoring 9 ATS categories...");
    }, 850);

    try {
      const formData = new FormData();
      formData.append("file", selectedFile);
      if (title.trim()) formData.append("title", title.trim());
      formData.append("is_primary", String(isPrimary));
      if (existingResumeId) formData.append("resume_id", existingResumeId);

      const created = await api.resumes.upload(formData);
      setSelectedFile(null);
      setTitle("");
      onUploaded(created);
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Failed to analyze uploaded resume."
      );
    } finally {
      clearTimeout(stageTimer);
      setUploading(false);
      setStageText("");
    }
  };

  return (
    <form onSubmit={handleUpload} className="space-y-4">
      <div
        onDragOver={(e) => {
          e.preventDefault();
          setDragActive(true);
        }}
        onDragLeave={() => setDragActive(false)}
        onDrop={handleDrop}
        onClick={() => inputRef.current?.click()}
        className={`cursor-pointer rounded-xl border-2 border-dashed p-7 text-center transition-colors ${
          dragActive
            ? "border-sky-400 bg-sky-500/10"
            : "border-slate-800 bg-navy-950/60 hover:border-slate-700 hover:bg-navy-950"
        }`}
      >
        <input
          ref={inputRef}
          type="file"
          accept=".pdf,.docx,application/pdf,application/vnd.openxmlformats-officedocument.wordprocessingml.document"
          className="hidden"
          onChange={(e) => validateAndSelect(e.target.files?.[0])}
        />

        {selectedFile ? (
          <div className="flex flex-col items-center gap-2">
            <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-emerald-500/15 text-emerald-400">
              <CheckCircle2 className="h-5 w-5" />
            </div>
            <div className="text-sm font-medium text-slate-100">
              {selectedFile.name}
            </div>
            <div className="font-mono text-xs text-slate-400">
              {formatBytes(selectedFile.size)} • Click to replace file
            </div>
          </div>
        ) : (
          <div className="flex flex-col items-center gap-2">
            <div className="flex h-10 w-10 items-center justify-center rounded-lg border border-slate-800 bg-navy-900 text-sky-400">
              <UploadCloud className="h-5 w-5" />
            </div>
            <div className="text-sm font-medium text-slate-200">
              Drop your PDF or DOCX resume here, or click to browse
            </div>
            <div className="text-xs text-slate-500">
              Supports .pdf and .docx up to 10 MB • Validated against macros & malformed layouts
            </div>
          </div>
        )}
      </div>

      {selectedFile && (
        <div className="grid gap-3 sm:grid-cols-2 sm:items-end">
          {!existingResumeId && (
            <div className="space-y-1.5">
              <label className="text-xs font-medium text-slate-300">
                Resume Label
              </label>
              <Input
                value={title}
                onChange={(e) => setTitle(e.target.value)}
                placeholder="e.g., Backend & Platform Engineer Resume"
              />
            </div>
          )}

          <div className="flex items-center justify-between gap-3 sm:justify-end">
            {!existingResumeId && (
              <label className="inline-flex items-center gap-2 text-xs text-slate-300 cursor-pointer">
                <input
                  type="checkbox"
                  checked={isPrimary}
                  onChange={(e) => setIsPrimary(e.target.checked)}
                  className="h-4 w-4 rounded border-slate-700 bg-navy-950 text-sky-500"
                />
                Set as primary resume
              </label>
            )}
            <Button type="submit" disabled={uploading}>
              {uploading ? (
                <>
                  <Loader2 className="h-4 w-4 animate-spin" />
                  Analyzing...
                </>
              ) : (
                <>
                  <FileUp className="h-4 w-4" />
                  {existingResumeId ? "Upload New Version" : "Upload & Analyze"}
                </>
              )}
            </Button>
          </div>
        </div>
      )}

      {uploading && stageText && (
        <div className="flex items-center gap-2.5 rounded-lg border border-sky-500/25 bg-sky-500/10 px-3.5 py-2.5 text-xs text-sky-300">
          <Loader2 className="h-3.5 w-3.5 animate-spin shrink-0" />
          <span>{stageText}</span>
        </div>
      )}

      {error && (
        <div className="flex items-start gap-2.5 rounded-lg border border-rose-500/30 bg-rose-500/10 px-3.5 py-2.5 text-xs text-rose-300">
          <AlertCircle className="h-4 w-4 shrink-0 mt-0.5" />
          <span>{error}</span>
        </div>
      )}
    </form>
  );
}
