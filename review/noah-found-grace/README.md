# But Noah Found Grace (cartoon film, in progress)

Genesis 6-9 for someone who barely knows the Bible, in five chapters and a closing lesson. The words are in `script.py`, built from the author's posts
and decks named there; lines marked `M(...)` are joining lines or plain meanings that aren't his. `P(...)` is a quiet stretch, `L(...)` a chapter's one-line lesson.

The thread: the gold light is grace in Christ. It comes on over Noah's tent, shows round the door as the LORD shuts him in, turns the altar smoke gold,
is the bow, and fills the door when Christ says "I am the door". Scene 33 matches scene 1; scene 31 matches scene 15.

Settled with the author: no sons of God or giants, end at the rainbow, the bow in soft gold.

George is directed: `direction.py` gives every line a mood, the words that carry it and its breaths. `voice.py` speaks it and reshapes the pitch,
`measure.py` checks that the marked words really are the strongest, `hear.py` that every word is clear. Then `timing.py`, `storyboard.py`, and `listen.py`
(a page where the author taps the word that should carry a line). Voice model in `voice-model/`; the venv also needs `praat-parselmouth`.

Prompts: `mkprompts.py` -> `art-prompts.md` and `sheets/copy-prompts.html`. The author's Noah is `sheets/art/noah.jpg`. Scenes 12, 21 and 22 and the
rainbow are drawn here; the three crosses in scene 30 come from `himself-a-lamb/sheets/art/crosses.jpg`.

## Status
- [x] Script, voice and storyboard, approved by the author
- [x] George directed line by line (17:41), page sent for the author's ear
- [x] Gemini and Flow prompts
- [x] Noah, made by the author
- [x] The author's pictures, 44 of them (`file_art.py` files them by scene and makes small touch-ups; `sheets/art/`)
- [ ] Six pictures: scene 3 (never made); a lioness in 17A and a doe in 17A-second (the words say male and female); the lamp and a grown Japheth in 23;
      plain doorway, Ham without a beard in 26; grown Japheth in 27
- [ ] Eight Flow clips, best first: 13A, 18, 19, 9, 13B, 32, 25, 17A (192 credits)
- [ ] Made here from the pictures, no credits: 11, 14, 15 (with the poses in `15-laughing.jpg`), 17B, 23, 26, 27 and every still
- [ ] The author to decide: `20-flood.jpg` (people in the water) in the film or not
- Fix here in 28: the ark's door should stand open, as in 27
