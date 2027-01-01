# Capitol Park, Detroit

A living painting of Capitol Park in downtown Detroit, seen from the David Stott Building and looking across to the Farwell. It opens live: Detroit's own time, date and season, the same moment for everybody who tunes in. The sun crosses, shadows move, windows and lamps come on, it rains or snows some days, and people stroll through at their own pace. Lean in anywhere.

**[See it live](https://dills122.github.io/capitol-park-detroit/)**

[![Sunrise, lunch on the bench, rain, an autumn evening, snow and a summer night](pictures/moving.webp)](https://dills122.github.io/capitol-park-detroit/)

## In the picture

Move the mouse, or tap, for the controls. Scroll or pinch to lean in, drag to look around.

- **Live** is how it opens, and how to come back to now
- **Watch a day** runs one whole day, dawn to one at night, in 90 seconds
- **The track** along the bottom moves to another hour
- **The daybook** goes to another date, season or weather, lists what is worth seeing that day, and finds the people below
- **Sound** starts muted. Click the speaker or press **M**. The arrow opens separate sliders for Music, Street and La Lanterna, controls for cars, voices and weather, and a choice between following the view and listening from a fixed window

- **Walt & Biscuit** live across the square. Out at dawn, noon and dusk; the evening walk goes home by way of La Lanterna.
- **Nico** waits tables at La Lanterna, lunch and dinner. Rosa has Tuesdays. Both drop everything for Biscuit.
- **The park cat** belongs to nobody. She lives in the planting in the middle of the square, naps on its stone edge, and has a bench of her own.
- **June** has the lit window in the middle of the Farwell's front, lunch on the park bench, Sundays off. If the kitchen is still open after work, June crosses over for supper.

They are all made up, and so is everybody else you see. Nobody's day is scripted: [Ordinary Hours](https://github.com/dills122/ordinary-hours) works out each day from a few habits, so days differ and people meet, or just miss each other. When it rains they carry umbrellas, eat indoors, and Biscuit wears a coat.

The weather is made up too. It follows the time of year, not the forecast. Spring borrows summer's picture for now.

## Films

Five short ones, [all on one page](https://dills122.github.io/capitol-park-detroit/films/). They have no sound; the painting does.

[![The regulars](live/films/regulars.jpg)](https://dills122.github.io/capitol-park-detroit/films/#regulars)<br>**[The regulars](https://dills122.github.io/capitol-park-detroit/films/#regulars)**, 1:38<br>In real time, one summer day: lunch on the park bench, Walt and Biscuit’s evening walk by way of La Lanterna, June’s lit window in the Farwell, and supper across the street after work. [Full quality](https://github.com/dills122/capitol-park-detroit/releases/download/films/capitol-park-regulars-1080p.mp4).

| | |
|---|---|
| [![A summer day](live/films/summer.jpg)](https://dills122.github.io/capitol-park-detroit/films/#summer)<br>**[A summer day](https://dills122.github.io/capitol-park-detroit/films/#summer)**, 0:54<br>Before dawn to one in the morning, in under a minute. [Full quality](https://github.com/dills122/capitol-park-detroit/releases/download/films/capitol-park-summer-1080p.mp4). | [![A rainy evening](live/films/rain.jpg)](https://dills122.github.io/capitol-park-detroit/films/#rain)<br>**[A rainy evening](https://dills122.github.io/capitol-park-detroit/films/#rain)**, 0:58<br>The rain comes in, the streets shine, umbrellas go up, and Biscuit wears the yellow coat. [Full quality](https://github.com/dills122/capitol-park-detroit/releases/download/films/capitol-park-rain-1080p.mp4). |
| [![Autumn](live/films/autumn.jpg)](https://dills122.github.io/capitol-park-detroit/films/#autumn)<br>**[Autumn](https://dills122.github.io/capitol-park-detroit/films/#autumn)**, 1:20<br>A bright fall day in the park, then lunch on the bench and the lamps coming on. [Full quality](https://github.com/dills122/capitol-park-detroit/releases/download/films/capitol-park-autumn-1080p.mp4). | [![Winter](live/films/winter.jpg)](https://dills122.github.io/capitol-park-detroit/films/#winter)<br>**[Winter](https://dills122.github.io/capitol-park-detroit/films/#winter)**, 1:24<br>Sun on the snow, then more of it falling, and a dog in a red coat. [Full quality](https://github.com/dills122/capitol-park-detroit/releases/download/films/capitol-park-winter-1080p.mp4). |

## Stills

| | |
|---|---|
| ![Summer noon](pictures/summer-day.jpg) | ![Autumn, early evening](pictures/autumn-evening.jpg) |
| ![Snow in the evening](pictures/winter-evening.jpg) | ![Dusk after rain](pictures/dusk-after-rain.jpg) |

## Run it here

Needs Node 22 and a recent browser. Nothing to install, though the pictures and films make it a download of about 330 MB.

```bash
cd live && node serve.mjs 4330
```

Then open <http://127.0.0.1:4330>.

## How it is made

The square and its buildings are built from code in Blender, from map data. Blender renders the empty city once for each season, as separate pictures of its light: the sky from several sides, street lamps, shops, and every window. The page mixes those for the minute on Detroit's clock, adds the sun with real shadows, puts in live people, dogs and cars, then paints the whole frame in layers of brushwork, again and again. The shared sound player follows the moving cars, visible walkers, occupied seats, time of day and weather. It loads recordings only when you turn on sound.

| Folder | |
|---|---|
| [`live/`](live/README.md) | the living painting and its checks |
| [`blender/`](blender/README.md) | the square, the buildings and the light, all from code |

## Credit

- Streets and building outlines © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), under the [Open Database License](https://opendatacommons.org/licenses/odbl/1-0/). The map files made from them (`blender/map/`, and `place.json`, `routes.json` and `ways.json` in `live/data/`) are under the same license.
- Brushwork from [Open All Night](https://github.com/dills122/open-all-night), days kept by [Ordinary Hours](https://github.com/dills122/ordinary-hours), drawn with [three.js](https://threejs.org), all MIT.
- Sound player and controls from the [Living Painting Kit](https://github.com/dills122/living-painting-kit). *Warm Stone* and *After Eleven* were made with OpenAI Sound for [the other Capitol Park painting](https://github.com/dills122/capitol-park).
- [Street recordings by Joseph Sardin and additional music by HoliznaCC0](live/Sources.json) are [CC0](https://creativecommons.org/publicdomain/zero/1.0/).
- Lettering in [Cormorant](https://github.com/CatharsisFonts/Cormorant), under the SIL Open Font License (`live/fonts/`).
- Everything else here is under the [MIT License](LICENSE).

An artist's impression. The buildings are real; what happens in and around them is not, and none of the businesses shown had a part in it.
