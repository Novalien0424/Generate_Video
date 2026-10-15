# Clinic explainer

Use approved `SCRIPT.md`/`FACTS.md` and the user's voice recordings; preserve accepted ad tone.
The recorded approved claims are 「15年以上」 experience and 「約1小時」 operation time.
Do not add new medical claims without checking sources and updating the facts document.
No bottom caption bar; deliver a transcript. The approved portrait end-card name is
「如一聯合診所－鍾雲霓外科診所」.

`hf/` is the landscape project; `hf-portrait/` is the separately designed 1080×1920 version.
They share timing under `work/`. Edit source builders and regenerate HTML rather than
patching generated markup: landscape `hf/tools/build_index.py`; portrait `hf-portrait/tools/build.py`.
Rebuild font subsets after on-screen text changes with the corresponding `tools/subset_fonts.sh`.
For narration changes, inspect the existing ASR/alignment/cue workflow and regenerate cues first.
Read the relevant child `AGENTS.md` for framework checks; keep each project's CLI pin.
