"use client";
import { useRouter } from "next/navigation";
import { useEffect } from "react";
import { store } from "./browser";

export function GoToLanguage() {
  const router = useRouter();
  useEffect(() => {
    const saved = store.get<string>("lang", "");
    router.replace(saved === "bn" || (!saved && navigator.language.startsWith("bn")) ? "/bn/" : "/en/");
  }, [router]);
  return null;
}
/** Remembers the language of the last page. */
export function KeepLanguage({ lang }: { lang: string }) {
  useEffect(() => store.set("lang", lang), [lang]);
  return null;
}
