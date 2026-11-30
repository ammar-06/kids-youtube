# Animation library

Every background moves, and every move works on every character (Mo, Zara, Mom, Dad, Grandpa, Biscuit).
Each backgrounds file has a preview script that renders every scene and puts the screenshots side by side.

## Backgrounds (25 looks so far)

| File | Scenes |
|---|---|
| `cartoon/scene2d.py` | garden with house, windmill, birds and butterflies |
| `cartoon/scenes_more.py` | playroom, park with pond, rainy street (grey sky that turns blue, then a rainbow) |
| `cartoon/scenes_beach.py` | living room at sunrise, day road, night road, beach, sandcastle close-up, shoreline with a big wave, under the sea (fish, crab, octopus), ice-cream van promenade, sunset |
| `cartoon/scenes_lib.py` | kitchen, bathroom, bedroom (day and night), playground, forest (summer, autumn, winter), snowy hill, jungle, outer space, city (day and night), birthday party, farmyard, rainbow candy land |

## Moves

- **In `rig2d.py`:** walk, enter, exit, hop, jump, spin, wave, clap (front, high and low), point, stretchy point, place hands, stomp, wag, wiggle, dance, nod, look, blink, mouth shapes and lip sync.
- **In `family_song.py`:** touching body parts (nose, ears, tummy, head) and bending to the toes.
- **In `moves.py`:** run, skip, tiptoe, march, zoom in, cartwheel, roll, cheer, shimmy, twirl, sway, bow, surprised, laugh, shrug, think, yawn, sleep, wake, peekaboo, airplane, flap, drum, row, conduct, high ten, stretch, squat jump, dizzy, hula, hug.
- **In `beach_day.py`:** swim, sleep in the car, ride in the car, holding things (ice-cream cones).

## Engines

- `story2d.py`: a song made of shots. Each shot has its own background, cast and camera. Transitions are iris, wipe, slide, zoom, swirl and bars. The vertical Short reuses the same shots, panned to the action.
- `family_song.py`: one place, the whole cast on stage. Used for videos 2–5.
- `sfx.py`: synthesized sound effects (whoosh, pop, splash, ding, vroom, snap, boing, woof, honk, sparkle, zzz, tick, bubble), mixed into the song at the moment each word is sung.
