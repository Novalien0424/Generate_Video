# Check one finished film (fill in and send to a fresh reviewer after its finish run)

You check a film that is already rendered; you did not build it. Change no picture code, script, timing or record.
Scratch only in `<scratch folder>/film-check-<unit>/`. No upload, no paid service; delete nothing, stop nobody's
process. Work in the course folder `<course>` with `<python>`; `K=<kit>/scripts`.

- **Unit:** `<unit>`, a **new film** / a **revised film** whose changed scenes are `<S__, S__>` (from `<the record of
  the revision>`).
- **Title card complete at:** beat `<S__ b_>`; poster second now `<poster_at, or "not set">`.
- **Never on screen:** `<the course's banned words, or "none">`.
- **Labels a kind of picture must carry:** `<picture: label, e.g. generated picture: "synthetic picture"; or "none">`.
- **Qualifiers a claim must carry:** `<claim: qualifier, e.g. "when enabled", "as of <date>"; or "none">`.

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
5. **What one frame at rest does not show.**
   - Labels: the label is there for every moment its picture is visible, also while the picture enters, leaves, is
     dimmed or shrunk. Take every frame around each entrance and exit, not one frame a beat.
   - Qualifiers: on the same frame as the claim, wherever the plate or phrase stands, also in later scenes where it
     stands dimmed as context.
   - Chapter names are on-screen wording: read them against the same rules. A renamed chapter must still fit its slot
     (the finish run stops on a name that does not): shorten the name, do not shrink the type.
   - Camera push or pan: three frames across the move (start, middle, end), for anything cut by the frame edge or slid
     under another element.
   - A numeral or label under a moving marker: every position the marker takes.
   - A number beside an icon or ring: can it be read as a different number (a ring as a 0, a bar as a 1)?
6. **Sound.** Integrated loudness and true peak (`ebur128=peak=true`); `silencedetect=n=-45dB:d=2` for a hole nobody
   planned; the first and last captions of `<unit>/work/captions.json` against the film's length.
7. **Poster.** Open the frame at the poster second: it is the title card at rest, complete. If not, name a better
   second and open that frame too. Check it again after every re-render: the title card may have moved.

**Confirm pass.** A film rendered again after a FIX is not done until its verify lines and poster are read again
and the fixed frames, and only those, are opened from the new file (its date is later than the fix): each finding is
gone.

A flaw in a beat that is unchanged from the published film is a note, not a stop.

## Report, under 100 words

`OK`, `OK WITH NOTES` or `FIX`; for each finding the time, what is wrong, the frame you saw it in and the smallest fix;
loudness and true peak; the poster second; what you did not look at.
