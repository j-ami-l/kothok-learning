import type { Metadata } from "next";
import { LANGS, TEXT, type Lang } from "./i18n";

/** The public address. Set SITE_URL when you build for the internet. */
export const SITE_URL = (process.env.SITE_URL ?? "http://localhost:8200").replace(/\/$/, "");
/** The public folder with the lessons, labs and mini-kothok. */
export const COURSE_URL = "https://github.com/j-ami-l/kothok-learning";
export const absolute = (path: string) => `${SITE_URL}${process.env.SITE_BASE_PATH ?? ""}${path}`;

/** `path` is the address without the language, for example "guides/g20-voice/". */
export function meta(lang: Lang, path: string, title: string, description: string, onlyEnglish = false): Metadata {
  const url = absolute(`/${onlyEnglish ? "en" : lang}/${path}`);
  return {
    title: `${title} · ${TEXT[lang].site}`, description,
    alternates: { canonical: url, languages: Object.fromEntries(LANGS.map((l) => [l, absolute(`/${l}/${path}`)])) },
    openGraph: { title, description, url, siteName: TEXT[lang].site, type: "article", locale: lang === "bn" ? "bn_BD" : "en_US" },
  };
}
