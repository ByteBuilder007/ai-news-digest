"use client";

import { useEffect, useState } from "react";
import { Radio, Globe, Rss, Hash } from "lucide-react";
import LoadingState from "@/components/LoadingState";
import type { Source } from "@/lib/api";

const typeIcons: Record<string, typeof Globe> = {
  rss: Rss,
  api: Hash,
  web: Globe,
};

export default function SourcesPage() {
  const [sources, setSources] = useState<Source[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function load() {
      try {
        const res = await fetch("/api/v1/sources");
        if (!res.ok) throw new Error("Failed");
        const data = await res.json();
        setSources(data);
      } catch {
        setSources([]);
      } finally {
        setLoading(false);
      }
    }
    load();
  }, []);

  if (loading) {
    return (
      <div className="max-w-6xl mx-auto px-4 md:px-6 py-8">
        <LoadingState />
      </div>
    );
  }

  const activeSources = sources.filter((s) => s.is_active);
  const totalArticles = sources.reduce((sum, s) => sum + s.article_count, 0);

  return (
    <div className="max-w-4xl mx-auto px-4 md:px-6 py-8">
      {/* Header */}
      <header className="mb-10 animate-fade-in">
        <div className="flex items-center gap-3 mb-5">
          <div className="flex items-center gap-2 px-2.5 py-1 bg-surface border border-border rounded-sm">
            <Radio size={14} className="text-gold" />
            <span className="font-body text-2xs text-gold-dim uppercase tracking-[0.25em]">
              Data Sources
            </span>
          </div>
          <div className="gold-line flex-1" />
        </div>

        <h1 className="font-serif text-4xl md:text-5xl text-text-primary mb-3 tracking-tight">
          新闻来源
        </h1>
        <p className="font-body text-sm text-text-secondary tracking-wide">
          {activeSources.length} 个活跃来源 · {totalArticles} 篇文章已采集
        </p>
      </header>

      {/* Stats */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-10 animate-slide-up">
        <div className="terminal-card p-4">
          <span className="data-label block mb-2">Total Sources</span>
          <span className="data-number text-text-primary">{sources.length}</span>
        </div>
        <div className="terminal-card p-4">
          <span className="data-label block mb-2">Active</span>
          <span className="data-number text-terminal-green">{activeSources.length}</span>
        </div>
        <div className="terminal-card p-4">
          <span className="data-label block mb-2">Articles</span>
          <span className="data-number text-score-A">{totalArticles}</span>
        </div>
        <div className="terminal-card p-4">
          <span className="data-label block mb-2">Coverage</span>
          <span className="data-number text-gold">{sources.length > 0 ? Math.round((activeSources.length / sources.length) * 100) : 0}%</span>
        </div>
      </div>

      {/* Source list */}
      <div className="space-y-3 animate-slide-up" style={{ animationDelay: "100ms" }}>
        {sources.map((source, i) => {
          const Icon = typeIcons[source.type] || Globe;
          return (
            <div
              key={source.id}
              className="card p-4 flex items-center gap-4 animate-fade-in"
              style={{ animationDelay: `${i * 50}ms` }}
            >
              <div className="w-10 h-10 flex items-center justify-center bg-surface-elevated border border-border rounded-sm flex-shrink-0">
                <Icon size={16} className="text-gold-dim" />
              </div>
              <div className="flex-1 min-w-0">
                <div className="flex items-center gap-2 mb-1">
                  <h3 className="font-body text-sm text-text-primary tracking-wide">
                    {source.name}
                  </h3>
                  {source.is_active ? (
                    <span className="w-1.5 h-1.5 bg-terminal-green rounded-full" />
                  ) : (
                    <span className="w-1.5 h-1.5 bg-text-dim rounded-full" />
                  )}
                </div>
                <div className="flex items-center gap-3">
                  <span className="font-body text-2xs text-text-dim uppercase tracking-wider">
                    {source.type}
                  </span>
                  <span className="font-body text-2xs text-text-dim">
                    {source.article_count} articles
                  </span>
                </div>
              </div>
            </div>
          );
        })}
      </div>

      {sources.length === 0 && (
        <div className="min-h-[30vh] flex flex-col items-center justify-center gap-4 animate-fade-in">
          <div className="gold-line-short mb-2" />
          <p className="font-body text-sm text-text-secondary">暂无来源配置</p>
        </div>
      )}
    </div>
  );
}
