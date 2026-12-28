---
name: cartoon-film
description: Make a short narrated 1930s black-and-white cartoon film from one of Chris's studies, sermons, doctrines or essays, in the style and process of "Yet It Was" (three acts, George's voice, silent-era KJV verse cards, clips Chris makes in Google Flow, everything else made here, then into the app). Use when Chris asks for a cartoon, a film or "another one like Yet It Was", wants a Bible story made into a video, asks for Flow or Gemini "copy prompts", or sends clips for a film in progress.
---

# Cartoon films in the style of "Yet It Was"

The first film is the model: `review/yet-it-was/` (its README lists every scene and fix), lesson `yet-it-was` in the app.
CLAUDE.md rules all apply: KJV only and pulled by code, Chris's words, claims and doctrine as he wrote them, no paid
services unless he asks, merge only on "merge".

## The goal: it stands on its own

Chris wants to send a film to someone with minimal Bible understanding and have them get something out of it without him there.
He showed the first two films in Sunday school (December 2026) and had to keep pausing to explain: they were held back by
credits and length, and not as thorough as he wants. So, for every film from here on:

- **Assume the viewer knows nothing.** The first time a person, place, object or Bible word comes up (Moses, the ark, atonement,
  Pharisee), the film says or shows who or what it is, in a plain line. Say when and where we are, and what happened before.
- **Give the why, not only the what**: why it happened, why it matters, how it points to Christ, and what the viewer should do.
- **After a hard verse card, say it plainly** before moving on. The card stays pure KJV; the plain words are Chris's, from his
  studies and decks. If he hasn't written the explanation, ask him; don't invent doctrine.
- **End with the gospel**, clear enough for someone who has never heard it.
- **Length follows the teaching.** No set limit. A long subject can be a series of short parts, each complete by itself.
- **Don't depend on Flow.** Chris has Google AI Pro, but on 28 December 2026 he was down to 2 Flow credits and believes it gives about 50 a
  day; a clip has cost about 30, so count on one clip a day at most. Plan every scene so the film can be finished with no Flow at
  all: still pictures from Gemini brought to life here, cards, maps and labelled drawings. Reuse sets and people from scene to
  scene and film to film (`review/*/art`, `bg`, `mk`), so fewer new pictures are needed. At the script stage, name the one to three
  scenes a Flow clip would help most, in order; each has a puppet version that stands if the clip never comes. Never suggest
  buying credits or an add-on.
- **The cold-viewer test, before any picture is made:** go through the script line by line as someone who has never opened a Bible, and
  list every place they would ask "who?", "what does that mean?" or "why?". Fix each, and show Chris the list with the script.
  Ask him where he had to stop and explain in class; those answers go in the script.

**Who does what.** Chris makes the pictures in Gemini, and a Flow clip when he has credits, on his phone. Claude does everything else: script, voice, verse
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
- Length: as long as it takes to stand on its own (see the goal above). The first three ran 4 to 6 minutes, and that was too
  tight to teach without stopping.
- Voice: Kokoro "George", free and local. See "Narration in Chris's videos" in the `hyperframes` skill.
- Sound: the clips' own wind, fire and crowds, kept low under the voice. No music or speech.

## The steps

**This is the process for every film.** Chris makes the pictures, and a few Flow clips when credits allow; the script, voice, cards, animation, fixes and joining
are all done here. "Look and Live" was tried in Google Antigravity first: it came back to these same steps with worse results, so
don't suggest it or write prompts for it.

Stop for Chris at the steps marked **(Chris)**.

1. **Choose and read the source.** The deck in `lessons/src/`, the study in `studies/data/books/`, or his essay.
2. **Script and storyboard (Chris).** Start the folder with `python3 .claude/skills/cartoon-film/new_film.py <film-id>`, write
   `script.py`, and send him the script as a readable page: what is said, what is seen, the running time, and the cold-viewer list. Mark any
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

- Settings: **Video, Omni Flash, 16:9, 720p, 10 seconds, one video.** About 30 credits on his plan in December 2026.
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
