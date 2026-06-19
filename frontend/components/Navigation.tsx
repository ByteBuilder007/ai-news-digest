"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { Newspaper, FileText, Radio, Settings, Activity, Sun, Moon } from "lucide-react";
import { useEffect, useState } from "react";

const navItems = [
  { href: "/", label: "日报", icon: Newspaper },
  { href: "/articles", label: "文章", icon: FileText },
  { href: "/sources", label: "来源", icon: Radio },
  { href: "/settings", label: "设置", icon: Settings },
];

function SignalStrength() {
  const [activeBars, setActiveBars] = useState(4);

  useEffect(() => {
    const interval = setInterval(() => {
      setActiveBars(Math.floor(Math.random() * 2) + 3);
    }, 2000);
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="flex items-end gap-[2px] h-3">
      {[1, 2, 3, 4].map((bar) => (
        <div
          key={bar}
          className={`w-[3px] rounded-sm transition-all duration-500 ${
            bar <= activeBars ? "bg-terminal-green" : "bg-border"
          }`}
          style={{ height: `${bar * 3}px` }}
        />
      ))}
    </div>
  );
}

function LiveClock() {
  const [time, setTime] = useState("");

  useEffect(() => {
    const update = () => {
      const now = new Date();
      setTime(
        now.toLocaleTimeString("en-US", {
          hour12: false,
          hour: "2-digit",
          minute: "2-digit",
          second: "2-digit",
        })
      );
    };
    update();
    const interval = setInterval(update, 1000);
    return () => clearInterval(interval);
  }, []);

  return (
    <span className="font-body text-2xs text-text-dim tracking-wider tabular-nums">
      {time}
    </span>
  );
}

function ThemeToggle() {
  const [theme, setTheme] = useState<"dark" | "light">("dark");

  useEffect(() => {
    const saved = localStorage.getItem("theme") as "dark" | "light" | null;
    const initial = saved || "dark";
    setTheme(initial);
    document.documentElement.setAttribute("data-theme", initial);
  }, []);

  const toggle = () => {
    const next = theme === "dark" ? "light" : "dark";
    setTheme(next);
    document.documentElement.setAttribute("data-theme", next);
    localStorage.setItem("theme", next);
  };

  return (
    <button
      onClick={toggle}
      className="flex items-center gap-1 px-2 py-1 rounded-sm text-text-dim hover:text-gold transition-colors"
      title={theme === "dark" ? "切换日间模式" : "切换夜间模式"}
    >
      {theme === "dark" ? <Sun size={12} /> : <Moon size={12} />}
      <span className="hidden sm:inline font-body text-2xs tracking-wider">
        {theme === "dark" ? "日间" : "夜间"}
      </span>
    </button>
  );
}

export default function Navigation() {
  const pathname = usePathname();

  return (
    <nav className="fixed top-0 left-0 right-0 z-50 bg-background border-b border-border">
      {/* Top info bar */}
      <div className="border-b border-border/50">
        <div className="max-w-6xl mx-auto px-4 md:px-6 h-7 flex items-center justify-between">
          <div className="flex items-center gap-4">
            <div className="flex items-center gap-1.5">
              <div className="status-dot bg-terminal-green animate-glow-pulse" />
              <span className="font-body text-2xs text-text-dim tracking-wider uppercase">
                System Online
              </span>
            </div>
            <div className="hidden sm:flex items-center gap-1.5">
              <Activity size={10} className="text-gold-dim" />
              <span className="font-body text-2xs text-text-dim tracking-wider">
                v2.1.0
              </span>
            </div>
          </div>
          <div className="flex items-center gap-3">
            <ThemeToggle />
            <SignalStrength />
            <LiveClock />
          </div>
        </div>
      </div>

      {/* Main nav */}
      <div className="max-w-6xl mx-auto px-4 md:px-6 h-14 flex items-center justify-between">
        <Link href="/" className="flex items-center gap-3 group">
          <div className="relative">
            <Newspaper size={20} className="text-gold transition-colors group-hover:text-gold-bright" />
            <div className="absolute -top-0.5 -right-0.5 w-1.5 h-1.5 bg-terminal-green rounded-full animate-glow-pulse" />
          </div>
          <div className="flex flex-col">
            <span className="font-display text-xs sm:text-sm tracking-wide text-text-primary leading-tight">
              News Digest
            </span>
            <span className="hidden sm:block font-body text-2xs text-text-dim tracking-widest uppercase leading-tight">
              AI Editorial System
            </span>
          </div>
        </Link>

        <div className="flex items-center gap-0.5 sm:gap-1">
          {navItems.map((item) => {
            const isActive = pathname === item.href;
            const Icon = item.icon;
            return (
              <Link
                key={item.href}
                href={item.href}
                className={`relative px-2 sm:px-3 py-2 rounded-sm transition-all duration-300 group ${
                  isActive
                    ? "text-gold"
                    : "text-text-muted hover:text-text-secondary"
                }`}
              >
                <div className="flex items-center gap-1.5 sm:gap-2">
                  <Icon size={14} className={`transition-transform duration-300 ${isActive ? "scale-110" : "group-hover:scale-105"}`} />
                  <span className="font-body text-2xs sm:text-xs tracking-wider hidden sm:inline">
                    {item.label}
                  </span>
                </div>
                {isActive && (
                  <div className="absolute bottom-0 left-3 right-3 h-px bg-gold/60" />
                )}
              </Link>
            );
          })}
        </div>
      </div>
    </nav>
  );
}
