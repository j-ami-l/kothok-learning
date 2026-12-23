import { Stops } from "@/components/Progress";
import { groups, KINDS, type Kind } from "@/lib/course";
import { LANGS, TEXT, type Lang } from "@/lib/i18n";
import { meta } from "@/lib/site";

export const dynamicParams = false;
export const generateStaticParams = () => LANGS.flatMap((lang) => KINDS.map((kind) => ({ lang, kind })));
type Props = { params: Promise<{ lang: string; kind: string }> };
const load = async ({ params }: Props) => { const p = await params; return { lang: p.lang as Lang, kind: p.kind as Kind }; };

export async function generateMetadata(props: Props) {
  const { lang, kind } = await load(props);
  return meta(lang, `${kind}/`, TEXT[lang][kind], groups(lang).find((g) => g.kind === kind)?.question ?? "");
}

export default async function KindPage(props: Props) {
  const { lang, kind } = await load(props), all = groups(lang).filter((g) => g.kind === kind);
  return (
    <div className="home"><h1>{TEXT[lang][kind]}</h1>
      {all.length === 1 && <p className="lead">{all[0]!.question}</p>}
      <div className="parts">{all.map((g) => <section key={g.title} className="part">{all.length > 1 && <><h2>{g.title}</h2><p>{g.question}</p></>}<Stops pages={g.pages.map(({ key, title, href }) => ({ key, title, href }))} /></section>)}</div>
    </div>
  );
}
