import type { Metadata } from "next";
import "./globals.css";
export const metadata: Metadata = { title: "AXION ? Enterprise Discovery", description: "Map your company environment and create a versioned Digital Environment Profile." };
export default function RootLayout({ children }: {children: React.ReactNode}) { return <html lang="en"><body><a className="skip-link" href="#main">Skip to content</a>{children}</body></html>; }
