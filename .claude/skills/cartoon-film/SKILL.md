---
name: cartoon-film
description: Make a short narrated 1930s black-and-white cartoon film from one of Chris's studies, sermons, doctrines or essays, in the style and process of "Yet It Was" (three acts, George's voice, silent-era KJV verse cards, clips Chris makes in Google Flow, everything else made here, then into the app). Use when Chris asks for a cartoon, a film or "another one like Yet It Was", wants a Bible story made into a video, asks for Flow or Gemini "copy prompts", or sends clips for a film in progress.
---

# Cartoon films in the style of "Yet It Was"

The first film is the model: `review/yet-it-was/` (its README lists every scene and fix), lesson `yet-it-was` in the app.
CLAUDE.md rules all apply: KJV only and pulled by code, Chris's words, claims and doctrine as he wrote them, no paid
services unless he asks, merge only on "merge".

**Who does what.** Chris makes the clips in Google Flow on his phone. Claude does everything else: script, voice, verse
cards, labels, prompts, touch-ups, timing, joining, and adding it to the app.

## The style (settled; don't reopen it)

- **1930s rubber-hose cartoon**, black and white, hand-inked, grey wash, film grain, rounded projector frame.
- **Gold is saved for Christ.** Nothing else in the film has color: not crowns, fire or the priest's plate.
- **The Lord** is a plain silhouette with no face, seen against the light. No halo. As a baby: only a golden glow in the
  manger, soft and with no edge.
- **Verses are silent-era title cards**, white on black, one for every quotation, with the reference on the card. George
  reads the verse and never the reference.
- **Labels** (small cream tags) name people and places the voice doesn't make plain. No other words on the picture.
- **Three acts**, each with a title card. An opening before the title, and a very short last line. A verse or picture
  that returns ties the acts together.
- **More patience** (Chris's son's words, December 2026, after viewers said the films were too short, a digest). Tell one story slowly for
  someone who barely knows the Bible: one idea at a time, a plain meaning after each verse or hard word, quiet stretches with no voice
  (`P(seconds, what we watch)`), a question and a pause before its answer, and one line at the end of each chapter saying what it taught.
  12 to 17 minutes in chapters that can each be shown alone. The model for this is `review/noah-found-grace/` (its `script.py`, `timing.py` and `storyboard.py`).
- Voice: Kokoro "George", free and local. See "Narration in Chris's videos" in the `hyperframes` skill.
- Sound: the clips' own wind, fire and crowds, kept low under the voice. No music or speech.

## The standard: "Noah: He Walked with God"

Chris, December 2026: "This will be the standard." For a Bible story, copy `review/noah-found-grace/` (its tools, not only its look), and follow
this section wherever it differs from the older notes below.

- **Patience.** About 19 minutes, in five chapters and a closing lesson, for someone who barely knows the Bible. Quiet stretches with only the
  sound of the place. A slow camera. Dissolve between people; never whip past them.
- **Nearly free.** Chris makes one still for each scene in Gemini, then lets Gemini turn the best ones into GIFs (3 seconds, 30 drawings).
  Flow only for acting (9 credits a clip). When asking him for a picture, show him the picture it starts from; he doesn't know file names.
- **George is directed** line by line: `direction.py` (mood, the word that carries it, the breaths), `voice.py`, `hear.py`, `measure.py`, `timing.py`.
- **Pictures.** `upscale.py` / `gifclip.py` redraw the GIFs at full size. `rest.py` holds the general tools: `cam` (camera), `sky`, `water`, `rain`, `snow`,
  `breathe`, `lid` (blinks), `afloat` (the ark on the sea), `gold`, `tag`, each shot one small function. Clouds may move; whatever stands
  against them must not bend.
- **Sounds** are made in `sounds.py`: rain, deep water, wind, fire, hammers, feet, birds. Soft, and they sink under George.
- **Putting it together.** `scene.py` puts in the verse cards by itself. Then `level.py` (George equally loud in every scene) and `join.py` (app copy
  kept under GitHub's 100 MB).
- **Look before the long render.** One frame from the start, middle and end of every shot first; it takes seconds and shows most mistakes.
- **Check** with `check.py` (words, length, loudness), `jumps.py` (jumps and frozen shots) and a sheet of every scene.
- **George's voice.** Transcribing never catches an odd voice. After any reshaping of his pitch, measure it: no jumps over 8 half-steps, no
  lift over about 2.5 on a stressed word, and no single held note at the end of a sentence (`steady()` in Noah's `voice.py`).
- **No flashes.** A scene that opens on a verse opens on its card. Look for any picture on the screen under a second and a half.
- **End with "The End"** (`titles.py`), after the last picture closes.
- Look for marks nobody asked for: Flow laced a shirt into a five-pointed star.
- Watch for things out of their time: a sword at the tree before the fall, a lantern in the ark, rain before the door is shut, a door shut that
  should stand open. The same person must be the same person: the one who walks up the ramp is the young man from the street.
- **The gold** is soft on a man (it is grace on him), stronger behind Christ.

## The steps

**This is the process for every film.** Chris makes the pictures and Flow clips; the script, voice, cards, animation, fixes and joining
are all done here. "Look and Live" was tried in Google Antigravity first: it came back to these same steps with worse results, so
don't suggest it or write prompts for it.

Stop for Chris at the steps marked **(Chris)**.

1. **Choose and read the source.** The deck in `lessons/src/`, the study in `studies/data/books/`, or his essay.
2. **Script and storyboard (Chris).** Start the folder with `python3 .claude/skills/cartoon-film/new_film.py <film-id>`, write
   `script.py`, and send him the script as a readable page: what is said, what is seen, the running time. Mark any
   sentence that isn't his. One idea to a scene; a scene over 9 seconds of speech needs two clips or a verse card.
3. **Voice.** `tts.py`, `hear.py` (transcribes it back; every difference must be explained), `timing.py`. Fix misread
   names by sound in `FIX` in `tts.py`.
4. **Portraits (Chris).** Anyone in more than one scene needs one portrait first, attached to every clip they are in.
   Make sure nobody else looks like them (a crowned man in Yet It Was looked too much like Herod).
5. **Prompts (Chris).** Fill in `mkprompts.py`; it writes `gemini-prompts.md` and `sheets/copy-prompts.html`, a phone page with a
   Copy button for each. In chat give him the next two or three as copy blocks, with what to attach to each.
6. **Clips (Chris).** He sends them in any order. Look at a contact sheet of every clip before building.
7. **Build each scene** with its plan in `build.py`: the action lands on its word. Send each finished scene.
8. **Cards and joining.** `titles.py`, then `join.py`, act by act and then the whole film.
9. **Check** (below), send the film, and tell him to save it: clips and films are never kept in `review/`.
10. **Into the app** when he asks (below).

## Flow: what works

- Settings: **Video, Omni Flash, 16:9, 720p, 10 seconds, one video.** 24 credits for 8 seconds, 30 for 10 (December 2026). His Pro plan gives 1,000 a month
  on his billing date, plus 50 a day that don't carry over. Veo 3.1 Lite is 10 for 8 seconds, not yet tried with a start picture.
  A daily limit can stop him, so give the most important scenes first.
- Flow takes only pictures and video as attachments, and long pasted text gets cut off. Keep a prompt under about 1,800
  letters.
- **Be very specific.** Every prompt runs in this order: look, place, **who and how many**, timed beats (0 to 3 seconds…),
  color, camera still, leave out. `p()` in `mkprompts.py` does this.
- Say "exactly one crown," "exactly two men." Doubles are the commonest mistake.
- Leave out by name: writing, music, speech, frames, cuts, camera moves, crosses, churches, minarets, domes.
- The priest's headdress is described, not named: a rounded turban of wrapped white linen with one small plain metal plate.
- Things in an attached picture leak into the new one. Say what to use it for and what not to show.
- **Save credits with still pictures.** Scenes without acting are made free in Gemini (same prompts, "one still picture", white light and an empty
  sky) and brought to life here: `review/himself-a-lamb/stills.py` adds slow camera moves, stars, gold light, blinks, things rising or flying.
  Ask for scenes on the same place as edits of one attached picture; Gemini keeps it exactly the same.
- **Try a free GIF before Flow.** Gemini's app offers to turn a picture into a GIF (Chris found it December 2026): 3 seconds, 640x360, 30 real drawings, true
  acting, no Flow credits. `review/noah-found-grace/gifclip.py` redraws it at 1280x720 (needs `torch` and `realesr-animevideov3.pth`). Ask for one small action
  with the camera still; an action that ends where it began (a hammer blow) can repeat. Use Flow only for what a GIF gets wrong.
  Walking, crowds, water and faces come out well. **Things striking or touching do not** (a hammer went behind its peg three times): ask for everything but the
  blow, and draw the blow here from the GIF's own drawings (`hammer.py`). Two or three drawings are enough.
- **Make every clip in two steps.** Flow ignores attached portraits, but it keeps a start frame exactly. First a wide start picture in Gemini
  (free, portraits attached, checked here), then Flow with that picture as the start frame and a short prompt that only says what moves.
  Ask for wide 16:9 in the first line and check Flow's own shape setting. Clips may come back 8 seconds long; that is enough.
- **Never pay Flow to change a clip.** It charged 60 credits for the same video again. He sends the flawed clip here.
- "Interests of third-party content providers": the scene looks like a famous film. (An old lion and cub on a hilltop was
  refused; an old lion by a stone den was not.) Change the setting, not only the words.

**Fixable here:** color in the wrong place, halo rings, small stray marks, a cross or tower, late or early action, an object
missing from the first frames, one person's hat or collar. **Make again:** a face on the Lord, a doubled main figure, the wrong
action, writing across the picture.

## The tools (in `review/<film-id>/` after step 2)

Python venv in the scratchpad with `kokoro-onnx soundfile faster-whisper pillow numpy`. Put `kokoro-v1.0.onnx` and `voices-v1.0.bin`
(kokoro-onnx release "model-files-v1.0") in `voice-model/`, which git ignores.

| File | Does |
|---|---|
| `script.py` | The words, verses and scene order. Stops if a verse isn't the KJV |
| `tts.py`, `hear.py`, `timing.py` | Voice, transcribe back, `voice.wav` and `timing.json` |
| `mkprompts.py` | The Flow prompts and the copy page |
| `build.py` | `python build.py 03 clipA.mp4,clipB.mp4 voice.wav crimson-pro-600.ttf crimson-pro-700.ttf scene-03.mp4`; plans explained at the top |
| `card.py`, `titles.py` | Verse cards; title and act cards |
| `join.py` | The film, an app copy and a small copy for texting |

For harder scenes copy from `review/yet-it-was/`: `scene02.py` (gold in one light only), `scene03.py` (painting out towers),
`tree.py` and `family.py` (a diagram drawn here from cut-out portraits), `scene12_fix.py` (changing one man's hat and collar),
`scene13_fix.py` (an object that melts in late), `scene16.py` (flames into a soft glow, closing circle).

**Still pictures brought to life** (Chris liked this better than a camera drifting over a still, and it costs no credits): copy
`stage.py`, `scenes.py`, `seg.py` and `join.py` from `review/look-and-live/`. Each person is cut out of the picture and moves on
joints (head, arms, hands), with breathing, blinking and tears, over an empty set with moving clouds. Cut to closer shots inside
a scene. Keep hands wholly inside or outside a joint, or the fingers melt. Ask Flow only for what puppets can't do: walking, a hammer blow.

**Direct George, don't just record him.** Left alone he starts nearly every sentence high and falls away, so the first words get the weight (measured
December 2026: right in 77 of 171 breaths). Copy `direction.py`, `voice.py`, `measure.py` and `listen.py` from `review/noah-found-grace/` in place of `tts.py`:
every line gets a mood, its key words marked and its breaths, then is measured and transcribed back. Keep it to one or two marked words a breath.
Send Chris `listen.py`'s page; his ear has the last word. Paste his notes back into `direction.py`.

**Words George gets wrong** (start from `review/look-and-live/fix.json`): wrath is "rath", loatheth is "LOATH-eth", Nehushtan is
"nih-HUSH-tan", and "live" at the end of a sentence comes out as "lyve", so check the sounds of every "live". Transcribing does
not catch these; print the sounds he is given and read them.

Finish writing a fixed clip before starting the build that reads it. Build scenes at the same time where they don't depend on
each other.

## Checks before sending

- A contact sheet at full size: doubles, faces, stray color, labels sitting on the right person.
- Transcribe the finished scene or film and compare it with the script, in order.
- Length of picture and sound match; about -16 LUFS; no long black gaps.
- Every card reads word for word as the KJV, with no lone word on its last line.
- Claude can't hear music. Ask Chris to listen for it.

## Into the app

The app copy goes in `lessons/<series>/video/<film-id>.mp4` (GitHub refuses files over 100 MB). In `review/lessons.json` give
it its own lesson with the part "Watch the film", and add it as "Film · <name>" to the lesson it came from. List it in
`"videos"` in the same file (group "Cartoon films") for the Videos tab, with a 640x360 still beside the film, `<film-id>.jpg`. Then
`python3 tools/build_lessons.py`, bump the version in `studies/app.js` and `studies/sw.js`, test at phone size, open a PR, and wait
for "merge".
