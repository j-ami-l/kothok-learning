import Link from "next/link";
import { GoToLanguage } from "@/components/GoToLanguage";
import { meta } from "@/lib/site";

export const metadata = { ...meta("en", "", "Learn Kothok", "How a verified AI voice and chat agent is built, from zero to deep. In English and Bangla."), title: "Learn Kothok · কথক শিখুন" };

/** The first address of the site. It sends you on in your language; without JavaScript you choose yourself. */
export default function Start() {
  return (
    <main>
      <GoToLanguage />
      <p className="ask-bn" lang="bn">কথক</p>
      <h1>Learn Kothok</h1>
      <p className="go"><Link className="btn" href="/en/">English</Link> <Link className="btn" href="/bn/" lang="bn">বাংলা</Link></p>
    </main>
  );
}
