# পাঠ 06: Git, ধাপে ধাপে

**ফিচার:** F0-1 · 🧱 কোড আজই Kothok-এ আছে

## কী

**Git** একটা ফোল্ডারের ইতিহাস জমা রাখে। প্রতিটা জমা করা মুহূর্ত একটা **commit**। **Branch** হলো commit-এর একটা আলাদা সারি, যেখানে অন্যদের বিরক্ত না করে কাজ করা যায়।

## কেন

আপনি পেছনে ফিরতে পারেন, কে কী কেন বদলেছে দেখতে পারেন, আর তিনজন মানুষ নিরাপদে একই প্রজেক্ট বদলাতে পারে।

## ছবি

<!-- viz:06 -->

```
 main  ●─────────────────────────────●  v0.2     always ready to show
        \                           /
 dev     ●────●────●────●────●─────●             everyone's work joins here
               \            /
 feature/F2-..  ●──●──●────┘  PR: review + CI, then squash into one commit
```

একটা বদল কোথায় কোথায় থাকে:

```
 Working folder ──git add──► Staging area ──git commit──► Local history ──git push──► GitHub
   (editing)                  (chosen)                      (saved)                   (shared)
```

## ধাপে ধাপে: রোজকার কাজ

| ধাপ | কমান্ড |
|---|---|
| 1. কী বদলেছে? | `git status`, `git diff` |
| 2. নতুন branch | `git switch -c feature/F3-facts` |
| 3. ফাইল বাছাই | `git add backend/app/modules/facts` |
| 4. জমা করা | `git commit -m "feat(facts): add review status"` |
| 5. ইতিহাস | `git log --oneline --graph` |
| 6. জমা না করা বদল বাতিল | `git restore file.py` (আপনার লেখা হারিয়ে যাবে!) |
| 7. ভাগাভাগি হয়ে যাওয়া commit বাতিল | `git revert <id>` (উল্টো একটা নতুন commit বানায়) |

## Commit message-এর একটা গঠন আছে

```
 feat(sources): add file upload
  │      │            └── what, short, like a command
  │      └── which part
  └── kind: feat, fix, docs, test, chore, refactor
```

Kothok-এ একটা **hook** এটা যাচাই করে। Hook হলো ছোট একটা script, যেটা Git নিজেই চালায়: [check-commit-msg.sh](../../../../kothok/scripts/check-commit-msg.sh)।

## দুজন একই লাইন বদলালে

Git নিজে বাছতে পারে না, তাই থেমে যায়। একে বলে **merge conflict**।

```
<<<<<<< HEAD
Delivery in Dhaka: 65 taka
=======
Delivery in Dhaka: 70 taka
>>>>>>> feat/new-price
```

1. জিজ্ঞেস করুন: কোনটা *সত্যি*? দরকার হলে মানুষটার সাথে কথা বলুন।
2. ঠিক লাইনটা রাখুন। চিহ্ন দেওয়া তিনটা লাইন মুছে দিন।
3. `git add prices.txt`, তারপর `git commit`।

## Kothok-এর গল্প: দুই migration, এক বাবা-মা

দুটো branch-ই একই migration-এর পরে একটা করে database migration যোগ করেছিল। Git **কোনো conflict দেখেনি**, কারণ ফাইল দুটো আলাদা। কিন্তু database-এর সামনে তখন দুটো "পরের ধাপ"। CI-তে *একটাই Alembic head* থাকার পরীক্ষা আছে, আর সমাধান ছিল একটা migration-কে অন্যটার পেছনে বসানো। শিক্ষা: "conflict নেই" মানে "ঠিক আছে" নয়। এজন্যই merge-এর পরেও CI চলে।

## Kothok-এ কোথায়

- Branch-এর নিয়ম: [CONTRIBUTING.md](../../../../kothok/CONTRIBUTING.md) আর [ADR-0025](../../../../kothok/docs/03-decisions/adr/0025-git-flow-main-dev-feature.md)
- `dev`-এ PR ঢোকে **squash-merge** হয়ে: দশটা ছোট commit একটা পরিষ্কার commit হয়ে যায়।
- গোপন তথ্য কখনো commit করবেন না। মুছে দিলেও সেটা ইতিহাসে থেকে যায়।

## কোড ধরে হাঁটুন

লাইনগুলো কীভাবে জোড়া লাগে দেখুন। **চালান** চাপুন, বা ধাপে ধাপে যান। কোনো বাক্সে চাপ দিলে সেই ফাইলের এখানে ব্যবহার করা সব কোড দেখা যাবে।

<!-- viz:w-06 -->

## অনুশীলন: খেলার মাঠ

`kothok-learning` ফোল্ডার থেকে:

```bash
bash practice/git-playground.sh
```

- 🟢 `cd playground`, তারপর `git log --oneline --graph --all`। যা দেখছেন আঁকুন।
- 🟡 `git merge feat/new-price`। Conflict মিটিয়ে commit করুন।
- 🔴 ইতিহাস **না মুছে** merge-টা বাতিল করুন: `git revert -m 1 HEAD`। তারপর `prices.txt` আর log দেখুন। `revert` কেন নতুন একটা commit বানায়?

শেষ হলে মুছে ফেলুন: `rm -r playground`।

## নিজেকে যাচাই করুন

<details><summary>Commit আর push-এর পার্থক্য কী?</summary>

Commit আপনার কম্পিউটারে জমা করে। Push সেই commit-গুলো GitHub-এ পাঠায়।
</details>
<details><summary>`main` সুরক্ষিত কেন?</summary>

এটা সবসময় দেখানোর মতো অবস্থায় থাকতে হবে। বদল ঢোকে শুধু পর্যালোচনা করা PR দিয়ে, সবুজ চেক সহ।
</details>

## সারাংশ

পরিষ্কার message দিয়ে ছোট ছোট ধাপ একটা branch-এ commit করুন, আর পর্যালোচনা করা PR দিয়ে জোড়া দিন। Conflict আসলে একটা প্রশ্ন: কোনটা সত্যি? এর উত্তর শুধু মানুষই দিতে পারে।
