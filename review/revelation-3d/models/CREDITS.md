# Where the models came from

The great red dragon is shaped and skinned from the author's own picture by `dragon.py`: seven heads, ten horns, seven crowns.
The four horsemen and their horses are carved from the author's own turnaround sheet (front, side, back) by `riders.py`.
The beast out of the sea, the beast out of the earth, the first of the four beasts, the wings full of eyes, the mighty angel, the woman on the scarlet beast, Babylon enthroned, Abaddon, Lucifer and the locusts are carved from the author's own sheets by `figures.py` (outlines in `figures_measured.py`).

The rest are CC0 (public domain), from OpenGameArt. Credit is not required; it is given here gladly.

| Used for | Source |
|---|---|
| The other horses, lamb, calf | Farm Animals Pack, Quaternius: opengameart.org/content/lowpoly-animated-farm-animal-pack |
| Eagle | Animal Pack Vol. 2, Quaternius: opengameart.org/content/animated-animales-low-poly |
| Angels' wings | Angel Wing: opengameart.org/content/angel-wing |

`convert.py` (Blender's Python, `pip install bpy`) turns the downloads into the small `.json` files here:
`python convert.py <horse|horselo|lamb|calf|eagle|wing> <downloads folder>`. People, angels, cities and trees are made in `src/`.
