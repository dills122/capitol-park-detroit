# Capitol Park, live

The painted view from the Stott, moving, at any hour. Blender's empty city comes as pictures of its light in parts: sky from overhead and from three sides, street lamps, shops, and every window. The browser mixes those for the minute on Detroit's clock, adds the sun with real shadows, lays a wet city over the dry one when it rains, puts live people, dogs and cars in, then paints the whole frame with Open All Night's brush.

    node serve.mjs 4330                                            # then open http://127.0.0.1:4330
    node kit/page/crowd/watch.mjs [summer|autumn|winter]           # nobody may appear or vanish where they can be seen; before publishing anything that touches people
    node check.mjs [walk|regulars|guests|visitors|day|detail|calm|speed]    # snaps and collisions, three weeks of the regulars, ten days of guests at La Lanterna, a whole day of light, windows surviving the brush, paint flicker, time per frame
    node --test pace.test.mjs                                      # does every computer get a picture it can keep up with?
    node look.mjs outdir 1600x900 name:1000:1.4,.1,.2::18.5        # one picture: moment, center x, center y, height seen, then the hour
    node film.mjs out.mp4 1920x1080 27 "1000;.8889,.5,1@0;…" "5@0;25@27"   # a clip, and how the day runs in it
    node lost.mjs winter 21 .8889 .5 1 6 40 out.jpg                 # how many people the paint hides, and pictures of the worst (W=1920 FINE=4 for a picture size and brush)
    node --test sound.test.mjs                                    # camera, traffic, weather, saved levels, sources and SDK pins
    node check-sound.mjs                                          # measure each channel in muted Chrome
    node listen.mjs outdir 24 supper:summer:clear:19.5:1.18:.36:.15 # records the sound of a moment: loudness, clicks, a .wav and a picture of it (DAY=24 squeezes a whole day in)
    node film.mjs out.mp4 1920x1080 1 scenes.json                  # short real-time scenes, each keeping somebody company; THEN=scenes-winter.json puts them after a day

The page opens live: Detroit's real date and time, the season that goes with it, and the weather as it comes, so everybody sees the same moment. Anything else is a visit, and Live comes back from it. `?at=18:30` starts at an hour, `?date=2026-10-18` on a date, `?rate=720` runs the day faster, `?t=1000` fixes the walkers' clock, `?fine=4` uses a lighter brush, `?step=3` keeps to one step of `pace.js`, `?who=june` (or `walt`, `host`) leans in on somebody. `?season=winter` (or `autumn`, `summer`) picks the time of year; otherwise it goes by the date. `?sky=clear` or `?sky=falling` (rain, or snow in winter) picks the weather, `?sound=1` requests sound and may require a tap in the browser. Each season's sun keeps the hours of one day: 20 June, 18 October, 28 December. The tools take `SEASON=winter` and `SKY=falling` in front instead, and use a dry summer day without them.

| File | What it does |
|---|---|
| `clock.js` | what time it is in the picture: live, visits, pausing, a whole day in 90 seconds; Detroit's clock and sunrise for any date |
| `controls.js` | everything around the picture: buttons, keys, the track, the daybook, keeping somebody company. Another season is another picture, so the page opens again in it, with a note of what was asked for |
| `pace.js` | how large and how finely to paint, so that this computer keeps up: measured before the curtain opens and all the while after. Fast computers get the whole painting, one without a graphics card a new picture every two seconds |
| `view.js` | leaning in, looking around, the whole painting |
| `daybook.js` | the name of an hour, and what is worth seeing on a day, read from the sun, the weather and the regulars' plans |
| `cat.js`, `puss.js`, `fur.js` | the park cat: how she moves, her places and habits, and her fur: a few round bones under one soft skin, drawn by the graphics card, with her stripes and white paws worked out from where on her a point is |
| `listen.js` | the shared mixer, saved levels, focus and audio lifecycle |
| `day.js` | where the sun stands, sky color, lamps, haze, and who has a light on, for any minute |
| `shade.js` | the sun's shadows: city and trees (redrawn as the sun moves), people and cars (every frame) |
| `season.js` | what changes with the time of year: picture, sun, clothes, how many people; and the weather, which is made up: snow on about three winter days in five, showers on a third of summer days, longer rain on four autumn days in ten |
| `hours.js` | how many people, diners and cars are out at each hour, and who minds the rain |
| `stage.js` | mixes the light, puts city, figures, glow, color and paint together; loads sharper pieces as you lean in and lets go of them again; has the drawing programs built on the side before the first picture, because all at once they would hold up the whole browser; falling snow and rain |
| `figures.js` | draws people, dogs, cars, lit by light measured in Blender at the spot where they stand |
| `cast.js` | who is out: walks, pauses, talk, sips, crossing lights. Everything follows from the clock, nothing is stored |
| `life.js` | the regulars' days, as Ordinary Hours sees them: habits, and what follows from what. One world per month |
| `regulars.js` | how that looks: sitting down, crouching to a dog, carrying a tray, June's room behind the glass; also the words under a name |
| `diners.js` | La Lanterna's guests: out of the door, to their chair, and back in |
| `kit/page/crowd/`, `crowd.config.mjs` | friends who walk up to talk and people who sit down in the park, from the SDK; and its check, with this painting's doors and days |
| `spots.js` | the doors, where friends stop to talk, the regulars' own bench, table and corners, and the ways between them |
| `kit/` | pinned sound and controls from the Living Painting Kit |
| `park-sound.js` | projects this frame’s walkers, groups, occupied seats and moving trips into the SDK’s camera coordinates |
| `sound.js` | the Stott’s mix, with separate street and restaurant levels and short reflections |
| `music.js` | the eight-track programme and on-demand recordings from [Sources.json](Sources.json) and `music/` |
| `traffic.js` | signals (80 s round) and slow cars |
| `routes.mjs` | finds walkable ways around everything in the square → `data/routes.json`; to La Lanterna's chairs, and for the regulars, ways you can see from up here; from places nobody can see into to everybody else's chair, bench or corner → `data/ways.json` (`SEASON=winter` for winter's own) |
| `seen.mjs` | which ground can be seen past trees and umbrellas → `data/seen.json` |
| `data/stills/` | finished paintings of every season, sky and hour, without anybody in them. One of them hangs there within a moment, until the living one takes over (`glimpse.js`, `start.js`). Remake them with `node stills.mjs` after anything about the scene has changed |
| `data/shapes.bin` | everything that throws a shadow, packed small without losing anything (`shapes.js`). `squeeze.mjs` makes it from the `shade-v.bin` and `shade-i.bin` that come from Blender |
| `data/<season>-wet-view/` | the city after rain. Distances and window numbers come from the dry picture |
| `data/<season>/` | files that differ from summer's |
| `data/` | made by `../blender`. Do not edit by hand |

Rebuild after changing the scene (from `../blender`, each line `blender -b … -P`, see the top of each file): `scene.py -- build summer` → `parts.py -- view summer 1,4 32` (~50 min) → `pack.py -- parts summer-view whole`, then `0` and `1` side by side → `live.py` with `light a`, `light b`, `light s0` to `light s5`, `ground`, `cars`, `shadows` → `sky.py` (only if the sky model changes) → copy `build/summer-place.json` to `data/place.json` → `node seen.mjs` → `node routes.mjs` → `node squeeze.mjs`. Autumn and winter go the same way with their own name, up to `shadows` (their `live.py` files land in `data/<season>/`; no `cars` or `sky.py`), then `SEASON=winter node routes.mjs`. Rain needs only `parts.py -- view summer-wet 1,4 32` (~35 min) and `pack.py -- parts summer-wet-view whole`, `0`, `1`; the same for autumn.

Map data needs its OpenStreetMap credit on the page; it is at the end of the daybook. The painter is MIT (see `LICENSE-open-all-night.txt`); ours differs in one place: until night it judges contrast against how dark a spot is, so windows in shade keep their small strokes, more so leaning in. Ordinary Hours is MIT too (`vendor/ORDINARY-HOURS-LICENSE.txt`, version 0.3.0-alpha.7).

## Checking sound

The first speaker tap starts Music at 30%, Street at 20% and La Lanterna at 20% unless the listener has saved changes. The arrow opens the mixer. **Listen at** visits lunch, rush hour, rain, snow or late night. **Follow zoom** fades activity at the crop edges. **Fixed window** keeps the whole painting in earshot.

The street and patio use the same SDK player with separate recordings and faders. Cars, voices and weather are relative trims. The mixer still starts muted when the page first opens. The short films stay silent.

To verify both components from an up-to-date SDK checkout, run `node tool/check-paintings.mjs ../capitol-park-detroit/live/kit`. Update the pins there with `node tool/copy-sound.mjs copy ../capitol-park-detroit/live/kit` and `node tool/copy-overlay.mjs copy ../capitol-park-detroit/live/kit`. Keep local bindings outside the pinned directory.
