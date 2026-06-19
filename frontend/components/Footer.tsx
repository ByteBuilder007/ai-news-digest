"use client";

export default function Footer() {
  return (
    <footer className="border-t border-border mt-20">
      <div className="max-w-6xl mx-auto px-4 md:px-6 py-8">
        <div className="flex flex-col md:flex-row items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <div className="gold-line-short" />
            <span className="font-body text-2xs text-text-dim tracking-wider">
              AI GENERATED CONTENT — VERIFY INDEPENDENTLY
            </span>
          </div>
          <div className="flex items-center gap-4">
            <span className="font-body text-2xs text-text-dim tracking-wider">
              News Digest v2.1
            </span>
            <div className="flex items-center gap-1.5">
              <div className="w-1 h-1 bg-terminal-green rounded-full animate-glow-pulse" />
              <span className="font-body text-2xs text-terminal-green tracking-wider">
                OPERATIONAL
              </span>
            </div>
          </div>
        </div>
      </div>
    </footer>
  );
}
