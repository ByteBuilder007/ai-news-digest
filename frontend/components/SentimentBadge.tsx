"use client";

const sentimentConfig: Record<
  string,
  { label: string; color: string; bg: string; dot: string }
> = {
  bullish_tech: {
    label: "利好科技",
    color: "text-terminal-green",
    bg: "bg-terminal-green/8",
    dot: "bg-terminal-green",
  },
  bearish_market: {
    label: "利空市场",
    color: "text-terminal-red",
    bg: "bg-terminal-red/8",
    dot: "bg-terminal-red",
  },
  high_risk: {
    label: "高风险",
    color: "text-terminal-amber",
    bg: "bg-terminal-amber/8",
    dot: "bg-terminal-amber",
  },
  neutral: {
    label: "中性",
    color: "text-sentiment-neutral",
    bg: "bg-sentiment-neutral/8",
    dot: "bg-sentiment-neutral",
  },
};

export default function SentimentBadge({ sentiment }: { sentiment: string | null }) {
  const config = sentimentConfig[sentiment || "neutral"];

  return (
    <span
      className={`inline-flex items-center gap-1.5 px-2 py-0.5 text-2xs font-body tracking-wider rounded-sm ${config.color} ${config.bg}`}
    >
      <span className={`w-1 h-1 rounded-full ${config.dot}`} />
      {config.label}
    </span>
  );
}
