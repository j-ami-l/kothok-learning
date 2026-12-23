import { Picture } from "@/components/Picture";
import { ContinueLink, Stops } from "@/components/Progress";
import { SiteLink } from "@/components/SiteLink";
import { groups, pageByKey, pages, road } from "@/lib/course";
import { TEXT, type Lang } from "@/lib/i18n";
import { meta } from "@/lib/site";

type Props = { params: Promise<{ lang: string }> };
export async function generateMetadata({ params }: Props) {
  const lang = (await params).lang as Lang;
  return meta(lang, "", TEXT[lang].start, TEXT[lang].tagline);
}

export default async function Home({ params }: Props) {
  const lang = (await params).lang as Lang, x = TEXT[lang], bn = lang === "bn";
  const link = (key: string) => pageByKey(lang, key)!.href, n = (kind: string) => pages(lang).filter((p) => p.kind === kind).length;
  const way = [...new Map(road(lang).map(({ page }) => [page.key, { key: page.key, title: page.title, href: page.href }])).values()];
  const [lessons, guides, dives] = [n("lessons"), n("guides") - 1, n("deep-dives")];
  return (
    <div className="home">
      <div className="hero">
        <p className="ask-bn" lang="bn">ঢাকার ভিতরে ডেলিভারি চার্জ কত?</p>
        <h1>{bn ? "একটা প্রশ্নের পিছু নিয়ে পুরো Kothok ঘুরে দেখুন" : "Follow one question through the whole of Kothok"}</h1>
        <p>{bn
          ? `কাস্টমার জানতে চায় ঢাকার ভেতরে ডেলিভারির খরচ কত। প্রায় এক সেকেন্ডে সে সত্যি উত্তর পায়, সাথে উৎস। মাঝখানে যা যা ঘটে, এই কোর্স তার সবটা বোঝায়: ${lessons}টা পাঠ, টুলের ${guides}টা গাইড (শূন্য থেকে গভীর), ${dives}টা গভীর পাতা, আর ছোট একটা Kothok, যেটা আপনি ভাঙতে আর ঠিক করতে পারেন।`
          : `A customer asks what delivery inside Dhaka costs. In about a second they get a true answer with its source. This course explains everything that happens in between: ${lessons} lessons, ${guides} tool guides from zero to deep, ${dives} deep dives, and a small Kothok you can break and repair.`}</p>
        <p className="go">
          <ContinueLink way={way} label={x.continue} first={{ href: link("01"), title: bn ? "পাঠ 1 দিয়ে শুরু করুন" : "Start with lesson 1" }} />{" "}
          <SiteLink href={link("g00")}>{x.road}</SiteLink>{" "}
          <SiteLink href={link("g19")}>{bn ? "নিজের প্রথম backend বানান" : "Build your first backend"}</SiteLink>{" "}
          <SiteLink href={link("d6")}>{bn ? "সব সংযোগ দেখুন" : "See every connection"}</SiteLink>
        </p>
      </div>
      <Picture id="home" lang={lang} />
      <h2>{bn ? "পথটা" : "The route"}</h2>
      <p className="lead">{bn
        ? <>পথটা তথ্যের সাথে চলে: আগে কীভাবে বানাই, তারপর জ্ঞান ভেতরে যায়, উত্তর বের হয়, দ্রুত হয়, ঠিক বলে প্রমাণিত হয়, আর কাস্টমারের কাছে পৌঁছায়। FastAPI, database, Redis বা Docker নতুন লাগে? <SiteLink href={link("g00")}>নতুনদের পথ</SiteLink> ধরে চলুন: সেখানে টুলের গাইডগুলো পাঠের মাঝে মাঝে, ঠিক ক্রমে বসানো।</>
        : <>It follows the data: first how we build, then knowledge goes in, an answer comes out, it gets fast, it is proved right, and it reaches customers. New to FastAPI, databases, Redis or Docker? Follow <SiteLink href={link("g00")}>the beginner&apos;s road</SiteLink>: it puts the tool guides between the lessons, in the right order.</>}</p>
      <div className="parts">{groups(lang).filter((g) => g.kind !== "reference").map((g) => (
        <section key={g.title} className="part"><h3>{g.title}</h3><p>{g.question}</p><Stops pages={g.pages.map(({ key, title, href }) => ({ key, title, href }))} /></section>
      ))}</div>
    </div>
  );
}
