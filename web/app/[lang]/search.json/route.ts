import { pages } from "@/lib/course";
import { LANGS, type Lang } from "@/lib/i18n";
import { plainPage } from "@/lib/markdown";

export const dynamic = "force-static";
export const dynamicParams = false;
export const generateStaticParams = () => LANGS.map((lang) => ({ lang }));

export async function GET(_: Request, { params }: { params: Promise<{ lang: string }> }) {
  const lang = (await params).lang as Lang;
  return Response.json(pages(lang).map((p) => { const { heads, text } = plainPage(lang, p); return { title: p.title, group: p.group, href: p.href, heads, text }; }));
}
