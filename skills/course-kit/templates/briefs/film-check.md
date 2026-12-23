# Check one finished film (fill in and send to a fresh reviewer after its finish run)

You check a film that is already rendered; you did not build it. Change no picture code, script, timing or record.
Scratch only in `<scratch folder>/film-check-<unit>/`. No upload, no paid service; delete nothing, stop nobody's
process. Work in the course folder `<course>` with `<python>`; `K=<kit>/scripts`.

- **Unit:** `<unit>`, a **new film** / a **revised film** whose changed scenes are `<S__, S__>` (from `<the record of
  the revision>`).
- **Title card complete at:** beat `<S__ b_>`; poster second now `<poster_at, or "not set">`.
- **Never on screen:** `<the course's banned words, or "none">`.

## What to do

1. **Verify lines.** Read the unit's line in `work/finish-status.txt` and every `[verify]` line in
   `<unit>/work/finish.log`; explain each that is not PASS. A one-frame flash: `bash $K/check_flash.sh
   <unit>/renders/<unit>-final.mp4 <seconds>` (`flash` is a fault, `move` is not).
2. **Held pictures of 4.5 s and more.** `ffmpeg -hide_banner -nostats -i <film> -vf freezedetect=n=0.003:d=4.5
   -map 0:v -f null -`; open a frame of each. A hold on a full, readable picture is fine; on an empty or half-built
   one it is not.
3. **Contact sheet.** `<unit>/renders/qa/contact_sheet.jpg`, cut into parts you can read: a blank or half-built frame,
   text over text, an empty card, a leftover of the scene before, a missing source tag.
4. **Frames at rest against the storyboard.** From the final file, not from the group projects: one frame per changed
   scene, or for a new film one per beat, after the beat's move has settled, 1280 px wide. Compare every on-screen
   string with `<unit>/STORYBOARD.md` (and `work/STORYBOARD-RULINGS.md`, which wins), character by character.
5. **Sound.** Integrated loudness and true peak (`ebur128=peak=true`); `silencedetect=n=-45dB:d=2` for a hole nobody
   planned; the first and last captions of `<unit>/work/captions.json` against the film's length.
6. **Poster.** Open the frame at the poster second: it is the title card at rest, complete. If not, name a better
   second and open that frame too.

A flaw in a beat that is unchanged from the published film is a note, not a stop.

## Report, under 100 words

`OK`, `OK WITH NOTES` or `FIX`; for each finding the time, what is wrong, the frame you saw it in and the smallest fix;
loudness and true peak; the poster second; what you did not look at.
