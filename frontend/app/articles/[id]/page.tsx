import { notFound } from "next/navigation";
import { ArrowLeft, ExternalLink, Clock, Shield } from "lucide-react";
import Link from "next/link";
import ScoreBadge from "@/components/ScoreBadge";
import SentimentBadge from "@/components/SentimentBadge";
import type { Article } from "@/lib/api";

async function getArticle(id: string): Promise<Article | null> {
  try {
    const baseUrl = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
    const res = await fetch(`${baseUrl}/api/v1/articles/${id}`, {
      cache: "no-store",
    });
    if (!res.ok) return null;
    return res.json();
  } catch {
    return null;
  }
}

export default async function ArticleDetailPage({
  params,
}: {
  params: { id: string };
}) {
  const article = await getArticle(params.id);
  if (!article) notFound();

  return (
    <div className="max-w-4xl mx-auto px-4 md:px-6 py-8">
      {/* Back link */}
      <div className="mb-8 animate-fade-in">
        <Link
          href="/articles"
          className="inline-flex items-center gap-2 text-2xs font-body tracking-wider text-text-dim hover:text-gold transition-colors"
        >
          <ArrowLeft size={12} />
          返回文章列表
        </Link>
      </div>

      {/* Article header */}
      <header className="mb-8 animate-slide-up">
        <div className="flex items-center gap-2 mb-4">
          <ScoreBadge score={article.importance_score} />
          <SentimentBadge sentiment={article.sentiment} />
        </div>

        <h1 className="font-serif text-2xl md:text-3xl lg:text-4xl text-text-primary mb-4 tracking-tight leading-snug">
          {article.title}
        </h1>

        <div className="flex flex-wrap items-center gap-4 text-2xs font-body text-text-dim tracking-wider">
          {article.source_name && (
            <span className="flex items-center gap-1.5">
              <Shield size={11} />
              {article.source_name}
            </span>
          )}
          {article.published_at && (
            <span className="flex items-center gap-1.5">
              <Clock size={11} />
              {new Date(article.published_at).toLocaleDateString("zh-CN", {
                year: "numeric",
                month: "long",
                day: "numeric",
                hour: "2-digit",
                minute: "2-digit",
              })}
            </span>
          )}
        </div>
      </header>

      {/* Gold divider */}
      <div className="gold-line mb-8 animate-fade-in" />

      {/* Content sections */}
      <div className="space-y-6 animate-slide-up" style={{ animationDelay: "150ms" }}>
        {/* AI Summary Short */}
        {article.ai_summary_short && (
          <div className="terminal-card p-5 border-l-2 border-l-gold">
            <span className="data-label block mb-3">Executive Summary</span>
            <p className="text-base text-gold font-serif leading-relaxed">
              {article.ai_summary_short}
            </p>
          </div>
        )}

        {/* AI Summary */}
        {article.ai_summary && (
          <div className="terminal-card p-5">
            <span className="data-label block mb-3">Detailed Analysis</span>
            <p className="text-sm text-text-secondary leading-relaxed font-body">
              {article.ai_summary}
            </p>
          </div>
        )}

        {/* Impact Analysis */}
        {article.impact_analysis && (
          <div className="terminal-card p-5">
            <span className="data-label block mb-3">Impact Assessment</span>
            <p className="text-sm text-text-secondary leading-relaxed font-body">
              {article.impact_analysis}
            </p>
          </div>
        )}

        {/* Original Content */}
        {article.content && (
          <div className="terminal-card p-5">
            <span className="data-label block mb-3">Original Content</span>
            <div className="prose prose-invert prose-sm max-w-none font-body">
              <p className="text-text-secondary leading-relaxed whitespace-pre-line">
                {article.content}
              </p>
            </div>
          </div>
        )}

        {/* Categories */}
        {article.categories && article.categories.length > 0 && (
          <div className="flex flex-wrap gap-2">
            {article.categories.map((cat) => (
              <span key={cat.slug} className="category-pill text-text-dim">
                {cat.name}
              </span>
            ))}
          </div>
        )}

        {/* Source link */}
        {article.url && (
          <div className="pt-4">
            <a
              href={article.url}
              target="_blank"
              rel="noopener noreferrer"
              className="inline-flex items-center gap-2 px-4 py-2 border border-border hover:border-gold-dim transition-all duration-300 rounded-sm group"
            >
              <span className="font-body text-xs text-text-secondary group-hover:text-gold transition-colors tracking-wider">
                阅读原文
              </span>
              <ExternalLink size={12} className="text-text-dim group-hover:text-gold transition-colors" />
            </a>
          </div>
        )}
      </div>

      {/* Footer metadata */}
      <div className="mt-12 pt-6 border-t border-border/50 flex items-center justify-between animate-fade-in">
        <span className="font-body text-2xs text-text-dim tracking-wider">
          ID: {article.id.slice(0, 8)}
        </span>
        <span className="font-body text-2xs text-text-dim tracking-wider">
          {article.is_processed ? (
            <span className="flex items-center gap-1.5">
              <span className="w-1 h-1 bg-terminal-green rounded-full" />
              AI 已分析
            </span>
          ) : (
            <span className="flex items-center gap-1.5">
              <span className="w-1 h-1 bg-terminal-amber rounded-full animate-pulse" />
              待处理
            </span>
          )}
        </span>
      </div>
    </div>
  );
}
