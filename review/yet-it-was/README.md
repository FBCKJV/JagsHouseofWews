# Yet It Was (short narrated video)

Three acts from the author's essay: The King, The Priest, The Sceptre. 1930s black-and-white cartoon, art made by the
author in Gemini; voice, KJV captions, timing and film finish made here. Videos are sent as MP4 files, not kept in the repo.

- `script.md`: the script to read. Built by `mkscript.py` from `script.py`; edit `script.py`, not this file.
- `gemini-prompts.md`: one art prompt per scene.
- `script.py`: narration and verses. Verses are checked against the KJV as it loads.
- `tts.py` (voice "George", with sound-by-sound fixes for misread names), `hear.py` (transcribe back), `timing.py`.
- `scene.py`: sets one Gemini clip to its narration.
- `3d-mockup/`: the first 3D look. Set aside in favour of the Gemini art; kept for its captions and page camera.

## Decisions
Gold is saved for Christ; everything else is black and white. He is a plain silhouette with no face, and in the manger
only a golden glow, no halo. Scene 13 stays as the author wrote it.

## Status
- [x] Scene 1, Herod (clip hit 6.75 s, word "destroyed" at 5.66 s)
- [ ] Scene 2: color fixed with `scene02.py` (gold in the centre light only). Waiting on the author: the clip shows a bishop's mitre, not Aaron's linen headdress
- [ ] Scene 3: first clip has a second crown on his head after the first falls, two thrones, crosses and minarets; new prompts written
- [ ] Next: 9 and 16, then the rest

## Rebuild
Needs ffmpeg and, in a Python venv, `kokoro-onnx soundfile faster-whisper pillow`. Put `kokoro-v1.0.onnx` and
`voices-v1.0.bin` (kokoro-onnx release "model-files-v1.0") in `voice-model/`. From this folder:

    python tts.py && python hear.py && python timing.py && python mkscript.py
    python scene.py 01 clip.mp4 scene-01.mp4 6.75 5.66
