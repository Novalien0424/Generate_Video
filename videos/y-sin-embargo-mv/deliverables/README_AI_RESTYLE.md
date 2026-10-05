# Y sin embargo: AI restyle hand-off

The Blender animation is the motion and timing master (revision 2). Each of the 62 shots is a separate clip at
1920×1080 and 24 fps, 1.5–8.7 s long, so it fits video-to-video model limits. The clips have no audio;
the song is added at the end.

## What's in this folder
| Path | What it is |
|---|---|
| `MV_Y_sin_embargo_blender_1080p.mp4` | The complete animated music video with the song (the Blender look). |
| `ai_shots/Sxx/Sxx.mp4` | Shot Sxx, exact cut length. **Feed this to the restyle model.** |
| `ai_shots/Sxx/Sxx_handles.mp4` | The same shot plus extra frames before and after, if you want to re-cut. |
| `ai_shots/Sxx/Sxx_first.png`, `_mid.png`, `_last.png` | Anchor frames (first / middle / last). |
| `ai_shots/Sxx/prompt.txt` | The restyle prompt for that shot, plus negatives and timing. |
| `ai_shots/SHOTS.csv` | All 62 shots in film order (S01–S29, N01–N25, S43–S50): id, start/end on the song, duration, location, characters, prompt. |
| `character_refs/*_SHEET.jpg` | Turnarounds and face close-ups for each character, to use as character / identity references. |
| `story/` | `STORY.md` (story, character bible, colour script), `SHOTLIST.md` and the two research guides. |
| `tools/reassemble_ai.py` | Puts your restyled clips back on the song clock and rebuilds the film. |
| `song/Y_sin_embargo.mp3` | The original Suno track. |

## Suggested restyle workflow (FAL / Higgsfield)
1. **Lock the look on one frame first.** Restyle `N16_mid.png` (her first frontal close-up) as an image with
   the N16 prompt and the `hy26` reference sheet until you like her face and the theatre's look. Do the
   same for `S11_mid.png` (Uncle Hai) and `S07_mid.png` (Taipei night). Use those three as style
   references for everything else.
2. **Restyle shot by shot.** Use the video-to-video or restyle mode with `Sxx.mp4` as the source and the
   text from `prompt.txt`. Keep the motion and structure strength high: the timing must stay exactly as it
   is, because every cut, breath and gesture is on the music. Keep the same seed and style reference
   across a sequence (all the livehouse shots, all the grand-theatre shots, and so on).
3. **Name each result `ai_shots/Sxx/Sxx_restyled.mp4`.** Any resolution or fps is fine; the tool conforms it.
4. **Rebuild the film:**
   `python tools/reassemble_ai.py --shots ai_shots --song song/Y_sin_embargo.mp3 --out MV_restyled.mp4`
   Any shot without a `_restyled` clip falls back to the Blender render, so you can rebuild after every few
   shots and watch the film improve.

## Things that matter for this film
- **N13 → N14 is the match cut** on her turn at 2:32.14: under the Taipei arcade in the black dress, she turns
  away from the lens and the cut finds her in the Buenos Aires wing, in the red dress, as the stage lights snap on.
  Restyle both with the same framing reference so the cut still lines up.
- **N10's slip (NEVER GIVE UP) is the only text in the film,** on the back of Uncle Hai's postcard. If the model
  mangles the letters, keep the original pixels of the card (mask it) or composite N10 from the original render.
- **The transformation (N11–N14)** changes her clothes and age on hidden frames, as foreground pillars or passers-by
  wipe across her. Keep each wipe's frames; don't let the model blend two looks into one.
- **Climax transitions (N15–N25)** are done in the edit: gold flash, zoom push-through, whip blur and match cuts.
  `reassemble_ai.py` cuts the restyled clips together plainly, so re-apply those effects in your editor if you
  want them on the restyled version, or rebuild with the project's `blender/tools/assemble.py`.
- **Colour script:**
  - cold blue/green Taipei nights;
  - the warm range-hood pool;
  - the livehouse's flat white spot, then green work lights;
  - the amber streetlamp in the rain at Uncle Hai's corner;
  - the transformation through morning grey and evening gold;
  - Buenos Aires in gold and red with cyan backlight;
  - Taipei morning gold in the coda.
- **Her looks:**
  - 17: school uniform (white blouse, navy skirt, low ponytail), with a mole under her left eye;
  - 17, club: green keyhole dress, long hair down;
  - 20: cream fisherman sweater, long dark skirt, bob;
  - 23: black fitted dress, hair down;
  - 26: deep-red dress, hair swept up.
- **Uncle Hai:** 73, small, cropped white hair, dark-red scarf (a scar under it), grey sweater-vest, bandoneón.
