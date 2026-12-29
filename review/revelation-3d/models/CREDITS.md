# Where the models came from

The great red dragon is shaped and skinned from the author's own picture by `dragon.py`: seven heads, ten horns, seven crowns.
The four horsemen and their horses are carved from the author's own turnaround sheet (front, side, back) by `riders.py`.
The beast out of the sea, the beast out of the earth, the first of the four beasts, the wings full of eyes, the mighty angel, the woman on the scarlet beast, Babylon enthroned, Abaddon, Lucifer and the locusts are carved from the author's own sheets by `figures.py` (outlines in `figures_measured.py`).

The rest are CC0 (public domain), from OpenGameArt. Credit is not required; it is given here gladly.

| Used for | Source |
|---|---|
| The other horses | Farm Animals Pack, Quaternius: opengameart.org/content/lowpoly-animated-farm-animal-pack |
| Angels' wings | Angel Wing: opengameart.org/content/angel-wing |

`convert.py` (Blender's Python, `pip install bpy`) turns the downloads into the small `.json` files here:
`python convert.py <horse|horselo|wing> <downloads folder>`. 
The two witnesses, John, the angels with the trumpets and vials, the calf, the man and the flying eagle are carved from the author's own sheets by `figures2.py`. `carve.py` is the carving tool both scripts share.
The golden altar is measured on the author's own sheet and wears its front view (`altar.py`, built in `src/kit.js`).
The four and twenty elders on their seats, the seven lamps of fire, the throne and the sealed of the twelve tribes are carved from the author's own sheets by `figures3.py`.
The pearl gates, the three palaces of the holy city, the tree of life and the jasper of the wall are measured on, and wear, the author's own sheets (`city.py`, built in `src/kit.js`).
The cube of the holy city: its streets, smaller houses, gardens, jewelled cornice and the top of its wall are modelled and shaded in Blender (`holycity.py`, with the free `bpy` package); the great palaces and the pavement of gold are still the author's sheets.
The street of gold, the twelve foundations, the mouth of the pit, the lake of fire, the rock of hell and the first house of Jerusalem are cut from the author's own sheets (`ground.py`, built in `src/kit.js`).
The man and the woman in white, the common man, the soldier, the kings, Michael, the image of the beast, the Lamb and the scroll that unrolls seal by seal are carved from the author's own sheets by `figures4.py`.
The temple at Jerusalem, the temple in heaven, the gate towers, the wall, the second house, the great white throne and the opened books are measured on, and wear, the author's own sheets (`buildings.py`).
The dry ground, the grass, the mountain rock, the sea, the storm clouds, the clouds of glory, the limestone and the crown of the tree of life are cut from the author's own sheets (`ground2.py`).
The great palace, the tower and the merchant's house of Babylon and the merchant ship are measured on, and wear, the author's own sheets (`babylon.py`); the olive and the cypress are cut from them (`trees.py`, stood up in `src/world.js`).
The white horse, the saints on white horses, the horsemen of the kings, the horsemen with heads as of lions and the frogs are carved from the author's own sheets by `horses.py`. The tombs, the ark, the winepress, the millstone, the sword, the sickle, the harps, the palms and the censer are from the author's own sheets too (`things.py`).
The fowls of the supper of the great God, on the wing and at meat, are cut from the author's own sheet by `birds.py`.
The reading voice is Kokoro ("George", bm_george; Apache 2.0, github.com/hexgrad/kokoro), run here by `voice/voice.py`. What he reads is set in `src/voice.js`; `voice/say.json` spells old words for his ear only.
After a change to what he reads: `node build.mjs --script script.json`, `voice/voice.py`, `voice/long.py`, then `node build.mjs`.
The woman clothed with the sun, her crown of twelve stars and the moon under her feet are carved from the author's second sheet by `woman.py` (the first carving, in `figures2`, is no longer shown).
