import type {
  ApplicationItem,
  JobCardItem,
  JobSourceItem,
  ResumeDetail,
  ResumeListItem,
  TokenResponse,
  UserMe,
} from "@/types/api";

const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_URL?.replace(/\/$/, "") || "http://localhost:8000/api/v1";

const TOKEN_STORAGE_KEY = "talentlens_access_token";

export function getStoredToken(): string | null {
  if (typeof window === "undefined") return null;
  return window.localStorage.getItem(TOKEN_STORAGE_KEY);
}

export function setStoredToken(token: string | null): void {
  if (typeof window === "undefined") return;
  if (token) {
    window.localStorage.setItem(TOKEN_STORAGE_KEY, token);
  } else {
    window.localStorage.removeItem(TOKEN_STORAGE_KEY);
  }
}

export class ApiError extends Error {
  status: number;
  constructor(message: string, status: number) {
    super(message);
    this.name = "ApiError";
    this.status = status;
  }
}

async function request<T>(
  path: string,
  options: RequestInit = {},
  isFormData = false
): Promise<T> {
  const token = getStoredToken();
  const headers = new Headers(options.headers || {});
  if (!isFormData && !headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }
  if (token) {
    headers.set("Authorization", `Bearer ${token}`);
  }

  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...options,
    headers,
  });

  if (response.status === 204) {
    return undefined as T;
  }

  const contentType = response.headers.get("content-type") || "";
  const payload = contentType.includes("application/json")
    ? await response.json()
    : await response.text();

  if (!response.ok) {
    let message = "Request failed.";
    if (typeof payload === "object" && payload !== null && "detail" in payload) {
      const detail = (payload as { detail: unknown }).detail;
      if (typeof detail === "string") {
        message = detail;
      } else if (Array.isArray(detail) && detail.length > 0) {
        message = detail.map((d) => d?.msg || JSON.stringify(d)).join("; ");
      }
    }
    throw new ApiError(message, response.status);
  }

  return payload as T;
}

export const api = {
  auth: {
    register: (data: { email: string; password: string; full_name: string }) =>
      request<TokenResponse>("/auth/register", {
        method: "POST",
        body: JSON.stringify(data),
      }),
    login: (data: { email: string; password: string }) =>
      request<TokenResponse>("/auth/login", {
        method: "POST",
        body: JSON.stringify(data),
      }),
    me: () => request<UserMe>("/auth/me"),
  },

  profile: {
    update: (data: Record<string, unknown>) =>
      request<UserMe>("/profile", {
        method: "PATCH",
        body: JSON.stringify(data),
      }),
  },

  resumes: {
    list: () => request<ResumeListItem[]>("/resumes"),
    get: (id: string) => request<ResumeDetail>(`/resumes/${id}`),
    upload: (formData: FormData) =>
      request<ResumeDetail>(
        "/resumes/upload",
        {
          method: "POST",
          body: formData,
        },
        true
      ),
    reanalyze: (id: string) =>
      request<ResumeDetail>(`/resumes/${id}/analyze`, { method: "POST" }),
    update: (id: string, data: { title?: string; is_primary?: boolean }) =>
      request<ResumeDetail>(`/resumes/${id}`, {
        method: "PATCH",
        body: JSON.stringify(data),
      }),
    delete: (id: string) =>
      request<void>(`/resumes/${id}`, { method: "DELETE" }),
  },

  jobs: {
    sources: () => request<JobSourceItem[]>("/jobs/sources"),
    list: (params?: URLSearchParams) =>
      request<{ total: number; page: number; page_size: number; items: JobCardItem[] }>(
        `/jobs${params?.toString() ? `?${params.toString()}` : ""}`
      ),
  },

  applications: {
    list: () => request<ApplicationItem[]>("/applications"),
    create: (data: Record<string, unknown>) =>
      request<ApplicationItem>("/applications", {
        method: "POST",
        body: JSON.stringify(data),
      }),
    update: (id: string, data: Record<string, unknown>) =>
      request<ApplicationItem>(`/applications/${id}`, {
        method: "PATCH",
        body: JSON.stringify(data),
      }),
    delete: (id: string) =>
      request<void>(`/applications/${id}`, { method: "DELETE" }),
  },
};
