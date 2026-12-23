/** Checks the lessons themselves. If one of these fails, the site is not built. */
import { readFileSync } from "node:fs";
import path from "node:path";
import { renderToString } from "react-dom/server";
import { expect, test } from "vitest";
import { Interactive } from "@/components/interactive/Interactive";
import { INTERACTIVE } from "@/components/interactive/names";
import { bodyOf, glossary, pageByKey, pages, road, stages } from "@/lib/course";
import { diagram, diagramIds } from "@/lib/diagram";
import { graph, picturesOn, projectFiles } from "@/lib/files";
import { LANGS, TEXT } from "@/lib/i18n";
import type { Dictionary } from "@/lib/interactive";
import { isMarkdown, plainPage, renderDocument, renderPage } from "@/lib/markdown";
import { allProblems, readYaml } from "@/lib/source";
import { startTexts } from "@/lib/start";
import { walk, walkIds } from "@/lib/walk";

/** Names and measures that stay the same in Bangla. */
const SAME = /^(-?[\d.]+ (ms|s|KB)|p\d+ .*|\/[\w/]+|(FROM|COPY) .*|(red|blue)-shop|async def \+ .*|Network|Reranker|Cache|Embedding|Search|Preact|React \+ Next\.js|DNS|HTML|CSS|JavaScript|Sources|Sign in|Chat|Home|Members|New workspace|Dashboard|Agent)$/;
const count = (t: string, re: RegExp) => (t.match(re) ?? []).length;
/** The parts of a lesson that must be the same in both languages. */
function shape(text: string) {
  const code = [...text.matchAll(/^( *```[\s\S]*?^ *```)/gm)].map((m) => m[1]).sort(), t = text.replace(/^ *```[\s\S]*?^ *```/gm, "");
  return {
    headings: count(t, /^#+ /gm), rows: count(t, /^\|/gm), questions: count(t, /<details>/g), steps: count(t, /^\*\*\d+\. /gm),
    pictures: t.match(/<!-- viz:\S+/g) ?? [], code, links: [...t.matchAll(/\]\(([^)\s]+)\)/g)].map((m) => path.basename(m[1]!.split("#")[0]!)).sort(),
  };
}

test("every page has an English and a Bangla file with the same parts", () => {
  const [en, bn] = LANGS.map((l) => new Map(pages(l).filter((p) => p.kind !== "reference").map((p) => [p.key, p])));
  expect([...bn!.keys()]).toEqual([...en!.keys()]);
  for (const [key, p] of en!) expect(shape(bodyOf(bn!.get(key)!)), `${key} in Bangla`).toEqual(shape(bodyOf(p)));
});

test("every page, diagram and code walk can be drawn, without a problem", async () => {
  for (const lang of LANGS) {
    for (const p of pages(lang)) { await renderPage(p, lang); plainPage(lang, p); }
    for (const id of diagramIds()) expect(diagram(id, lang).stories[0]!.steps.length, id).toBeGreaterThan(0);
    for (const id of walkIds()) await walk(id, lang);
    road(lang);
    glossary(lang);
  }
  graph();
  expect(allProblems()).toEqual([]);
});

test("every picture is used on a page", () => {
  const used = new Set(["home", "start-page", ...pages("en").flatMap(picturesOn)]);
  expect([...diagramIds(), ...walkIds(), ...INTERACTIVE].filter((id) => !used.has(id))).toEqual([]);
});

test("interactive pictures have all their texts in Bangla", () => {
  const words = readYaml<Dictionary>("interactive-bn.yaml"), missing = new Set<string>();
  for (const id of INTERACTIVE) {
    expect(renderToString(<Interactive id={id} words={null} />), id).toContain("<figcaption>");
    renderToString(<Interactive id={id} words={words} missing={(t) => { if (!SAME.test(t)) missing.add(t); }} />);
  }
  expect([...missing]).toEqual([]);
});

test("the site has the same texts in both languages", () => {
  expect(Object.keys(TEXT.bn).sort()).toEqual(Object.keys(TEXT.en).sort());
});

test("no page shows a file with secrets", () => {
  const names = [...projectFiles().values()].map((f) => path.basename(f.path));
  expect(names.filter((n) => /^\.env(?!\.example$)|\.pem$|\.key$|credentials/.test(n))).toEqual([]);
  expect(readFileSync(path.join(process.cwd(), "next.config.ts"), "utf8")).toContain('output: "export"');
});

test("Markdown files of the project are drawn as documents, not as raw text", async () => {
  const docs = [...projectFiles().values()].filter(isMarkdown);
  expect(docs.length).toBeGreaterThan(40);
  for (const f of docs) {
    const doc = await renderDocument(f, "en");
    expect(doc.heads.length, f.path).toBeGreaterThan(0);
    expect(new Set(doc.heads.map((h) => h.id)).size, `${f.path}: two headings with one address`).toBe(doc.heads.length);
  }
});

test("the guide for beginners names real pages, and both languages have the same road", () => {
  for (const p of startTexts().paths.list) for (const key of p.pages) for (const lang of LANGS) expect(pageByKey(lang, key), key).toBeDefined();
  const way = (lang: (typeof LANGS)[number]) => stages(lang).map((s) => s.stops.map((x) => x.page.key));
  expect(way("en")).toHaveLength(10);
  expect(way("bn")).toEqual(way("en"));
});
