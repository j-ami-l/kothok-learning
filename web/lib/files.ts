/** The project files shown on the site, and how they are connected: by code walks and by the pages that explain them. */
import { readdirSync } from "node:fs";
import path from "node:path";
import { pageByFile, pageByKey, pages, bodyOf, type Page } from "./course";
import type { Lang } from "./i18n";
import { COURSE, isFile, isFolder, memo, problem, read, WORKSPACE } from "./source";
import { locate, walkIds } from "./walk";

export type ProjectFile = { path: string; full: string; slug: string[]; folder: boolean };
export const fileHref = (lang: Lang, file: ProjectFile, line?: number) => `/${lang}/files/${file.slug.map(encodeURIComponent).join("/")}/${line ? `#L${line}` : ""}`;

/** Links in a Markdown text, but not those inside code. */
export const linksIn = (text: string) =>
  [...text.replace(/^ *```.*?^ *```/gms, "").replace(/`[^`\n]*`/g, (code) => code.replace(/[[\]()]/g, " ")).matchAll(/\]\(([^)\s]+)\)/g)].map((m) => m[1]!);
export const isLocal = (url: string) => !/^(https?:|mailto:|#)/.test(url);
/** Which pictures (diagrams, walks, interactive ones) a page shows. */
export const picturesOn = (p: Page) => [...bodyOf(p).matchAll(/^<!-- viz:([\w-]+) -->/gm)].map((m) => m[1]!);

const isSecret = (file: string) => { const n = path.basename(file); return n.startsWith(".env") && !n.endsWith(".example"); };

export const projectFiles = memo((): Map<string, ProjectFile> => {
  const out = new Map<string, ProjectFile>(), slugs = new Map<string, string>();
  const add = (full: string) => {
    if (out.has(full) || full === COURSE || pageByFile("en", full)) return;
    if (!full.startsWith(WORKSPACE + path.sep) || !(isFile(full) || isFolder(full))) return;
    if (isSecret(full)) return problem(`secret file is linked: ${path.basename(full)}`);
    const rel = path.relative(WORKSPACE, full), slug = rel.replace(/\./g, "-").split(path.sep), key = slug.join("/");
    if (slugs.has(key)) problem(`two files have the same address: ${rel} and ${slugs.get(key)}`);
    slugs.set(key, rel);
    out.set(full, { path: rel, full, slug, folder: isFolder(full) });
  };
  for (const p of [...pages("en"), ...pages("bn")])
    for (const url of linksIn(bodyOf(p)).filter(isLocal)) add(path.resolve(path.dirname(p.file), decodeURI(url.split("#")[0]!)));
  for (const id of walkIds()) for (const f of locate(id).files) if (f.path) add(path.join(WORKSPACE, f.path));
  // A document may link to more documents: take those too, so that you can go on reading
  for (const f of out.values()) {
    if (f.folder || !f.path.endsWith(".md")) continue;
    for (const url of linksIn(read(f.full)).filter(isLocal)) {
      const full = path.resolve(path.dirname(f.full), decodeURI(url.split("#")[0]!));
      if (!isSecret(full)) add(full);
    }
  }
  return new Map([...out].sort((a, b) => (a[1].path < b[1].path ? -1 : 1)));
});
export const fileByPath = (rel: string) => projectFiles().get(path.join(WORKSPACE, rel));
export const fileBySlug = memo((slug: string) => [...projectFiles().values()].find((f) => f.slug.join("/") === slug));

export type Call = { from: string; to: string; walk: string; step: number; page: string };
export type Graph = { calls: Call[]; explained: Record<string, string[]>; lines: Record<string, number[]> };
/** Who uses whom (from the code walks), and which pages explain a file. Pages are given by key. */
export const graph = memo((): Graph => {
  const home = new Map<string, string>(), explained: Record<string, string[]> = {}, lines: Record<string, number[]> = {}, calls: Call[] = [];
  const explain = (file: string, key: string) => { const l = (explained[file] ??= []); if (!l.includes(key)) l.push(key); };
  for (const p of pages("en")) {
    for (const id of picturesOn(p)) if (!home.has(id)) home.set(id, p.key);
    for (const url of linksIn(bodyOf(p)).filter(isLocal)) {
      const f = projectFiles().get(path.resolve(path.dirname(p.file), decodeURI(url.split("#")[0]!)));
      if (f && p.kind !== "reference") explain(f.path, p.key);
    }
  }
  for (const id of walkIds()) {
    const { files, steps } = locate(id), page = home.get(id);
    if (!page) { problem(`walk ${id} is on no page`); continue; }
    for (const f of files) if (f.path) explain(f.path, page);
    steps.forEach((at, step) => {
      for (const a of at) { const f = files.find((x) => x.id === a.file); if (f?.path) (lines[f.path] ??= []).push(...a.lines); }
      const [a, b] = at.map((x) => files.find((f) => f.id === x.file)?.path);
      if (a && b && a !== b && !calls.some((c) => c.from === a && c.to === b)) calls.push({ from: a, to: b, walk: id, step, page });
    });
  }
  return { calls, explained, lines };
});
export const explainers = (lang: Lang, file: string) => (graph().explained[file] ?? []).flatMap((k) => pageByKey(lang, k) ?? []);
export const folderList = (f: ProjectFile) =>
  readdirSync(f.full, { withFileTypes: true })
    .filter((e) => (!/^(\.env|__pycache__|\.git$|node_modules|\.next|\.venv)/.test(e.name) || e.name === ".env.example"))
    .sort((a, b) => Number(b.isDirectory()) - Number(a.isDirectory()) || a.name.localeCompare(b.name))
    .map((e) => ({ name: e.name + (e.isDirectory() ? "/" : ""), full: path.join(f.full, e.name) }));
