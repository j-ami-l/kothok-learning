/** All interactive pictures and their titles. Interactive.tsx must have a component for each: TypeScript checks it. */
export const TITLES = {
  "07-layers": "Which layers must be built again?",
  "10-race": "One cook, three pots",
  "13-rls": "Who can see which row?",
  "19-chunk": "Where would you cut this text?",
  "21-releases": "Which value is true in which release?",
  "22-rrf": "Join two lists by place",
  "24-stream": "The same answer, two feelings",
  "26-budget": "Where does one voice turn spend its time?",
  "26-percentiles": "Why the average lies",
  "27-race": "The same four helpers, two ways",
  "28-cache": "Will the cache find it?",
  "32-gates": "Can this agent be published?",
  "35-budget": "Can you stay under 50 KB?",
  "37-states": "Be the customer",
  "d1-numbers": "p50 for four real addresses",
  "d2-chart": "More people: what happens to waiting and to work?",
  "d2-queue": "15 connections, and a waiting line",
  "d3-waterfall": "Opening the Sources page",
  "d4-pages": "First load of each page",
  "d4-squares": "How small does it get?",
  "g04-crowd": "Many people come at the same moment",
  "g10-map": "A map of meaning",
} as const;
export type Name = keyof typeof TITLES;
export const INTERACTIVE: readonly string[] = Object.keys(TITLES);
