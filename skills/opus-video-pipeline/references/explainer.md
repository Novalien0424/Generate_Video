# Explainer mode (educational videos)

Pipeline: SCRIPT.md + FACTS.md (approved) → narrate.py → scenes.json → visuals per scene (each
exactly `span_sec` long) → raw.mp4 → compose.py --voice [--music bed] → verify.py.

Contents: SCRIPT.md format · De-AI pass · Voice · Visual engine by content · Music bed.

## SCRIPT.md format (narrate.py reads it)

```markdown
# <video title>
## S01 | <scene title>
NARRATION:
<what the voice says — flowing sentences, no stage directions>
VISUAL:
<what the viewer sees; formulas; what animates on which sentence>
```
Target 120–180 s for a first video (≈ 550–800 CJK characters or 300–450 English words).
`narrate.py --dry-run` estimates duration before any voice is generated.

Teaching rules that reviews of delivered lessons enforced:

- **Idea first, name last.** Show the problem and what solves it, then give the term as the last
  thing in its passage. A name that arrives before its idea, or with "we'll explain later", is not
  learnt.
- **A demonstration shows only what the tool does**, in the tool's own verbs. Nothing recovers,
  restarts or connects by itself on screen unless the thing being taught does that; Kubernetes
  replaces a Pod, it does not move one.
- **Claim what the source supports.** State confirmed facts plainly and word the rest as what the
  source shows ("the diagram has…"). Keep each simplification in FACTS.md as a decision. No
  absolutes the source lacks (「所有的帳號」 became 「自己有權限的帳號」).
- **Check the wrong reading** of each picture: a card passed between people teaches a shared
  account, not single sign-on. Split a table cell whose answer depends on a condition. An
  arrow, link or slip between two named things states a relation: check each against FACTS.md
  (an audit-log slip dropped into another service's tray teaches a feed that does not exist).
- **A picture outlives its sentence.** When the script denies or reverses something an earlier beat
  drew, clear that drawing on the same beat: a shelf still full of recordings under 「沒有 cloud
  recording」 teaches the opposite. A hypothetical amount is drawn hollow with its condition in
  words on screen.
- **A sum card must follow from its own rows** (`4 × 30 ≈ 5,200` lacked the per-day figure), and two
  rounded figures meet with `≈`, never `＝`.
- **A figure near a real product's tile reads as that product's**, even after its plate has left:
  stage the example's costs and counts on the example's own objects.
- **A real product's mark leaves before anything fails**: beside a switched-off backup it reads
  as a claim about that product.
- **One story across scenes.** Read the script once for the story's facts only, because scenes
  drift apart (one sends the new version straight to customers, the next says it was tested first).
- **Local vocabulary.** Check technical terms against the audience's usage; for zh-TW avoid
  mainland terms (`secret` is 機密, not 密鑰).
- **Hold a new name.** A scene that ends on a new term gets a pad of at least 1.2 s after it.
- **Direct the voice per scene:** one baseline and one or two turns the picture can answer
  (`elevenlabs-v4` emotion map).

## De-AI pass (before the script approval)

Every script gets a de-AI pass on the text people hear or read: NARRATION, on-screen titles and
labels, and the delivered transcript. VISUAL directions are instructions to the builder; skip them.

| Script language | Skill |
|---|---|
| Traditional Chinese (incl. English terms inside zh-TW lines) | `speak-human-tw` (claude.ai synced: `anthropic-skills:speak-human-tw`) |
| English | `humanizer` (plugin `humanizer-blader@anthropic-plugin-directory`) |
| Both languages | each skill on its own lines |

1. Write the draft and FACTS.md first.
2. Run the skill. speak-human-tw returns a numbered list (original / why / suggested fix) and
   writes nothing until the user picks; humanizer runs in embedded mode and returns the final text.
3. Check the rewrite against FACTS.md: no number, term, unit or claim added, dropped or softened.
   Read narration as speech: keep sentences a narrator can say in one breath, and spell numbers and
   symbols the way they should be voiced.
4. Present the de-AI'd script + FACTS.md (+ the speak-human-tw list, for zh-TW) in one message.
   The user's script approval covers the picked fixes; this adds no separate gate.

Re-run the pass on any scene whose narration changes after approval. In a sub-agent or other
non-interactive run, speak-human-tw applies its fixes and reports a summary instead of asking.
If a skill is missing, say so and run `video-doctor`; do not skip the pass silently.

## Voice (demo free; final per audio.md)

| Need | Command |
|---|---|
| Fastest, offline (Mac) | `narrate.py --script SCRIPT.md --work $P/work --engine say` (Meijia zh-TW / Samantha en) |
| Best free zh-TW quality | `--engine edge-tts` (HsiaoChen / HsiaoYu / YunJhe; online, unofficial: demo voice) |
| Local neural model | `--engine cmd --cmd-template '<your tts cli> --text-file {text_file} --out {out}'`: BreezyVoice (Taiwan accent), VoxCPM2, or mlx-audio on Apple Silicon; check the tool's `--help` first. On a 16 GB Mac prefer small models and one scene at a time. |
| Paid final voice | Only after the user OKs the demo, then blind A/B and a quoted batch: [audio.md](audio.md) (ElevenLabs template, Azure). Settle it before the build: a new voice changes every span. |

Re-voice a single scene after an edit: `--scene S03`. Word-level captions: run
`align_lyrics.py --lyrics $P/work/narration_text.txt --vocals $P/work/narration.wav --work $P/work`
(or feed a SenseVoice/sherpa-onnx transcript via `--transcript`); otherwise use the
sentence-level `captions.srt` from narrate.py.

## Visual engine by content

| Content | Engine | How scenes match the voice |
|---|---|---|
| Math, physics, algorithms, formulas | **Manim CE** | One `Scene` class per script scene. End every scene with `rest = SPAN - self.renderer.time` then `if rest > 1/FPS: self.wait(rest)` (SPAN = that scene's `span_sec`; check the clip length with ffprobe). Render `manim -qh --fps <brief fps> -r 1920,1080 scenes.py S01 S02 …`, concat the clips in order (ffmpeg concat demuxer) → `renders/raw.mp4`. MathTex needs LaTeX (BasicTeX). |
| Diagrams, typography, UI, data-viz, Chinese text | **HyperFrames** (`/hyperframes`) | One sub-composition per scene at `data-start = span_start`, duration `span_sec`; mount `work/narration.wav` as the audio track; captions from `captions.json`. English-only narration can instead use `/faceless-explainer` with offline Kokoro (free) — set `music: none`, then extract its narration (`ffmpeg -i raw.mp4 -vn work/narration.wav`) for compose. |
| React ecosystem, 3D, charts libraries | **Remotion** | `assets/remotion/video-timeline.ts` → `useNarration()`; mount each scene in a `<Sequence from={round(span_start*fps)} durationInFrames={round(span_sec*fps)}>`; `<Audio src={staticFile("narration.wav")}/>`. |

Mixing engines is fine: render each scene with whatever suits it, make every clip exactly its
`span_sec` at the same size/fps, concat in scene order.

## Music bed (optional)

Demo: an instrumental made by code (Tone.js) or a local model (audio.md). Final: an **instrumental**
from Suno or ElevenLabs Music (calm, no vocals, roughly the video length; it is looped if shorter). compose.py places it at −20 dB, side-chain ducks it under the voice and fades it out:
`compose.py --video $P/renders/raw.mp4 --voice $P/work/narration.wav --music $P/input/bed.wav --out $P/renders/final.mp4 --subs $P/work/captions.srt --subs-mode soft`
