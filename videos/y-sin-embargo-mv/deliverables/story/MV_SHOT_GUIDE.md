# MV Shot Guide: "Y sin embargo" (wordless tango MV)

For the screenwriter model and the 3D lead (Blender 5.2 EEVEE, 1920x1080, 24 fps, 2–10 s shots, then v2v restyle). Times are from `work/song_map.md`. Lens mm assume Blender's default 36 mm sensor (full-frame equivalent). **(WR)** = a working rule derived for this pipeline; test it on one shot first.

**Core rules**
1. **The camera stays with her.** Libatique (*A Star Is Born*): "the minute you get into the audience's perspective... you lose a little bit of your feeling for the character." Audience POV only twice: to oppress (failure) and to reveal (triumph).
2. **Stillness earns movement.** After static coverage, even a slight push feels "grand" (*The Godfather*). *Up*'s camera "doesn't really start moving until after they get married."
3. **The two performances rhyme.** Same blocking; flip light, lens and support.
4. **Light is the color script.** Cold and imposed, then the mentor's warm light, then her own key.
5. **Light for the model, grade for the audience.** v2v needs steady, well-lit sources.

---

## 1. Emotional shot vocabulary

| Function | Size / lens | Height & angle | Move | Light | Composition | Our beat |
|---|---|---|---|---|---|---|
| Isolation | WS–EWS; 24–28 mm (dwarfed) or 100–135 mm from far (cut off) | Eye level or slightly high | Static or very slow pull-out | One cold practical, pool in darkness | Small figure, ⅔ negative space, door frame-in-frame | Desk at night, seen through door gap |
| Pressure / trapped | MCU; 75–100 mm compresses walls and parents onto her | Slightly high (parents' height) | Locked, or creeping push | Hard top light, cold fluorescent, no fill | Parents as cropped dark FG shoulders, tight headroom, shelves like bars | Father taps the workbook |
| Longing / the call | CU + insert; 50–85 mm | Her eye level | Rack focus screen → face | Screen glow as moving key | Object and face layered | Grand-stage broadcast |
| Secret joy | MS→MCU; 35–50 mm | Her eye level | Slow handheld drift or lateral track | Warm lamp vs blue moonlight | Lead room, shallow DoF | Humming at 0:23 |
| Fear / stage fright | CU 85 mm shallow, or ONE dolly-zoom (dolly back + zoom in = room closes in) | High (shrinks her) | Static, except that dolly-zoom | Flat follow spot, black house | Centered, dark headroom pressing down | Voice wavers ~1:45 |
| Humiliation / collapse | High wide or top-down, 28–35 mm | Overhead (fly-bar) | Static, then an "almost imperceptible" pull-back (*Up*) | Spot dies; flat house lights snap on | Small, low, off-center; empty light circle | Voice stops 1:58 |
| Being seen / mentorship | OTS two-shot → single; 50 mm | Mentor kneels to her eye level | Static; slow push on her reaction | His warm side light spills onto her | His hand in FG, eyelines locked | Gesture on 2:03 surge |
| Resolve | CU→ECU eyes; 85–100 mm | Eye level → slightly low | Slow push after static run | Rim light rises behind her | Symmetrical, centered | Chin lifts ~2:20 |
| The leap | WS from behind → MS; 24–35 mm | Low, following | Follow into the light, or crane-up | Backlit silhouette; spot snaps on at the 152.14 cut | Vanishing point down the stage | Out of the wing |
| Triumph / catharsis | Low MCU 35–50 mm, then 18–24 mm reveal | Low, then high crane | Orbit ≤90° or push-in; crane-up over her shoulder | Warm key + cyan backlight through haze, flares | Centered, arms into open space, lit audience | 2:36–2:55 |
| Reconciliation | MS two/three-shot; 50 mm | Eye level | Static | Parents' faces lit for the first time | Parents and girl in ONE frame | Coda 2:58 |

Lenses: at the same framing, 24 mm puts us "in her inner circle" and 180 mm "completely cuts us off" (PremiumBeat). Long lenses box characters in (Safdies, Mann at 75 mm+); 35–50 mm observes honestly. *Piper* shot at the bird's scale, so put the lens at **her** eye height. The parents loom because they're shot from her height.

## 2. Movement and transitions

| Device | Emotional job | Our beat | v2v note |
|---|---|---|---|
| Push-in | Inner realization | Mentor's words land: MCU→CU over 6 s | Subject scale ≤1.5× per shot (WR) |
| Pull-out reveal | Isolation, or context arriving | After 1:58: half-empty seats | Safe if slow |
| Dolly zoom | World warps; fear | Stage-fright peak only | Once, ≥3 s, eased |
| Crane up / down | Up = release, scale; down = arrival, judgment | Down: city → her window. Up: 2:32 reveals the hall | Ease the start and stop |
| Orbit | Her world revolves around her; slow + backlit = triumph, fast = menace | 2:43.6–2:53.8 phrase | ≤90°; plain costume (patterns drift) |
| Slow lateral track | Life passing (*Up*: "they're going through life") | Study montage past doors | Very safe |
| Handheld drift | Subjectivity, nerves | First small stage | Low-frequency only |
| Rack focus | Attention shift, decision | Competition flyer → her face | Safe |
| Match on action | Intent carries across time and space | Breath in (small stage) → breath out (grand stage) | Safe (it's a cut) |
| Graphic match | Rhyme, symbol (Satoshi Kon's signature) | Desk-lamp circle → spotlight; moon → follow spot | Safe |
| Light-cue transition | World bends to her inner state (*La La Land*: lights go down until she "stands in a spotlight") | Humming: room dims to a pool. 2:32: spot snaps on | Hard snaps ON the cut; in-shot fades ≥8–12 frames |
| Whip pan | Energy | **Avoid** | Smears. Use a dark FG wipe between two restyled shots, or add blur after restyle |
| Slow motion | Time stops at the peak (*Street Spirit*) | Hair and dress at 152.14 | Animate it slow in Blender; never retime after AI |

*This Is America* joined long takes with whip-pan-style cuts and one invisible edit. Our version: 6–10 s segments joined by dark FG wipes.

## 3. Lighting for a performance film

- **Spotlight isolation.** The hard edge is the point: "stepping out of it is stepping out of the scene." Blender Spot: Blend ≈0.05–0.15, small radius. At the failure she steps **back** out of the circle; at the triumph she steps **into** it.
- **Haze and beams.** Beams need particulate. Use a low-density volume and backlight 120–180° from camera so beams rake toward the lens. Keep density constant; pulsing haze flickers after restyle.
- **Practicals.** Desk lamp, TV glow, exit signs, mirror bulbs. Every key needs a visible motivation.
- **Color script.** Home: cyan-grey fluorescent. Secret singing: warm lamp vs moonlight. Small stage: flat cold white. Mentor: amber. Grand stage: gold key against cyan or tango-red backlight; the house lights end warm. Like Ellie's pink in *Up*, the mentor's color later becomes hers. Libatique gave Ally her own key light when she owned the stage ("up until then, she existed in his light").
- **Chiaroscuro** for pressure: one key, no fill. Keep catchlights in her eyes in stage close-ups, as Broadway captures do.
- **Silhouettes** at thresholds (the wing, the doorway). **Reflections:** a backstage mirror (two selves), a glossy floor doubling the spot. Keep them broad; detailed reflections shimmer in v2v.

**First failure vs final triumph: rhyme, then flip**

| | Small stage (failure) | Grand stage (triumph) |
|---|---|---|
| Rhymes (keep identical) | Wing shot from behind; first-breath CU; center mark; hand grips skirt | Same three shots; the hand opens |
| Space / lens | Low ceiling, 35 mm close, shallow space | Deep hall, 24 mm wides + 85 mm CUs |
| Support | Handheld, unsteady | Smooth crane / Steadicam (*Bohemian Rhapsody* moved from handheld and grainy to Steadicam and crane as Queen rose) |
| Light | One flat cold spot, no haze, then work lights | Warm key, haze beams, backlight, flares |
| Audience | One oppressive POV: dark, chatty, phones | Held back until the crane-up reveal |
| Mentor / parents | Absent or looking away | Reaction arc in 2–3 inserts (*Whiplash*'s finale worked only once Fletcher is "won over" and they look "more pointedly at each other") |
| Ending | Light on an empty circle | House lit warm, crane up and out |

At most one memory flash of the failure inside the climax (the *Hurt* intercut), joined with a graphic match.

## 4. Editing to music

- Music-video editing follows rhythm, timbre, melody and form, not continuity; graphic matches and jump cuts are native (Vernallis).
- **Instrumental surges:** cut on downbeats or accents, 1–2 frames early for snap. **Vocal phrases:** cut at breaths and phrase ends, never mid-note. Key moves to phrases, as Billie Eilish blocked her one-take: "zoom out until here on these lyrics, then zoom in on the face."
- **Pattern, then break.** Alternate fast snaps with slow breathers; uniform length feels robotic.
- **Stillness before the drop.** 2:26–2:32 is one static, darkest frame, then a cut exactly on 152.14.
- **Peak.** "Audition" (*La La Land*) "begins as a tentative whisper, builds to a declarative cry"; Chazelle strips everything away and just watches her. Don't cut inside the longest phrase.

| Time | Section | Story job (suggested) | Shots | Rule |
|---|---|---|---|---|
| 0:00–0:11 | Intro A, low | Ordinary world | 1–2 | One long establishing move |
| 0:11–0:19 | Intro B, HIGH | Pressure | 3 | On accents, ≥2 s |
| 0:19–0:23 | Breath | Alone | 1 | Hold |
| 0:23–0:50 | Vocal 1 | Secret joy | 5–6 | Phrase cuts; push on 42.63 |
| 0:50–1:27 | Instrumental | Pressure / call / to the stage | 9–11 | 2–4 s downbeat cuts; hold 58.40; speed up 74.37 |
| 1:27–1:58 | Vocal 2 | Small stage, falters | 6–8 | Held, then irregular; hard stop 1:58 |
| 1:58–2:12 | Aftermath | Collapse; mentor on 122.83 | 2–3 | Longest holds |
| 2:12–2:26 | Strings rise | Mentor → resolve | 4–5 | Shot/reverse on phrases |
| 2:26–2:32 | Held breath | Before the leap | 1 | Static |
| 2:32–2:36 | Launch | Leap | 1–2 | Cut + light snap on 152.14 |
| 2:36–2:55 | Climax | Triumph | 4–5 | One unbroken ~10 s shot, 2:43.6–2:53.8 |
| 2:55–2:58 | Gasp | Audience frozen | 1 | Hold |
| 2:58–3:15 | Coda | Reconciliation | 3–4 | 4–6 s holds |
| 3:15–3:35 | Outro | Resolution | 2–3 | Pull-out rhyming with the opening |

**Total: ~45–55 shots, averaging ~4–4.5 s.**

## 5. Animation and AI-pipeline notes

- **Silhouette test.** Viewport: Flat lighting, single black color, white world. If pose and emotion don't read as a black shape, restage.
- **Depth layers.** FG: dark, defocused frame elements (curtain, seat backs, books). MG: her, with the strongest value contrast. BG: lit through haze, lower contrast. One focal point per frame.
- **Tangents.** Edges either overlap or clearly separate. Never crop at a joint (neck, wrist, knee). Keep her head off door edges and horizon lines. If FG and BG edges align, move the camera.
- **Screen direction (convention).** Her goal is screen right: she moves L→R toward it, retreats R→L at the failure, and the mentor enters from the right.
- **Faces at 1080p (WR).** If the expression must read, the face is ≥1/8 of frame height (~135 px); emotional CUs ≥1/3 (~360 px). In wides, pose carries the emotion. v2v re-invents tiny faces.
- **v2v motion limits (WR).** Screen motion ≤⅓ frame width per second (≈27 px/frame), which means pans and orbits of ≈24°/s at 24 mm, 18°/s at 35 mm, 13°/s at 50 mm, 8°/s at 85 mm. Orbit ≤90° per shot. Bezier ease ≥12 frames at both ends, with no velocity spikes. Handheld noise ≤1 Hz, ≤0.5°.
- **Source quality.** Restyle edits "stable, well-lit footage" cleanest and keeps "slow-to-moderate camera moves" coherent; "motion blur and low light degrade the signal," and shake adds drift. So render with motion blur off (add it later), expose faces brighter than the final look and grade down after. Clips ≥2 s.
- **Detail drift.** Fine patterns (stripes, lace, text) wander in orbits. Use plain costume surfaces and pin 1–3 anchor stills per shot (Aleph takes up to 5). Prompt "one change + what must stay," with the same prompt and seed per sequence. LTX: flicker, warble, identity drift and motion jumps all grow with unusual motion, fine detail and clip length.

## 6. Shot-list review checklist

1. Does every shot name ONE story function from §1? *If not, assign one or cut it.*
2. Is the camera on her side of the footlights, except the two planned audience POVs? *Move it onstage or behind her.*
3. Do lens and height match the emotion? *Swap per §1.*
4. Is the first ~25 s mostly static? *Lock off the early shots.*
5. Is the dolly-zoom used at most once? *Keep the best one.*
6. Are there no whip pans or fast spins? *Use a dark FG wipe or a match cut.*
7. Is every move within the §5 speed limits, eased? *Lengthen the shot or shrink the move.*
8. Is every shot 2–10 s? *Merge, or split at a phrase.*
9. Is 2:26–2:32 one still shot, with the cut exactly on 152.14? *Retime.*
10. Is 2:43.6–2:53.8 one unbroken shot? *Remove the internal cuts.*
11. Do vocal-passage cuts land on breaths? *Slide them to phrase ends.*
12. Do the failure and triumph share three rhyming setups? *Copy the cameras across.*
13. Do light, lens, support and audience flip between the two stages? *Apply the §3 table.*
14. Does color run cold → amber → her own warm key? *Recolor the off-script shots.*
15. Is every key light motivated? *Add a practical.*
16. Is every hard light change on a cut? *Move it, or fade over ≥8–12 frames.*
17. Does each frame pass the silhouette test, with one focal point? *Re-pose or re-angle.*
18. Is the frame free of tangents and joint crops? *Nudge the camera or the blocking.*
19. Are faces big enough wherever expression carries the beat? *Go tighter.*
20. Does each shot have FG, MG and BG layers? *Add FG dressing and BG haze.*
21. Do the mentor and parents get reaction arcs in the climax? *Add 2–3 inserts with locked eyelines.*
22. Does screen direction hold (goal = right)? *Flop the blocking.*
23. Are moving costumes and sets free of fine patterns? *Simplify, or pin anchor stills.*
24. Do the opening and closing shots rhyme (crane down / crane up)? *Mirror the move.*

## 7. Sources (read)

- https://www.studiobinder.com/blog/different-types-of-camera-movements-in-film/
- https://www.studiobinder.com/camera-shots/camera-movements/push-in-shot/
- https://www.studiobinder.com/blog/best-dolly-zoom-vertigo-effect/
- https://www.studiobinder.com/blog/match-cuts-creative-transitions-examples/
- https://www.premiumbeat.com/blog/various-focal-lengths-for-images/
- https://www.indepthcine.com/videos/focal-length
- https://theasc.com/article/shooting-stars-a-star-is-born/
- https://filmmakermagazine.com/106432-a-star-is-born-cinematographer-matthew-libatique/
- https://theasc.com/article/the-shows-must-go-on-screen/
- https://neiloseman.com/newton-thomas-sigel-on-the-cinematography-of-bohemian-rhapsody/
- https://www.motionpictures.org/2018/11/how-bohemian-rhapsodys-cinematographer-recreated-queens-most-iconic-performances/
- https://melies.co/cinematic-techniques/lighting/spotlight
- https://www.indiewire.com/features/general/inside-the-making-of-the-savage-whiplash-finale-with-editor-tom-cross-189403/
- https://nofilmschool.com/2015/04/breaking-down-oscar-winning-editing-whiplash
- https://larsenonfilm.com/la-la-land
- https://www.themoviebuff.net/2026/08/ten-years-later-la-la-land-still-knows-what-dreams-cost/
- https://www.premiumbeat.com/blog/interview-editor-this-is-america/
- https://www.indiewire.com/features/general/hiro-miurai-this-is-america-director-influences-1201963031/
- https://www.nypress.com/news/cashs-hurt-a-music-video-worthy-of-film-comparison-JXNP1020030318303189991
- https://www.itsnicethat.com/articles/my-favourite-music-video-camilla-mantovani
- https://www.nme.com/blogs/nme-radar/billie-eilish-when-the-partys-over-video-meaning-lyrics-2467555
- https://www.cambridge.org/core/books/british-music-videos-1966-2016/editing/2E87457E3550B559081310C87752BAE7
- https://www.markstudios.com/blog/editing-pacing-and-rhythm-the-invisible-craft-behind-every-great-video
- https://www.theringer.com/2022/06/14/movies/up-first-10-minutes-making-of
- https://en.wikipedia.org/wiki/Up_opening_sequence
- https://hyperallergic.com/the-art-of-pixar-chronicle-books/
- https://sciencebehindpixar.org/pipeline/sets-and-cameras
- https://www.awn.com/animationworld/captivating-magic-pixar-s-newest-short-piper
- https://blog.cg-wire.com/staging-animation-principle/
- https://pixune.com/blog/animation-staging/
- http://visualcomposing.blogspot.com/2008/07/avoiding-tangents.html
- https://www.cartoonbrew.com/anime/learn-how-satoshi-kon-edited-space-and-time-102014.html
- https://runware.ai/docs/models/runway-aleph-2-0/guides/editing-video
- https://ltx.io/blog/temporal-consistency-in-ai-video

Not usable: the pages tried for Chandelier (blocked or empty), Kendrick Lamar "HUMBLE." (empty) and Bring Me The Horizon (no craft content). None of them is cited above.
