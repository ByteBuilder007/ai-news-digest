import type { Metadata } from "next";
import "./globals.css";
import Navigation from "@/components/Navigation";
import Footer from "@/components/Footer";

export const metadata: Metadata = {
  title: "News Digest — 全球重要新闻日报",
  description: "AI 驱动的高级国际新闻编辑系统，自动抓取、筛选、总结并输出高质量日报",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="zh-CN" suppressHydrationWarning>
      <head>
        <script
          dangerouslySetInnerHTML={{
            __html: `(function(){var t=localStorage.getItem("theme")||"dark";document.documentElement.setAttribute("data-theme",t);})()`,
          }}
        />
      </head>
      <body className="min-h-screen bg-background">
        {/* Scan line effect */}
        <div className="scan-line" />

        {/* Navigation */}
        <Navigation />

        {/* Main content with top padding for fixed nav */}
        <main className="relative z-10 pt-[84px]">
          {children}
        </main>

        <Footer />
      </body>
    </html>
  );
}
