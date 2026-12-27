# Where the models came from

The great red dragon is shaped and skinned from the author's own picture by `dragon.py`: seven heads, ten horns, seven crowns.
The four horsemen are and their horses are carved from the author's own turnaround sheet (front, side, back) by `riders.py`.

The rest are CC0 (public domain), from OpenGameArt. Credit is not required; it is given here gladly.

| Used for | Source |
|---|---|
| The other horses, lamb, calf | Farm Animals Pack, Quaternius: opengameart.org/content/lowpoly-animated-farm-animal-pack |
| Eagle; lion and the seven-headed beasts (built from the wolf) | Animal Pack Vol. 2, Quaternius: opengameart.org/content/animated-animales-low-poly |
| Angels' wings | Angel Wing: opengameart.org/content/angel-wing |

`convert.py` (Blender's Python, `pip install bpy`) turns the downloads into the small `.json` files here:
`python convert.py <horse|horselo|lamb|calf|eagle|wing|lion|beast|scarlet> <downloads folder>`. People, angels, cities and trees are made in `src/`.
