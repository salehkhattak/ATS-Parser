import Link from "next/link";
import { ArrowRight, ClipboardList, FileSearch, Layers3, Sparkles, Target } from "lucide-react";
import { Brand } from "@/components/layout/brand";
import { ResumeIllustration } from "@/components/layout/resume-illustration";

const FEATURES = [
  { icon: FileSearch, title: "Resume analysis", text: "Review a nine-category readiness report and see where your document can improve.", color: "#f3bf55" },
  { icon: Layers3, title: "Resume library", text: "Keep your uploaded resumes and structured profiles together in one workspace.", color: "#a9cdb6" },
  { icon: ClipboardList, title: "Application tracker", text: "Follow opportunities from interested through interview and offer.", color: "#efaa8e" },
];

export default function LandingPage() {
  return (
    <div className="min-h-screen bg-navy-950 text-slate-100">
      <header className="border-b-2 border-[#29251f] bg-[#fff6e4]">
        <div className="mx-auto flex min-h-[76px] max-w-7xl items-center justify-between gap-4 px-5 sm:px-8">
          <Brand />
          <nav className="flex items-center gap-3 sm:gap-6" aria-label="Main navigation">
            <a href="#features" className="hidden font-bold sm:inline">Explore features</a>
            <Link href="/login" className="font-bold">Sign in</Link>
            <Link href="/register" className="retro-sticker inline-flex items-center gap-2 rounded-full bg-[#c83a24] px-4 py-2.5 text-sm font-bold text-[#fff6e4] transition-transform hover:-translate-y-0.5">
              Get started <ArrowRight size={16} />
            </Link>
          </nav>
        </div>
      </header>
      <main>
        <section className="mx-auto grid max-w-7xl items-center gap-10 px-5 py-12 sm:px-8 md:grid-cols-[1.05fr_0.95fr] md:py-20 lg:gap-16 lg:py-24">
          <div>
            <div className="retro-sticker mb-6 inline-flex -rotate-2 items-center gap-2 rounded-full bg-[#e5aa37] px-4 py-1.5 font-mono text-xs font-bold uppercase tracking-wider">
              <Sparkles size={15} /> Career workspace
            </div>
            <h1 className="retro-display text-[clamp(3.5rem,7.5vw,7rem)]">
              Your resume,<br />
              <span className="italic text-[#c83a24]">in focus.</span>
            </h1>
            <p className="mt-6 max-w-xl text-lg leading-relaxed text-slate-300">
              Understand your resume’s ATS readiness, explore clear feedback, and keep your job applications organized in TalentLens.
            </p>
            <div className="mt-8 flex flex-wrap items-center gap-4">
              <Link href="/register" className="retro-sticker inline-flex items-center gap-3 rounded-full bg-[#c83a24] px-6 py-3.5 font-bold text-[#fff6e4] transition-transform hover:-translate-y-0.5">
                Analyze your resume <ArrowRight size={19} />
              </Link>
              <Link href="/login" className="inline-flex items-center gap-2 rounded-full border-2 border-[#29251f] px-5 py-3 font-bold hover:bg-[#eddcbd]">
                Sign in
              </Link>
            </div>
            <p className="mt-6 font-mono text-xs font-bold uppercase tracking-wider text-slate-400">PDF + DOCX · Nine scoring categories</p>
          </div>
          <ResumeIllustration />
        </section>
        <div className="retro-marquee py-3" aria-label="Resume analysis, clear feedback, application tracking">
          <div className="retro-marquee-track" aria-hidden="true">
            {[0, 1].map((copy) => (
              <div key={copy} className="flex shrink-0 items-center gap-6 pr-6 font-mono text-sm font-bold uppercase tracking-[.16em]">
                {Array.from({ length: 3 }, (_, i) => (
                  <span key={i} className="flex items-center gap-6">Resume analysis <span>✳</span> Clear feedback <span>✳</span> Application tracking <span>✳</span></span>
                ))}
              </div>
            ))}
          </div>
        </div>
        <section id="features" className="mx-auto max-w-7xl px-5 py-16 sm:px-8">
          <div className="mb-8 flex flex-wrap items-end justify-between gap-4">
            <div>
              <p className="font-mono text-xs font-bold uppercase tracking-widest text-[#a52d1d]">The toolkit</p>
              <h2 className="retro-display mt-2 text-4xl sm:text-5xl">Explore TalentLens</h2>
            </div>
            <p className="max-w-sm text-sm leading-relaxed text-slate-400">A practical workspace for reviewing documents and managing your search.</p>
          </div>
          <div className="grid gap-5 md:grid-cols-3">
            {FEATURES.map(({ icon: Icon, title, text, color }, index) => (
              <article key={title} className="retro-sticker rounded-[22px] p-6" style={{ backgroundColor: color }}>
                <div className="mb-7 flex items-center justify-between">
                  <span className="flex h-12 w-12 items-center justify-center rounded-full border-2 border-[#29251f] bg-[#fff6e4]"><Icon size={24} /></span>
                  <span className="font-mono text-xs font-bold">0{index + 1}</span>
                </div>
                <h3 className="retro-display text-3xl">{title}</h3>
                <p className="mt-3 text-sm font-medium leading-relaxed">{text}</p>
              </article>
            ))}
          </div>
          <div className="mt-12 flex items-center gap-3 rounded-2xl border-2 border-[#29251f] bg-[#fff6e4] p-5">
            <Target className="shrink-0 text-[#a52d1d]" size={23} />
            <p className="text-sm leading-relaxed">Readiness scores are TalentLens estimates. They do not represent an employer’s internal ATS ranking.</p>
          </div>
        </section>
      </main>
      <footer className="border-t-2 border-[#29251f]">
        <div className="retro-checker h-3" />
        <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-3 px-5 py-6 sm:px-8">
          <Brand />
          <span className="font-mono text-xs font-bold uppercase tracking-wider">Career workspace</span>
        </div>
      </footer>
    </div>
  );
}
