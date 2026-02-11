import type { Metadata } from "next";
import "@/app/globals.css";

export const metadata: Metadata = {
  title: "NeuroPilot – Autonomous AI Agent",
  description: "Multi-tool AI agent with real-time reasoning trace",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" className="dark">
      <body className="min-h-screen font-sans">{children}</body>
    </html>
  );
}
