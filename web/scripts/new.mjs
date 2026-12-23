/** Makes a new page in both languages: pnpm new guides g21-nginx "Nginx"   or   pnpm new lessons/part-9-ship 46-backups "Backups" */
import { existsSync, mkdirSync, writeFileSync } from "node:fs";
import path from "node:path";

const [place = "", name = "", title = ""] = process.argv.slice(2), root = path.resolve(import.meta.dirname, "../..");
const stop = (text) => { console.error(text); process.exit(1); };
if (!/^(guides|deep-dives|lessons\/part-\d+-[\w-]+)$/.test(place) || !/^[a-z]*\d+-[a-z0-9-]+$/.test(name) || !title) stop('Use it like this: pnpm new guides g21-nginx "Nginx"');
const nr = Number(name.match(/\d+/)[0]);
const [en, bn] = place.startsWith("lessons") ? ["Lesson", "পাঠ"] : place === "guides" ? ["Guide", "গাইড"] : ["Deep dive", "গভীরে"];
const page = (kind, h) => `# ${kind} ${nr}: ${title}\n\n${h.map((x) => `## ${x}\n\n…\n`).join("\n")}`;
const files = [
  [path.join(root, place, `${name}.md`), page(en, ["What", "Why", "Picture", "Step by step", "Practice", "Remember"])],
  [path.join(root, "bn", place, `${name}.md`), page(bn, ["কী", "কেন", "ছবি", "ধাপে ধাপে", "অনুশীলন", "মনে রাখুন"])],
];
for (const [file] of files) if (existsSync(file)) stop(`${file} already exists`);
for (const [file, text] of files) {
  mkdirSync(path.dirname(file), { recursive: true });
  writeFileSync(file, text);
  console.log(`made ${path.relative(root, file)}`);
}
