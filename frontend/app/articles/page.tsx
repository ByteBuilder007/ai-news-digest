"use client";

import { useEffect, useState } from "react";
import { FileText, Filter, ArrowUpDown } from "lucide-react";
import ArticleCard from "@/components/ArticleCard";
import LoadingState from "@/components/LoadingState";
import type { Article } from "@/lib/api";

const importanceFilters = [
  { value: "", label: "全部" },
  { value: "S", label: "S 级" },
  { value: "A", label: "A 级" },
  { value: "B", label: "B 级" },
];

export default function ArticlesPage() {
  const [articles, setArticles] = useState<Article[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [filter, setFilter] = useState("");
  const [sortBy, setSortBy] = useState<"date" | "score">("date");

  useEffect(() => {
    async function loadArticles() {
      try {
        setLoading(true);
        const params = new URLSearchParams();
        params.set("limit", "50");
        if (filter) params.set("importance", filter);

        const res = await fetch(`/api/v1/articles?${params.toString()}`);
        if (!res.ok) throw new Error("Failed to fetch");
        const data = await res.json();
        setArticles(data);
      } catch {
        setError("无法加载文章列表");
      } finally {
        setLoading(false);
      }
    }
    loadArticles();
  }, [filter]);

  const sortedArticles = [...articles].sort((a, b) => {
    if (sortBy === "date") {
      return new Date(b.published_at || 0).getTime() - new Date(a.published_at || 0).getTime();
    }
    const scoreOrder = { S: 3, A: 2, B: 1, C: 0 };
    return (scoreOrder[b.importance_score as keyof typeof scoreOrder] || 0) -
           (scoreOrder[a.importance_score as keyof typeof scoreOrder] || 0);
  });

  if (loading) return <div className="max-w-6xl mx-auto px-4 md:px-6 py-8"><LoadingState /></div>;

  if (error) {
    return (
      <div className="max-w-6xl mx-auto px-4 md:px-6 py-12">
        <div className="min-h-[50vh] flex flex-col items-center justify-center gap-4">
          <div className="gold-line-short mb-2" />
          <h1 className="font-serif text-2xl text-text-primary">加载失败</h1>
          <p className="font-body text-sm text-text-secondary">{error}</p>
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-4xl mx-auto px-4 md:px-6 py-8">
      {/* Header */}
      <header className="mb-10 animate-fade-in">
        <div className="flex items-center gap-3 mb-5">
          <div className="flex items-center gap-2 px-2.5 py-1 bg-surface border border-border rounded-sm">
            <FileText size={14} className="text-gold" />
            <span className="font-body text-2xs text-gold-dim uppercase tracking-[0.25em]">
              Article Archive
            </span>
          </div>
          <div className="gold-line flex-1" />
        </div>

        <h1 className="font-serif text-4xl md:text-5xl text-text-primary mb-3 tracking-tight">
          文章列表
        </h1>
        <p className="font-body text-sm text-text-secondary tracking-wide">
          共 {articles.length} 篇文章
        </p>
      </header>

      {/* Filters */}
      <div className="flex flex-wrap items-center justify-between gap-4 mb-8 animate-slide-up">
        <div className="flex items-center gap-2">
          <Filter size={12} className="text-gold-dim" />
          <span className="font-body text-2xs text-text-dim uppercase tracking-widest mr-2">Filter</span>
          {importanceFilters.map((f) => (
            <button
              key={f.value}
              onClick={() => setFilter(f.value)}
              className={`category-pill ${filter === f.value ? "active" : ""}`}
            >
              {f.label}
            </button>
          ))}
        </div>

        <button
          onClick={() => setSortBy(sortBy === "date" ? "score" : "date")}
          className="flex items-center gap-1.5 px-3 py-1.5 border border-border hover:border-gold-dim transition-all rounded-sm text-2xs font-body tracking-wider text-text-dim hover:text-gold"
        >
          <ArrowUpDown size={11} />
          {sortBy === "date" ? "按时间" : "按评分"}
        </button>
      </div>

      {/* Articles */}
      <div className="space-y-4">
        {sortedArticles.map((article, i) => (
          <ArticleCard key={article.id} article={article} index={i} />
        ))}
      </div>

      {sortedArticles.length === 0 && (
        <div className="min-h-[30vh] flex flex-col items-center justify-center gap-4 animate-fade-in">
          <div className="gold-line-short mb-2" />
          <p className="font-body text-sm text-text-secondary">暂无文章</p>
        </div>
      )}
    </div>
  );
}
