import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./components/**/*.{js,ts,jsx,tsx,mdx}",
    "./app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        background: "var(--bg-primary)",
        surface: "var(--bg-surface)",
        "surface-elevated": "var(--bg-elevated)",
        "surface-hover": "var(--bg-elevated)",
        border: "var(--border)",
        "border-hover": "var(--border-hover)",
        "border-glow": "var(--border-hover)",
        "text-primary": "var(--text-primary, #ede8e0)",
        "text-secondary": "var(--text-secondary, #b0aca8)",
        "text-muted": "var(--text-muted, #807b76)",
        "text-dim": "var(--text-dim, #706c68)",
        gold: "var(--gold, #c9a96e)",
        "gold-bright": "var(--gold-bright, #d4b87a)",
        "gold-dim": "var(--gold-dim, #8a7a5a)",
        "gold-glow": "var(--gold-glow, rgba(201,169,110,0.15))",
        "sentiment-bullish": "#7ab88a",
        "sentiment-bearish": "#c08080",
        "sentiment-risk": "#d4b060",
        "sentiment-neutral": "#6b6b7b",
        score: {
          S: "#c9a96e",
          A: "#7a9ab8",
          B: "#7a8a7a",
          C: "#6b6b7b",
        },
        terminal: {
          green: "#7ab88a",
          red: "#c08080",
          amber: "#c9a96e",
          cyan: "#6a9aaa",
        },
      },
      fontFamily: {
        display: ["Playfair Display", "Georgia", "serif"],
        body: ["JetBrains Mono", "monospace"],
        serif: ["Noto Serif SC", "Songti SC", "serif"],
      },
      fontSize: {
        "2xs": "0.6875rem",  // 11px — bumped from 10px for readability
      },
      animation: {
        "fade-in": "fadeIn 0.7s cubic-bezier(0.22, 1, 0.36, 1) forwards",
        "slide-up": "slideUp 0.6s cubic-bezier(0.22, 1, 0.36, 1) forwards",
        "slide-in-right": "slideInRight 0.5s cubic-bezier(0.22, 1, 0.36, 1) forwards",
        "scale-in": "scaleIn 0.4s cubic-bezier(0.22, 1, 0.36, 1) forwards",
        "glow-pulse": "glowPulse 4s ease-in-out infinite",
        "shimmer": "shimmer 2.5s ease-in-out infinite",
        "typing": "typing 0.8s steps(3) forwards",
        "blink": "blink 1s step-end infinite",
        "scan": "scan 4s linear infinite",
        "float": "float 6s ease-in-out infinite",
      },
      keyframes: {
        fadeIn: {
          "0%": { opacity: "0", transform: "translateY(12px)" },
          "100%": { opacity: "1", transform: "translateY(0)" },
        },
        slideUp: {
          "0%": { opacity: "0", transform: "translateY(24px)" },
          "100%": { opacity: "1", transform: "translateY(0)" },
        },
        slideInRight: {
          "0%": { opacity: "0", transform: "translateX(20px)" },
          "100%": { opacity: "1", transform: "translateX(0)" },
        },
        scaleIn: {
          "0%": { opacity: "0", transform: "scale(0.96)" },
          "100%": { opacity: "1", transform: "scale(1)" },
        },
        glowPulse: {
          "0%, 100%": { opacity: "0.3", filter: "brightness(1)" },
          "50%": { opacity: "0.6", filter: "brightness(1.2)" },
        },
        shimmer: {
          "0%": { backgroundPosition: "-200% 0" },
          "100%": { backgroundPosition: "200% 0" },
        },
        typing: {
          "0%": { width: "0" },
          "100%": { width: "3ch" },
        },
        blink: {
          "0%, 100%": { opacity: "1" },
          "50%": { opacity: "0" },
        },
        scan: {
          "0%": { transform: "translateY(-100%)" },
          "100%": { transform: "translateY(100vh)" },
        },
        float: {
          "0%, 100%": { transform: "translateY(0)" },
          "50%": { transform: "translateY(-6px)" },
        },
      },
      backdropBlur: {
        xs: "2px",
      },
    },
  },
  plugins: [],
};

export default config;
