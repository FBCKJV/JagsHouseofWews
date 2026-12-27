# Where the models came from

The great red dragon is shaped and skinned from the author's own picture by `dragon.py`: seven heads, ten horns, seven crowns.
The four horsemen and their horses are carved from the author's own turnaround sheet (front, side, back) by `riders.py`.
The beast out of the sea, the beast out of the earth, the first of the four beasts, the wings full of eyes, the mighty angel, the woman on the scarlet beast, Babylon enthroned, Abaddon, Lucifer and the locusts are carved from the author's own sheets by `figures.py` (outlines in `figures_measured.py`).

The rest are CC0 (public domain), from OpenGameArt. Credit is not required; it is given here gladly.

| Used for | Source |
|---|---|
| The other horses, lamb | Farm Animals Pack, Quaternius: opengameart.org/content/lowpoly-animated-farm-animal-pack |
| Angels' wings | Angel Wing: opengameart.org/content/angel-wing |

`convert.py` (Blender's Python, `pip install bpy`) turns the downloads into the small `.json` files here:
`python convert.py <horse|horselo|lamb|wing> <downloads folder>`. People, angels, cities and trees are made in `src/`.
The woman clothed with the sun, the two witnesses, John, the angels with the trumpets and vials, the calf, the man and the flying eagle are carved from the author's own sheets by `figures2.py`. `carve.py` is the carving tool both scripts share.
The golden altar is measured on the author's own sheet and wears its front view (`altar.py`, built in `src/kit.js`).
The four and twenty elders on their seats, the seven lamps of fire, the throne and the sealed of the twelve tribes are carved from the author's own sheets by `figures3.py`.
The pearl gates, the three palaces of the holy city, the tree of life and the jasper of the wall are measured on, and wear, the author's own sheets (`city.py`, built in `src/kit.js`).
The street of gold, the twelve foundations, the mouth of the pit, the lake of fire, the rock of hell and the first house of Jerusalem are cut from the author's own sheets (`ground.py`, built in `src/kit.js`).
