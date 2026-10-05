---
workflow: general-video
flow: automation
storyboard: no
message: "痔瘡到了需要手術的程度，交給我們：流程清楚、當天回家、恢復快，全程有人照顧"
destination: phone feeds (Reels, TikTok, YouTube Shorts, LINE VOOM)
aspect: 1080x1920
language: zh-TW
audience: "Adults in Taiwan with hemorrhoid trouble weighing surgery; anxious about pain, embarrassment and recovery"
length: 173.75s
angle: explainer
---

## Intent

Portrait (9:16) remake of the clinic's V3 explainer for phones, created 2026-10-05. Same approved voice
recording, same timing, same music bed. Every scene is redesigned for a vertical frame, not cropped.
User's words: "complete redesign each scene … make it funny and educational, it must be aesthetically appealing."

Concept: **「小桃的痔瘡日記」** — a peach-shaped butt mascot (小桃, stands for "you") lives through the
narration as a vertical sticker-comic, with a cheeky coral troublemaker (痔痔, the hemorrhoid) who keeps
popping out until the surgery sends it off with a suitcase. Real clinic photos carry every trust beat;
cartoons never sit on a real person's photo.

## Assets

- ../work/narration.wav (copied to assets/audio) — the user's own recording, the master clock.
- ../work/cues.json, ../work/lyrics.json, ../work/transcript.json — voice-aligned scene spans and cue words.
- ../input/music/bed_playground_fun.wav — V3 music bed, mixed at compose time (`compose.py --music-db -12`).
- Clinic photos from ../hf/assets/img (Dr. 鍾 portrait, team, consult room, OR, recovery lounge, Dr. with model).

## Customizations

- No burned-in captions (client request 2026-10-03). On-screen keywords carry the message.
- 1080x1920 only, no 4K (user 2026-10-05).
- Comic lettering in jf open 粉圓 (Huninn, OFL) for gags and SFX words; Noto Serif/Sans CJK TC for information.
- Key text and gags stay inside the phone-feed safe box: x 64–944, y 230–1500 (platform UI covers the
  right edge and the bottom ~400px).

## Notes

- Same compliance limits as the 16:9 film: no prices, testimonials, recurrence numbers, 「無痛/保證」 on
  screen, no put-downs of other treatments. Anatomy clean and non-graphic.
- Experience 「15年以上」; operation 「約1小時」; 「近萬例」 as in FACTS.md.
- Zero-cost: local render only.
