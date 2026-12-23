import path from "node:path";
import { SiteLink } from "@/components/SiteLink";
import { BackLink } from "@/components/wayback";
import { FileConnections } from "@/components/FileConnections";
import { explainers, fileBySlug, fileHref, folderList, graph, projectFiles } from "@/lib/files";
import { highlight, languageOf } from "@/lib/highlight";
import { LANGS, TEXT, type Lang } from "@/lib/i18n";
import { meta } from "@/lib/site";
import { read } from "@/lib/source";

export const dynamicParams = false;
export const generateStaticParams = () => LANGS.flatMap((lang) => [...projectFiles().values()].map((f) => ({ lang, path: f.slug })));
type Props = { params: Promise<{ lang: string; path: string[] }> };
const load = async ({ params }: Props) => {
  const p = await params;
  return { lang: p.lang as Lang, file: fileBySlug(p.path.map(decodeURIComponent).join("/"))! };
};

export async function generateMetadata(props: Props) {
  const { lang, file } = await load(props);
  return meta(lang, `files/${file.slug.join("/")}/`, path.basename(file.path), `${TEXT[lang].fileNote}: ${file.path}`, true);
}

export default async function FilePage(props: Props) {
  const { lang, file } = await load(props), x = TEXT[lang], used = new Set(graph().lines[file.path]);
  const lessons = explainers(lang, file.path);
  let code = "";
  if (!file.folder) {
    const lines = await highlight(read(file.full).replace(/\n$/, ""), languageOf(file.path));
    code = lines.map((l, i) => `<span id="L${i + 1}" data-l="${i + 1}"${used.has(i + 1) ? ' class="used"' : ""}>${l}</span>`).join("\n");
  }
  return (
    <>
      <BackLink label={x.backTo} all={x.allFiles} allHref={`/${lang}/files/`} />
      <article className="wide">
        <p className="where">{x.fileNote}</p>
        <h1 className="path">{file.path}</h1>
        <FileConnections lang={lang} file={file} />
        {lessons.length > 0 && <div className="links"><section><h2>{x.explainedIn}</h2><ul>{lessons.map((p) => <li key={p.key}><SiteLink href={p.href}>{p.title}</SiteLink><small>{p.group}</small></li>)}</ul></section></div>}
        {file.folder
          ? <ul className="files">{folderList(file).map((f) => { const known = projectFiles().get(f.full); return <li key={f.name}>{known ? <SiteLink href={fileHref(lang, known)}><code>{f.name}</code></SiteLink> : <code>{f.name}</code>}</li>; })}</ul>
          : <>{used.size > 0 && <p className="note">{x.linesUsed}</p>}<div className="code src"><pre tabIndex={0} dangerouslySetInnerHTML={{ __html: code }} /></div></>}
      </article>
    </>
  );
}
