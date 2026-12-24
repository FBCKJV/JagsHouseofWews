# Yet It Was (short narrated video)

Three acts from the author's essay: The King, The Priest, The Sceptre. 1930s black-and-white cartoon, art made by the
author in Gemini; voice, KJV captions, timing and film finish made here. Videos are sent as MP4 files, not kept in the repo.

- `script.md`: the script to read. Built by `mkscript.py` from `script.py`; edit `script.py`, not this file.
- `gemini-prompts.md`: one art prompt per clip. Built by `mkprompts.py`; edit that file, not this one.
- `sheets/`: pages for the style sheet and storyboard given to Gemini (PNG copies beside them).
- `script.py`: narration and verses. Verses are checked against the KJV as it loads.
- `tts.py` (voice "George", with sound-by-sound fixes for misread names), `hear.py` (transcribe back), `timing.py`.
- `build.py`: sets a clip to its narration with its verse cards; one plan per scene. Use this for the scenes from 9 on.
- `scene.py`: sets one Gemini clip to its narration.
- `3d-mockup/`: the first 3D look. Set aside in favour of the Gemini art; kept for its captions and page camera.

## Decisions
Gold is saved for Christ; everything else is black and white. He is a plain silhouette with no face, and in the manger
only a golden glow, no halo. Scene 13 stays as the author wrote it.
Verses are silent-era title cards, white on black (`card.py`), one for every Scripture quotation.
The author approved scenes 2 and 3. Scene 3's wailing and wind are just right; scene 2's clip has faint music in it.

## Status
- [x] Scene 1, Herod (clip hit 6.75 s, word "destroyed" at 5.66 s)
- [x] Scene 2, crown and high priest's headdress (`scene02.py`): gold in the centre light only
- [x] Scene 3, Jeconiah (`scene03.py`): crown lifts on "judgment", verse card, two tower tops and a small cross painted out
- [x] Title and three act cards (`titles.py`), and the opening joined through scene 3
- [x] Scene 9, after the order of Melchisedec (`build.py 09`): a halo ring painted out
- [x] Scene 16, the manger (`scene16.py`): the clip's flames replaced with a soft glow; closes with a cartoon circle
- [x] Scenes 4 and 5, the family tree (`tree.py`, portraits cut by `family.py` from `sheets/family/`; needs `opencv-python-headless`)
- [x] Scenes 6 and 7 (`build.py 06 clipA.mp4,clipB.mp4`, `build.py 07`), and everything joined through Act I
- [x] Scenes 8 and 10 (`build.py`), Act II joined, and Acts I and II joined
- [x] Scenes 11 and 12 (`build.py`); the lion prompt had to drop the cub and hilltop (Flow refused it)
- [x] Scene 12: the crowned man in the crowd looked like Herod, so `scene12_fix.py` gives him a headcloth and grey collar; run it before `build.py 12`
- [x] Scene 13 (`scene13_fix.py` first: the clip's window melted out of the shelves; then `build.py 13 fixedA.mp4,clipB.mp4`)
- [x] Scene 14 (`build.py 14 clipA.mp4,clipB.mp4`)
- [x] Scene 15 (`build.py 15 15A.mp4,15B.mp4,13B.mp4,8.mp4`), with short looks back at scenes 13 and 8
- [x] Whole film joined, 4:57: 1, 2, title, Act I, 3 to 7, Act II, 8 to 10, Act III, 11 to 16
- [x] In the app (v2.81): `lessons/prophecy/video/yet-it-was.mp4`, lesson `yet-it-was`

## Rebuild
Needs ffmpeg and, in a Python venv, `kokoro-onnx soundfile faster-whisper pillow`. Put `kokoro-v1.0.onnx` and
`voices-v1.0.bin` (kokoro-onnx release "model-files-v1.0") in `voice-model/`. From this folder:

    python tts.py && python hear.py && python timing.py && python mkscript.py
    python scene.py 01 clip.mp4 scene-01.mp4 6.75 5.66
    python scene02.py clip.mp4 crimson-pro-700.ttf scene-02.mp4
    python scene03.py clip.mp4 crimson-pro-600.ttf crimson-pro-700.ttf scene-03.mp4
    python titles.py crimson-pro-600.ttf crimson-pro-700.ttf out-folder

Scenes 2 and 3 need `audio/02.wav` and `audio/03.wav`: that scene's voice, all its pieces joined with their pauses.
