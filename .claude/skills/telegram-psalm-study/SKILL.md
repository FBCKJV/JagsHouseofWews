---
name: telegram-psalm-study
description: Add the author's daily chapter study (the Psalms series and any later series) from the House of Wews Telegram channel to the Chapter Studies app and save it as a Google Doc in Drive, with typos fixed and every quoted verse checked against the KJV. Use when Chris says a study "is up on Telegram", "ready to be reviewed, posted to the app and placed in the Drive", or names a new Psalm or chapter to add from Telegram.
---

# Daily study: Telegram → app → Drive

Chris posts each morning's study on the public channel **t.me/s/HouseOfWews2**. "Psalm N is up on Telegram"
means: review it, add it to the app as that chapter's study, put a Google Doc copy in Drive, open a PR.
The repo's CLAUDE.md rules all apply (KJV only, his wording kept, merge only on "merge").

## 1. Find the posts

```
python3 .claude/skills/telegram-psalm-study/fetch_study.py list            # newest posts
python3 .claude/skills/telegram-psalm-study/fetch_study.py list --before N # older page
```

A day's study is usually: one post with the chapter in KJV (`**Psalm N**` then italics; skip it, the builder
makes the chapter text from the KJV), then one to three study posts that continue each other. A study can run
over two days (Psalm 74: 18173–18175 and 18177). Leave out memes, forwards and other posts between them.
If one post is missing from the page or looks cut off, say so and ask.

## 2. Fetch and check

```
python3 .claude/skills/telegram-psalm-study/fetch_study.py get 18181 18182 18183 --chapter "Psalms 75" --out <scratchpad>/p75
```

Writes `study.md`, `scripture.md` (the whole chapter from the KJV) and `check.txt`. Then read `study.md`
through yourself and fix only:

- **Spelling and typos** (wonderous → wondrous, Philistene, smitting, dessolation…). Not his word choices,
  British spellings he uses (judgement), or terms like soulwinners. Not doctrine, history or tone.
- **Formatting slips** `check.txt` flags: an unclosed `**Ref`, a `***` run, italics that start or stop a
  word late (`Selah. *This` → `Selah.* This`, which the check can miss; look for `. *` and `*.`).
- **Quoted verses**: every `DIFF` in `check.txt`. Put back the KJV word or punctuation (a dropped closing
  colon is common). A reference that plainly does not match its verse gets the right reference.
  Each quoted passage stays `**Ref**` on one line and `*verse*` on the next.

Keep a list of every fix for the commit message.

## 3. Add to the app

Append to `"drive"` in `review/refile.json` (Python `json`, `indent=1`, `ensure_ascii=False`, the whole file
rewritten so its layout stays the same):

```json
{"to": "Psalms 75", "id": "psalms-75", "date": "YYYY-MM-DD", "series": true,
 "scripture": "<scripture.md>", "text": "<fixed study.md>"}
```

`date` is the day of the last study post. Then:

```
sed: APP_VERSION / APP_DATE in studies/app.js, and CACHE in studies/sw.js (same number, +0.01)
python3 tools/clean_studies.py
python3 tools/build_search.py
```

Check it shows: serve the repo (`python3 -m http.server`), open `studies/#Psalms-75` with Playwright, confirm
the study's text is there, no raw `**` or `*`, no page errors. (A first-visit "About these studies" box may sit
on top; that is fine.) Stop the server you started.

Add a checked line to `review/todo.md` under "Where we left off", like the ones before it:
`- [x] **Psalm 75** added from Telegram (21 Dec 2026, posts 18180–18183), with its Drive doc (vX.YY). …`

## 4. Save it in Drive

The studies sit in the same Drive folder as the earlier ones: search `title contains 'Psalm 74'` (the
previous chapter) and use its `parentId`. Title the doc `Psalm 75` (chapter name, singular "Psalm").
Content: the scripture block, then the fixed study, turned into simple HTML, one `<p>` per line,
`**x**` → `<b>x</b>`, `*x*` → `<i>x</i>`, text HTML-escaped. Upload with Drive `create_file`,
`contentMimeType: text/html` (it converts to a Google Doc), the file passed as a `sha256:` file reference.
Read it back with `read_file_content` and check the end of the study is there.

**Never put the Drive link or file id in the repo, a commit message or a PR.** Give the link to Chris in chat only.

## 5. Commit, PR, files

Commit "Psalm N study (vX.YY)" with the post numbers and every typo and verse fix in the message. Push the
session branch, open a PR (`gh api repos/FBCKJV/JagsHouseofWews/pulls`), send Chris the changed source files
with SendUserFile (`review/refile.json`, `review/todo.md`, `studies/app.js`, `studies/sw.js`), and tell him
the fixes, the Drive doc link, and the PR. Merge only when he says "merge".

The chapter's deck is not part of this; it waits until he asks (decks go two chapters at a time).
