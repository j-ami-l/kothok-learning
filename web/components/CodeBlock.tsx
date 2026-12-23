import { TEXT, type Lang } from "@/lib/i18n";
import { CopyButton } from "./CopyButton";

export function CodeBlock({ lines, drawing, lang }: { lines: string[]; drawing: boolean; lang: Lang }) {
  const x = TEXT[lang];
  return (
    <div className={drawing ? "code draw" : "code"}>
      <pre tabIndex={0}><code dangerouslySetInnerHTML={{ __html: lines.join("\n") }} /></pre>
      {!drawing && <CopyButton copy={x.copy} copied={x.copied} selected={x.selected} />}
    </div>
  );
}
