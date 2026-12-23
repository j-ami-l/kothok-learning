import { CodeBlock } from "@/components/CodeBlock";
import { Picture } from "@/components/Picture";
import { NextPage, RoadMap } from "@/components/RoadMap";
import { SiteLink } from "@/components/SiteLink";
import { fullTitle, pageByKey, stages } from "@/lib/course";
import { highlight } from "@/lib/highlight";
import { pick, TEXT, type Lang, type Two } from "@/lib/i18n";
import { COURSE_URL, meta } from "@/lib/site";
import { startTexts } from "@/lib/start";

type Props = { params: Promise<{ lang: string }> };
export async function generateMetadata({ params }: Props) {
  const lang = (await params).lang as Lang, s = startTexts();
  return meta(lang, "start/", pick(s.title, lang), pick(s.lead, lang));
}

/** The guide for a new visitor: what first, what then, and where you are now. */
export default async function StartHere({ params }: Props) {
  const lang = (await params).lang as Lang, s = startTexts(), t = (two: Two) => pick(two, lang);
  const way = stages(lang).map((g) => ({ no: g.no, title: g.title, can: g.can, stops: g.stops.map(({ page, how }) => ({ key: page.key, title: fullTitle(lang, page), href: page.href, how })) }));
  const labs = await Promise.all(s.labs.steps.map(async (step) => ({ say: t(step.say), lines: await highlight(step.code, "bash") })));
  return (
    <div className="home start">
      <h1>{t(s.title)}</h1>
      <p className="lead">{t(s.lead)}</p>
      <p className="lead"><NextPage stages={way} label={t(s.next)} finished={{ text: t(s.finished), href: pageByKey(lang, "45")!.href }} /></p>

      <h2>{t(s.page.title)}</h2>
      <p className="lead">{t(s.page.text)}</p>
      <Picture id="start-page" lang={lang} />

      <h2 id="road">{t(s.road.title)}</h2>
      <p className="lead">{t(s.road.text)}</p>
      <section><RoadMap stages={way} x={{ can: t(s.road.can), here: t(s.road.here), of: TEXT[lang].of }} /></section>

      <h2>{t(s.paths.title)}</h2>
      <section className="paths">{s.paths.list.map((p, i) => (
        <div key={i}><h3>{t(p.who)}</h3><p>{t(p.do)}</p>
          <ol>{p.pages.map((key) => { const page = pageByKey(lang, key)!; return <li key={key}><SiteLink href={page.href}>{fullTitle(lang, page)}</SiteLink></li>; })}</ol></div>
      ))}</section>

      <section className="links">
        <div><h2>{t(s.need.title)}</h2><ul>{s.need.list.map((l, i) => <li key={i}>{t(l)}</li>)}</ul></div>
        <div><h2>{t(s.stuck.title)}</h2><ul>{s.stuck.list.map((l, i) => <li key={i}>{t(l)}</li>)}</ul></div>
      </section>

      <h2 id="labs">{t(s.labs.title)}</h2>
      <p className="lead">{t(s.labs.text)} <a href={COURSE_URL} target="_blank" rel="noopener">{t(s.labs.link)}</a></p>
      <section className="labs"><ol>{labs.map((l) => <li key={l.say}>{l.say}<CodeBlock lines={l.lines} drawing={false} lang={lang} /></li>)}</ol></section>
    </div>
  );
}
