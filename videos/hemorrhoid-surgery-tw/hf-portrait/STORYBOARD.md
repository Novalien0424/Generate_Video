---
message: "痔瘡到了需要手術的程度，交給我們：流程清楚、當天回家、恢復快，全程有人照顧"
audience: "Adults in Taiwan with hemorrhoid trouble weighing surgery, watching on a phone"
mode: autonomous
canvas: 1080x1920
fps: 30
duration: 173.75
clock: ../work/narration.wav (spans and cue words in ../work/cues.json; extra word cues computed by tools/build.py)
transition: vertical push-up 0.8s power2.inOut, centred on each span boundary
music: V3 bed "Playground Fun" at -12 dB, mixed at compose time
---

Version: v2 (2026-10-05). Arc: worry (S01) → understand (S02) → decide (S03) → our method (S04) → your day
(S05) → your recovery (S06) → trust + invitation (S07) → call (S08).

**Spine.** 小桃, a peach sticker (big mint leaf with a teal vein, stubby arms and feet, plum sticker outline,
only a faint crease at the top — deliberately not the 屁桃君 silhouette) is "you". It is on stage in every
scene; its face carries the arc from sweating on the toilet (S01) to an OK face on the same toilet (S06).
Its foil 痔痔 (coral blob) pops out uninvited (S01), acts out the four grades (S02), is separated out
during surgery (S04) and is blocked by the water + fibre guards when it peeks back (S06). The broccoli buddy
recurs (S03 fibre → S05 "on holiday" for the low-residue diet). A story-style progress bar fills chapter by chapter.

**Callbacks.** S01 toilet ↔ S06 toilet. S03 broccoli ↔ S05 broccoli. S01 痔痔 「嗨～」 ↔ S04 「掰掰～」 ↔ S06 blocked.
S07 mustache peach ↔ S08 both peaches wave.

**Held frame.** S07 「痔瘡，不用再忍」: the stage stops for ~1.1s while the line lands.

**Bans.** No slideshow (each scene is one stage that changes state); no screensaver motion. No captions bar,
no 「無痛/保證」 on screen, no ✓ on outcomes (sphincter), no percentages or years that read as statistics,
no cartoon over a real photo, no anatomy model or surgical close-up, no blood beyond one small coral drop.

**Layout.** Progress bar y≈250, chapter pill y≈292 (decorative; may sit under feed headers). Must-read text
inside x 64–944, y 340–1450, never under 48px. Below y≈1470: floor band, ambient shapes, small clinic name.

## Changes from v1 (Fable review, 2026-10-05)
- Compliance: S04 banner crops the Dr. photo to her face (the anatomy model is out of frame); no ✓ on 括約肌
  (shield only); S08 adds the registered name 「如一聯合診所－鍾雲霓外科診所」, all end-card text at y ≤ 1450;
  S05 「舒眠麻醉」 → 「舒服地睡一覺」 (narrated wording); S03 battery has no numbers; S01 calendar has no years.
- Gags kept medically honest: S03 buddies hand over (point to the coral tier) instead of slumping; S03 verdict
  is a round sticker, not a rubber stamp; S03 heart → a speech bubble 「一起決定」; S06 toilet callback is a calm
  OK face that flows straight into the 7-day strip; S06 guards block 痔痔 and 「降低」 is the coral word.
- Pacing: S01 labels shortened (full headline at frame 0); S02 one weight with three stacking labels, callout
  on 血管 (2.64); S05 scroll starts 6.9, 1h is a segment inside the 3h ring; S06 one pose filmstrip and one
  「上完廁所」 card; S07 room photos placed at once, only the path and 小桃 animate; S03 小桃 stays on stage.
- Craft: toilet paper on the left (TikTok action stack is on the right); 48px text floor.

Cue times below are slot-local seconds (cues.json + word cues).

## Frame 1
status: outline
src: compositions/s01.html
slot: 0.000 + 18.778
beat: frame 0: headline 「每次上廁所，都提心吊膽？」 already set; 小桃 on a cute toilet, eyes darting, sweat bead.
chip1 2.36 粉圓 「抖抖抖」 jitter, 小桃 trembles, sweat flies. chip2 3.50 toilet-paper roll (left wall) unrolls,
one small coral drop, 「!」, 小桃 goes pale, tag 「見紅」. chip3 4.60 痔痔 pops up behind the seat 「嗨～」, tag
「腫一團」, 小桃 cringes. b 7.54 calendar (no years, each page 「忍」) sheds pages, 小桃 clenches (><), headline
「就這樣，忍了好幾年」. w1 9.84 / w2 10.36 / w3 11.10 thought bubbles 「怕痛」「怕開刀」「不好意思開口」 stack up; blush
floods, zipper mouth. c 12.40 pull back: 小桃 among ~15 peaches, headline 「痔瘡，是肛門最常見的毛病」, ul 14.52
coral underline under 最常見, bubbles 「我也是」「+1」. sub 16.08 crowd softens, 小桃 smiles, 「來看醫生，不需要難為情」.
why: hook in the first second; the crowd turns "most common" into "you're not alone".

## Frame 2
status: outline
src: compositions/s02.html
slot: 17.978 + 24.141
beat: a 0.43 headline 「痔瘡是什麼？」; tall canal cross-section, exit line 「肛門口」 at the bottom, two pillow
cushions with sleepy faces that breathe and blink. 2.64 (血管) callout 「肛門墊＝血管＋軟組織」. cause1 5.05 one weight
drops on the cushions labelled 「排便用力」; cause2 5.51 「懷孕生產」 and cause3 6.43 「年紀」 stack onto it as extra
plates; sag 7.17 cushions stretch and droop, 「呼～」, label 「慢慢鬆弛 → 痔瘡」. b 9.48 zoom to the exit stage,
headline 「依脫出程度，分成四級」, level badge + pips ①②③④. 痔痔 performs: g1 11.68 inside 「我在裡面～」 → 「不會脫出」;
g2 13.00 slides out 「咻～」 → 「排便時掉出來」, back 15.02 springs back 「縮！」 → 「會自己縮回去」; g3 16.70 stuck, glove
pushes it back 「推～」 → 「要用手才推得回去」; g4 19.02 out and bigger, g4b 20.37 glove pushes, it boings out, crying →
「一直卡在外面」. ~21.9 recap row of four mini icons.
why: one performer on one stage makes the four grades a sequence the viewer remembers.

## Frame 3
status: outline
src: compositions/s03.html
slot: 41.319 + 26.261
beat: 小桃 stays on stage (lower right) the whole scene. a 0.43 mint tier 「一、二級：先保守治療」: con1 2.13 broccoli
「飲食」, con2 2.55 water glass 「多喝水」, con3 3.27 ointment 「用藥」. right 5.26 coral tier 「三、四級：該評估手術」,
小桃 holds a clipboard: k1 7.59 「常常出血」, k2 8.37 「脫出」, k3 8.81 「腫痛影響生活」, k4 11.05 「保守治療沒起色」 — on k4 the
buddies turn and point down to the coral tier (hand-over). stamp 13.23 a round coral sticker slaps on 「評估手術」.
note 15.03 tiers glide up; 小桃 with a battery icon draining (no numbers), dizzy eyes, 「長期出血 → 可能貧血」;
n2 17.58 magnifier sweeps a friendly gut squiggle, 「請醫師排除 其他腸道問題」. doc 21.16 「要不要開刀？」; d2 22.16
Dr. 鍾 arch portrait rises (photo untouched) 「鍾雲霓 醫師」; together 23.92 小桃 beside it with a speech bubble
「一起決定」, line 「檢查後，跟你一起做決定」.
why: "try this first" vs "time to evaluate", then the decision handed to doctor + patient together.

## Frame 4
status: outline
src: compositions/s04.html
slot: 66.780 + 18.471
beat: h 1.13 banner photo cropped to Dr. 鍾's face, headline 「我們的微創痔瘡手術」. Below, a portrait cross-section
window: canal space (left), mucosa band 「黏膜」 (blush, wavy), hemorrhoid layer with two blobs labelled 「內痔」 (above
the 肛門口 line) and 「外痔」 (below it), sphincter band 「括約肌」 (teal, calm face + shield) on the right. cut 3.51 tiny
dotted cut 「小傷口」. lift 4.91 a dotted outline traces 內痔, it floats out into the canal with a suitcase 「掰掰～」,
label 「細細分離」. safe 6.40 shield glows 「避免傷害括約肌」 (no tick). keep 8.82 mucosa glows 「保留正常黏膜」; flat 10.86
it smooths from wavy to flat with sparkles 「平整貼回」. p1 12.87 外痔 leaves too 「內痔・外痔 一次處理」; p2 15.13 chip
「必要時 搭配雷射消融」 with a soft sparkle beam.
why: the method as three layers; the suitcase joke keeps it non-graphic and memorable.

## Frame 5
status: outline
src: compositions/s05.html
slot: 84.451 + 25.829
beat: a vertical day-planner; the camera scrolls down a timeline rail. 手術前: p1 1.11 「術前2天｜低渣飲食」 (清蒸水煮・
少纖維・暫停奶類), broccoli + milk carton leave in sunglasses 「先去度假～」; p2 3.73 「前一晚｜喝清腸藥」, moon, 小桃 dashes
off 「衝～」; p3 4.85 「術前8小時｜記得空腹」 「咕嚕～」. Scroll starts 6.90 → 手術當天 settled by day 7.63: OR photo;
st1 8.25 IV drip 「麻醉專科醫師 打點滴」; st2 11.39 小桃 tucked in with a sleep mask 「舒服地睡一覺」; zzz 13.85 Zs; st3
14.69 badge 「＋局部麻醉」; op 17.23 a 3-hour ring appears with a 1-hour coral segment 「手術約1小時」; wake 18.39 mask
up, 小桃 eats a bun, recovery-lounge photo 「醒來就能走動・吃東西」; total 21.19 the ring completes 「到院→回家 約3小時」;
badge 23.25 sticker 「免住院」 + confetti, 小桃 waves from a house door.
why: the whole day as one scroll, so "當天回家" feels short.

## Frame 6
status: outline
src: compositions/s06.html
slot: 109.480 + 28.530
beat: 「回家以後」. a 1.09 a filmstrip of three poses fills left→right (坐・站・走); ticks land together at 2.23. q4 4.75
CALLBACK: the S01 toilet, 小桃 with a calm OK face 「正常排便」, flowing into b 6.73 a 7-day strip of faces 😣→🙂
「頭一週 比較不舒服」; meds 9.39 two pill buddies high-five 「止痛藥＋軟便劑」; relief 10.91 faces turn mint 「多半能緩解」.
c 13.67 one card 「上完廁所」: ✓溫水沖洗 (13.67), ✓擦藥膏 (15.25), badges 「不用換藥」 16.83 and 「不用坐浴」 17.91.
d1 18.91 小桃 hugs a pillow 「休息2～3天 再上班」; d2 20.97 dumbbell + 暫停 sign 「兩週內 避免激烈運動」; note 23.57
water + fibre guards stand up, 痔痔 peeks in and is blocked, 「保持排便順暢 → 降低復發機會」 (降低 in coral).
why: recovery as ordinary life resuming, with the honest "first week" caveat attached to the laugh.

## Frame 7
status: outline
src: compositions/s07.html
slot: 137.210 + 24.728
beat: a 1.59 Dr. 鍾 full-height portrait card, count 2.77 「15年以上」 counts up 「外科經驗」, st2 4.15 「近萬例 微創痔瘡
手術」. team 6.97 team photo 「全女性醫護團隊」, c2 8.55 「＋麻醉專科醫師」. rooms 10.98 three room photos placed at once
(術前準備 · 手術室 · 恢復室); a dotted path draws through them and 小桃 walks it; with 12.86 「每一步都陪著你」. end 14.98
HELD 「痔瘡，不用再忍」; e2 16.14 「先來門診，讓我們看看」; e3 18.22 「再一起決定 適合你的治療方式」. men 21.50
「然後記得——」; menB 22.84 mustache peach with a teal bow tie slides in 「嗨！」 + 「我們也看男病人哦！」.
why: proof by real people and rooms; the warm close; the mustache answers "only for women?".

## Frame 8
status: outline
src: compositions/s08.html
slot: 161.138 + 12.612
beat: name 1.25 「如一聯合診所」 + small 「鍾雲霓外科診所｜鍾雲霓微創痔瘡診所」. n1 2.56 「(02)」, n2 3.14 「2755」, n3 3.98
「0077」 stack in big serif numerals. kk 5.73 the two zeros open eyes and wink, 「空空七七！」. call 8.07 「記得來電！」 pill,
ringing phone; both peaches wave. Address, MRT exit, hemordr.com and 「本影片為衛教說明，實際治療方式請依醫師評估。」
held (all at y ≤ 1450); last 0.7s fades to the page.
why: the number is the call to action, so it is the largest thing in the film.
