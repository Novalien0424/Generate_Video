# The manifest and the page: caption languages, seasons, phones

Key formats are in `yt.py -h` and `site.py -h`; this file holds what they do not: when to use
which shape, how the page behaves, and what to look at after a template edit.

## One film, several caption languages
When every language watches the same film (one voice, captions in each language), keep one track
and give it `"subtitles"` instead of a second track: one upload per episode, one playlist, and a
caption track per language on the same video. Make a second track only when the film itself differs
(another voice, other on-screen text). Format in `yt.py -h` and `site.py -h`: the track lists each
language (`lang`, `label` for the page, `caption_name` for YouTube, optional course title, tagline
and episode label), each episode gives `"subtitles": {"en": {"title", "captions", "transcript"}}`
and may lack a language.
- `sync` adds these caption tracks after the main ones (400 units each, counted by `plan`), records
  them under the episode's `"subtitles"` in the state, retries a refused one on the next run and
  clears them with `captionId` when a film is replaced. An older state file just gains them.
- The page shows a 字幕 / Subtitles switch (the track's `label` first). A subtitle language takes
  the titles, labels, transcript and page words of that language (the main ones where an entry is
  missing; a missing transcript hides the button) and opens the player with those captions on. With
  several tracks as well, the track switch is labelled 語言 / Language beside it.
- A manifest without `"subtitles"` builds the same page as before, byte for byte (the template's
  `%%SUBS%%` sections are dropped). After a template edit, run `test_site.py`.

## Seasons: tracks that are not languages
A second season in the same language is a second track: its own `key` (`s2`), `course_title`,
`episode_label`, `playlist_title` and episodes, the same `lang` and the same `"subtitles"`. Each
track is its own videos, playlist and episode keys (`s2-01`); nothing in `yt.py`, `site.py check`
or `deploy.py verify` is keyed by language. Two keys make the page say seasons, not languages:
- `"track_switch": {"zh": "季別", "en": "Season"}` (manifest): the track switch's name, default
  語言 / Language (one language is enough; the other falls back to it). With it the words that
  call a track a language turn neutral (這個語言還沒有影片 becomes 這裡還沒有影片).
- `"caption_label": "中文"` (track): the track's own language in the 字幕 / Subtitles switch,
  default the track's `label` (which would read 第一季 / English).

```json
{"slug": "ai-course", "track_switch": {"zh": "季別", "en": "Season"},
 "tracks": [
  {"key": "s1", "label": "第一季", "caption_label": "中文", "lang": "zh-TW",
   "course_title": "…", "episode_label": "第{n}集", "yt_title": "{course}｜{label} {title}",
   "playlist_title": "… 第一季", "caption_name": "中文",
   "subtitles": [{"lang": "en", "label": "English", "caption_name": "English", "course_title": "…"}],
   "episodes": [{"n": 1, "title": "…", "video": "…", "captions": "…", "transcript": "…",
                 "subtitles": {"en": {"title": "…", "captions": "…", "transcript": "…"}}}]},
  {"key": "s2", "label": "第二季", "caption_label": "中文", "lang": "zh-TW", "…": "the same fields"}]}
```
- On the page, `?lang=zh-TW` and the browser's language open the first track of that language; a
  saved choice of another track of that language, `?lang=s2` or an episode link (`#s2-03`) wins.
  Changing season opens it at its first unwatched episode, not the same number (that is for
  languages); captions are chosen per track.
- Adding season 2 to a live course: keep the first track's key as it is (a course that started as
  `zh` keeps `zh`). The state file is keyed by episode key, so renaming `zh` to `s1` would upload
  every film of season 1 again. Only the new films upload; `sync` makes the new playlist.
- `site.py build` notes tracks that share a language while the switch is still called 語言.
  A manifest without either key builds the page it built before they existed, byte for byte
  (`tests/golden/`, checked by `test_site.py`; the template's `%%IF:NAMED%%` sections go).
- `yt.py adopt` leaves a film whose file name another episode's film shares (`ep01.mp4` in each
  season's folder): those cannot be told apart by name.
- **A level name and a short line per track** (2026-12-17): a track's `"label"` may be a level
  (`"基礎課程"`, `"進階課程"`) and its optional `"blurb"` a short line shown under it in the switch
  (`"第一季・業務與 PM"`: about ten full-width characters, or it wraps on a 360 px phone). The
  line is always visible; the track's `tagline` is the button's tooltip. A tooltip alone was
  considered and dropped: a phone has no hover, so the line would never show there. For the
  English page words, give `"track_label"` and `"blurb"` in the track's `"subtitles"` entry. The
  track `label` is not used in YouTube titles (`{label}` there is the episode label), so renaming
  it edits no video. A manifest without these keys builds the page it built before.

## Phones
The page is one template for every width: under 560 px one column with the switches on top and
full-width buttons, 560 to 999 px a two-column episode list, from 1000 px the list beside the
player. Hover effects sit in `@media (hover:hover)` (a tap would leave them stuck on), and a phone
held sideways gets a player no taller than the screen. After a template edit look at 320, 390,
844x390 and 1440 px (`site.py serve`, a browser tool that can resize), and compare 1440 px with the
page before: a phone fix must not move anything there.
