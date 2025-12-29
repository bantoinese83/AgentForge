import type { Metadata } from "next";
import { Inter } from "next/font/google";
import "./globals.css";

const inter = Inter({ subsets: ["latin"] });

export const metadata: Metadata = {
  title: "AgentForge - Transform Chat Logs into AI Agents | AI-Powered Customer Support",
  description: "Transform customer support chat logs into production-ready AI agents, microsites, and sales sequences. Deploy custom AI agents that handle 80%+ of repeat queries in seconds.",
  keywords: [
    "AI agents",
    "chat log analysis",
    "customer support automation",
    "AI customer service",
    "LangGraph",
    "multi-agent systems",
    "support bot generation",
    "sales automation",
  ],
  authors: [{ name: "AgentForge" }],
  creator: "AgentForge",
  publisher: "AgentForge",
  openGraph: {
    title: "AgentForge - Transform Chat Logs into AI Agents",
    description: "Transform customer support chat logs into production-ready AI agents in seconds",
    type: "website",
    locale: "en_US",
  },
  twitter: {
    card: "summary_large_image",
    title: "AgentForge - Transform Chat Logs into AI Agents",
    description: "Transform customer support chat logs into production-ready AI agents",
  },
  robots: {
    index: true,
    follow: true,
    googleBot: {
      index: true,
      follow: true,
      "max-video-preview": -1,
      "max-image-preview": "large",
      "max-snippet": -1,
    },
  },
  viewport: {
    width: "device-width",
    initialScale: 1,
    maximumScale: 5,
  },
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body className={inter.className}>{children}</body>
    </html>
  );
}

