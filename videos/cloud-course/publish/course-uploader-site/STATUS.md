# course-uploader public pages

Two static pages Google asks for before an OAuth app can leave Testing: `index.html` (what the tool is) and
`privacy.html`. Public, no gate, no personal details. Served at https://apps.novalien.com/course-uploader/.

- 2026-12-11: release `2026-12-11-a` published from Macmini-M6-Anhe (server folder
  `/root/apps/.course-uploader-releases/2026-12-11-a`, link `/root/apps/course-uploader`; upload kept in
  `~/course-uploader-incoming/`). All three files answer 200; the other apps' answers were unchanged.
- Used by: Google Auth Platform, Branding page of project `course-uploader` (home page, privacy policy link,
  authorised domain `novalien.com`). Taking the pages down would not undo the sign-in, but keep them up while
  the project is In production.
