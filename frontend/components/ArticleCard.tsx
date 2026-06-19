"use client";

import { ArrowUpRight, Clock, ExternalLink } from "lucide-react";
import SentimentBadge from "./SentimentBadge";
import ScoreBadge from "./ScoreBadge";
import type { Article } from "@/lib/api";
import Link from "next/link";

const sentimentBorder: Record<string, string> = {
  bullish_tech: "border-l-terminal-green",
  bearish_market: "border-l-terminal-red",
  high_risk: "border-l-terminal-amber",
  neutral: "border-l-border-hover",
};

export default function ArticleCard({
  article,
  index,
  compact = false,
}: {
  article: Article;
  index: number;
  compact?: boolean;
}) {
  const borderColor = sentimentBorder[article.sentiment || "neutral"];

  return (
    <article
      className={`card relative pl-5 pr-5 py-5 border-l-2 ${borderColor} animate-fade-in group`}
      style={{ animationDelay: `${index * 70}ms` }}
    >
      {/* Top row: score, sentiment, source */}
      <div className="flex items-start justify-between gap-3 mb-3">
        <div className="flex items-center gap-2 flex-wrap">
          <ScoreBadge score={article.importance_score} />
          <SentimentBadge sentiment={article.sentiment} />
        </div>
        <span className="font-body text-2xs text-text-dim tracking-wider uppercase flex-shrink-0 mt-1">
          {article.source_name || "Unknown"}
        </span>
      </div>

      {/* Title */}
      <Link href={`/articles/${article.id}`} className="block group/title">
        <h3 className="font-serif text-lg md:text-xl leading-snug text-text-primary mb-3 tracking-tight group-hover/title:text-gold transition-colors duration-300">
          {article.title}
        </h3>
      </Link>

      {/* Short summary - highlighted */}
      {article.ai_summary_short && (
        <p className="text-sm text-gold font-medium mb-3 leading-relaxed font-serif">
          {article.ai_summary_short}
        </p>
      )}

      {/* Full summary */}
      {!compact && article.ai_summary && (
        <p className="text-sm text-text-secondary leading-relaxed mb-3 line-clamp-3 font-body">
          {article.ai_summary}
        </p>
      )}

      {/* Impact analysis */}
      {!compact && article.impact_analysis && (
        <div className="mb-3 p-3 bg-surface-elevated border border-border/50 rounded-sm">
          <span className="font-body text-2xs text-text-dim uppercase tracking-widest block mb-1.5">
            Impact Analysis
          </span>
          <p className="text-sm text-text-secondary leading-relaxed font-body">
            {article.impact_analysis}
          </p>
        </div>
      )}

      {/* Categories */}
      {article.categories && article.categories.length > 0 && (
        <div className="flex flex-wrap gap-1.5 mb-3">
          {article.categories.map((cat) => (
            <span
              key={cat.slug}
              className="category-pill text-text-dim"
            >
              {cat.name}
            </span>
          ))}
        </div>
      )}

      {/* Bottom row: meta info + link */}
      <div className="flex items-center justify-between pt-3 border-t border-border/60">
        <div className="flex items-center gap-4 text-2xs text-text-dim">
          {article.published_at && (
            <span className="flex items-center gap-1 font-body tracking-wider">
              <Clock size={11} />
              {new Date(article.published_at).toLocaleDateString("zh-CN", {
                month: "short",
                day: "numeric",
                hour: "2-digit",
                minute: "2-digit",
              })}
            </span>
          )}
          {article.is_processed && (
            <span className="flex items-center gap-1 font-body tracking-wider">
              <div className="w-1 h-1 bg-terminal-green rounded-full" />
              AI 已分析
            </span>
          )}
        </div>

        <div className="flex items-center gap-3">
          <Link
            href={`/articles/${article.id}`}
            className="flex items-center gap-1 text-2xs font-body tracking-wider text-text-dim hover:text-gold transition-colors"
          >
            详情
            <ArrowUpRight size={11} />
          </Link>
          {article.url && (
            <a
              href={article.url}
              target="_blank"
              rel="noopener noreferrer"
              className="flex items-center gap-1 text-2xs font-body tracking-wider text-text-dim hover:text-gold transition-colors"
            >
              原文
              <ExternalLink size={11} />
            </a>
          )}
        </div>
      </div>
    </article>
  );
}
