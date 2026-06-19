"use client";

import { useEffect, useState, useCallback } from "react";
import { Settings, Radio, Globe, Rss, Hash, Shield, Key, Eye, EyeOff, Check, X, Activity, RefreshCw } from "lucide-react";
import type { Source } from "@/lib/api";
import { getApiKey, setApiKey, clearApiKey, authHeaders } from "@/lib/auth";

const typeIcons: Record<string, typeof Globe> = {
  rss: Rss,
  api: Hash,
  web: Globe,
};

const typeLabels: Record<string, string> = {
  rss: "RSS",
  api: "API",
  web: "Web",
};

export default function SettingsPage() {
  const [sources, setSources] = useState<Source[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [saving, setSaving] = useState<string | null>(null);
  const [toast, setToast] = useState("");
  const [apiKey, setApiKeyState] = useState("");
  const [showKey, setShowKey] = useState(false);
  const [keyStatus, setKeyStatus] = useState<"idle" | "testing" | "valid" | "invalid">("idle");
  const [keySaved, setKeySaved] = useState(false);

  useEffect(() => {
    const saved = getApiKey();
    if (saved) {
      setApiKeyState(saved);
      setKeySaved(true);
    }
  }, []);

  const loadSources = useCallback(async () => {
    try {
      const res = await fetch("/api/v1/sources");
      if (!res.ok) throw new Error("Failed");
      const data = await res.json();
      setSources(data);
    } catch {
      setError("无法加载来源配置");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadSources();
  }, [loadSources]);

  const toggleSource = async (sourceId: string, active: boolean) => {
    setSaving(sourceId);
    try {
      const res = await fetch(`/api/v1/sources/${sourceId}`, {
        method: "PATCH",
        headers: { "Content-Type": "application/json", ...authHeaders() },
        body: JSON.stringify({ is_active: !active }),
      });
      if (res.ok) {
        setSources((prev) =>
          prev.map((s) => (s.id === sourceId ? { ...s, is_active: !active } : s))
        );
        showToast(active ? "已停用" : "已启用");
      } else if (res.status === 401 || res.status === 403) {
        showToast("需要有效的 API Key");
      }
    } catch {
      showToast("操作失败");
    } finally {
      setSaving(null);
    }
  };

  const saveKey = () => {
    if (apiKey.trim()) {
      setApiKey(apiKey.trim());
      setKeySaved(true);
      showToast("API Key 已保存");
    }
  };

  const testKey = async () => {
    setKeyStatus("testing");
    try {
      const res = await fetch("/api/v1/sources?limit=1", { headers: authHeaders() });
      setKeyStatus(res.ok ? "valid" : "invalid");
    } catch {
      setKeyStatus("invalid");
    }
  };

  const showToast = (msg: string) => {
    setToast(msg);
    setTimeout(() => setToast(""), 2000);
  };

  const activeSources = sources.filter((s) => s.is_active);
  const totalArticles = sources.reduce((sum, s) => sum + s.article_count, 0);

  if (loading) {
    return (
      <div className="max-w-4xl mx-auto px-4 md:px-6 py-8">
        <div className="animate-pulse space-y-4">
          {[...Array(6)].map((_, i) => (
            <div key={i} className="h-16 bg-surface rounded-sm" />
          ))}
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-4xl mx-auto px-4 md:px-6 py-8">
      {/* Toast */}
      {toast && (
        <div className="fixed top-20 right-6 z-50 px-4 py-2 bg-surface border border-gold/30 rounded-sm text-xs text-gold font-body animate-slide-up">
          {toast}
        </div>
      )}

      {/* Header */}
      <header className="mb-10 animate-fade-in">
        <div className="flex items-center gap-3 mb-5">
          <div className="flex items-center gap-2 px-2.5 py-1 bg-surface border border-border rounded-sm">
            <Settings size={14} className="text-gold" />
            <span className="font-body text-2xs text-gold-dim uppercase tracking-[0.25em]">
              System Settings
            </span>
          </div>
          <div className="gold-line flex-1" />
        </div>
        <h1 className="font-serif text-4xl md:text-5xl text-text-primary mb-3 tracking-tight">
          系统设置
        </h1>
      </header>

      {/* Stats */}
      <section className="mb-10 animate-slide-up">
        <div className="section-header mb-6">
          <Activity size={14} className="text-gold-dim flex-shrink-0" />
          <h2 className="font-serif text-lg text-text-primary tracking-wide flex-shrink-0">
            系统概览
          </h2>
        </div>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <div className="terminal-card p-4">
            <span className="data-label block mb-2">数据来源</span>
            <span className="data-number text-text-primary">{sources.length}</span>
          </div>
          <div className="terminal-card p-4">
            <span className="data-label block mb-2">活跃来源</span>
            <span className="data-number text-terminal-green">{activeSources.length}</span>
          </div>
          <div className="terminal-card p-4">
            <span className="data-label block mb-2">文章总数</span>
            <span className="data-number text-score-A">{totalArticles}</span>
          </div>
          <div className="terminal-card p-4">
            <span className="data-label block mb-2">覆盖率</span>
            <span className="data-number text-gold">
              {sources.length > 0 ? Math.round((activeSources.length / sources.length) * 100) : 0}%
            </span>
          </div>
        </div>
      </section>

      {/* Source Management */}
      <section className="mb-10 animate-slide-up" style={{ animationDelay: "100ms" }}>
        <div className="section-header mb-6">
          <Radio size={14} className="text-gold-dim flex-shrink-0" />
          <h2 className="font-serif text-lg text-text-primary tracking-wide flex-shrink-0">
            来源管理
          </h2>
          <button
            onClick={loadSources}
            className="ml-auto flex items-center gap-1.5 px-3 py-1 border border-border hover:border-gold-dim rounded-sm text-2xs text-text-dim hover:text-gold transition-all"
          >
            <RefreshCw size={11} />
            刷新
          </button>
        </div>

        {error && (
          <p className="text-sm text-terminal-red mb-4">{error}</p>
        )}

        <div className="space-y-2">
          {sources.map((source, i) => {
            const Icon = typeIcons[source.type] || Globe;
            return (
              <div
                key={source.id}
                className="terminal-card p-4 flex items-center gap-4 animate-fade-in"
                style={{ animationDelay: `${i * 30}ms` }}
              >
                {/* Type icon */}
                <div className="w-10 h-10 flex items-center justify-center bg-surface-elevated border border-border rounded-sm flex-shrink-0">
                  <Icon size={16} className={source.is_active ? "text-gold-dim" : "text-text-dim"} />
                </div>

                {/* Info */}
                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-2 mb-1">
                    <h3 className="font-body text-sm text-text-primary tracking-wide truncate">
                      {source.name}
                    </h3>
                    <span className="font-body text-2xs text-text-dim uppercase px-1.5 py-0.5 bg-surface-elevated border border-border rounded-sm flex-shrink-0">
                      {typeLabels[source.type] || source.type}
                    </span>
                  </div>
                  <div className="flex items-center gap-3 text-2xs text-text-dim">
                    <span>{source.article_count} 篇</span>
                    {source.slug && <span>{source.slug}</span>}
                  </div>
                </div>

                {/* Toggle */}
                <button
                  onClick={() => toggleSource(source.id, source.is_active)}
                  disabled={saving === source.id}
                  className={`relative w-11 h-6 rounded-full transition-all duration-300 flex-shrink-0 ${
                    source.is_active
                      ? "bg-terminal-green/80"
                      : "bg-border"
                  } ${saving === source.id ? "opacity-50" : ""}`}
                >
                  <span
                    className={`absolute top-0.5 w-5 h-5 rounded-full bg-white transition-all duration-300 ${
                      source.is_active ? "left-5.5" : "left-0.5"
                    }`}
                    style={{ left: source.is_active ? "22px" : "2px" }}
                  />
                </button>
              </div>
            );
          })}
        </div>
      </section>

      {/* API Key */}
      <section className="mb-10 animate-slide-up" style={{ animationDelay: "200ms" }}>
        <div className="section-header mb-6">
          <Key size={14} className="text-gold-dim flex-shrink-0" />
          <h2 className="font-serif text-lg text-text-primary tracking-wide flex-shrink-0">
            API Key
          </h2>
        </div>

        <div className="terminal-card p-6">
          <p className="font-body text-xs text-text-secondary mb-4 leading-relaxed">
            API Key 用于保护来源管理、日报生成等操作。在项目 <code className="text-gold-dim bg-surface-elevated px-1 rounded">.env</code> 中 <code className="text-gold-dim bg-surface-elevated px-1 rounded">SECRET_KEY</code> 的值即为默认 API Key。
          </p>

          <div className="flex items-center gap-3">
            <div className="flex-1 relative">
              <input
                type={showKey ? "text" : "password"}
                value={apiKey}
                onChange={(e) => { setApiKeyState(e.target.value); setKeySaved(false); }}
                placeholder={keySaved ? "••••••••••••" : "输入 API Key"}
                className="w-full bg-surface-elevated border border-border rounded-sm px-3 py-2 font-mono text-sm text-text-primary placeholder:text-text-dim focus:border-gold/50 focus:outline-none transition-colors"
              />
              <button
                onClick={() => setShowKey(!showKey)}
                className="absolute right-2 top-1/2 -translate-y-1/2 p-1 text-text-dim hover:text-gold transition-colors"
              >
                {showKey ? <EyeOff size={14} /> : <Eye size={14} />}
              </button>
            </div>
            <button
              onClick={saveKey}
              className="px-4 py-2 bg-surface-elevated border border-border hover:border-gold-dim rounded-sm text-xs font-body text-text-secondary hover:text-gold transition-all flex-shrink-0"
            >
              保存
            </button>
            <button
              onClick={testKey}
              disabled={keyStatus === "testing"}
              className={`px-4 py-2 rounded-sm text-xs font-body transition-all flex-shrink-0 flex items-center gap-1.5 ${
                keyStatus === "valid"
                  ? "bg-terminal-green/10 border border-terminal-green/40 text-terminal-green"
                  : keyStatus === "invalid"
                  ? "bg-terminal-red/10 border border-terminal-red/40 text-terminal-red"
                  : "bg-surface-elevated border border-border hover:border-gold-dim text-text-secondary hover:text-gold"
              }`}
            >
              {keyStatus === "testing" ? (
                "测试中..."
              ) : keyStatus === "valid" ? (
                <><Check size={12} /> 有效</>
              ) : keyStatus === "invalid" ? (
                <><X size={12} /> 无效</>
              ) : (
                "测试"
              )}
            </button>
          </div>
          {keySaved && (
            <p className="font-body text-2xs text-terminal-green mt-2">✓ API Key 已配置，写入操作可用</p>
          )}
        </div>
      </section>

      {/* Notification Settings */}
      <section className="mb-10 animate-slide-up" style={{ animationDelay: "200ms" }}>
        <div className="section-header mb-6">
          <Shield size={14} className="text-gold-dim flex-shrink-0" />
          <h2 className="font-serif text-lg text-text-primary tracking-wide flex-shrink-0">
            通知配置
          </h2>
        </div>

        <div className="terminal-card p-6">
          <div className="space-y-6">
            {/* Email */}
            <div>
              <h3 className="font-body text-sm text-text-primary mb-3 flex items-center gap-2">
                <span className="w-1.5 h-1.5 bg-gold rounded-full" />
                邮件推送
              </h3>
              <p className="font-body text-xs text-text-secondary mb-4 leading-relaxed">
                配置 SMTP 后可每天自动推送日报到邮箱。在项目 <code className="text-gold-dim bg-surface-elevated px-1 rounded">.env</code> 中添加：
              </p>
              <div className="bg-surface-elevated border border-border rounded-sm p-4 font-mono text-2xs text-text-dim leading-relaxed overflow-x-auto">
                SMTP_HOST=smtp.qq.com<br />
                SMTP_PORT=465<br />
                SMTP_USERNAME=你的邮箱@qq.com<br />
                SMTP_PASSWORD=授权码<br />
                SMTP_FROM_EMAIL=你的邮箱@qq.com
              </div>
              <p className="font-body text-2xs text-text-dim mt-2">
                QQ邮箱需在设置中开启SMTP服务获取授权码
              </p>
            </div>

            <div className="gold-line" />

            {/* API Access */}
            <div>
              <h3 className="font-body text-sm text-text-primary mb-3 flex items-center gap-2">
                <span className="w-1.5 h-1.5 bg-gold rounded-full" />
                API 访问
              </h3>
              <p className="font-body text-xs text-text-secondary leading-relaxed">
                API 地址：
                <code className="text-gold-dim bg-surface-elevated px-1 rounded ml-1">
                  http://localhost:8000
                </code>
              </p>
              <p className="font-body text-2xs text-text-dim mt-1">
                文档：/docs · 健康检查：/health
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* Footer */}
      <div className="pt-8 border-t border-border flex items-center justify-center gap-2 animate-fade-in">
        <div className="w-1 h-1 bg-text-dim rounded-full" />
        <p className="font-body text-2xs text-text-dim tracking-wider text-center">
          News Digest System Settings
        </p>
        <div className="w-1 h-1 bg-text-dim rounded-full" />
      </div>
    </div>
  );
}
