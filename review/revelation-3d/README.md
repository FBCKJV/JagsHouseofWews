# The Revelation in Two Accounts (3D)

`revelation-3d.html` is the finished page: one file that works with no internet. It is **built**, so change `src/` and rebuild.

- `src/beats.js`: the 34 scenes in order, their days, verses, words from the studies, camera places and names to tap
- `src/world.js`: everything seen. All of it is worked out from the clock, so it can be scrubbed both ways
- `src/kit.js`, `src/main.js`, `src/page.html`: figures and particles; panes, bar and labels; the page
- `build.mjs`: pulls the KJV from the KJVBible repo beside this one, and stops if a reference is bad or a quotation is not in the
  Revelation studies word for word. `node build.mjs --check` checks without building

Build: in any folder run `npm i three@0.170.0 esbuild world-atlas topojson-client @fontsource/crimson-pro @fontsource/im-fell-english`,
then `DEPS=<that folder> node build.mjs`.

Days follow the Daniel's 70th Week chart (Faithful Word Baptist Church, designed by Richard Miller) and the Post-Trib, Pre-Wrath
Timeline. The seventh trumpet and vial are at day 2524, not where the chart spaces them (about 2445), because Revelation 11:14-15
puts them after the two witnesses' 1260 days.
