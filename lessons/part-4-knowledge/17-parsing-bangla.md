# Lesson 17: Parsing and Bangla text

**Feature:** F2-3 · 🧱 the code is in Kothok today

## What

**Parsing** takes the plain text out of a file. For Bangla this has two special traps.

## Why

Everything later depends on this text. If the text is broken here, search, facts and answers are all broken, and nobody will know why. *Garbage in, garbage out.*

## Picture

<!-- viz:17 -->

```
 PDF  ─► pypdf        ─┐
 DOCX ─► python-docx  ─┼─► NFC ─► old Bijoy font? ─ yes ─► stop, tell the owner
 TXT / MD / CSV       ─┘                          ─ no ──► pages of clean text ─► chunker
```

## Step by step

**Trap 1: the same letter, saved in two ways.**

A computer saves letters as numbers (**Unicode**). `ড়` can be one number (U+09DC), or two: `ড` + a dot. They look the same, but `==` says they are different, so search fails.

**NFC** is a rule that turns both into the same form. Kothok uses it on the source text **and** on the question. Doing it on only one side does not help.

(Funny detail: for `ড়` NFC chooses the *two*-number form. It does not matter which one, only that it is always the same.)

**Trap 2: Bijoy.** Many older Bangladeshi documents use the font *SutonnyMJ*. The file contains English letters, and the font draws Bangla shapes:

```
 What you see:       আমার সোনার বাংলা
 What is inside:     Avgvi †mvbvi evsjv
```

Copying gives nonsense. Kothok looks at the font names and at the text, and tells the owner: please upload a Unicode copy.

Why not convert it? Converters exist, but they make mistakes in joined letters and numbers. A wrong price is worse than an honest warning.

**Bangla digits.** `৬০` and `60` are the same number. Fact lookup and grading must treat them the same.

**Trap 3: dangerous files.** A DOCX is a zip. A small zip can unpack to many gigabytes (a *zip bomb*). Limits: 100 MB unpacked, 5 million characters.

**Scanned PDFs** contain pictures, not text. The result is empty, and the source must say so, not say "done".

## In Kothok

[parsers.py](../../../kothok/backend/app/modules/sources/parsers.py): `normalize_nfc`, `detect_legacy_bangla`, `parse_file` · tests: [test_sources_parsers.py](../../../kothok/backend/tests/test_sources_parsers.py)

## Follow the code

Watch the lines connect. Press **Play**, or go step by step. Click a box to see all of that file's code used here.

<!-- viz:w-17 -->

## Practice: lab `bangla`

- 🟢 `same_text` · 🟡 `bangla_number` · 🔴 `looks_like_bijoy`

```bash
python3 practice/check.py bangla
```

See it with your own eyes:

```bash
python3 -c "import unicodedata as u; a='\u09dc'; b='\u09a1\u09bc'; print(a, b, a==b, u.normalize('NFC',a)==u.normalize('NFC',b))"
```

🔴 Extra: the font *SutonnyOMJ* is Unicode, and *SutonnyMJ* is not. What goes wrong if we only check the font's name, without looking at the letters?

## Check yourself

<details><summary>Search finds "ডেলিভারি" in one page but not in another, though both show it. First idea?</summary>

Different Unicode forms, or a Bijoy file. Print the characters' numbers with `[hex(ord(c)) for c in text]`.
</details>

## Summary

Text that looks the same may be different inside. NFC fixes that. Bijoy cannot be trusted, so we warn. Limits protect us from files made to hurt.

---

← [16 Background jobs](../part-4-knowledge/16-background-jobs.md) · [Syllabus](../../SYLLABUS.md) · [18 The crawler and the SSRF guard](../part-4-knowledge/18-crawler.md) →
