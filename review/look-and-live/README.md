# Look and Live (film 3, finished)

The brazen serpent: Numbers 21:4-9, John 3:1-16, and the epilogue on Nehushtan (2 Kings 18:4).
They only had to look and live, and we only have to believe on Christ lifted up. In the app: `lessons/bible/video/look-and-live.mp4` (3:53).

The script and scene list began in Antigravity. Chris made the pictures and the Flow clips (scenes 1, 3, 6, 7 and 12).
The other scenes are his still pictures, brought to life here as puppets. The Flow clips themselves are not kept in git.

| File | What it does |
|---|---|
| `voice.py`, `fix.json`, `voice.json` | George's lines (verses read from the KJV), the words he gets wrong, and the length of each line |
| `seg.py`, `plate.py`, `fixart.py` | Cut the people out of a picture, and paint the empty set behind them |
| `stage.py` | The puppet stage: joints, breathing, blinking, tears, clouds, dust, gold light, camera |
| `scenes.py` | Every animated scene. `python scenes.py 05 test` makes a contact sheet, `python scenes.py 05` renders it |
| `nic.py` | Clip 7: lamp turned grey, gold only round Christ, slow push in. Also takes the real wall from it for scene 8 |
| `join.py` | The whole film in order: `plan`, `audio`, then parts `0` to `3` |
| `art/`, `bg/`, `mk/` | Pictures, empty sets and cut-out masks. The scripts read `.png`: turn the `.webp` files back first |
| `finish.py` | The earlier tool that set one clip to the voice |

To run them again: make folders `a`, `in` and `st`, and put the voice files in `../models/`.

Decisions: brass serpent is grey, lifeless and never glows; gold only for the light around Christ; three empty crosses, no crucifix;
Nicodemus stays in the dark and is not converted; Moses holds his staff in his left hand, Hezekiah his hammer in his right;
"a thing of brass", not bronze.
