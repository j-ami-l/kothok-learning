import type { MetadataRoute } from "next";
import { KINDS, pages } from "@/lib/course";
import { LANGS } from "@/lib/i18n";
import { absolute } from "@/lib/site";

export const dynamic = "force-static";
export default function sitemap(): MetadataRoute.Sitemap {
  return LANGS.flatMap((lang) => ["", ...KINDS.map((k) => `${k}/`), "start/", "pictures/", "files/"].map((p) => `/${lang}/${p}`)
    .concat(pages(lang).filter((p) => lang === "en" || p.kind !== "reference").map((p) => p.href))).map((p) => ({ url: absolute(p) }));
}
