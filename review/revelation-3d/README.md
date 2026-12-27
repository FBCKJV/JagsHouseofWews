# The Revelation in Two Accounts (3D)

`revelation-3d.html` is the finished page: one file that works with no internet. It is **built**, so change `src/` and rebuild.

- `src/beats.js`: the 39 scenes in order, their days, verses, words from the studies, camera places and names to tap
- `src/world.js`: everything seen. All of it is worked out from the clock, so it can be scrubbed both ways
- `models/`: the figures, carved from the author's own sheets, and a few animals from public-domain (CC0) models; see `models/CREDITS.md`
- `src/kit.js`, `src/main.js`, `src/page.html`: figures and particles; panes, bar and labels; the page
- `build.mjs`: pulls the KJV from the KJVBible repo beside this one, and stops if a reference is bad or a quotation is not in the
  Revelation studies word for word. `node build.mjs --check` checks without building

A scene with a `j:` in `beats.js` is one where the two accounts meet: the two pictures become one, with both sets of verses. In the
trumpet and vial scenes the trumpet plays in the first half and its vial in the second. The day of the Lord runs in this order: sixth
seal, Matthew 24, 1 and 2 Thessalonians, then the great multitude of Revelation 7.

Build: in any folder run `npm i three@0.170.0 esbuild world-atlas topojson-client @fontsource/crimson-pro @fontsource/im-fell-english`,
then `DEPS=<that folder> node build.mjs`.

Days follow the Daniel's 70th Week chart (Faithful Word Baptist Church, designed by Richard Miller) and the Post-Trib, Pre-Wrath
Timeline. The seventh trumpet and vial are at day 2524, not where the chart spaces them (about 2445), because Revelation 11:14-15
puts them after the two witnesses' 1260 days.
