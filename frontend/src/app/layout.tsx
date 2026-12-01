import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "AI Startup Strategy Advisor | Multi-Agent Venture Studio",
  description:
    "6-agent LangGraph + Google Gemini strategy studio with RAG market sizing, SWOT, Business Model Canvas, financial modeling, HITL approval, and PDF export.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className="dark">
      <body className="min-h-screen bg-[#090d16] text-slate-100 antialiased">
        {children}
      </body>
    </html>
  );
}
