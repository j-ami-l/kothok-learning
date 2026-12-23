/** Coloured code. Colours are CSS classes, so light and dark need no second copy. */
import path from "node:path";
import { createCssVariablesTheme, createHighlighter, type Highlighter } from "shiki";

const LANGUAGES = ["python", "sql", "javascript", "typescript", "tsx", "bash", "yaml", "json", "toml", "docker", "html", "css", "ini", "make", "diff"] as const;
const BY_END: Record<string, string> = {
  ".py": "python", ".sql": "sql", ".js": "javascript", ".mjs": "javascript", ".ts": "typescript", ".tsx": "tsx", ".sh": "bash", ".yml": "yaml", ".yaml": "yaml",
  ".json": "json", ".jsonl": "json", ".toml": "toml", ".html": "html", ".css": "css", ".ini": "ini", ".example": "bash",
};
const SHORT: Record<string, string> = { py: "python", js: "javascript", ts: "typescript", sh: "bash", yml: "yaml", dockerfile: "docker" };
export const languageOf = (file: string) => {
  const name = path.basename(file);
  return /^Dockerfile/.test(name) ? "docker" : name === "Makefile" ? "make" : (BY_END[path.extname(name)] ?? "");
};
const CLASS: Record<string, string> = {
  keyword: "tk", string: "ts", "string-expression": "ts", comment: "tc", function: "tf", constant: "tn", parameter: "", punctuation: "", link: "ts",
};
let ready: Promise<Highlighter> | undefined;
const escape = (t: string) => t.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");

/** One HTML text per line. */
export async function highlight(code: string, language: string): Promise<string[]> {
  const lang = SHORT[language] ?? language;
  if (!(LANGUAGES as readonly string[]).includes(lang)) return code.split("\n").map(escape);
  const theme = createCssVariablesTheme({ name: "site", variablePrefix: "--s-", fontStyle: false });
  ready ??= createHighlighter({ themes: [theme], langs: [...LANGUAGES] });
  const { tokens } = (await ready).codeToTokens(code, { lang: lang as (typeof LANGUAGES)[number], theme: "site" });
  return tokens.map((line) =>
    line.map((t) => {
      const cls = CLASS[/token-([\w-]+)/.exec(t.color ?? "")?.[1] ?? ""];
      return cls && t.content.trim() ? `<i class="${cls}">${escape(t.content)}</i>` : escape(t.content);
    }).join(""),
  );
}
