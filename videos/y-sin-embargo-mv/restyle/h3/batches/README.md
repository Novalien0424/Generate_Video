# Batch scripts (what ran, in order)

Each script is one overnight/afternoon batch: renders, then report, Drive export and cleanup. Settings per run
are also in `../runs/<SHOT>_<TAG>.json`, so these are the record of how runs were chained, not the only copy.
Run from anywhere: they `cd` to the project folder.

| script | date | what |
|---|---|---|
| runs_night0*.sh, runs_n08_tune.sh, runs_refs_A.sh | 2026-10-05/06 | Night 0: photoreal N04-N08 (TaoMate, 20-step, staging fix, N08 framing tests, reference pictures) |
| runs_night1_hai.sh, runs_night1b.sh | 2026-10-06 | Night 1: Uncle Hai faces at Acc8 1024 and 1344 |
| runs_anime_masters.sh, runs_anime_step2.sh, runs_anime_step3.sh | 2026-10-07 | anime masters (her from the Mars photos, Hai) and anime pictures |
| runs_anime_go.sh -> runs_anime.sh | 2026-10-07 | Hai pictures, then the anime rain scene N04-N08 at 1024x576 (N05 on the second M6) |
