"use client";

const scoreConfig: Record<string, {
  label: string;
  color: string;
  bg: string;
  glow: string;
}> = {
  S: {
    label: "S",
    color: "text-score-S",
    bg: "bg-score-S/8",
    glow: "shadow-[0_0_12px_rgba(201,169,110,0.15)]",
  },
  A: {
    label: "A",
    color: "text-score-A",
    bg: "bg-score-A/8",
    glow: "shadow-[0_0_8px_rgba(122,154,184,0.12)]",
  },
  B: {
    label: "B",
    color: "text-score-B",
    bg: "bg-score-B/8",
    glow: "",
  },
  C: {
    label: "C",
    color: "text-score-C",
    bg: "bg-score-C/5",
    glow: "",
  },
};

export default function ScoreBadge({ score }: { score: string | null }) {
  const config = scoreConfig[score || "C"];

  return (
    <span
      className={`inline-flex items-center justify-center w-6 h-6 text-xs font-bold font-body border rounded-sm ${config.color} ${config.bg} border-current/30 ${config.glow}`}
    >
      {config.label}
    </span>
  );
}
