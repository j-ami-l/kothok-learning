import type { ReactNode } from "react";
import { ThemeScript } from "@/components/ThemeScript";
import "../globals.css";

export default function StartLayout({ children }: { children: ReactNode }) {
  return <html lang="en" suppressHydrationWarning><head><ThemeScript /></head><body className="choose">{children}</body></html>;
}
