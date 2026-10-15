# Setting up a project for render-to-real

Create `<project>/restyle/` with three files. Paths inside `restyle.json` are relative to it.

## restyle.json

```json
{"project": "my-film", "fps": 24, "width": 1920, "height": 1080, "aspect": "16:9",
 "paths": {"shotlist": "../story/SHOTLIST.json", "meta": "../renders/meta/{id}.json",
           "frames": "../renders/shots/{id}", "bible": "bible.json", "ai_shots": "../deliverables/ai_shots",
           "song": "../work/master.wav", "backup": "~/Library/CloudStorage/<Drive>/<folder>/restyle_jobs"},
 "credential": {"keychain_service": "fal-api-key"},
 "budget": {"approved_usd": 0}}
```

Expected inputs: a shot list `{"shots": [{"id", "start", "end", "location", "characters", "transition_in",
"sing", "action", "camera", ...}]}` with times on the film clock, and per shot a meta file
`{"n", "cut_first", "cut_last"}` plus its lossless frames `f_####.png` (cut frames plus any handle frames). The
harness counts the handle frames on disk itself.

## bible.json (prompt preparation, shared by every request)

- `style.target` (the photoreal look in one sentence), `style.keep` (keep motion/cuts/timing exactly),
  `style.avoid`, `style.signage`.
- `characters.<id>`: `look` or `look_by_shot` (`[{"shots": [...] | ["*"], "look": id}]`).
- `looks.<id>`: `description` (photoreal wording: age, face, hair, outfit), `source_refs` (Blender renders: lookdev
  inputs, and Seedance's stylized identity refs), `approved_refs` (filled by `lookdev.py approve`, face first).
- Lookdev outputs: `refs/<look>/`, `anchors/<SHOT>_fNNNN.png`, `plates/<SHOT>_fNNNN.png` (keyed by render frame).
- `locations.<id>`: one sentence of what the set really is.
- `shots.<id>`: `flags` (`isolate`, `text`, `transformation`, `match_cut_in/out`), `looks` overrides (a list when
  the look changes inside the shot), `text` (exact on-screen words), `note`.

## beats.json (per-shot prompt content)

`{"<id>": {"beat": "...", "events": [[film_seconds, "..."]], "proxies": "..."}}`

- `beat`: what is seen and happens, present tense, photoreal words (no "animated", "render", "stylized").
- `events`: moments that must land on time; `prompts.py` converts film seconds to seconds inside each request.
- `proxies`: what simplified Blender elements stand for (silhouette crowds = real people in low light; a dark
  wipe = a passer-by out of focus). Silent proxies come back as flat shapes.

Write beats from the shot list's action text, then read the full action text again for any shot you
summarised from a truncated view: a beat must never add events the animation doesn't contain.
