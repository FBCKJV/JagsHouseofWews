# The Revelation, Chapters 4 to 22 (3D)

`revelation-3d.html` is the finished page: one file that works with no internet. It is **built**, so change `src/` and rebuild.

- `src/beats.js`: the 47 scenes in order, their days, verses, words from the studies, camera places and names to tap
- `src/world.js`: everything seen. All of it is worked out from the clock, so it can be scrubbed both ways
- `models/`: the figures, carved from the author's own sheets, and a few animals from public-domain (CC0) models; see `models/CREDITS.md`
- `src/kit.js`, `src/main.js`, `src/page.html`: figures and particles; the camera, bar and labels; the page
- `build.mjs`: pulls the KJV from the KJVBible repo beside this one, and stops if a reference is bad or a quotation is not in the
  Revelation studies word for word. `node build.mjs --check` checks without building

It is one story. Chapters 12-22 are told in the same days as 4-11 where they run together, and then go on past them. The order is
the author's: the recap of 27 January 2023 in the Revelation studies ("So let's recap") and the Post-Tribulation, Pre-Wrath Timeline.
Satan is cast down before the covenant (his own placing); the first five seals; then, in the midst of the week, the woman
flees; the rider on the white horse becomes the beast; the head wound and its
healing, the false prophet, the abomination, the two witnesses and the mark, all before the sixth seal; then Matthew 24 and 1 and 2
Thessalonians, with the 144,000 coming sealed with Jesus as the elect are gathered, mount Sion, and the great multitude.
Matthew 24 stands beside the seals as on the church's Book of Revelation Chronology chart. `PIECES` in `beats.js` is the "At the same time" list: what each one is doing in every scene. In the trumpet and vial scenes the trumpet plays in the first half and its vial in the second.
A scene with a `cam2:` looks one way in its first half and another in its second.

Build: in any folder run `npm i three@0.170.0 esbuild world-atlas topojson-client @fontsource/crimson-pro @fontsource/im-fell-english`,
then `DEPS=<that folder> node build.mjs`.

No scene shows a numbered day; `day` in `beats.js` only moves the mark on "The days". Those follow the Daniel's 70th Week chart (Faithful Word Baptist Church, designed by Richard Miller) and the Post-Trib, Pre-Wrath
Timeline. The seventh trumpet and vial are at day 2524, not where the chart spaces them (about 2445), because Revelation 11:14-15
puts them after the two witnesses' 1260 days.
