/** Interactive pictures write English. On Bangla pages every text is looked up in content/interactive-bn.yaml. */
export type Dictionary = Record<string, string>;
const quote = (s: string) => s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");

/** "{}" in a key catches a changing part, "{1}" in the value puts it back. */
export function translator(words: Dictionary | null, missing?: (text: string) => void) {
  if (!words) return (text: string) => text;
  const exact = new Map<string, string>(), rules: [RegExp, string][] = [];
  for (const [k, v] of Object.entries(words)) {
    if (k.includes("{}")) rules.push([new RegExp(`^${k.split("{}").map(quote).join("(.+?)")}$`, "s"), v]);
    else exact.set(k.toLowerCase(), v);
  }
  const t = (text: string): string => {
    if (!/[A-Za-z]/.test(text) || /[\u0980-\u09ff]/.test(text)) return text;
    const core = text.trim(), put = (v: string) => text.replace(core, () => v);
    const hit = exact.get(core.toLowerCase());
    if (hit) return put(hit);
    for (const [rx, v] of rules) {
      const m = rx.exec(core);
      if (m) return put(v.replace(/\{(\d)\}/g, (_, n: string) => t(m[Number(n)] ?? "")));
    }
    missing?.(core);
    return text;
  };
  return t;
}
