"use client";

import { useEffect, useState } from "react";
import DigestView from "@/components/DigestView";
import LoadingState from "@/components/LoadingState";
import type { Article, Digest } from "@/lib/api";

export default function HomePage() {
  const [digest, setDigest] = useState<Digest | null>(null);
  const [articles, setArticles] = useState<Article[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    async function load() {
      try {
        const [digestRes, sRes, aRes] = await Promise.all([
          fetch("/api/v1/digests/today"),
          fetch("/api/v1/articles?importance=S&limit=50&sort_by=created_at"),
          fetch("/api/v1/articles?importance=A&limit=100&sort_by=created_at"),
        ]);

        let digestData: Digest | null = null;
        if (digestRes.status === 404) {
          // no digest
        } else if (!digestRes.ok) {
          throw new Error("Failed to fetch digest");
        } else {
          digestData = await digestRes.json();
          setDigest(digestData);
        }

        const sArticles = sRes.ok ? await sRes.json() : [];
        const aArticles = aRes.ok ? await aRes.json() : [];
        // 只保留与日报同一天抓取的文章
        const digestDate = digestData?.date;
        const isSameDay = (a: Article) => {
          if (!digestDate) return true;
          const created = a.created_at ? new Date(a.created_at) : null;
          const target = new Date(digestDate);
          return created && created.toDateString() === target.toDateString();
        };
        setArticles(
          [...sArticles, ...aArticles].filter(isSameDay)
        );
      } catch {
        setError("无法连接到后端服务");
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

  if (error) {
    return (
      <div className="max-w-6xl mx-auto px-4 md:px-6 py-12">
        <div className="min-h-[50vh] flex flex-col items-center justify-center gap-6">
          <div className="gold-line-short mb-2" />
          <h1 className="font-display text-3xl text-text-primary tracking-tight">
            连接异常
          </h1>
          <p className="font-body text-sm text-text-secondary text-center max-w-md">
            {error}
          </p>
          <div className="flex items-center gap-2 mt-4">
            <div className="w-1.5 h-1.5 bg-terminal-red rounded-full animate-glow-pulse" />
            <span className="font-body text-2xs text-terminal-red tracking-wider uppercase">
              Connection Failed
            </span>
          </div>
        </div>
      </div>
    );
  }

  if (!digest) {
    return (
      <div className="max-w-6xl mx-auto px-4 md:px-6 py-12">
        <div className="min-h-[50vh] flex flex-col items-center justify-center gap-6">
          <div className="gold-line-short mb-2" />
          <h1 className="font-display text-3xl text-text-primary tracking-tight">
            今日日报尚未生成
          </h1>
          <p className="font-body text-sm text-text-secondary text-center max-w-md">
            系统正在抓取和分析最新新闻，日报将在数据处理后自动生成。
          </p>
          <div className="flex items-center gap-2 mt-4">
            <div className="w-1.5 h-1.5 bg-terminal-amber rounded-full animate-glow-pulse" />
            <span className="font-body text-2xs text-text-dim tracking-wider uppercase">
              Waiting for data ingestion
            </span>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-6xl mx-auto px-4 md:px-6 py-8">
      <DigestView digest={digest} articles={articles} />
    </div>
  );
}
