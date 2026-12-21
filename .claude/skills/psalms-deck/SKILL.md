---
name: psalms-deck
description: Make the next Psalms series slide deck (two chapters to a deck, e.g. Psalms 74–75) from the author's daily series studies already in the app, in the pattern every Psalms deck follows, and add it to the app. Use when Chris asks for "the Psalms N–M deck", "the next Psalms deck", or a deck for chapters whose studies came in from Telegram or Drive. For other series follow the pattern written at the top of that series' first deck in the same way.
---

# Psalms series deck

The repo's CLAUDE.md "Building a slide deck" and "Deck style" rules all apply: the deck is the deliverable, the
author's words and doctrine are kept, Scripture comes only from the builder's KJV, merge only on "merge".
The model to copy is the last deck made (`lessons/src/psalms-74-75.deck`, `psalms-72-73.deck`); the pattern note
is at the top of `lessons/src/psalms-1-5.deck`.

## 1. Sources

- Which chapters: `review/todo.md` "New Psalms decks … next group from Psalm N". Two psalms to a deck
  (N and N+1). If one of the two has no study yet, say so and ask.
- The studies: `review/refile.json` → `"drive"` entries `psalms-N` (`text`, `date`). Note each one's Telegram
  posts and date from `review/todo.md` or the git log ("Psalm N study").
- The typos were fixed when the studies were added; the deck uses the fixed text. If you find another slip, fix
  it in both the study (`refile.json`, then `clean_studies.py`) and the deck, and list it.

## 2. Write `lessons/src/psalms-N-M.deck`

Header (meta, then the comment):
```
title: Psalms N–M: <a phrase from each psalm, Title Case>
description: Psalms N and M in the King James Bible: <the points, in the study's own words>, from the Psalms series studies.
output: lessons/bible/psalms-N-M.html
context: yes

# Built from the Psalms series studies (review/refile.json "drive": psalms-N (<date>, Telegram posts …) and
# psalms-M (…)), each in full and in its own order.
# Layout: the Psalms series pattern in psalms-1-5.deck, two psalms to a deck. Long passages (…) are split at a
# verse, with ", continued" on the next slide.
# Fixed (…): every typo or slip, quoted. Every verse the studies quote matched the KJV. Nothing else.
```

Slides, in this order:
1. `=== Introduction` / `--- Psalms N–M [title]`: `overline: The Book of Psalms`, `heading: Psalms N–M`,
   `sub:` the two opening phrases joined by " • ", `refs: Psalm N:1; Psalm M:1`, and the `hint:` line
   (copy it from the last deck).
2. For each psalm, `=== Psalm N`, then `--- Psalm N [title]` with `overline: The Book of Psalms`,
   `heading: Psalm N`, `sub:` its KJV superscription ("Maschil of Asaph", "A Psalm or Song of Asaph"; leave out
   "To the chief Musician…"), `refs: Psalm N:1`.
3. The study, **in full and in its own order**, one to three `p:` paragraphs a slide:
   - The verses a paragraph speaks of come **first** on its slide: `scripture: Psalm N:a-b | mark: …` (or `big:`
     for one verse), then the paragraph. Every verse of the psalm is shown once, in order; a verse the study
     doesn't quote sits with the nearest point. Where the study repeats a verse inline that is now on the slide
     above it, that inline repeat can drop.
   - A passage the study quotes (`**Ref**` + `*verse*`) stays where the study has it, after the sentence that
     introduces it, as `scripture:` (or `big:` for one verse). More than about four verses: split at a verse onto
     a ", continued" slide with the same kicker.
   - A verse quoted inside a sentence becomes `[[Ref|its words]]`; a bare reference `[[Ref]]`.
   - `mark:` takes exact KJV words (separate several with `;`), the ones the point is about.
   - Kickers: `Psalm N · <the point>` on the psalm's own slides, `Cross references • Psalm N:v` on the others.
   - Slide titles are short phrases from the KJV or the study.
   - A link the study makes to another lesson (Till Shiloh Come, etc.) is a `read:` line on that slide.
4. The psalm's last slide may end on `center: Amen` where the study does.
5. `--- Read on`: `kicker: Psalms N–M`, `heading: Read on`, `read:` the two decks before it and
   `psalms-1-5 | Back to Psalms 1–5`, then `note: The chapter studies` and `read: app:Psalms-N | Psalm N`,
   `read: app:Psalms-M | Psalm M`.

Also add `read: psalms-N-M | Psalms N–M` as the first `read:` of the previous deck's Read on slide.

## 3. Build and check

```
python3 tools/build_deck.py lessons/src/psalms-N-M.deck lessons/src/<previous deck>.deck
node tools/check_decks.js lessons/bible/psalms-N-M.html lessons/bible/<previous deck>.html
```
The builder stops on a bad reference, a `mark:` not in the verse, or raw `[[`/`**` on a slide. A slide that
doesn't fit is split at a line break with ", continued" (never shrink the type). Repeat until "All decks fit".
Look at a few slides with Playwright (1280×800) for raw codes or page errors.

## 4. Catalogue, version, to-do

- `review/lessons.json`: a new line right after the previous Psalms deck's, same shape:
  `id`, `title` (= the deck's title), `"shelf": "bible"`, `"order": 0`, `summary` ("Psalms N and M, each verse
  before the point made on it: …"), `"by": null`, `topics` (2–3 existing topic ids), `chapters`
  (`"Psalms N"`, `"Psalms M"`), `verses` (3–4 key verses, book written "Psalms"), `parts`
  `[{"label": "Slides", "file": "lessons/bible/psalms-N-M.html"}]`. Check it still parses as JSON.
- Bump `APP_VERSION` in `studies/app.js` and `CACHE` in `studies/sw.js` together.
- `python3 tools/build_lessons.py`, then `python3 tools/build_search.py`.
- `review/todo.md`: "the decks run through Psalm M; next group from Psalm M+1", and on each psalm's line
  "Deck: Psalms N–M (vX.YY)".

## 5. Deliver

Commit "Psalms N–M deck (vX.YY)", push a session branch, open a PR, send Chris with SendUserFile the deck source,
the built deck (`lessons/bible/psalms-N-M.html`, a single file he can download), and the other changed source
files (`lessons/src/<previous>.deck`, `review/lessons.json`, `review/todo.md`, `studies/app.js`, `studies/sw.js`).
Merge only when he says "merge".
