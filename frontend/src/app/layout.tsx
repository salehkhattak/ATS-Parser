import type { Metadata } from "next";
import { AuthProvider } from "@/lib/auth-context";
import "./globals.css";

export const metadata: Metadata = {
  title: "TalentLens — AI-Powered ATS Resume Analyzer & Job Intelligence",
  description:
    "Analyze ATS resume readiness, discover verified opportunities across authorized job sources, inspect transparent job compatibility scores, and track applications.",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" className="dark">
      <body className="min-h-screen bg-navy-950 font-sans text-slate-100">
        <AuthProvider>{children}</AuthProvider>
      </body>
    </html>
  );
}
