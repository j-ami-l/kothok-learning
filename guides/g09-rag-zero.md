# Guide 9: RAG from zero

**For:** beginners, no AI knowledge needed · **Practice:** mini-kothok, lab `prompt`

## What

**RAG** means *Retrieval-Augmented Generation*. In easy words: **search first, then write.** Before the AI model answers, we search in the shop's own approved texts and give the best pieces to the model.

## Why

A language model has read a large part of the internet, but it has never read **your** shop's price list. If you ask it, it does not say "I don't know". It writes something that sounds right. For a shop this is dangerous: "Delivery costs 50 taka" is a promise.

Think of an exam. Without RAG the student answers from memory. With RAG it is an **open-book exam**, and Kothok adds: only this book, and if it is not in the book, say so.

## Picture

<!-- viz:g09-rag -->

## Level 1: zero

**1. RAG has two halves.** They run at different times:

| Half | When | Steps |
|---|---|---|
| **Prepare** | When the owner adds knowledge | read → clean → cut into chunks → make vectors → save → approve |
| **Answer** | When a customer asks | search → choose → build the prompt → write → show the source |

**2. A small example.** The knowledge has these chunks:

```
 [1] Delivery inside Dhaka costs 60 taka and takes 24 to 48 hours.
 [2] Outside Dhaka the delivery charge is 120 taka.
 [3] You can return a product within 7 days.
```

The customer asks "ঢাকার ভিতরে ডেলিভারি চার্জ কত?" Search finds [1] and [2]. The model gets this:

```
 Rules: answer only from the context. If it is not there, say you are not sure.
 Context: [1] Delivery inside Dhaka costs 60 taka ...  [2] Outside Dhaka ...
 Question: ঢাকার ভিতরে ডেলিভারি চার্জ কত?
```

The answer: "৬০ টাকা", with source [1].

## Level 2: medium

**3. RAG or training the model?** Training a model with your data is called *fine-tuning*.

| | RAG | Fine-tuning |
|---|---|---|
| New price | Change one row, true at once | Train again |
| Where does it come from? | We can show the source | Nobody can say |
| Shops stay separate | Yes, the database guards it | Hard: all is mixed in one model |
| Good for | **facts** | style and special tasks |

So Kothok chose RAG ([ADR-0003](../../kothok/docs/03-decisions/adr/0003-rag-not-fine-tuning.md)).

**4. Every step can break the answer.** This table is your map for finding mistakes:

| Step | What can go wrong | You see | Learn it in |
|---|---|---|---|
| Read | The PDF gives broken letters | Nothing is found | [lesson 17](../lessons/part-4-knowledge/17-parsing-bangla.md) |
| Cut | The price and its product are in two chunks | Half answers | [lesson 19](../lessons/part-4-knowledge/19-chunking.md) |
| Vectors | A model that is weak in Bangla | Wrong chunks | [guide 10](g10-embeddings-pgvector.md) |
| Search | The best chunk is in place 30 | "Not sure", although we know | [guide 11](g11-hybrid-search.md) |
| Prompt | Weak rules | Invented additions | [guide 12](g12-language-models.md) |
| Everything | Nobody measures | You don't know that it is bad | [guide 13](g13-rag-quality.md) |

**5. Look at the chunks first.** When an answer is wrong, do not change the prompt at once. Print the found chunks. If the right one is missing, the model had no chance, and you must repair the search. This one habit saves days.

## Level 3: deep

**6. What Kothok adds to normal RAG.**

```
 normal RAG:   all texts ─────────────────► search ─► model ─► answer
 Kothok:       texts ─► facts ─► owner approves ─► numbered release ─► search ─► model ─► answer + source
                                                                        │
                                                                        └─ no good evidence ─► "not sure" + human
```

- **Approved:** an old page on the website cannot simply become the truth.
- **Release:** the tests were done with exactly this knowledge ([lesson 21](../lessons/part-4-knowledge/21-approval-releases.md)).
- **"Not sure" is a good answer.** The model is not even called, so it cannot invent anything. Today Kothok's code does this only when search finds nothing. The check "is the best piece really about this?" is still an open task ([lesson 22](../lessons/part-5-answers/22-hybrid-search.md)).

**7. Often the model is not needed.** "What does delivery cost?" is one approved value. Reading it takes about 5 ms and is always the same. The model needs 400 ms and may choose other words. So Kothok asks first the cache, then the facts, then RAG ([lesson 28](../lessons/part-6-latency/28-cache-facts-rerank.md)).

**8. Questions that simple RAG cannot answer.**

| Question | Problem | Idea |
|---|---|---|
| "And outside?" | Makes sense only with the question before | Give the history, or rewrite the question first |
| "Which product is the cheapest?" | You need **all** products, not the best 8 chunks | A real SQL query over facts |
| "Are you open now?" | Needs a clock | Fact plus our own code ([lesson 45](../lessons/part-9-ship/45-final-project.md)) |
| "Where is my order?" | Lives in another system | An integration, later |

**9. Long context instead of RAG?** Some models can read a whole book in every question. For a tiny shop this may even work. But you pay for the whole book with each question, it is slower, and nobody can say which sentence was used. Search stays useful.

**10. The path in the code.** [engine.py](../../kothok/backend/app/modules/answer_engine/engine.py), function `stream_answer`: cache and facts start together, the question becomes a vector, search, reranker, prompt, stream. If a model fails on the way, the customer gets "not sure", never a guess.

## Follow the code

Watch the lines connect. Press **Play**, or go step by step. Click a box to see all of that file's code used here.

<!-- viz:w-g09 -->

## Practice

- 🟢 In mini-kothok, add the three chunks from above as one source, and ask "What does delivery inside Dhaka cost?" Which source is shown? Then ask the same in Bangla. You get "not sure"! That is correct for our toy: it compares letters, and Bangla and English share none. A real multilingual model closes this gap ([guide 10](g10-embeddings-pgvector.md)).
- 🟡 Ask about "helicopters". Then add a source about helicopters and ask again. You did not train anything. What changed?
- 🔴 Write ten questions a real customer would ask a shop you know. Sort them: fact, search, needs history, needs another system. How many can RAG answer?

## Check yourself

<details><summary>The agent gives an old price. Is the model bad?</summary>

Probably not. It wrote what it was given. Look at the chunks and the release first.
</details>
<details><summary>Does RAG stop all invented answers?</summary>

No. It makes them rarer. That is why Kothok also has rules in the prompt, "not sure", tests before publishing, and a second model as grader.
</details>

## Summary

Search first, then write. Prepare the knowledge once, answer many times. When something is wrong, look at the found chunks before you touch the prompt.
