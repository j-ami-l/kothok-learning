/** Markdown becomes React elements. Pictures, word help and links to files are added here. */
import path from "node:path";
import type { List, Nodes, PhrasingContent, RootContent, Table } from "mdast";
import { Fragment, type ReactNode } from "react";
import remarkGfm from "remark-gfm";
import remarkParse from "remark-parse";
import { unified } from "unified";
import { CodeBlock } from "@/components/CodeBlock";
import { CourseLink } from "@/components/CourseLink";
import { Mermaid } from "@/components/Mermaid";
import { Picture } from "@/components/Picture";
import { Term } from "@/components/Term";
import { bodyOf, glossary, pageByFile, type Page, type Word } from "./course";
import { fileHref, projectFiles, type ProjectFile } from "./files";
import { highlight } from "./highlight";
import { TEXT, type Lang } from "./i18n";
import { COURSE, memo, problem, read } from "./source";

const parser = unified().use(remarkParse).use(remarkGfm);
const parse = (text: string) => parser.parse(text).children;
export const slug = (t: string) => t.toLowerCase().replace(/[^\p{L}\p{N}_\u0980-\u09ff]+/gu, "-").replace(/^-|-$/g, "");
/** The same #names as GitHub makes, because links inside the project documents use them. */
const githubSlug = (t: string) => t.toLowerCase().trim().replace(/[^\p{L}\p{M}\p{N}_\- ]/gu, "").replace(/ /g, "-");
export const textOf = (n: Nodes): string => ("value" in n ? (n.type === "html" ? "" : n.value) : "children" in n ? n.children.map((c) => textOf(c as Nodes)).join("") : "");

type Part = { ask: string; text: string } | { ask: null; text: string };
/** Questions with a hidden answer are written as <details>. Everything else is normal Markdown. */
function parts(text: string): Part[] {
  const out: Part[] = [];
  let rest: string[] = [], ask: string | null = null, code = false;
  const close = () => { if (rest.join("").trim()) out.push({ ask, text: rest.join("\n") } as Part); rest = []; };
  for (const line of text.split("\n")) {
    if (/^\s*```/.test(line)) code = !code;
    const open = code ? null : /^<details><summary>(.*?)<\/summary>(.*)$/.exec(line);
    if (open) { close(); ask = open[1]!; rest = [open[2]!]; }
    else if (!code && ask !== null && line.includes("</details>")) { rest.push(line.replace("</details>", "")); close(); ask = null; }
    else rest.push(line);
  }
  close();
  return out;
}

const LEVEL: Record<string, "basic" | "medium" | "deep"> = { "🟢": "basic", "🟡": "medium", "🔴": "deep" };
export type Heading = { id: string; text: string; depth: number };

class Reader {
  heads: Heading[] = [];
  private seen = new Set<string>();
  private words: (Word & { rx: RegExp })[];
  private names = new Map<string, number>();
  /** `doc`: a document of the project itself. It is shown as it is: no word help, no lesson marks. */
  constructor(private page: Page, private lang: Lang, private doc = false) {
    // Word help: the first time a word of the glossary appears, but not in its own lesson
    this.words = page.kind === "reference" ? [] : glossary(lang)
      .filter((w) => w.word.length > 2 && w.key !== page.key)
      .sort((a, b) => b.word.length - a.word.length)
      .map((w) => ({ ...w, rx: new RegExp(`(?<!\\w|\\w-)${w.word.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")}(?!\\w|-\\w)`, /^[A-Z]{2}/.test(w.word) ? "" : "i") }));
  }

  private anchor(text: string) {
    if (!this.doc) return slug(text);
    const name = githubSlug(text), n = this.names.get(name) ?? 0;
    this.names.set(name, n + 1);
    return n ? `${name}-${n}` : name;
  }

  private withHelp(text: string): ReactNode {
    for (const w of this.words) {
      if (this.seen.has(w.word)) continue;
      const m = w.rx.exec(text);
      if (!m) continue;
      this.seen.add(w.word);
      return <>{text.slice(0, m.index)}<Term word={w.word} meaning={w.meaning} href={w.href} open={TEXT[this.lang].openLesson}>{m[0]}</Term>{text.slice(m.index + m[0].length)}</>;
    }
    return text;
  }

  inline(nodes: PhrasingContent[], help = false): ReactNode {
    return nodes.map((n, i) => {
      switch (n.type) {
        case "text": return <Fragment key={i}>{help ? this.withHelp(n.value) : n.value}</Fragment>;
        case "strong": return <strong key={i}>{this.inline(n.children)}</strong>;
        case "emphasis": return <em key={i}>{this.inline(n.children)}</em>;
        case "delete": return <del key={i}>{this.inline(n.children)}</del>;
        case "inlineCode": return <code key={i}>{n.value}</code>;
        case "break": return <br key={i} />;
        case "link": return <Fragment key={i}>{this.link(n.url, this.inline(n.children))}</Fragment>;
        case "html":
          if (/^<br\s*\/?>$/i.test(n.value)) return <br key={i} />;
          if (this.doc) return n.value.startsWith("<!--") ? null : <Fragment key={i}>{n.value}</Fragment>; // <a place to fill in> in a template
      }
      if (this.doc) return <Fragment key={i}>{textOf(n)}</Fragment>;
      problem(`${path.relative(COURSE, this.page.file)}: cannot show "${n.type}" in a text`);
      return null;
    });
  }

  private link(url: string, label: ReactNode): ReactNode {
    if (/^(https?:|mailto:)/.test(url)) return <a href={url} target="_blank" rel="noopener">{label}</a>;
    const [file = "", hash = ""] = url.split("#");
    if (!file) return <a href={`#${hash}`}>{label}</a>;
    const target = path.resolve(path.dirname(this.page.file), decodeURI(file)), end = hash ? `#${hash}` : "";
    const page = pageByFile(this.lang, target);
    if (page) return <CourseLink href={page.href + end} mark={this.page.key === "g00" ? page.key : undefined}>{label}</CourseLink>;
    if (target === path.join(COURSE, "README.md")) return <CourseLink href={`/${this.lang}/`}>{label}</CourseLink>;
    const f = projectFiles().get(target);
    if (f) return <CourseLink href={fileHref(this.lang, f) + end}>{label}</CourseLink>;
    if (this.doc) return label;
    problem(`${path.relative(COURSE, this.page.file)}: link to ${file} not found`);
    return label;
  }

  private async list(n: List, top: boolean): Promise<ReactNode> {
    const items = await Promise.all(n.children.map(async (item, i) => {
      const [first, ...rest] = item.children;
      let level: "basic" | "medium" | "deep" | undefined, head: ReactNode = null;
      if (first?.type === "paragraph") {
        const start = first.children[0];
        if (start?.type === "text" && !this.doc) {
          const sign = [...start.value][0] ?? "";
          level = LEVEL[sign];
          if (level) start.value = start.value.slice(sign.length).trimStart();
        }
        head = this.inline(first.children, top);
      }
      const more = await this.blocks(first?.type === "paragraph" ? rest : item.children, false);
      return level
        ? <li key={i} className={`lvl ${level}`}><b className="tag">{TEXT[this.lang].levels[level]}</b> {head}{more}</li>
        : <li key={i} className={typeof item.checked === "boolean" ? (item.checked ? "box ticked" : "box") : undefined}>{head}{more}</li>;
    }));
    return n.ordered ? <ol start={n.start && n.start !== 1 ? n.start : undefined}>{items}</ol> : <ul>{items}</ul>;
  }

  private table(n: Table): ReactNode {
    const [head, ...rows] = n.children, titles = head?.children.some((c) => c.children.length);
    return (
      <div className="table" tabIndex={0} role="region" aria-label="Table"><table>
        {titles && <thead><tr>{head!.children.map((c, i) => <th key={i} scope="col">{this.inline(c.children)}</th>)}</tr></thead>}
        <tbody>{rows.map((r, i) => <tr key={i}>{r.children.map((c, k) => <td key={k}>{this.inline(c.children, true)}</td>)}</tr>)}</tbody>
      </table></div>
    );
  }

  async blocks(nodes: RootContent[], top = true): Promise<ReactNode[]> {
    const out: ReactNode[] = [];
    // One after the other: word help marks the first place on the page
    for (let i = 0; i < nodes.length; i++) {
      const n = nodes[i]!;
      out.push(<Fragment key={i}>{await this.block(n, top, nodes[i + 1], () => i++)}</Fragment>);
    }
    return out;
  }

  private async block(n: RootContent, top: boolean, next: RootContent | undefined, skip: () => void): Promise<ReactNode> {
    switch (n.type) {
      case "paragraph": return <p>{this.inline(n.children, top)}</p>;
      case "heading": {
        const text = textOf(n), id = this.anchor(text), H = `h${n.depth}` as "h1" | "h2" | "h3" | "h4";
        this.heads.push({ id, text, depth: n.depth });
        return <H id={id}>{this.inline(n.children)}</H>;
      }
      case "list": return this.list(n, top);
      case "table": return this.table(n);
      case "blockquote": return <blockquote>{await this.blocks(n.children as RootContent[], false)}</blockquote>;
      case "thematicBreak": return <hr />;
      case "code":
        if (n.lang === "mermaid") return <Mermaid source={n.value} x={TEXT[this.lang]} />;
        return <CodeBlock lines={await highlight(n.value, n.lang ?? "")} drawing={!n.lang} lang={this.lang} />;
      case "html": {
        const id = /^<!-- viz:([\w-]+) -->/.exec(n.value)?.[1];
        if (!id && this.doc) return n.value.startsWith("<!--") ? null : <p>{n.value}</p>;
        if (!id) { if (!n.value.startsWith("<!--")) problem(`${path.relative(COURSE, this.page.file)}: HTML is not shown: ${n.value.slice(0, 40)}`); return null; }
        // A drawing made of letters right after a picture is its text version
        const plain = next?.type === "code" && !next.lang ? next.value : undefined;
        if (plain) skip();
        return <Picture id={id} lang={this.lang} plain={plain} />;
      }
      default:
        if (this.doc) return <p>{textOf(n)}</p>;
        problem(`${path.relative(COURSE, this.page.file)}: cannot show "${n.type}"`);
        return null;
    }
  }

  async read(text: string): Promise<ReactNode[]> {
    const out: ReactNode[] = [];
    for (const [i, part] of parts(text).entries()) {
      if (part.ask === null) { out.push(<Fragment key={i}>{await this.blocks(parse(part.text))}</Fragment>); continue; }
      const q = parse(part.ask)[0];
      out.push(<details key={i} className="ask"><summary>{q?.type === "paragraph" ? this.inline(q.children) : part.ask}</summary><div>{await this.blocks(parse(part.text), false)}</div></details>);
    }
    return out;
  }
}

export async function renderPage(page: Page, lang: Lang) {
  const reader = new Reader(page, lang);
  const body = await reader.read(bodyOf(page));
  return { body, heads: reader.heads };
}

export const isMarkdown = (file: { path: string; folder: boolean }) => !file.folder && file.path.endsWith(".md");
/** A Markdown file of the project, drawn as a document. */
export async function renderDocument(file: ProjectFile, lang: Lang) {
  const text = read(file.full).replace(/\r\n/g, "\n"), front = /^---\n([\s\S]*?)\n---\n/.exec(text), title = path.basename(file.path);
  const reader = new Reader({ key: "", kind: "reference", slug: "", title, group: "", file: file.full, href: "" }, lang, true);
  const body = await reader.read(front ? text.slice(front[0].length) : text);
  return { body, heads: reader.heads, front: front?.[1], title: reader.heads.find((h) => h.depth === 1)?.text };
}

/** Plain text for the search and for the description of a page. */
export const plainPage = memo((lang: Lang, page: Page) => {
  const heads: string[] = [], text: string[] = [];
  let about = "";
  const walk = (nodes: RootContent[]) => {
    for (const n of nodes) {
      if (n.type === "heading") heads.push(textOf(n));
      if (n.type === "code" && !n.lang) { text.push(n.value.replace(/[─│┌┐└┘├┤┬┴►▼▲◄█■▏▎▁▂▃▄▅▆▇]+/g, " ")); continue; }
      if (n.type === "table") { for (const r of n.children) text.push(r.children.map(textOf).join(" ")); continue; }
      if (n.type === "list") { for (const item of n.children) text.push(textOf(item)); continue; }
      const t = textOf(n as Nodes);
      if (!about && heads.length === 1 && n.type === "paragraph") about = t;
      text.push(t);
    }
  };
  for (const part of parts(bodyOf(page))) { if (part.ask) text.push(part.ask); walk(parse(part.text)); }
  const all = text.join(" ").replace(/\s+/g, " ").trim().normalize("NFC");
  const short = (about || all).replace(/\s+/g, " ");
  return { heads, text: all, about: short.length > 160 ? short.slice(0, 157).replace(/\s\S*$/, "") + "…" : short };
});
