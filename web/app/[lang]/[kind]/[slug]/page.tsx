import { OnThisPage } from "@/components/OnThisPage";
import { DoneButton } from "@/components/Progress";
import { SiteLink } from "@/components/SiteLink";
import { fullTitle, pageBySlug, pages, road, where, type Page } from "@/lib/course";
import { fill, LANGS, TEXT, type Lang } from "@/lib/i18n";
import { plainPage, renderPage } from "@/lib/markdown";
import { absolute, meta } from "@/lib/site";

export const dynamicParams = false;
export const generateStaticParams = () => LANGS.flatMap((lang) => pages(lang).map(({ kind, slug }) => ({ lang, kind, slug })));
type Props = { params: Promise<{ lang: string; kind: string; slug: string }> };
const load = async ({ params }: Props) => {
  const p = await params, lang = p.lang as Lang;
  return { lang, page: pageBySlug(lang, p.kind, p.slug)! };
};

export async function generateMetadata(props: Props) {
  const { lang, page } = await load(props);
  return meta(lang, `${page.kind}/${page.slug}/`, page.title, plainPage(lang, page).about, page.kind === "reference");
}

export default async function LessonPage(props: Props) {
  const { lang, page } = await load(props), x = TEXT[lang];
  const { body, heads } = await renderPage(page, lang), order = pages(lang), i = order.findIndex((p) => p.key === page.key);
  const before = order[i - 1], after = order[i + 1], study = page.kind !== "reference", english = !study && lang !== "en";
  const about = { "@context": "https://schema.org", "@type": "LearningResource", name: page.title, inLanguage: study ? lang : "en", url: absolute(page.href), isAccessibleForFree: true, educationalLevel: "Beginner" };
  return (
    <div className="reading">
      <article>
        <p className="where">{where(lang, page)}</p>
        <h1 lang={english ? "en" : undefined}>{page.title}</h1>
        {english && <p className="note">{x.onlyEnglish}</p>}
        {body}
        {study && <p className="finish"><DoneButton id={page.key} no={x.done} yes={x.doneYes} /></p>}
        {study && <Road lang={lang} page={page} />}
        {study && <p className="note topic">{x.sameTopic}:</p>}
        <nav className="pager" aria-label={x.pager}>
          {before ? <SiteLink href={before.href}>← {before.title}</SiteLink> : <span />}
          {after && <SiteLink className="next" href={after.href}>{after.title} →</SiteLink>}
        </nav>
        <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(about).replace(/</g, "\\u003c") }} />
      </article>
      <OnThisPage heads={heads.filter((h) => h.depth === 2).map(({ id, text }) => ({ id, text }))} label={x.onPage} />
    </div>
  );
}

/** Where the beginner's road goes from this page. */
function Road({ lang, page }: { lang: Lang; page: Page }) {
  const way = road(lang), x = TEXT[lang];
  const next = way.flatMap((s, i) => (s.page.key === page.key && way[i + 1] ? [way[i + 1]!] : []));
  if (!next.length) return null;
  return (
    <div className="road">
      <p><SiteLink href={`/${lang}/start/#road`}>{x.nextOnRoad}</SiteLink></p>
      {next.map((n, i) => <SiteLink key={i} className="btn nextpage" href={n.page.href}><small>{fill(x.stageNo, { n: n.stage })}</small> {fullTitle(lang, n.page)} →</SiteLink>)}
    </div>
  );
}
