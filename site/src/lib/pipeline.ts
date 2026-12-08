/** Build-time readers for pipeline data outside the content collections:
 *  curriculum coverage, domain names, and evidence-source metadata. All reads
 *  are from the git-tracked repo — the site is reproducible from the repo. */

import { readFileSync, existsSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { load } from "js-yaml";

const repoRoot = fileURLToPath(new URL("../../..", import.meta.url));
const p = (rel: string) => repoRoot + rel;

export interface CurriculumTopic {
  id: string;
  title: string;
  domain: string;
  priority?: string;
}

export function domainNames(): Record<string, string> {
  return load(readFileSync(p("curriculum/domains.yaml"), "utf8")) as Record<string, string>;
}

export function curriculumTopics(): CurriculumTopic[] {
  return load(readFileSync(p("curriculum/topics.yaml"), "utf8")) as CurriculumTopic[];
}

export function topicStates(): Record<string, { status: string }> {
  if (!existsSync(p("state/topics-state.yaml"))) return {};
  return (load(readFileSync(p("state/topics-state.yaml"), "utf8")) ?? {}) as Record<
    string,
    { status: string }
  >;
}

export { evidenceMeta } from "./evidence-meta.mjs";

export interface TopicState {
  status: string;
  next_review?: string;
  last_published?: string;
}

export function topicStateOf(id: string): TopicState | undefined {
  return (topicStates() as Record<string, TopicState>)[id];
}
