/** Code walks: content/walks/*.yaml names lines by their text, and this file finds them in the real code. */
import { readdirSync } from "node:fs";
import path from "node:path";
import { highlight, languageOf } from "./highlight";
import { pick, type Lang, type Two } from "./i18n";
import { CONTENT, isFile, memo, problem, read, readYaml, WORKSPACE } from "./source";

type SourceFile = { role: Two; path?: string; show?: string[]; example?: string; text?: string };
type Source = { title: Two; files: Record<string, SourceFile>; steps: { at: { file: string; line: string; more?: number }[]; now?: string; text: Two }[] };
type Found = { id: string; name: string; path: string | null; lines: string[]; shown: [number, number][] };
export type WalkLine = { no: number; pad: number; html: string };
export type WalkFile = { id: string; name: string; role: string; path: string | null; first: number; blocks: { gap: boolean; lines: WalkLine[] }[] };
export type WalkStep = { at: { file: string; lines: number[] }[]; now: string; text: string };
export type Walk = { id: string; title: string; files: WalkFile[]; steps: WalkStep[] };

export const walkIds = memo(() => readdirSync(path.join(CONTENT, "walks")).map((f) => f.replace(".yaml", "")).sort());
const source = (id: string) => readYaml<Source>("walks", `${id}.yaml`);

/** The files and line numbers of a walk. The same in every language. */
export const locate = memo((id: string): { files: Found[]; steps: WalkStep["at"][] } => {
  const src = source(id);
  const find = (lines: string[], text: string, from = 0, among?: Set<number>) => {
    for (let i = from; i < lines.length; i++) if (lines[i]!.includes(text) && (!among || among.has(i + 1))) return i;
    problem(`walk ${id}: not found in the file: ${text}`);
    return Math.min(from, lines.length - 1);
  };
  const files = Object.entries(src.files).map(([key, f]): Found => {
    if (!f.path) {
      const lines = (f.text ?? "").replace(/\n$/, "").split("\n");
      return { id: key, name: f.example ?? key, path: null, lines, shown: [[1, lines.length]] };
    }
    const full = path.join(WORKSPACE, f.path);
    if (!isFile(full)) { problem(`walk ${id}: no file ${f.path}`); return { id: key, name: key, path: null, lines: [""], shown: [[1, 1]] }; }
    // Notes for the checking tools only distract here
    const lines = read(full).replace(/\n$/, "").split("\n").map((l) => l.replace(/\s+# (noqa: \w+|type: ignore\S*)$/, ""));
    let at = 0;
    const shown = (f.show ?? []).map((range): [number, number] => {
      const cut = range.indexOf(" .. ");
      const a = find(lines, (cut < 0 ? range : range.slice(0, cut)).trim(), at);
      const b = cut < 0 ? a : find(lines, range.slice(cut + 4).trim(), a);
      at = b + 1;
      return [a + 1, b + 1];
    });
    return { id: key, name: path.basename(f.path), path: f.path, lines, shown };
  });
  // two files with the same name also show their folder
  const names = files.map((f) => f.name);
  for (const f of files) if (f.path && names.filter((n) => n === f.name).length > 1) f.name = f.path.split("/").slice(-2).join("/");
  const steps = src.steps.map((s) => s.at.flatMap((a) => {
    const f = files.find((x) => x.id === a.file);
    if (!f) { problem(`walk ${id}: unknown file ${a.file}`); return []; }
    const among = new Set(f.shown.flatMap(([x, y]) => Array.from({ length: y - x + 1 }, (_, i) => x + i)));
    const start = find(f.lines, a.line, 0, among) + 1;
    return [{ file: a.file, lines: Array.from({ length: (a.more ?? 0) + 1 }, (_, i) => start + i).filter((n) => among.has(n)) }];
  }));
  return { files, steps };
});

const indent = (t: string) => t.length - t.trimStart().length;

export const walk = memo(async (id: string, lang: Lang): Promise<Walk> => {
  const src = source(id), found = locate(id);
  const files = await Promise.all(found.files.map(async (f): Promise<WalkFile> => {
    const html = await highlight(f.lines.join("\n"), languageOf(f.name));
    const blocks = f.shown.map(([a, b], n) => {
      const part = f.lines.slice(a - 1, b), least = Math.min(...part.filter((t) => t.trim()).map(indent), 99);
      return {
        gap: n > 0 || (a > 1 && !!f.path),
        lines: part.map((t, i) => ({ no: a + i, pad: Math.max(0, indent(t) - least), html: (html[a - 1 + i] ?? "").replace(/^((?:<i class="t\w">)?)\s+/, "$1") })),
      };
    });
    return { id: f.id, name: f.name, role: pick(src.files[f.id]?.role, lang), path: f.path, first: f.shown[0]?.[0] ?? 1, blocks };
  }));
  return { id, title: pick(src.title, lang), files, steps: found.steps.map((at, i) => ({ at, now: src.steps[i]?.now ?? "", text: pick(src.steps[i]?.text, lang) })) };
});
