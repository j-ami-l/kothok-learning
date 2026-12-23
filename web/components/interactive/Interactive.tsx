"use client";
import { useMemo, type ComponentType, type ReactNode } from "react";
import { translator, type Dictionary } from "@/lib/interactive";
import { AnswerBudget, AnswerStream, CacheKeys, Chunks, Crowd, Gates, JoinLists, MeaningMap, Percentiles, Releases, RowSecurity, States } from "./ideas";
import { BuildLayers, BundleBudget, BundleSquares, ConnectionQueue, CookRace, HelperRace, LoadCharts, PageLoad, PageSizes, RealNumbers } from "./measures";
import { TITLES, type Name } from "./names";
import { Title, Words } from "./parts";

const ALL: Record<Name, ComponentType> = {
  "07-layers": BuildLayers, "10-race": CookRace, "13-rls": RowSecurity, "19-chunk": Chunks, "21-releases": Releases, "22-rrf": JoinLists, "24-stream": AnswerStream,
  "26-budget": AnswerBudget, "26-percentiles": Percentiles, "27-race": HelperRace, "28-cache": CacheKeys, "32-gates": Gates, "35-budget": BundleBudget, "37-states": States,
  "d1-numbers": RealNumbers, "d2-queue": ConnectionQueue, "d2-chart": LoadCharts, "d3-waterfall": PageLoad, "d4-squares": BundleSquares, "d4-pages": PageSizes,
  "g04-crowd": Crowd, "g10-map": MeaningMap,
};

export function Interactive({ id, words, children, missing }: { id: string; words: Dictionary | null; children?: ReactNode; missing?: (text: string) => void }) {
  const t = useMemo(() => translator(words, missing), [words, missing]), Picture = ALL[id as Name];
  return <Words value={t}><Title value={TITLES[id as Name]}><figure className="viz widget" id={`pic-${id}`}><Picture />{children}</figure></Title></Words>;
}
