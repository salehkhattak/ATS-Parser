import Link from "next/link";

export function BrandMark() {
  return (
    <span className="inline-flex h-10 w-10 shrink-0 items-center justify-center rounded-full border-2 border-[#29251f] bg-[#e5aa37] text-[#29251f]">
      <svg viewBox="0 0 32 32" className="h-7 w-7" aria-hidden="true">
        <circle cx="13" cy="13" r="7.5" fill="#fff6e4" stroke="currentColor" strokeWidth="2.5" />
        <path d="M18.5 18.5 26 26" stroke="currentColor" strokeWidth="4" strokeLinecap="round" />
        <path d="m9 13 3-3 3 3-3 3z" fill="#c83a24" />
      </svg>
    </span>
  );
}

export function Brand() {
  return (
    <Link href="/" className="inline-flex items-center gap-2.5 text-[#29251f]">
      <BrandMark />
      <span className="retro-display text-[27px] italic">TalentLens</span>
    </Link>
  );
}
