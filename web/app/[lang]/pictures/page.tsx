import { TITLES } from "@/components/interactive/names";
import { SiteLink } from "@/components/SiteLink";
import { pages } from "@/lib/course";
import { diagram, diagramIds, type Diagram } from "@/lib/diagram";
import { picturesOn } from "@/lib/files";
import { TEXT, type Lang } from "@/lib/i18n";
import { translator, type Dictionary } from "@/lib/interactive";
import { meta } from "@/lib/site";
import { readYaml } from "@/lib/source";
import { walk, walkIds } from "@/lib/walk";

type Props = { params: Promise<{ lang: string }> };
const SAY = {
  en: { lead: "Every picture of the course in one place. Click one to open it in its lesson.", move: "Things you can move", flow: "Animated diagrams", code: "Code walks: how real files work together" },
  bn: { lead: "কোর্সের সব ছবি এক জায়গায়। চাপ দিলে তার পাঠে খুলবে।", move: "যা নিজে নাড়াতে পারেন", flow: "চলমান ছবি", code: "কোড ধরে হাঁটা: আসল ফাইলগুলো কীভাবে একসাথে কাজ করে" },
};
export async function generateMetadata({ params }: Props) {
  const lang = (await params).lang as Lang;
  return meta(lang, "pictures/", TEXT[lang].pictures, SAY[lang].lead);
}

function Thumb({ d }: { d: Diagram }) {
  return (
    <svg className="thumb" viewBox={`0 0 ${d.width} ${d.height}`} aria-hidden="true">
      {d.lines.map((l, i) => <path key={i} className="edge" d={l.d} style={{ strokeWidth: 4 }} />)}
      {d.boxes.map((b) => <g key={b.id} className={`node k-${b.kind}`}><rect x={b.x} y={b.y} width={b.w} height={b.h} rx="9" style={{ strokeWidth: 4 }} /></g>)}
    </svg>
  );
}

export default async function Pictures({ params }: Props) {
  const lang = (await params).lang as Lang, say = SAY[lang], t = translator(lang === "bn" ? readYaml<Dictionary>("interactive-bn.yaml") : null);
  const home = new Map(pages(lang).flatMap((p) => picturesOn(p).map((id) => [id, p] as const)));
  const place = (id: string) => { const p = home.get(id); const other = id === "start-page" ? { href: `/${lang}/start/`, title: TEXT[lang].startHere } : { href: `/${lang}/`, title: TEXT[lang].start };
    return { href: `${(p ?? other).href}#pic-${id}`, from: (p ?? other).title }; };
  const walks = await Promise.all(walkIds().map((id) => walk(id, lang)));
  return (
    <div className="home">
      <h1>{TEXT[lang].pictures}</h1><p className="lead">{say.lead}</p>
      <h2>{say.move}</h2>
      <ul className="cards">{Object.entries(TITLES).map(([id, title]) => <li key={id}><SiteLink href={place(id).href}><b>{t(title)}</b><small>{place(id).from}</small></SiteLink></li>)}</ul>
      <h2>{say.flow}</h2>
      <ul className="cards">{diagramIds().map((id) => { const d = diagram(id, lang); return <li key={id}><SiteLink href={place(id).href}><b>{d.title}</b><small>{place(id).from}</small><Thumb d={d} /></SiteLink></li>; })}</ul>
      <h2>{say.code}</h2>
      <ul className="cards">{walks.map((w) => <li key={w.id}><SiteLink href={place(w.id).href}><b>{w.title}</b><small>{place(w.id).from}</small><span>{w.files.map((f, i) => <span key={f.id}>{i > 0 && " → "}<code>{f.name}</code></span>)}</span></SiteLink></li>)}</ul>
    </div>
  );
}
