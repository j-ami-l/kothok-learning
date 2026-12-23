import { pageByKey } from "@/lib/course";
import { fileByPath, fileHref, graph, type Call, type ProjectFile } from "@/lib/files";
import { TEXT, type Lang } from "@/lib/i18n";
import { SiteLink } from "./SiteLink";

const W = 250, H = 48, GAP = 96, ROW = 60;
const short = (path: string) => { const t = path.split("/").slice(-2).join("/"); return t.length > 28 ? `…${t.slice(-27)}` : t; };

/** Left: files that use this one. Right: files that this one uses. Taken from the code walks. */
export function FileConnections({ lang, file }: { lang: Lang; file: ProjectFile }) {
  const x = TEXT[lang], { calls } = graph(), from = calls.filter((c) => c.to === file.path), to = calls.filter((c) => c.from === file.path);
  if (!from.length && !to.length) return null;
  const rows = Math.max(from.length, to.length, 1), height = rows * ROW + 34, mid = 30 + (rows * ROW - (ROW - H)) / 2, width = W * 3 + GAP * 2 + 8;
  const col = (i: number) => 4 + i * (W + GAP), y = (i: number, n: number) => 30 + ((rows - n) * ROW) / 2 + i * ROW;
  const box = (path: string, i: number, n: number, c: number) => {
    const f = fileByPath(path), inside = <g className="node k-program"><rect x={col(c)} y={y(i, n)} width={W} height={H} rx="8" /><text x={col(c) + W / 2} y={y(i, n) + 29} className="mono">{short(path)}</text></g>;
    return f ? <SiteLink key={path} href={fileHref(lang, f)} aria-label={path}>{inside}</SiteLink> : inside;
  };
  const row = (c: Call, path: string) => { const f = fileByPath(path), page = pageByKey(lang, c.page); return <li key={path}>{f ? <SiteLink href={fileHref(lang, f)}><code>{path}</code></SiteLink> : <code>{path}</code>}{page && <small><SiteLink href={`${page.href}#pic-${c.walk}`}>{x.seeWalk}: {page.title}</SiteLink></small>}</li>; };
  return (
    <>
      <figure className="viz connections">
        <figcaption>{x.fileMap}</figcaption>
        <div className="scroll" tabIndex={0} role="region" aria-label={x.scroll}><svg className="seen" viewBox={`0 0 ${width} ${height}`} style={{ "--w": `${width}px` }} role="group" aria-label={x.fileMap}>
          <defs><marker id="fc" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="12" markerHeight="12" markerUnits="userSpaceOnUse" orient="auto"><path d="M0 .8 7 4 0 7.2z" /></marker></defs>
          {from.length > 0 && <text className="elabel" x={col(0) + W / 2} y="16">{x.calledBy}</text>}{to.length > 0 && <text className="elabel" x={col(2) + W / 2} y="16">{x.calls}</text>}
          {from.map((c, i) => { const a = y(i, from.length) + H / 2; return <path key={c.from} className="edge flowing" markerEnd="url(#fc)" d={`M${col(0) + W} ${a}C${col(0) + W + 50} ${a} ${col(1) - 50} ${mid} ${col(1)} ${mid}`} />; })}
          {to.map((c, i) => { const b = y(i, to.length) + H / 2; return <path key={c.to} className="edge flowing" markerEnd="url(#fc)" d={`M${col(1) + W} ${mid}C${col(1) + W + 50} ${mid} ${col(2) - 50} ${b} ${col(2)} ${b}`} />; })}
          {from.map((c, i) => box(c.from, i, from.length, 0))}
          <g className="node k-knowledge"><rect x={col(1)} y={mid - H / 2} width={W} height={H} rx="8" /><text x={col(1) + W / 2} y={mid + 5} className="mono">{short(file.path)}</text></g>
          {to.map((c, i) => box(c.to, i, to.length, 2))}
        </svg></div>
      </figure>
      <div className="links">
        <section><h2>{x.calledBy}</h2>{from.length ? <ul>{from.map((c) => row(c, c.from))}</ul> : <p className="note">{x.nobody}</p>}</section>
        <section><h2>{x.calls}</h2>{to.length ? <ul>{to.map((c) => row(c, c.to))}</ul> : <p className="note">{x.nobody}</p>}</section>
      </div>
    </>
  );
}
