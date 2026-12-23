/** Where the content is on disk, and a small memory so that each file is read once per build. */
import { existsSync, readFileSync, statSync } from "node:fs";
import path from "node:path";
import { parse } from "yaml";

export const WEB = process.cwd();
export const COURSE = path.dirname(WEB); // kothok-learning
export const WORKSPACE = path.dirname(COURSE); // the folder with kothok and kothok-learning
export const CONTENT = path.join(WEB, "content");

/** Everything wrong with the content. `pnpm check` fails when this is not empty. */
const problems = new Set<string>();
export const problem = (text: string) => void problems.add(text);
export const allProblems = () => [...problems];

const DEV = process.env.NODE_ENV === "development";
/** Remember results. While developing, forget them after a second so that a changed text shows up. */
export function memo<A extends unknown[], R>(fn: (...args: A) => R): (...args: A) => R {
  const seen = new Map<string, { at: number; value: R }>();
  return (...args) => {
    const key = JSON.stringify(args);
    const old = seen.get(key);
    if (old && (!DEV || Date.now() - old.at < 1000)) return old.value;
    const value = fn(...args);
    seen.set(key, { at: Date.now(), value });
    return value;
  };
}
export const read = memo((file: string) => readFileSync(file, "utf8"));
export const readYaml = <T>(...parts: string[]): T => parse(read(path.join(CONTENT, ...parts))) as T;
export const isFile = (p: string) => existsSync(p) && statSync(p).isFile();
export const isFolder = (p: string) => existsSync(p) && statSync(p).isDirectory();
