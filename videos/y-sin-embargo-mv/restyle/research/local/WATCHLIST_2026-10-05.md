# YouTube watch list: output examples for the local-route finalists

Checked 2026-10-05 with yt-dlp (title, channel, upload date, views, description read). All links resolve.
Caveat: almost all of these were made on NVIDIA GPUs at full precision. On the M6 we'd run the same models
quantized (q8/Q4), which can soften detail, so treat them as the quality ceiling.

## A. LTX-2.3 + Union-Control IC-LoRA (primary candidate: exact depth/outline passes + photoreal first frame)
- Mickmumpitz, "We Built a FREE AI Render Engine for CG & Facial Animation (ComfyUI + Blender)", 2026-06-19, 60k views. Whole CG short (motel bears commercial) rendered this way. Paid NVIDIA partnership. https://youtu.be/7J7hi-Hxpac
- Benji's AI Playground, "LTX 2.3 IC-LoRA New Cool Features: V2V ControlNet & Motion Track in ComfyUI", 2026-03-10, 23k. https://youtu.be/Jf1QzQKTH1w
- bigboss97, "LTX-2.3 V2V Union Control LoRA - on 8GB VRAM" (depth-map v2v), 2026-06-03, 13k. https://youtu.be/Q1PXfeRSlr0
- Benji's AI Playground, "LTX2 IC LoRA ControlNet Vs Wan Vace", 2026-01-09, 16k (older LTX-2, useful A/B against Wan). https://youtu.be/wesiwFmDYbk

## A'. LTX-2.3 + 3DREAL IC-LoRA (render-to-real A/B)
- fx node, "AO PLAYBLAST & AI REF FRAME & LTX 2.3 3DREAL LoRA = AI RENDERING", 2026-07-23, 281 views. Closest to our setup: playblast plus one AI reference frame. https://youtu.be/Pmn9O4Rn5LI
- The Ai Blueprint, "LTX 2.3 3D REAL Tutorial | Turn 3D Renders Into Realistic Video in ComfyUI", 2026-07-24, 6.9k. https://youtu.be/hSGRHqjmKbc
- fal's own 33-shot film made with 3DREAL (blog, not YouTube): https://blog.fal.ai/from-clay-3d-render-to-a-real-action-short-a-3d-to-ai-pipeline-with-total-control/
- Newer sibling, LTX-2.5 Layout-to-Render (days old): Mikkel Lassalle, "How to Use LTX + ComfyUI for Controlled Local AI Video | Layout to Render", 2026-10-02, 23k. https://youtu.be/dqeK4GD2Bd8

## B. MiniMax H3 Ref2VA + Fun ControlNet (secondary candidate: depth/pose control + reference images)
- Smart Vision, "MiniMax H3 Finally Has REAL Control | Pose, Depth & More in ComfyUI", 2026-08-30, 17k. Tests pose, depth, strengths, pose+depth. https://youtu.be/oH72JWQmMiI
- AI Late to Class, "MiniMax H3 Fun ControlNet ComfyUI Transfer ANY Video Pose with Image to Video", 2026-08-29, 18k. https://youtu.be/N6NUZaT71KM
- 遇見AI, "ComfyUI H3 FunControl 完整實測 (Depth/Canny/Pose/HED/MLSD)… 這是一條避坑影片", 2026-08-31 (Chinese; a pitfalls test). https://youtu.be/Hgdf8s4t9cc
- Benji's AI Playground, "MiniMax H3 Video-to-Video in ComfyUI — All-In-1 Video Editing", 2026-08-10, 46k (refs + ControlNet, character swap). https://youtu.be/3LdtyMeELWk

### H3 driven straight from a Blender playblast (no ControlNet)
- Mickmumpitz, "This new AI Render Engine is amazing!", 2026-08-12, 55k. Viewport playblast → finished render with H3. https://youtu.be/Q2oVBVQNQ_U
- Sean Magnee, "MiniMax H3 ComfyUI Tutorial – Gray Render to Cinematic Video", 2026-09-11, 3.2k. https://youtu.be/UCSsnPPsJOE

## B'. Viggle-Animate (H3 fine-tune: driving video + one repainted frame)
- Fuzz Puppy, "Viggle Animate + MiniMax H3: Character Replacement | Wan2GP Tutorial", 2026-09-09, 12k. https://youtu.be/LxV9Irklw4g
- SOTAI, "Minimax H3 Character Replacement: The Fastest ComfyUI Workflow Just Dropped!", 2026-09-12, 12k. https://youtu.be/Ff-_9m32Qq0

## Head-to-head comparisons
- Fuzz Puppy, "AI Face Motion Control - MiniMax H3 vs LTX-2.5", 2026-08-27, 31k. Faces and expressions (relevant to the singing close-ups). https://youtu.be/6yUOv7WrEbM
- Hermann Fischer, "LTX 2.3 vs 2.5 vs MiniMax H3: Max Quality on RTX 5090", 2026-08-13, 6.6k. Same start image and prompt per model. https://youtu.be/ru4fZQcrE3s
- Fuzz Puppy, "MiniMax H3 vs Wan Animate 2 vs SCAIL 2: Who Wins?", 2026-08-12, 9.7k. https://youtu.be/4fT1G7Fhn3g

## Reference only (route dropped for this Mac)
- Mickmumpitz, "We Built an AI Render Engine for FREE" (Wan VACE + SkyReels), 2026-02-25, 176k. https://youtu.be/0WkixvqnPXw
- Artemii Pogodin, "AI Render Battle: ComfyUI (WAN 2.1) vs Kling, Seedance, Weavy & Higgsfield", 2026-04-07, 7.2k. https://youtu.be/hPclUYdm_uo

## On a Mac
- Tech-Practice, "MiniMax H3 on Apple Silicon: Impressive, But There's a Catch", 2026-09-04, 13k. Runs H3 with h3.c; the video also promotes a cloud service. https://youtu.be/cdKcqexF71Y

## What to look for (our film's hard parts)
- Faces through head turns and profile: does the person stay the same person within a shot?
- Camera and silhouette adherence in split screens: do bodies and walls stay where the source put them?
- Flicker or crawling texture on skin, hair and fabric; plastic-looking skin.
- Hands and feet during fast moves (dance, the collision in the rain).
- Low light, rain and practical lights (street at night, livehouse, theatre spotlights).
- Mouth shapes on singing faces.
