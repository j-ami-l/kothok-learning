import { FileFilter } from "@/components/FileFilter";
import { SiteLink } from "@/components/SiteLink";
import { fileByPath, fileHref, graph, projectFiles } from "@/lib/files";
import { fill, TEXT, type Lang } from "@/lib/i18n";
import { meta } from "@/lib/site";

type Props = { params: Promise<{ lang: string }> };
const SAY = {
  en: { lead: "Every file that a lesson talks about. Open one to see its code, which files it works with, and which lessons explain it.", hubs: "Start with the files that connect the most", links: "{n} connections", one: "1 connection", filter: "Type a part of a name, for example engine", none: "No file has this in its name. Try a shorter part." },
  bn: { lead: "পাঠে যেসব ফাইলের কথা আছে তার সব। একটা খুললে দেখবেন তার কোড, কোন ফাইলের সাথে কাজ করে, আর কোন পাঠে বোঝানো আছে।", hubs: "যে ফাইলগুলোর সংযোগ সবচেয়ে বেশি, সেগুলো দিয়ে শুরু করুন", links: "{n}টা সংযোগ", one: "1টা সংযোগ", filter: "নামের একটা অংশ লিখুন, যেমন engine", none: "কোনো ফাইলের নামে এটা নেই। আরও ছোট অংশ দিন।" },
};
export async function generateMetadata({ params }: Props) {
  const lang = (await params).lang as Lang;
  return meta(lang, "files/", TEXT[lang].files, SAY[lang].lead);
}

export default async function Files({ params }: Props) {
  const lang = (await params).lang as Lang, say = SAY[lang], { calls } = graph();
  const links = (path: string) => calls.filter((c) => c.from === path || c.to === path).length;
  const amount = (n: number) => (n === 1 ? say.one : fill(say.links, { n }));
  const hubs = [...projectFiles().values()].map((f) => ({ f, n: links(f.path) })).sort((a, b) => b.n - a.n).slice(0, 8);
  const areas = new Map<string, { path: string; href: string; note: string }[]>();
  for (const f of projectFiles().values()) {
    const parts = f.path.split("/"), depth = f.path.startsWith("kothok/backend/app/") ? 4 : f.path.startsWith("kothok/") ? 2 : 2;
    const area = parts.slice(0, Math.min(depth, parts.length - 1)).join("/"), n = links(f.path);
    areas.set(area, [...(areas.get(area) ?? []), { path: f.path, href: fileHref(lang, f), note: n ? amount(n) : "" }]);
  }
  return (
    <div className="home">
      <h1>{TEXT[lang].files}</h1><p className="lead">{say.lead}</p>
      <h2>{say.hubs}</h2>
      <ul className="cards">{hubs.map(({ f, n }) => <li key={f.path}><SiteLink href={fileHref(lang, fileByPath(f.path)!)}><b><code>{f.path.split("/").slice(-2).join("/")}</code></b><small>{amount(n)}</small></SiteLink></li>)}</ul>
      <FileFilter areas={[...areas].map(([title, files]) => ({ title, files }))} label={say.filter} none={say.none} />
    </div>
  );
}
