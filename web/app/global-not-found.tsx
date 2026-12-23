import type { Metadata } from "next";
import { ThemeScript } from "@/components/ThemeScript";
import "./globals.css";

export const metadata: Metadata = { title: "Page not found · Learn Kothok", robots: { index: false } };
const base = process.env.SITE_BASE_PATH ?? "";

export default function NotFound() {
  return (
    <html lang="en" suppressHydrationWarning><head><ThemeScript /></head><body className="choose"><main>
      <h1>This page does not exist</h1>
      <p>The address is wrong, or the page has moved. Start again from the first page. <span lang="bn">এই পাতাটা নেই। প্রথম পাতা থেকে আবার শুরু করুন।</span></p>
      <p className="go"><a className="btn" href={`${base}/en/`}>English</a> <a className="btn" href={`${base}/bn/`} lang="bn">বাংলা</a></p>
    </main></body></html>
  );
}
