import { diagram, diagramIds } from "@/lib/diagram";
import { fileByPath, fileHref } from "@/lib/files";
import { TEXT, type Lang } from "@/lib/i18n";
import type { Dictionary } from "@/lib/interactive";
import { problem, readYaml } from "@/lib/source";
import { walk, walkIds } from "@/lib/walk";
import { DiagramPlayer } from "./DiagramPlayer";
import { Interactive } from "./interactive/Interactive";
import { INTERACTIVE } from "./interactive/names";
import { WalkPlayer } from "./WalkPlayer";

/** One picture by its name: an animated diagram, a code walk, or an interactive one. */
export async function Picture({ id, lang, plain }: { id: string; lang: Lang; plain?: string }) {
  const x = TEXT[lang];
  const text = plain && <details className="plain"><summary>{x.plain}</summary><div className="code draw"><pre tabIndex={0}><code>{plain}</code></pre></div></details>;
  if (diagramIds().includes(id)) return <DiagramPlayer data={diagram(id, lang)} x={x}>{text}</DiagramPlayer>;
  if (walkIds().includes(id)) {
    const data = await walk(id, lang), links: Record<string, string> = {};
    for (const f of data.files) { const file = f.path && fileByPath(f.path); if (file) links[f.id] = fileHref(lang, file); }
    return <WalkPlayer data={data} links={links} x={x} />;
  }
  if (INTERACTIVE.includes(id)) return <Interactive id={id} words={lang === "bn" ? readYaml<Dictionary>("interactive-bn.yaml") : null}>{text}</Interactive>;
  problem(`no picture called ${id}`);
  return null;
}
