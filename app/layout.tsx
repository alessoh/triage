import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Triage — Clinical Decision Support",
  description:
    "Multi-agent triage copilot. Decision support, not decision automation.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body className="antialiased">{children}</body>
    </html>
  );
}
