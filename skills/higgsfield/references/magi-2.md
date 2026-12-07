# MAGI-2 (Sand AI) on Higgsfield, model id `magi_2`

Tags: **D** documented by Sand AI, Higgsfield or another API host with an example; **R** a named
user's report; **M** measured on this account. Where **M** and the others disagree, **M** wins.
When a new take settles something, add it under "Measured" and delete the line it replaces.

## Contents

- What it is
- Two modes that cannot be mixed (Frames, References)
- Prompt skeleton
- Cuts inside one clip
- Splitting a sequence into takes
- References
- Frames mode
- Audio
- What goes wrong
- Measured on this account

## What it is

- One model call makes 4–30 s of 1080p video at **25 fps** with optional audio, from text, from a
  first frame, from first + last frames, or from references (≤10 images, ≤5 videos, ≤5 audio
  clips; video and audio 2–30 s each, 30 s total per kind) (D).
- Not chunked: no extend or continuation. Anything longer than 30 s is several generations joined
  in an edit (D).
- 2.5 credits per second whatever the aspect, audio or references. No draft mode, no 720p. Two
  jobs ran at once on a Lite plan; a 4–6 s take took several minutes (M).
- No negative-prompt field. Prompt limit 15,000 characters (D).

## Two modes that cannot be mixed

| Mode | `medias` roles | Gives | Costs you |
|---|---|---|---|
| **Frames** | `start_image`, optional `end_image` | the exact first (and last) picture; the tightest lock on style and layout | no character sheet, no video reference, no audio reference in that request |
| **References** | `image_references`, `video_references`, `audio_references` | identity from sheets, timing from an animatic, a song section to cut to | the first frame is the model's own |

Choose per shot: an approved keyframe that must appear as drawn → Frames. Several cuts with the
same characters, or anything timed to music → References.

## Prompt skeleton

Long and structured beats short: the model "fills in less by itself" (D) and leaves unmentioned
things still (R, M). 300–500 words for a 4–6 s take. English description; quoted speech or lyrics
in their own language (D). Fixed things first, motion second. The labels are a convention, not
keywords. This shape produced nine usable takes out of nine (M):

```
A 6-second cut from a 2D Japanese anime opening, 16:9, three shots joined by hard cuts at 1.9 and
3.8 seconds. One unified hand-drawn cel look in all three shots. Fast, snappy key poses.

REFERENCES (in attached order)
Image 1 = SORA, the woman with the short white bob: full design sheet. Her face, hair, costume and
colours come from this image only. Ignore the sheet's grey ground, its layout and its repeated figures.
Image 2 = JIN, the man in the black coat with a white armoured gauntlet on his right forearm. Same rule.

PLACE
A flat concrete rooftop above a vast megacity at night. Strong wind from screen left.

LOOK
<the film's one style block, word for word in every take>

SHOT 1 (0.0-1.9 s), CLOSE-UP of SORA, three-quarter front, eye level, slow push-in toward her eyes.
Her hair whips to screen right for the whole shot. 0.0-0.8 s: her eyes look down at the city.
0.8-1.2 s: her eyes snap up to something enormous above. 1.2-1.9 s: her brows set, her jaw tightens.

SHOT 2 (1.9-3.8 s), HARD CUT, MEDIUM SHOT ... (framing and camera on the header line, then the
action in tenths of a second, then what keeps moving)

KEEP
SORA is always the white-haired woman in the white jacket; JIN always the man in the black coat.
SORA is a head shorter than JIN. No other people.

DO NOT INTRODUCE
Text, subtitles, logos, numbers, watermarks, extra characters, photoreal skin, 3D or CGI surfaces.

AUDIO
None.
```

Every prompt of that film as sent: `pdoom-video/films/vortex-heroes/prompts/`.

- One framing and one camera move per shot, with an end point ("push in from medium to close-up,
  ending on her eyes"). Crew words work: dolly in, orbit, crane up, tracking, handheld, locked-off (D).
- How much fits: 4–10 s one movement; 10–15 s one or two linked actions; 15–30 s three or four.
  A reaction needs 1.2–1.7 s, a gesture 1.5–2.2 s, a jump or spin 2–3.5 s; a main shot 3 s (D).
- Name the light as a source and a direction, not a mood (D).
- Keep `enhance_prompt` **off** for hand-timed prompts: the published rewriter for the preview
  model calms the action, caps events at six and retimes (D for the preview; unknown for the
  hosted model).
- Exclusions: state the look positively, then a short list at the end ("flat 2D drawing, not 3D,
  not photoreal; no text, no logos"). Sand's own samples do this (D).
- `seed` repeats a result at the same settings. Whether a 4 s seed resembles a 30 s run: unknown.

## Cuts inside one clip

No syntax; plain time ranges and the words "hard cut" (D):

- Open with the count and the cut times ("five shots joined by hard cuts at 3.2, 6.4, 8.0 and
  11.2 seconds"), then repeat each range on its shot. Ranges add up to the duration.
- Give every shot a different framing so each cut lands on a new view. Keep each character on one
  side of frame and say so.
- Accuracy: others report cuts within 0.1–0.25 s of the plan (D, R). Here, from text alone, a
  first cut came 0.3–0.7 s late; with a previs video it came 1 frame late (M). Trim in the edit.
- A one-take alternative: the same ranges describe the camera's route, each change hidden behind
  something passing the lens (D).

## Splitting a sequence into takes

A take is one generation. The price per second is the same for a 4 s take and a 30 s one, so
splitting costs only the 4 s minimum and the rounding up to a whole second. Short takes hold
quality better and fail cheaper (the user's standing instruction):

- **4–6 s a take, two to four hard cuts in it**, each shot at least 1 s. One long clip is for a
  single continuous move only.
- **One place and at most two or three referenced characters per take.** Group shots by who is in
  frame and where, not by their order in the song; the edit puts them back in order.
- **One fast action per take**, in a shot of its own, not the first and not the last.
- Round the take up to the whole second and give the spare time to the last shot as a slow
  continuing action (not "hold": that freezes the frame): it is the trimming handle.
- The same sheets in the same order and the same style block in every take of the film.
- Run the takes one at a time, the cheapest informative one first, and look at each result before
  the next is submitted: every take corrects the prompts that follow it.
- A shot that is only an insert under a second is cut from a longer shot or made from a still in
  the edit; it does not get a take.

## References

- Labels: plain `Image 1`, `Video 1`, `Audio 1`, numbered per kind in the order attached (M).
  Attach in a fixed order and define each one in the first block.
- One job per reference, and say what it does not control: "Image 1 sets her face, hair and
  uniform only, not the pose, light or background; ignore the sheet's layout and white ground" (D, R).
  A sheet's layout leaks into the video when this is left out (R).
- Matching sets: one outfit, similar light, front + three-quarter + full body (D).
- Style only: "Take only the look from Image 2: …" then describe the new scene (D).
- A **turnaround video** holds a design and its line weight better than a still sheet (D demo, R).
- A **video reference** can give the camera path only, a performance, a Blender blockout's cuts,
  or a pencil animatic's timing: "Take the timing, poses and cut points from Video 1; do not copy
  its grey paper or sketch lines" (D). Trim it to the part wanted; important action early.
- Elements (`<<<element_id>>>`) and Soul ID are not MAGI-2 inputs.

## Frames mode

- Describe what the start frame already shows, then two lists: **WHAT MOVES** and **WHAT STAYS
  STILL** (D). A prompt that describes a different scene rewrites the picture.
- Make the frame at the request's aspect and size (1920×1080 for 16:9).
- Start + end: same place, light, character and lens, one change. Build the end frame from the
  start frame with an image edit; lock the camera when both share a framing; anyone who vanishes
  needs a real exit (D).
- Fast motion from a still is where structure collapses: one movement, modest speed (D).

## Audio

- Always write the sound line; without it the model may add music (D). For a silent clip set
  `generate_audio: false` as well.
- Its own audio is the weak point (R). For a film, generate silent or discard the track and lay
  the master in the edit.
- **A song section as `audio_references`** (WAV or MP3, ≤30 s): write "Audio 1 is the soundtrack;
  use it as it is; add no other music, effects or voices" and **write the tempo and the beat or
  cut times yourself** ("126 BPM, one bar every 1.905 s; cuts on bar lines at 3.81, 7.62 …").
  Every documented beat-synced example has the arithmetic in the prompt; nobody shows the model
  finding beats alone (D). The returned audio is not guaranteed to be the upload unchanged.
- Speech lip-sync: quote the exact words, name the speaker, give the line its own range (D);
  it slips (R). Lip-sync to an uploaded sung vocal is undocumented: avoid singing shots or test one.

## What goes wrong

| Problem | Source | What to do |
|---|---|---|
| 2D animation in medium and wide shots moves too smoothly | Sand's own limitation list | closer framings; stepped actions timed in tenths of a second |
| Extreme speed: broken trajectories | Sand | short range for the fast beat, static or side-tracking camera, one direction of travel |
| Motion "stiff", "sluggish" beside Seedance | R | ask for snap-and-hold timing; cut shorter; use Seedance for the one shot that needs violence |
| Characters drift between separate generations | R | same references in the same order every time; compare with the sheet, not the last clip |
| Text misspelt | D | composite all text |
| Unwanted score | R | `generate_audio: false` |
| Safe prompts blocked as NSFW | R | reword injuries, bodies, weapons on people |
| About one keeper in seven for showcase work | D | budget takes; fix single frames in post instead of regenerating |

## Measured on this account (2026-12-01/02: nine anime takes of 4–6 s, all kept)

**What worked**

- **Labels**: plain `Image 1`, `Image 2`, `Video 1` in the order attached. No `@` needed.
- **A sheet holds a drawn design** across cuts and across separate takes (two heroes, three
  giants; front and back views both used). A plate attached as "the look and scale of the world"
  kept palette and giant-to-city scale without copying its composition.
- **Named anime devices appear when asked**: an opaque smear on a thrown arm, a white impact
  frame at a named tenth of a second, speed lines, a shockwave ring.
- **Close-ups come out on twos by themselves** (frame differences alternate); wides do not.
- Two jobs render at once on a Lite plan; a take takes several minutes.

**What went wrong, and the wording that fixes it**

| Seen | Fix |
|---|---|
| A simile was drawn: "a chain as thick as a train" gave four frames of a train | sizes in metres or against things in the scene; no comparisons to other objects |
| Text-only cut times drifted: asked 1.9 and 3.8 s, got 2.64 and 4.48; asked 1.2, got 1.52. With a previs video: asked 1.80, got 1.84 | find the real cuts with `look_at_take.py`; write each shot shorter than needed; use a previs when a cut must sit on a beat |
| Several beats in a few seconds: the first is stretched and the fast ones arrive in the last second (a giant stood still 1.1 s, then spread its wings and dived in 1.2 s) | one event per shot, or accept it and cut the still part out in the edit |
| "Hold the pose" froze the picture (26 identical frames) | say what keeps moving: "her hair and jacket keep snapping in the wind" |
| A shot's subject nearly frozen for a second before its action | start the shot's text with the motion, not with the framing; trim in the edit |
| One hero drawn child-sized beside the other | "SORA is a head shorter than JIN"; it held in the next take |
| Screen sides swapped in a late wide shot | repeat "X on the left, Y on the right" in that shot's own lines |
| `status: nsfw` on a harmless pose (refunded): "back to back, knees bent", "fist ... trembling", "light leaking between the fingers" | "stand with their backs to each other in ready stances", "closes her hand around the light", "light shining between her fingers" |
| An asked-for "opaque ink smear" came out as two frames of brown fibrous blur | cut those frames in the edit (wind-up straight to the hit pose); do not ask for smears on a face-level action |
| A job sat in the queue and failed with "Generation timed out" (refunded) | submit the same request again |

Output runs slightly long (106 frames for 4 s, 154 for 6 s, at 25 fps). A quote lives 2 hours; a
signed upload URL stopped working within 8 hours.
