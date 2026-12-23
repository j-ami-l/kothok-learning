# Lesson 01: What is Kothok?

**Feature:** all · 📐 taught from the design

## What

Kothok is a website where a business makes its own **AI agent**. The agent answers the business's customers by **chat and voice**, in Bangla, English or a mix ("Banglish").

An *agent* here means: a program that reads a question, finds the answer in approved information, and replies.

Kothok starts with three kinds of business. We call each kind a **vertical**.

| Vertical | A customer asks | A wrong answer costs |
|---|---|---|
| E-commerce shop | "Dhaka delivery charge koto?" | An angry customer |
| Bank | "What does the card cost per year?" | Money and trust |
| Islamic knowledge site | "Is this halal?" | Religious harm |

## Why

Anyone can connect a chatbot to an AI model today. The problem is: **AI models invent things.** They say "delivery is 50 taka" in a confident voice when nobody ever told them the price.

So Kothok's special part is not the chat. It is **verification**: proof, before going live, that the agent answers correctly.

## Picture

<!-- viz:01 -->

```
 1 Sign up ─► 2 Give website/files ─► 3 System finds facts ─► 4 Owner approves
                                                                     │
 8 Website changes ◄─ 7 Customers ◄─ 6 Publish ◄─ 5 Test and score ◄─┘
      │                 chat + call        (only if it passes)
      └──► find what changed ──► approve ──► test again ──► publish
```

## Step by step: Rima's shop

1. Rima signs in with Google and makes a **workspace** (her private area).
2. She gives her website address and a price list PDF.
3. Kothok reads them and finds **facts**: `delivery inside Dhaka = 60 taka`.
4. It also says: "I found **no return policy**" and "your PDF says **80 taka**, your website says **60**".
5. Rima corrects this and approves.
6. Kothok plays many pretend customers. They ask normal questions, tricky questions, and questions with no answer.
7. She gets a **Readiness Score** from 0 to 100, and a list of failures.
8. She publishes. One line of code puts the chat box on her website.
9. When her prices change, Kothok notices, asks her, tests again, and only then changes the live agent.

## The rule that explains everything

> **If the agent does not know, it must say so and offer a human.**

The reply is `আমি নিশ্চিত নই, আপনাকে একজন প্রতিনিধির সাথে যুক্ত করছি।` You will see this rule again in search, prompts, tests and the score.

## In Kothok

- The full idea: [blueprint.md](../../../kothok/docs/00-overview/blueprint.md)
- Why these three verticals: [ADR-0002](../../../kothok/docs/03-decisions/adr/0002-direct-to-business-three-verticals.md)
- Rules per vertical in code: [verticals/](../../../kothok/backend/app/verticals/ecommerce.py)

## Follow the code

Watch the lines connect. Press **Play**, or go step by step. Click a box to see all of that file's code used here.

<!-- viz:w-01 -->

## Practice

- 🟢 Write three questions a customer would ask a shop you know. Mark each one: can the website answer it?
- 🟡 For one of them, write what a *bad* AI would invent, and what Kothok should say.
- 🔴 A competitor says: "Our bot answers 100% of questions." Explain in three sentences why that can be worse than 80%.

## Check yourself

<details><summary>What is Kothok's special part, compared with a normal chatbot?</summary>

Verification. It tests the agent before customers meet it, and tests again after every change.
</details>
<details><summary>Why must the owner approve facts?</summary>

Websites contain old and wrong text. The computer can find a price, but only a person knows which one is true.
</details>

## Summary

Kothok turns a business's own content into an AI agent for chat and voice. It proves the agent is right before publishing, and proves it again after changes. When it does not know, it says so.

---

[Syllabus](../../SYLLABUS.md) · [02 How programs talk](../part-0-big-picture/02-how-programs-talk.md) →
