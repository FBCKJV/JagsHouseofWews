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
- [x] The author's pictures, 46 of them (`file_art.py` files them by scene and makes small touch-ups; `sheets/art/`)
- [ ] Fix here in 23: swap the metal lantern for the clay lamp in `inside.jpg`
- [x] 13A `hammer.py` (Gemini's drawings, the blow redrawn here), 17A and 17A2 `animals.py`, 17B `tortoises.py`, 18 `walk.py`, 20 the people outside. `gif/*.mp4` are Gemini's GIFs, one frame a drawing
- [ ] Free GIFs made in Gemini from the pictures (3 seconds, 640x360, 30 drawings), 15 more of them, in the order on the copy page. `gifclip.py` redraws
      each one at 1280x720. Tested on `20-flood`: looks like the rest of the film
- [x] Scene 17 finished: `python scene.py 17 out/scene-17.mp4` (pictures, George, the verse card, film look; the next scenes go in its SHOTS)
- [x] Chris: in 17 the animals leave the picture at the right and the road to the door comes back from the right (`road.py`); footsteps and birds in the quiet
      (`sounds.py`, made here)
- [x] Chris: in 17 the first line comes round again, small and turned about, on the far road behind the second line (`herd.py`)
- [x] Scenes 20 and 25 built (`birds.py`). Noah's empty window and the flying dove both come out of the dove GIF. 20 runs in order: lights out one by one, the verse, the flood, then only water
- [x] The last seven GIFs are in: 03, 06, 13b, 27, 29, 31, 32 (saved in `gif/`). Next: build those scenes
- [x] Scenes 09, 14, 19 and 26 built (`flow.py`, `four.py`, `sounds.py`, `scene.py`) from Chris's Flow clips, 3 seconds each. 14 uses only the first 46 frames: after that Flow brought storm clouds and rain, years too soon
- [ ] Chris: a low grain in the sound, fine with the old style; when the scenes are joined, measure the quiet parts of each, make them even, and lower it if it builds up
- [x] Scene 18 built (`shut.py`, `sounds.py 18`, `scene.py 18`): the eight, Noah looks back, the empty ramp, the door shut with gold round its edge
- [x] Scene 15 built (`feast.py`, `sounds.py 15`, `scene.py 15`) from the clip Chris made in Flow, 3 seconds, 9 credits (`gif/15.mp4`). A man in it says "Look at that big ship!", left out
- [x] 25, the olive leaf (`dove.py` → `out/25-olive-leaf.mp4`)
- [x] 17D, seven clean beasts going in (`sevens.py`), on "of the clean beasts… by sevens. Remember that"; then the tortoises, in the quiet after George
- [x] Chris: no rain in 17 or 18. The first drop falls in 19, after the door is shut
- [ ] Flow only for what the GIFs can't do. Everything else is animated here (15 can also use the poses in `15-laughing.jpg`)
- [x] `20-flood` goes in at "and took them all away": dark, heavy rain, about 3 seconds, without the choking man at the lower left
- Fix here in 28: the ark's door should stand open, as in 27
