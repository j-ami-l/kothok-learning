# Lesson 15: Uploads and file storage

**Feature:** F2-3 · 🧱 the code is in Kothok today

## What

How a file goes from the owner's laptop into Kothok, safely.

## Why

An uploaded file comes from outside, so treat it as a letter from a stranger. It may be huge, broken, a virus with the name `prices.pdf`, or have a name like `../../secret`.

## Picture

<!-- viz:15 -->

```
 File ─► size ≤ 20 MB? ─► real kind? ─► safe name ─► storage ─► row in DB ─► job in queue
            │                 │                        │           │            │
          refuse            refuse                     │     fails? delete  fails? mark
                                                       ▼     the file       "failed"
                                             {workspace}/sources/{id}/{name}
```

## Step by step

**1. Size.** Limit 20 MB. Without a limit, one user can fill the memory.

**2. Real kind.** The ending `.pdf` is only a claim. Files begin with **magic bytes**:

| Kind | Real sign |
|---|---|
| PDF | Starts with `%PDF` |
| DOCX | Is a zip (`PK\x03\x04`) that contains `word/document.xml` |
| TXT, MD, CSV | Is valid UTF-8 text |

**3. Safe name.** Take away folders and strange characters, so `../../x` cannot walk out.

**4. Storage key.** Begins with the workspace id, so two shops can both have `prices.pdf`.

**5. Order of saving.** Two systems (storage and database) have no common transaction. So think: *what is left if we crash here?*

| Order | After a crash |
|---|---|
| Row first, then file | A row that points to nothing: users see a broken source |
| **File first, then row** | A file nobody sees: harmless, and we delete it |

Then the job is put in the queue. If the queue is down, the source is marked `failed` with a reason. It must never wait forever.

## Why object storage and not a folder?

SeaweedFS speaks **S3**, the common language of cloud storage. Changing to Cloudflare R2 or Amazon later means changing settings, not code ([ADR-0017](../../../kothok/docs/03-decisions/adr/0017-s3-storage-seaweedfs.md)).

Files are never public. To show one, we make a **signed URL**: a link with a signature and an end time. After some minutes it is dead.

Small trap: the API reaches storage at `seaweedfs:8333`, but the browser needs `localhost:8333`. The signature includes the address, so Kothok has two endpoint settings, one inside and one public.

## In Kothok

[upload.py](../../../kothok/backend/app/modules/sources/upload.py) (checks) · [storage.py](../../../kothok/backend/app/core/storage.py) · `create_upload_source` in [service.py](../../../kothok/backend/app/modules/sources/service.py)

## Follow the code

Watch the lines connect. Press **Play**, or go step by step. Click a box to see all of that file's code used here.

<!-- viz:w-15 -->

## Practice: lab `uploads`

- 🟢 `size_ok` · 🟡 `real_kind` · 🔴 `storage_key`

```bash
python3 practice/check.py uploads
```

Extra 🔴: write three more nasty file names and test your `storage_key` with them.

## Check yourself

<details><summary>The browser already checks the size. Why check again on the server?</summary>

An attacker does not use our page. They use `curl`. Checks in the browser help honest users; checks on the server protect us.
</details>

## Summary

Never trust a file's size, name or ending. Save the file first, then the row, then the job, and know what remains after a crash at each step.

---

← [14 Sign-in, sessions, CSRF, roles](../part-3-backend/14-auth.md) · [Syllabus](../../SYLLABUS.md) · [16 Background jobs](../part-4-knowledge/16-background-jobs.md) →
