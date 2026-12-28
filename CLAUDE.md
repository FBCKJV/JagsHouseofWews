# JagsHouseofWews

A family and church archive of KJV Bible teaching (https://fbckjv.app/JagsHouseofWews/studies/).

## Rules

- **Lessons use the deck template.** Any new lesson, and any older lesson rebuilt for review, is a slide deck made with
  `tools/build_deck.py` and `tools/deck/template.html` from a source in `lessons/src/*.deck`. Do not hand-write lesson
  HTML or add PDF-only lessons. Keep the outline or notes as a secondary part where they exist, and link a deck to
  related studies and lessons with `[[lesson:id|label]]` or `read:`.
  The deck is the deliverable. Do not add worksheets, answer keys or handouts unless the user asks.
  Every old hand-made page is being moved onto the template. The list and order are in `review/deck_migration.md`:
  take the next unchecked lesson from it, and move its row to Done in the same PR.

## Building a slide deck

When the user asks for a slide deck from a study, outline, sermon, post or other source in the app, do this directly,
in the repo, without publishing artifacts or building a separate page:

1. Read the source (the study or teaching text, the outline in `studies/data/notes/`, or the lesson in
   `review/lessons.json`).
2. Write `lessons/src/<id>.deck` and build it with `python3 tools/build_deck.py`. Use the template's elements (see the
   top of `tools/build_deck.py`). Scripture is pulled from the KJV by the builder, so never type verse text by hand.
3. Do not fact-check the author's sources, historical claims or doctrinal judgments, and do not question or soften them.
   The author makes their own points (for example, Constantine is called a pagan because he never believed the gospel
   and trusted in water baptism; that is the point being made, not a claim to verify against what the world, Catholics
   or other religions say). In the same way, the author's teaching that the Jews who reject Christ are reprobate
   silver, rejected of God, and that the Chabad / Noahide hope of a world kingdom with the Gentiles as servants is the
   beast system of the tribulation, is his doctrine: keep it in his words, do not drop it. Fix only basic spelling and typos, plain date or number slips (a year that contradicts the
   page's own text), and a Bible reference that plainly does not match the verse quoted. Bible text is always the KJV.
   Ask the user only when two old pages truly contradict each other or something looks dropped.
4. Fix typos and spelling in the user's source. Leave their wording otherwise.
5. Add the deck as the "Slides" part of the lesson in `review/lessons.json` (keep the outline as a secondary part),
   run `python3 tools/build_lessons.py`, and link related studies and lessons with `[[lesson:id|label]]` or `read:`.
6. Follow "Deck style" below, and run `node tools/check_decks.js <built decks>` until it passes. Bump `APP_VERSION`
   in `studies/app.js` and the cache name in `studies/sw.js`, and send the user the full changed files.
7. Open a PR and wait for the user to say "merge".

## Deck style (the same in every deck)

- **Look and controls.** Every deck gets its look from `tools/deck/template.html` and `lessons/deck-extras.js`, never
  from styling of its own. Every deck has Share, Full screen, **Projector** (P: bright words on a black screen, type
  grown to fill the screen, Crimson Pro with bold references) and **Day / Night** (D: dark words on a light page);
  both are remembered across decks. A change to the look goes in the template or `deck-extras.js`, so every deck
  gets it on the next build.
- **Verse callouts.** All Bible text comes from the KJV through the builder. The passage being taught is
  `scripture:`, with `mark:` on its key words; one key verse alone is `big:`. A cross reference is a `fig:` card of
  one or two verses with a line from the author (longer passages are tap-to-read buttons, not cards). Any other verse
  is a `[[ref]]` button in the sentence it belongs to, never a `refs:` row at the bottom of a slide (only the title
  slide has a `refs:` row). Other people's words that open like a verse use `say:`.
- **Chapter panel.** A deck that teaches through a chapter (a chapter study, a Psalm, a book read chapter by chapter)
  has `context: <its chapter>` at the top (`context: Psalm 51`; `context: yes` when it walks a whole book, as the John
  deck does). C or the Chapter button then opens the whole chapter of the slide's passage at the right, its verses lit,
  with the deck's own chapter as a second tab on cross-reference slides. The builder takes each slide's chapter from
  its `scripture:`, `big:`, `fig:` and `xr:` references, so nothing else is written by hand. On so far: Genesis,
  every Psalms deck, the John decks, Job and Daniel. Romans is the one left (a closed lesson plan).
- **A class keeps one pattern.** Every deck in a series follows the pattern of its first decks:
  - *Genesis class* (Genesis 1–5 and 8 on): title slide with overline "Young Adult Sunday School • Genesis Series",
    heading "Genesis N: Title", a `sub:` of themes joined by " • ", and the chapter as its `refs:`. Then the whole
    chapter in order, verse by verse: kicker `vv. a–b`, a `sub:` line, the `scripture:`, and one `p:` of the author's
    words (no `p:` where he said nothing on those verses). Cross references: kicker "Cross references • Genesis N:v",
    two `fig:` cards and a `callout:`, then ", continued" slides. The author's own applications: kicker
    "Application • …". The deck ends on one `center:` line.
  - *Job class*: the layout note at the top of `lessons/src/job-3-31-job-and-his-friends.deck`.
  - A new series writes its pattern in a comment at the top of its first deck; later decks follow it.
- **Fit.** Every slide fits with no scrolling on a laptop (1280×800, 1440×900) and in Projector mode on a big screen
  or projector (1920×1080, 1280×720, 1024×768). On a phone nothing runs off the side; a long slide may scroll down.
  `node tools/check_decks.js` checks all of this. A slide that fails is split in its source at a line break,
  wording unchanged, with its kicker repeated and ", continued" on the title. Never shrink the type to make a fit.
- Each deck source starts with a comment naming the posts it was built from and every typo or slip fixed.
- **Daily studies written in Google Drive.** The author saves new studies as Google Docs and announces the link here for
  the app. Read the doc with the Google Drive tools, then add it to `review/refile.json` under `"drive"`:
  `{"to": "Psalms 53", "id": "psalms-53", "date": "YYYY-MM-DD", "series": true, "scripture": "<chapter text>", "text": "<study>"}`
  for the day's study in the series (it becomes the chapter's study and "Latest in the series"; put the chapter's KJV
  text, built from the KJV, in "scripture"), or `{"to": "Psalms 52", "title": "Doeg", "date": ..., "id": ..., "text": ...}`
  for a stand-alone study that sits as its own titled tab beside the chapter's study.
  Never store or publish the Drive link or file id anywhere in the repo, in commit messages or in pull requests.
  In the text, put each quoted passage as `**Ref**` on one line and the verse in italics on the next (`*verse*`),
  and compare every quoted verse to the KJV text (fix only punctuation and plain slips). Leave the author's wording.
  Run `python3 tools/clean_studies.py`, bump the version, open a PR, and merge only on "merge" (or when the author
  says to add it and merge). The study appears as another tab on that chapter, with no Telegram link.
- **Running notes.** The author's to-do list is `review/todo.md`. When the author says they want to do something
  later (a study to write, a chapter to redo), add it there; check items off when they are done.
- **Narrated videos** (HyperFrames): the voice is the free, local Kokoro voice "George" (`bm_george`, speed 0.92). Follow
  "Narration in Chris's videos" at the end of `.claude/skills/hyperframes/SKILL.md`. In the text given to the voice, write
  BC / AD without periods ("B.C." makes it stop after each letter), split compounds like lawgiver into "law giver",
  and spell Pilate "Pih-let".
  Transcribe every clip back to check it. On-screen text and the KJV never change. Older videos are left as they are.
- **Cartoon films** (like "Yet It Was"): follow `.claude/skills/cartoon-film/SKILL.md`. 1930s black-and-white cartoon, three acts,
  silent-era KJV cards, gold saved for Christ, Christ a faceless silhouette with no halo. The author makes the clips in Google
  Flow; flawed clips are fixed here, never by paying Flow to change them. **The goal: a film stands on its own.** The author could send it to
  someone with little Bible knowledge and they would get something out of it, with nobody there to stop it and explain. (He
  showed the first two in Sunday school in December 2026 and had to keep pausing to explain.) The films add to his studies and
  decks; they don't replace them. Thoroughness comes before shortness: no set length, and never cut an explanation to save time or credits.
  Plan each film so it can be finished without Flow (he has very few credits): still pictures animated here come first, a Flow clip is a bonus.
- Whenever a file is changed, give the user the full file (SendUserFile), not fragments.
- Links go one way only: nothing is ever added to fbckjv.app.
- The "View on Telegram" buttons are off (`TELEGRAM_LINKS` in `studies/app.js`) because the text is in the app. The 69
  photos, a video and an animation that exist only on Telegram keep their link until they are saved here.
- Do not change the KJV language. Non-KJV pastes are corrected to the KJV.
- Fix the user's typos, but otherwise leave their wording. Do not change their historical claims, doctrine or tone.
  Correct only basic spelling and plain date or number slips.
- Merge a PR only when the user says "merge".

---

## Map of the repo

The site opens at `index.html`, which only redirects to `studies/`. Everything people use lives under `studies/` and `lessons/`.

| Path | What it is |
|---|---|
| `studies/index.html`, `app.js`, `app.css` | The Chapter Studies app. `APP_VERSION` and `APP_DATE` at the top of `app.js`; `TELEGRAM_LINKS` switch |
| `studies/sw.js` | `CACHE = 'wews-studies-vX.YY'`. Keep it equal to `APP_VERSION` |
| `studies/data/books/*.json` | One file per book (66): the chapter studies. **Built by `tools/clean_studies.py`** |
| `studies/data/lessons.json` | **Built by `tools/build_lessons.py`** from `review/lessons.json` |
| `studies/data/search/` | **Built by `tools/build_search.py`**: `index.json` (titles, links, verse index) and parts of about 1 MB (`s1`…, `t1`, `d1`…, `l1`, `m1`) the app loads in parallel |
| `studies/data/notes/`, `topics/`, `topics.json`, `books.json` | Outlines, topic pages and indexes the app reads |
| `studies/heaven.html`, `about.md` | Stand-alone pages |
| `lessons/src/*.deck` | Deck **sources** (~196). The only place a deck is written |
| `lessons/<series>/*.html` | Built decks by series: bible, doctrine, genesis, heresies, history, job, others, posts, prophecy, romans, sermons. **Never hand-edit** |
| `lessons/deck-extras.js`, `tools/deck/template.html` | The one look and control set for every deck |
| `review/` | The hand-edited catalogue and working lists: `lessons.json` (catalogue), `refile.json` (Drive studies and moves), `standalone.json`, `deck_migration.md`, `todo.md`, corrections and screening notes |
| `telegram_chapter_studies/` | The Telegram export: `chapter_studies.json`, `by_book/NN Book.md`, `coverage.csv`, `extract_studies.py` |
| `img/` | Logos, icons, and `pictures/` (the Memes tab); `pictures/thumbs/` are the grid's small copies, **made by `tools/build_lessons.py`** (needs Pillow) |

## Build order
Run what applies, in this order, then check:
```
python3 tools/clean_studies.py          # Telegram export + review/refile.json -> studies/data/books
python3 tools/build_deck.py <src.deck>  # or with no argument for every deck
python3 tools/build_lessons.py          # review/lessons.json -> studies/data/lessons.json, and meme thumbnails
python3 tools/build_search.py           # after the two above -> studies/data/search/
node tools/check_decks.js <built decks> # deck fit and style rules
```
Helpers: `tools/find_corrections.py` (likely mislabeled references and typos to review), `tools/sort_images.py` (sort channel images for the Memes tab), `tools/make_daniels_70th_week.py` (makes that deck's chart).

## Things that break quietly
- A study, lesson or deck edited in its **built** file is overwritten on the next build. Edit the source (`lessons/src`, `review/*.json`, the Telegram export) and rebuild.
- Forgetting `build_search.py` after new studies or lessons leaves them missing from search.
- `APP_VERSION` and the `sw.js` cache name must move together, or phones keep the old app.
- Lesson ids appear in `[[lesson:id|label]]` links across studies and decks. Renaming a deck's id breaks those links; search for the old id first.
- The Google Drive link or file id of a study must never land in the repo, a commit message or a PR (see the rule above).

## Chris's standing rules
1. **Never make me splice code.** In Claude Code, edit the files in place yourself. When I have to paste code somewhere by hand (the Apps Script editor, a chat answer), give me the complete updated file. No snippets, no "find X and replace with Y". Hand-splicing causes syntax errors.
2. **HTML lessons and decks are delivered as a single downloadable `.html` file**, not a hosted link.
3. **KJV only.** Scripture text is always the King James Version, verbatim. Never paraphrase it, modernize it, or substitute another translation, and never "correct" its spelling or archaic forms.
4. **No paid services or subscriptions** unless I ask for them. Prefer free tiers: GitHub Pages, Firebase free tier, Cloudflare R2, Google Apps Script.
5. **Ask before anything destructive or public**: force pushes, deleting files or branches, overwriting a Firebase database, or changing a live domain.
6. **Smallest change that fully solves it.** Don't refactor, rename, or restyle code I didn't ask about.
7. **Never commit secrets.** API keys, service-account JSON, and tokens go in local, untracked config.
8. **Ask before installing any skill or plugin.** When find-skills (or anything else) turns up a skill, show me its source, install count, and what its SKILL.md and any scripts do, then wait for my yes. Never install with `-y` on your own.
