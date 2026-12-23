/** All pages of the course. They are found from the files: a new Markdown file is a new page. */
import { readdirSync } from "node:fs";
import path from "node:path";
import { fill, pick, TEXT, type Lang, type Two } from "./i18n";
import { COURSE, memo, problem, read, readYaml } from "./source";

export const KINDS = ["lessons", "guides", "deep-dives", "reference"] as const;
export type Kind = (typeof KINDS)[number];
export type Page = { key: string; kind: Kind; slug: string; title: string; group: string; file: string; href: string };
export type Group = { kind: Kind; title: string; question: string; pages: Page[] };
type CourseFile = { parts: { title: Two; question: Two }[]; about: Record<"guides" | "deep-dives" | "reference", Two>; reference: string[] };

const NUMBER: Record<Lang, RegExp> = {
  en: /^(Lesson|Guide|Deep dive) \d+: /,
  bn: /^(পাঠ|গাইড|গভীরে) \d+: /,
};
const base = (lang: Lang) => (lang === "bn" ? path.join(COURSE, "bn") : COURSE);
const markdown = (folder: string) => readdirSync(folder).filter((f) => f.endsWith(".md")).sort();
export const titleOf = (file: string) => (read(file).split("\n", 1)[0] ?? "").replace(/^# */, "").trim();

const page = (lang: Lang, kind: Kind, file: string, group: string): Page => {
  const name = path.basename(file, ".md");
  const slug = kind === "reference" ? (name === "README" ? "mini" : name.toLowerCase()) : name;
  const key = kind === "reference" ? `r-${slug}` : (name.split("-")[0] ?? name);
  return { key, kind, slug, group, file, title: titleOf(file).replace(NUMBER[lang], ""), href: `/${lang}/${kind}/${slug}/` };
};

export const groups = memo((lang: Lang): Group[] => {
  const course = readYaml<CourseFile>("course.yaml");
  const lessons = path.join(base(lang), "lessons");
  const folders = readdirSync(lessons).sort();
  if (folders.length !== course.parts.length) problem(`course.yaml has ${course.parts.length} parts, but there are ${folders.length} lesson folders`);
  const out: Group[] = folders.map((folder, i) => {
    const part = course.parts[i];
    const title = `${TEXT[lang].part} ${i}: ${pick(part?.title, lang)}`;
    return {
      kind: "lessons", title, question: pick(part?.question, lang),
      pages: markdown(path.join(lessons, folder)).map((f) => page(lang, "lessons", path.join(lessons, folder, f), title)),
    };
  });
  for (const kind of ["deep-dives", "guides"] as const) {
    const title = TEXT[lang][kind];
    out.push({ kind, title, question: pick(course.about[kind], lang), pages: markdown(path.join(base(lang), kind)).map((f) => page(lang, kind, path.join(base(lang), kind, f), title)) });
  }
  const title = TEXT[lang].reference;
  out.push({ kind: "reference", title, question: pick(course.about.reference, lang), pages: course.reference.map((f) => page(lang, "reference", path.join(COURSE, f), title)) });
  return out;
});
export const pages = memo((lang: Lang) => groups(lang).flatMap((g) => g.pages));
export const pageBySlug = (lang: Lang, kind: string, slug: string) => pages(lang).find((p) => p.kind === kind && p.slug === slug);
export const pageByKey = (lang: Lang, key: string) => pages(lang).find((p) => p.key === key);
/** The page made from this file, in the language of the reader. */
export const pageByFile = (lang: Lang, file: string) => {
  const hit = pages("en").find((p) => p.file === file) ?? pages("bn").find((p) => p.file === file);
  return hit && pageBySlug(lang, hit.kind, hit.slug);
};
export const numbered = (p: Page) => (/^\d/.test(p.key) ? `${Number(p.key)}. ${p.title}` : p.title);
export const where = (lang: Lang, p: Page) =>
  p.kind === "lessons" ? fill(TEXT[lang].lessonOf, { n: Number(p.key), all: pages(lang).filter((x) => x.kind === "lessons").length, group: p.group }) : p.group;

/** The text without its title and without the links at the bottom: the site makes its own. */
export const bodyOf = (p: Page) => {
  const text = read(p.file).split("\n").slice(1).join("\n");
  return p.kind === "reference" ? text : (text.split(/\n---\n+(?=←|\[Syllabus\])/)[0] ?? "");
};

/** The beginner's road: guide 0 puts every page in order, in stages. A page may come twice. */
export const road = memo((lang: Lang): { stage: number; page: Page }[] => {
  const g0 = pageByKey(lang, "g00");
  if (!g0) return [];
  const out: { stage: number; page: Page }[] = [];
  const stages = read(g0.file).split(/\n### /).slice(1).filter((s) => /^\| \[/m.test(s));
  stages.forEach((text, i) => {
    for (const m of text.split("\n## ")[0]!.matchAll(/^\| \[[^\]]+\]\(([^)]+)\)/gm)) {
      const hit = pageByFile(lang, path.resolve(path.dirname(g0.file), m[1]!));
      if (hit) out.push({ stage: i + 1, page: hit });
    }
  });
  const on = new Set(out.map((x) => x.page.key));
  const missing = pages(lang).filter((p) => p.kind !== "reference" && p.key !== "g00" && !on.has(p.key));
  if (missing.length) problem(`The beginner's road (${lang}) forgets: ${missing.map((p) => p.slug).join(", ")}`);
  return out;
});

export type Word = { word: string; meaning: string; href: string; key: string };
export const glossary = memo((lang: Lang): Word[] => {
  const rows = [...read(path.join(COURSE, "reference/glossary.md")).matchAll(/^\| ([^|]+?) \| ([^|]+?) \| (\d\d)/gm)];
  const bn = readYaml<Record<string, string>>("words-bn.yaml");
  const words = new Set(rows.map((r) => r[1]!));
  for (const w of words) if (!bn[w]) problem(`words-bn.yaml: no Bangla for "${w}"`);
  for (const w of Object.keys(bn)) if (!words.has(w)) problem(`words-bn.yaml: "${w}" is not in glossary.md`);
  return rows.map(([, word, meaning, key]) => ({ word: word!, meaning: (lang === "bn" && bn[word!]) || meaning!, key: key!, href: pageByKey(lang, key!)?.href ?? "" }));
});
