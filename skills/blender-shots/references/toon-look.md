# The toon look, staging and story devices

Measured on one film (`~/Projects/pdoom-video/films/vortex-heroes`, 2026-12-03, Blender 5.2, EEVEE): numbers are
starting points that worked there, not limits.

## The look as rules

- **Three flat tones** per surface: Diffuse → Shader to RGB → a constant ColorRamp (shadow, mid,
  light), plus a rim colour from Layer Weight. `kit.toon(name, tones, rim)`.
- **Ink lines** are an inverted hull: a Solidify shell with flipped normals and a back-face-culled
  ink material (`ink=R["ink"]` in `kit.prim`). About 4.5 mm on a 0.4 m prop seen from 1.5 m. Meshes
  that repeat (chain links) share one shell mesh.
- **Light is flat colour**: emission materials (`kit.flat`) for LEDs, blades, streaks, stars. No glow
  in Blender: the edit adds bloom, so it matches the rest of the film.
- **One sun.** If a surface shows a single tone, raise the lamp; leave the ramp alone.
- **Thin parts cast no shadow**: soft shadows from chain links dithered through the ramp.
- **The backdrop is a painting**: a still on a shadeless plane fixed to the render camera, 25%
  oversize, slid a little each frame for parallax; darkened (gain about 0.6 at night) so the prop
  stands off it. **An insert between drawn shots uses a clean frame of that footage as its plate**
  (an empty sky, or the next shot's own frame behind a lock-on): over an unrelated photo-like plate
  a reviewer called the same shot "pasted on". Modelled background blocks are near-silhouettes with a parapet, a tank or antenna
  and rows of lit windows; a plain box reads as untextured CG.
- **View transform Standard**, 24 samples, PNG frames.
- **Banned**: PBR materials, depth of field, motion blur, the compositor, text objects, Freestyle.

## Staging for shots under a second

| Rule | Number that worked |
|---|---|
| The subject is big when the cut arrives | at least 30% of picture height on the first used frame |
| One idea, readable on the middle frame | 13 used frames; render 27 |
| Keep the action inside the rows the film shows | check the last frame, not only the middle |
| A logo faces the viewer while it must be read | tilt under 15°; a three-quarter view at the end of a turn |
| A thrown object travels on an arc and ends by filling the frame | about 90% of picture height two frames before the cut, then one or two near-white frames |
| Things that hit have weight | a chain link near a fifth of picture height, not a tenth |
| A trail is dimmer than its source | copies at 35% and 15%, a full object width behind |
| A hold stays alive | an outer ring turning about 40°, the subject breathing 3%, the camera pushing in 6–8% |
| A wave of small lights can be followed | each light at least 14 px, with a two-frame sparkle as it turns on |
| A state change shows on the whole object | the lamp down to about 35% as well as the LED changing colour |
| Something bound strains before it is freed | a 1° shake at about 12 Hz and rattling links |

Flashes: a white frame is a flash. Keep to three in any second across the cut and run the film's
flash check after cutting the shots in.

## Story devices that made a generated film make sense

The first cut of that film had the brand's logo only on the end card and no sign of what the brand
does. None of these needed new generated footage.

| Device | Where it is made |
|---|---|
| The product as a character: it watches, is chained and goes dark, is freed, wakes with the others | Blender shots, one prop, four states |
| The logo printed on the product | Blender: the PNG as a decal on the side facing the viewer |
| The logo's shape as the heroes' weapon: thrown, slicing, locking on | Blender inserts of 13 frames before the drawn hit |
| The logo as light inside drawn footage (a lens, a palm, a ring) | the edit: an additive patch tracked in the source frame's own coordinates |
| What each antagonist stands for | the edit: a name and a two-word charge on its card |
| The product's point of view: camera feeds with analytics boxes that tear to "signal lost" | the edit |
| The payoff: a wall of feeds coming back, then the end card over the product at dawn | the edit over a running Blender shot |

Order in the film: state the world in the first eight seconds (who watches, who takes it away),
give each fight a charge, show the thing being freed straight after the hit that frees it, and end
on the product working.
