"use client";
import type { ReactNode } from "react";
import { useDone } from "./browser";
import { SiteLink } from "./SiteLink";

/** A link inside a text. With `mark` it shows a tick when that lesson is finished. */
export function CourseLink({ href, mark, children }: { href: string; mark?: string; children: ReactNode }) {
  const { list } = useDone();
  return <SiteLink href={href} className={mark && list.includes(mark) ? "ok" : undefined}>{children}</SiteLink>;
}
