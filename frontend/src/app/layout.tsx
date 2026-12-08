import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Growth Engine",
  description: "Autonomous Instagram Reels research, production and publishing",
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en">
      <body className="min-h-screen font-sans">{children}</body>
    </html>
  );
}
