"use client";

import { Newspaper, TrendingUp, AlertTriangle, ArrowRight } from "lucide-react";
import ArticleCard from "./ArticleCard";
import type { Article, Digest } from "@/lib/api";
import { renderMarkdown } from "@/lib/markdown";
import Link from "next/link";

export default function DigestView({
  digest,
  articles,
}: {
  digest: Digest;
  articles: Article[];
}) {
  const sArticles = articles.filter((a) => a.importance_score === "S");
  const aArticles = articles.filter((a) => a.importance_score === "A");

  const sentimentCounts = articles.reduce(
    (acc, a) => {
      const s = a.sentiment || "neutral";
      acc[s] = (acc[s] || 0) + 1;
      return acc;
    },
    {} as Record<string, number>
  );

  const categoryCounts = articles.reduce(
    (acc, a) => {
      a.categories.forEach((c) => {
        acc[c.name] = (acc[c.name] || 0) + 1;
      });
      return acc;
    },
    {} as Record<string, number>
  );

  const sentimentLabels: Record<string, { label: string; color: string; dot: string }> = {
    bullish_tech: { label: "利好科技", color: "text-terminal-green", dot: "bg-terminal-green" },
    bearish_market: { label: "利空市场", color: "text-terminal-red", dot: "bg-terminal-red" },
    high_risk: { label: "高风险", color: "text-terminal-amber", dot: "bg-terminal-amber" },
    neutral: { label: "中性", color: "text-text-muted", dot: "bg-text-muted" },
  };

  return (
    <div className="max-w-4xl mx-auto">
      {/* ===== HERO HEADER ===== */}
      <header className="mb-12 animate-fade-in">
        {/* System label */}
        <div className="flex items-center gap-3 mb-5">
          <div className="flex items-center gap-2 px-2.5 py-1 bg-surface border border-border rounded-sm">
            <Newspaper size={14} className="text-gold" />
            <span className="font-body text-2xs text-gold-dim uppercase tracking-[0.25em]">
              Daily Digest
            </span>
          </div>
          <div className="gold-line flex-1" />
        </div>

        {/* Main title */}
        <h1 className="font-serif text-2xl md:text-4xl lg:text-5xl text-text-primary mb-3 tracking-tight leading-tight">
          今日全球重点新闻
        </h1>

        {/* Date */}
        <p className="font-body text-sm text-text-secondary mb-6 tracking-wide">
          {new Date(digest.date).toLocaleDateString("zh-CN", {
            year: "numeric",
            month: "long",
            day: "numeric",
            weekday: "long",
          })}
        </p>

        {/* Gold line */}
        <div className="gold-line mb-8" />

        {/* Stats Grid */}
        <div className="grid grid-cols-2 md:grid-cols-3 gap-3 md:gap-6">
          {digest.s_count > 0 && (
            <div className="terminal-card p-4 animate-slide-up">
              <span className="data-label block mb-2">S Level Priority</span>
              <div className="flex items-baseline gap-2">
                <span className="data-number text-score-S">{digest.s_count}</span>
                <span className="font-body text-2xs text-text-dim">must read</span>
              </div>
            </div>
          )}
          <div className="terminal-card p-4 animate-slide-up" style={{ animationDelay: "100ms" }}>
            <span className="data-label block mb-2">A Level Important</span>
            <div className="flex items-baseline gap-2">
              <span className="data-number text-score-A">{digest.a_count}</span>
              <span className="font-body text-2xs text-text-dim">worth knowing</span>
            </div>
          </div>
          <div className="terminal-card p-4 animate-slide-up" style={{ animationDelay: "200ms" }}>
            <span className="data-label block mb-2">Total Coverage</span>
            <div className="flex items-baseline gap-2">
              <span className="data-number text-text-secondary">{digest.total_count}</span>
              <span className="font-body text-2xs text-text-dim">articles</span>
            </div>
          </div>
        </div>
      </header>

      {/* ===== AI 晨报 ===== */}
      {digest.ai_briefing && (
        <section className="mb-10 animate-slide-up" style={{ animationDelay: "50ms" }}>
          <div className="terminal-card border-gold/30 bg-gold/[0.02] p-6">
            <div className="flex items-center gap-2 mb-4">
              <span className="text-lg">🌅</span>
              <h2 className="font-serif text-lg text-gold tracking-wide">
                AI 晨报
              </h2>
            </div>
            <div
              className="font-body text-text-secondary leading-relaxed text-sm"
              dangerouslySetInnerHTML={{ __html: renderMarkdown(digest.ai_briefing) }}
            />
          </div>
        </section>
      )}

      {/* ===== S LEVEL ===== */}
      {sArticles.length > 0 && (
        <section className="mb-12 animate-slide-up">
          <div className="section-header">
            <AlertTriangle size={14} className="text-score-S flex-shrink-0" />
            <h2 className="font-serif text-xl md:text-2xl text-score-S tracking-wide flex-shrink-0">
              S 级重点
            </h2>
            <span className="font-body text-2xs text-text-dim tracking-wider uppercase flex-shrink-0">
              Must Watch
            </span>
          </div>
          <div className="space-y-4">
            {sArticles.map((article, i) => (
              <ArticleCard key={article.id} article={article} index={i} />
            ))}
          </div>
        </section>
      )}

      {/* ===== A LEVEL ===== */}
      {aArticles.length > 0 && (
        <section className="mb-12 animate-slide-up" style={{ animationDelay: "200ms" }}>
          <div className="section-header">
            <TrendingUp size={14} className="text-score-A flex-shrink-0" />
            <h2 className="font-serif text-xl md:text-2xl text-score-A tracking-wide flex-shrink-0">
              A 级重要
            </h2>
            <span className="font-body text-2xs text-text-dim tracking-wider uppercase flex-shrink-0">
              Worth Knowing
            </span>
          </div>
          <div className="space-y-4">
            {aArticles.map((article, i) => (
              <ArticleCard
                key={article.id}
                article={article}
                index={i + sArticles.length}
              />
            ))}
          </div>
        </section>
      )}

      {/* ===== TREND ANALYSIS ===== */}
      {(Object.keys(categoryCounts).length > 0 || Object.keys(sentimentCounts).length > 0) && (
        <section className="mb-12 animate-slide-up" style={{ animationDelay: "250ms" }}>
          <div className="section-header">
            <TrendingUp size={14} className="text-gold flex-shrink-0" />
            <h2 className="font-serif text-xl md:text-2xl text-gold tracking-wide flex-shrink-0">
              今日趋势
            </h2>
            <span className="font-body text-2xs text-text-dim tracking-wider uppercase flex-shrink-0">
              Trend Analysis
            </span>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 mt-6">
            {/* Sentiment Overview */}
            <div className="terminal-card p-5">
              <span className="data-label block mb-4">市场情绪分布</span>
              <div className="space-y-3">
                {Object.entries(sentimentCounts)
                  .sort((a, b) => b[1] - a[1])
                  .map(([key, count]) => {
                    const config = sentimentLabels[key] || { label: key, color: "text-text-muted", dot: "bg-text-muted" };
                    const total = articles.length;
                    const pct = Math.round((count / total) * 100);
                    return (
                      <div key={key} className="flex items-center gap-3">
                        <span className={`w-2 h-2 rounded-full ${config.dot} flex-shrink-0`} />
                        <span className={`text-sm ${config.color} font-body w-20`}>{config.label}</span>
                        <div className="flex-1 h-1 bg-border rounded-full overflow-hidden">
                          <div className={`h-full rounded-full ${config.dot} opacity-60`} style={{ width: `${pct}%` }} />
                        </div>
                        <span className="text-sm text-text-secondary font-body tabular-nums w-12 text-right">{count}</span>
                      </div>
                    );
                  })}
              </div>
            </div>

            {/* Top Categories */}
            <div className="terminal-card p-5">
              <span className="data-label block mb-4">热门领域</span>
              <div className="space-y-3">
                {Object.entries(categoryCounts)
                  .sort((a, b) => b[1] - a[1])
                  .slice(0, 6)
                  .map(([name, count]) => {
                    const total = articles.length;
                    const pct = Math.round((count / total) * 100);
                    return (
                      <div key={name} className="flex items-center gap-3">
                        <span className="text-sm text-text-secondary font-body w-16 truncate">{name}</span>
                        <div className="flex-1 h-1 bg-border rounded-full overflow-hidden">
                          <div className="h-full rounded-full bg-gold/50" style={{ width: `${pct}%` }} />
                        </div>
                        <span className="text-sm text-text-dim font-body tabular-nums w-10 text-right">{count}</span>
                      </div>
                    );
                  })}
              </div>
            </div>
          </div>

          {/* AI 趋势发现 */}
          {digest.ai_trends && (
            <div className="terminal-card border-gold/20 bg-surface p-5 mt-4">
              <div className="flex items-center gap-2 mb-3">
                <span className="text-base">🔍</span>
                <h3 className="font-serif text-sm text-gold-dim tracking-wide">
                  AI 趋势发现
                </h3>
              </div>
              <div
                className="font-body text-text-secondary leading-relaxed text-sm"
                dangerouslySetInnerHTML={{ __html: renderMarkdown(digest.ai_trends) }}
              />
            </div>
          )}
        </section>
      )}

      {/* ===== RISK ALERTS ===== */}
      {articles.filter((a) => a.sentiment === "high_risk").length > 0 && (
        <section className="mb-12 animate-slide-up" style={{ animationDelay: "300ms" }}>
          <div className="section-header">
            <AlertTriangle size={14} className="text-terminal-amber flex-shrink-0" />
            <h2 className="font-serif text-xl md:text-2xl text-terminal-amber tracking-wide flex-shrink-0">
              风险提示
            </h2>
            <span className="font-body text-2xs text-text-dim tracking-wider uppercase flex-shrink-0">
              Risk Alerts
            </span>
          </div>

          <div className="space-y-3 mt-4">
            {articles
              .filter((a) => a.sentiment === "high_risk")
              .slice(0, 8)
              .map((article, i) => (
                <Link
                  key={article.id}
                  href={`/articles/${article.id}`}
                  className="block terminal-card p-4 border-l-2 border-l-terminal-amber hover:border-l-gold transition-all duration-300 group"
                >
                  <div className="flex items-start gap-3">
                    <span className="w-5 h-5 rounded-full bg-terminal-amber/20 text-terminal-amber text-2xs font-body flex items-center justify-center flex-shrink-0 mt-0.5">
                      {i + 1}
                    </span>
                    <div className="flex-1 min-w-0">
                      <h4 className="font-body text-sm text-text-primary group-hover:text-gold transition-colors mb-2">
                        {article.title}
                      </h4>
                      {article.ai_summary_short && (
                        <p className="font-body text-xs text-text-secondary mb-2 line-clamp-2">
                          {article.ai_summary_short}
                        </p>
                      )}
                      {article.impact_analysis && (
                        <p className="font-body text-2xs text-text-dim mb-2 line-clamp-2">
                          {article.impact_analysis}
                        </p>
                      )}
                      <div className="flex items-center gap-3">
                        {article.categories?.slice(0, 3).map((c) => (
                          <span key={c.slug} className="text-2xs text-text-dim font-body tracking-wider">
                            {c.name}
                          </span>
                        ))}
                        {article.source_name && (
                          <span className="text-2xs text-text-dim font-body">— {article.source_name}</span>
                        )}
                      </div>
                    </div>
                  </div>
                </Link>
              ))}
          </div>
        </section>
      )}

      {/* ===== ALL ARTICLES LINK ===== */}
      <div className="flex justify-center mb-12 animate-fade-in" style={{ animationDelay: "400ms" }}>
        <Link
          href="/articles"
          className="group flex items-center gap-2 px-5 py-2.5 border border-border hover:border-gold-dim transition-all duration-300 rounded-sm"
        >
          <span className="font-body text-xs text-text-secondary group-hover:text-gold transition-colors tracking-wider">
            查看全部文章
          </span>
          <ArrowRight size={14} className="text-text-dim group-hover:text-gold group-hover:translate-x-1 transition-all" />
        </Link>
      </div>

      {/* ===== FOOTER ===== */}
      <footer className="pt-8 border-t border-border animate-fade-in" style={{ animationDelay: "400ms" }}>
        <div className="flex items-center justify-center gap-2">
          <div className="w-1 h-1 bg-text-dim rounded-full" />
          <p className="font-body text-2xs text-text-dim tracking-wider text-center">
            本日报由 AI 自动生成，内容仅供参考，请独立核实重要信息
          </p>
          <div className="w-1 h-1 bg-text-dim rounded-full" />
        </div>
      </footer>
    </div>
  );
}
