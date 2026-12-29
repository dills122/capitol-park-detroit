# Capitol Park in Blender

The square, its buildings, trees, cars and light, all written as code. Nothing is downloaded: no photos, textures or ready-made models. Building outlines come from OpenStreetMap (credit "© OpenStreetMap contributors", ODbL).

| Step | Command | Time on this Mac |
|---|---|---|
| Draw the ground, only if paving or roads change | `blender -b --factory-startup --python-exit-code 1 -P ground.py` | 30 s |
| Build a season | `blender -b --factory-startup --python-exit-code 1 -P scene.py -- build summer` (or `autumn`, `winter`) | 5 s |
| Render | `blender -b build/summer.blend -P scene.py -- render dusk view 960x540 48 build/dusk-view` | 5 to 10 s |
| Finish: haze, glow, exposure | `blender -b --factory-startup -P finish.py -- build/dusk-view` | 1 s |

- **Moods** (`LOOKS` in `scene.py`): noon, golden, dusk, rain, autumn, snow. Add a clock time to try another hour, such as `noon@10:45`. The sun is where it really stands over Detroit at that time.
- **Viewpoints** (`CAMS`): `view` from about the 12th floor of the Stott, `park` and `tables` zoomed in from the same spot, `farwell` from a Farwell window toward La Lanterna.
- Open any `build/*.blend` in Blender to walk around or move things. Changes made there are lost at the next build unless they also go into the code.

## Real, estimated, invented

- **Real:** building outlines and positions, streets, park shape, tree positions, sun position, and what reference photos show: the Farwell's front, setback and sign, the white Malcomson, The Albert's arches and striped brick, lampposts, banners, umbrellas.
- **Estimated:** many building heights, window counts on side walls, most skyline fronts.
- **Invented:** the mural, park paving pattern, shop interiors, people, cars, exact table and string-light positions, winter lights in the trees.

## For the live version

- `empty-` before a look (`empty-dusk`) leaves out people and moving cars. A size like `2560x1440/1,0,4,4` renders one piece of a picture four times as wide.
- `parts.py` renders the empty city's light in parts (sky from four sides, lamps, shops, every window lit, and which window is which) as 1 + 16 pieces, up to 10,240 pixels wide. One set serves every hour of a season. Sunlight that has bounced once is rendered for six places of the sun, one white sun at a time, so that it keeps its color.
- `pack.py -- parts` turns those into web pieces; `pack.py -- looks` saves the color recipe as two small tables.
- `sky.py` tabulates the clear sky for every height of the sun.
- `live.py` captures the light at street level in the same parts, maps what is in the way, and exports the cars and everything that casts a shadow. See `../live/README.md`.
