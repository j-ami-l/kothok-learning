import type { ReactNode } from "react";
import { KeepLanguage } from "@/components/GoToLanguage";
import { Shell } from "@/components/Shell";
import { ThemeScript } from "@/components/ThemeScript";
import { groups } from "@/lib/course";
import { LANGS, TEXT, type Lang } from "@/lib/i18n";
import "../globals.css";

export const dynamicParams = false;
export const generateStaticParams = () => LANGS.map((lang) => ({ lang }));
type Props = { children: ReactNode; params: Promise<{ lang: string }> };

export default async function SiteLayout({ children, params }: Props) {
  const lang = (await params).lang as Lang, x = TEXT[lang];
  const menu = groups(lang).map((g) => ({ title: g.title, countable: g.kind !== "reference", pages: g.pages.map(({ key, title, href }) => ({ key, title, href })) }));
  return (
    <html lang={lang} suppressHydrationWarning>
      <head><ThemeScript /></head>
      <body>
        <a className="skip" href="#main">{x.skip}</a>
        <Shell lang={lang} x={x} labsHref={`/${lang}/start/#labs`} groups={menu} startHref={`/${lang}/start/`} />
        <main id="main">{children}</main>
        <KeepLanguage lang={lang} />
      </body>
    </html>
  );
}
