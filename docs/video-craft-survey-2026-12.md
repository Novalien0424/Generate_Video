# What makes the move work?

December 12, 2026 · A study for [Generate_Video](../.agents/skills/video-pipeline/SKILL.md). The [audit](codex-harness-audit.md) separates local results from capabilities reviewed in documentation.

## What the eye follows

I sampled the public films, then stepped through the passages below in presentation order. Times refer to the versions served during this review. The observations are my reading of the edit. No reference footage enters a production.

| Film and interval | What survives the edit | A useful experiment |
|---|---|---|
| [MacBook Neo](https://www.apple.com/macbook-neo/) · 1.08–4.80 s | The arc from throw to catch survives changes in finish. A hand gives the object scale. The opening sound leaves the voice room. | Change the material mid-action. Compare the projected path and velocity either side of the cut. Try the entrance with the music held back. |
| [iPhone Duo](https://www.apple.com/iphone-duo/) · 10.64–11.81 s | One side of the display unfolds while the familiar home screen remains legible on the other side. | Fix one edge or word. Let the new working space grow from it, then pause for the first interaction. |
| [iPhone 18 Pro](https://www.apple.com/iphone-18-pro/) · 15.10–17.18 s | A centered component cuts to a drawing of the same part. Changes around it make the cut feel continuous. | Align the silhouette and apparent size of a real detail with the next graphic. Compare a direct cut to a longer morph. |
| [Linear Agent](https://linear.app/changelog/2026-03-24-introducing-linear-agent) · 4–17 s | A request takes shape in the same panel where the answer starts to appear. The viewer has a fixed place to look. | Make the input readable and hold through its consequence. For a lesson, flatten the perspective before the viewer must read fine controls. |

**The transferable idea is continuity of attention.** Rehearse the moment the viewer changes their mind. Freeze the hardest intermediate pose. Can a viewer follow the same detail into the next shot with sound off? Play the whole rough edit with sound before investing in finishes. A constant succession of smooth moves can still feel monotonous.

## How to choose a treatment

- **Product.** [Apple’s transition examples](https://developer.apple.com/videos/play/wwdc2024/10145/) and [Carbon choreography](https://www.carbondesignsystem.com/building-blocks/foundations/motion/choreography) suggest a way to connect overview and detail. Follow the selected item. Let secondary elements wait. In a real product demonstration preserve camera, time, state and the distinction between a suggestion and a confirmed result.
- **Graphic identity.** Look at [BUCK’s Google Vids work](https://buck.co/work/google-vids) and [Figma’s November production notes](https://www.figma.com/blog/how-3d-transforms-and-figmas-agent-brought-a-launch-video-to-life/). Build a small set of editable shapes, type and materials from the subject. Test one sequence with changes to copy, light and framing. A style that falls apart on the second shot needs more design work.
- **Objects and performers.** [Tendril’s material studies](https://motionographer.com/news/tendril-alo-handbag-films-leather-light-movement) and [Blender Studio’s animation workflow](https://studio.blender.org/tools/artist-guide/shot-production/animation) point to different tests. Can light and a moving silhouette tell us what a surface feels like? Does a planted foot stay planted while the center of mass moves? Block these before polishing the shader.
- **Learning.** Use [signaling and segmentation](https://pmc.ncbi.nlm.nih.gov/articles/PMC5132380/) to isolate a decision. Give viewers a chance to see the evidence before naming it. Test at player width, including [Chinese punctuation and mixed scripts](https://www.w3.org/TR/clreq/). Ask a fresh viewer what happened and what they would do next.
- **Sound.** [Zelig Sound’s December interview](https://motionographer.com/2026/12/09/unsung-heroes-zelig-sound/) and [split edits](https://helpx.adobe.com/premiere/desktop/edit-projects/trim-clips/perform-j-cuts-and-l-cuts.html) suggest designing for the cut. Try letting the next sound start before its picture. Give a recurring sound a different ending when the search resolves. Check whether the story still lands through a small mono speaker.

## Implementation choices

| Material | Starting point | What could go wrong |
|---|---|---|
| Captured software, typography | Native recordings and a deterministic compositor, [HyperFrames 0.10.36](https://github.com/heygen-com/hyperframes/releases/tag/v0.10.36) for editable HTML or [Remotion](https://www.remotion.dev/docs/upgrading) for React | A smooth zoom can hide a changed search. Match the source and inspect a dense span. Pin compatible packages and retain the film’s renderer. |
| Proof, spatial form, interactive graphics | [Manim matching transforms](https://docs.manim.community/en/stable/reference/manim.animation.transform_matching_parts.TransformMatchingTex.html), Blender or [Three.js](https://threejs.org/manual/pages/color-management.html) | Track which term or point is conserved. Verify time seeking, color conversion and the joined shot. The installed Manim differs from the current manual. |
| Voice and music | [Timestamped speech](https://elevenlabs.io/docs/api-reference/text-to-speech/convert-with-timestamps), [Suno exports](https://help.suno.com/en/articles/13925249) when authorized | A timing response still needs a listen. A region export can shift the entire lyric map. Check a late phrase as well as the first onset. |
| Explicitly commissioned generated plates | [Runway motion direction](https://help.runwayml.com/hc/en-us/articles/48324313115155-Image-to-Video-Prompting-Guide), [Veo boundary frames](https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/video/generate-videos-from-first-and-last-frames) | Matching endpoints can hide a broken action. Keep UI, logos and type local. For [Higgsfield](https://higgsfield.ai/mcp) or [fal](https://fal.ai/docs/documentation/model-apis/inference/queue), check live scope, provider approval, cap and prior job state. No provider trial was charged. |

**Delivery.** Check the destination. [YouTube’s upload advice](https://support.google.com/youtube/answer/1722171?hl=en-gb) informs our SDR example. [FFmpeg](https://www.ffmpeg.org/ffmpeg-filters.html) can convert pixels and label them in separate steps. [BS.1770](https://www.itu.int/rec/R-REC-BS.1770-5-202311-I) defines loudness and true-peak measurement. Pick targets for the actual project. For accessibility check the [WAI caption guidance](https://www.w3.org/WAI/media/av/captions/) and the destination’s timing rules. [Netflix’s guidance](https://partnerhelp.netflixstudios.com/hc/en-us/articles/360051554394-Timed-Text-Style-Guide-Subtitle-Timing-Guidelines) is one platform example.

## What to borrow from post-production

**Separate the path from the timing.** [Adobe’s interpolation examples](https://helpx.adobe.com/after-effects/desktop/animate-in-after-effects/animation-keyframes/keyframe-interpolation.html) distinguish the curve through space from the speed along it. Track a recognizable corner and the distance it travels per frame. An attractive arc can still make the corner jump. [Apple Motion’s shutter controls](https://help.apple.com/pdf/motion/en_US/motion-user-guide.pdf#page=50) give a second useful comparison. Test the fastest move with and without exposure samples. Keep authored motion smooth and recorded events on their source clock.

**Choose where the detail comes from.** [After Effects’ 2026 updates](https://helpx.adobe.com/after-effects/desktop/what-s-new/whats-new.html) cover editable SVG shapes and depth of field in Advanced 3D. [Houdini’s material simulations](https://www.sidefx.com/docs/houdini/news/21/mpm.html) suit shots where contact changes the substance itself. For a cloud that must land in exact letterforms, test a seeded mapping between surfaces and type first. It lets the editor change a word or a beat and reproduce a specific frame. The commercial applications were reference studies.

**Keep light, display and delivery distinct.** For scene-linear material, pick an [output transform for the intended display](https://docs.acescentral.com/system-components/output-transforms/). Check the image after compositing display-referred footage and type. For a reusable editing file, [Apple describes ProRes 422 HQ](https://support.apple.com/en-il/102207) and [FFmpeg documents its software encoder](https://www.ffmpeg.org/ffmpeg-codecs.html#ProRes). Export from the source composition. A higher bit depth cannot recover lost highlight or camera detail. Compare the decoded mix with the original PCM and check the viewing copy separately.

## What changes for Astra

These timings describe what the eye follows. For a product story, also check when a new viewer understands why someone needs the result. A striking shot from the middle can lose its meaning when moved to the opening. [How the blue-car example lost its setup and how to repair it](vsaas-feature-films-2026-12.md#why-the-first-survey-missed-the-story)

[OpenAI’s GPT-6.3 migration guidance](https://developers.openai.com/api/docs/guides/latest-model?model=gpt-6.3-astra#prompting-best-practices) favors comparing the same jobs as instructions shrink. The [skill guide](https://learn.chatgpt.com/docs/build-skills) and [evaluation examples](https://developers.openai.com/blog/eval-skills) support keeping entrypoints specific. Leave the creative solution open. Keep the approved facts, clock, spending authority, technical contract and a way to check the result. Use direct audio and selective video inspection where the host and permissions allow. Observe how the encoded result behaves before claiming a benefit.

[Direct a passage](../.agents/skills/video-pipeline/references/direction.md) · [Review the master](../.agents/skills/video-pipeline/references/review.md) · [Reproduce the checks](../skills/README.md#codex)
