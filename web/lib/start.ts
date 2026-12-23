/** The texts of the page "Start here". The stages themselves come from guide 0. */
import type { Two } from "./i18n";
import { readYaml } from "./source";

type Block = { title: Two; text: Two };
export type Start = {
  title: Two; lead: Two; next: Two; finished: Two; page: Block; road: Block & { can: Two; here: Two };
  paths: { title: Two; list: { who: Two; do: Two; pages: string[] }[] };
  labs: Block & { link: Two; steps: { say: Two; code: string }[] };
  need: { title: Two; list: Two[] }; stuck: { title: Two; list: Two[] };
};
export const startTexts = () => readYaml<Start>("start.yaml");
