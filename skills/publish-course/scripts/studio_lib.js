/* YouTube Studio by script: upload, captions, delete, playlist tidy, content list.
 *
 * One parenthesized object literal, evaluated inside a Playwright `page` context (a browser tool that
 * runs `async (page) => {...}`), in a profile already signed in to the channel. How to load and run it,
 * and why each step is the way it is: references/studio-route.md. Nothing here is course data: jobs,
 * ids and titles are arguments.
 *
 *   p.__ai = eval(<this file's text>); p.__aiChannel = 'UC...';       // p: your own Studio tab
 *   p.__ai.up(p, {video, title, desc, playlist, resumeId?}, resume)   // unlisted, not made for kids
 *   p.__ai.cap(p, {id, original, originalLabel, translation, translationLabel})   // .srt paths
 *   p.__ai.del(p, id, expectedTitle, keepIds)                         // cannot be undone
 *   p.__ai.plTidy(p, playlistId, budgetMs?)                           // deleted videos' entries only
 *   p.__ai.list(p)                                                    // every video of the channel
 *   p.__ai.run(p, p.__ai.cap, items)    // not awaited: poll p.__aiBusy, p.__aiRes, p.__aiLog
 *
 * up, cap, del, plTidy and list answer an object with `ok`; when it is false, `stop` or the step
 * values say why. The functions call each other through `page.__ai`, so keep that name.
 */
({
// Every word of Studio's screen that the code looks for, in Traditional Chinese (Studio's language
// setting zh-TW). For another UI language change this table only; copy the words from the screen.
// `{label}` is replaced by a caption language's name as Studio shows it.
T: {
  uploading: '上傳',                       // in the progress line while the file is still going up
  publishAnyway: '仍要發布',               // the "checks not finished" dialog
  published: '影片已發布',
  processing: '影片處理中',
  confirm: '確認',
  setLanguage: '設定語言',
  channelDefault: '設為頻道預設值',
  videoLanguage: '影片語言：{label}',
  uploadCaptions: '上傳字幕',
  editCaptions: '編輯字幕',
  addLanguage: '新增語言',
  add: '新增',
  uploadFile: '上傳檔案',
  continue: '繼續',
  publish: '發布',
  captionDone: '已發布{label}字幕',
  delete: '刪除',
  deleteTitle: '要永久刪除這部影片嗎',
  deleteForever: '永久刪除',
  cancel: '取消',
  deleted: '已成功刪除影片',
  deletedVideo: '[已刪除影片]',            // a deleted video's entry in a playlist
  remove: '移除',
},

// ---------------------------------------------------------------- helpers

// a regular expression for an element whose whole text is `label`
whole: (label) => new RegExp('^\\s*' + label.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + '\\s*$'),
flat: (text) => (text || '').replace(/\s+/g, ' ').trim(),
body: async (page) => page.__ai.flat(await page.locator('body').innerText().catch(() => '')),
L: (page, m) => { (page.__aiLog = page.__aiLog || []).push(new Date().toISOString().slice(11, 19) + ' ' + m); },
// "leave this page?" dialogs would block the next goto
acceptDialogs: (page) => { if (!page.__aiDlg) { page.__aiDlg = true; page.on('dialog', x => x.accept().catch(() => {})); } },
// a real mouse click at a checkbox's centre: a forced click on the element does not register
tick: async (page, box, want) => {
  for (let n = 0; n < 3 && (await box.getAttribute('aria-checked')) !== want; n++) {
    const bb = await box.boundingBox();
    if (!bb) break;
    await page.mouse.click(bb.x + bb.width / 2, bb.y + bb.height / 2);
    await page.waitForTimeout(800);
  }
  return (await box.getAttribute('aria-checked')) === want;
},

// ---------------------------------------------------------------- upload

// resume: continue a draft. With job.resumeId the draft is opened by its id; without it the draft's
// dialog must still be open in this tab.
up: async (page, job, resume) => {
  const A = page.__ai, T = A.T, out = {title: job.title, ok: false};
  const d = page.locator('ytcp-uploads-dialog');
  const pd = page.locator('ytcp-playlist-dialog');
  const plOpen = async () => await pd.locator('.done-button').first().isVisible().catch(() => false);
  const plText = async () => A.flat(await d.locator('ytcp-video-metadata-playlists').innerText());
  const pickPlaylist = async () => {
    if (!(await plOpen())) { await d.locator('ytcp-video-metadata-playlists ytcp-dropdown-trigger, ytcp-video-metadata-playlists [role=button]').first().click(); }
    await pd.locator('.done-button').first().waitFor({state: 'visible', timeout: 15000});
    const row = pd.getByText(job.playlist, {exact: true}).first();
    await row.waitFor({state: 'visible', timeout: 10000});
    await page.waitForTimeout(800);
    await row.click();
    await page.waitForTimeout(500);
    await pd.locator('.done-button').first().click();
    await page.waitForTimeout(700);
  };
  A.acceptDialogs(page);
  if (!resume || job.resumeId) {
    if (!page.__aiChannel) { out.stop = 'set page.__aiChannel to the channel id first'; return out; }
    const url = 'https://studio.youtube.com/channel/' + page.__aiChannel + '/videos/upload?d=ud';
    if (job.resumeId) {
      await page.goto(url + '&udvid=' + job.resumeId);
    } else {
      await page.goto(url);
      const inp = d.locator('input[type=file]').first();
      await inp.waitFor({state: 'attached', timeout: 30000});
      await page.waitForTimeout(1500);
      if (!page.url().includes(page.__aiChannel)) { out.stop = 'wrong channel: ' + page.url().slice(0, 80); return out; }
      await inp.setInputFiles(job.video);
    }
  } else if (await plOpen()) { await pd.locator('.done-button').first().click(); await page.waitForTimeout(600); }
  const t = d.locator('#title-textarea #textbox');
  await t.waitFor({state: 'visible', timeout: 90000});
  await page.waitForTimeout(2500);
  await t.click(); await t.fill(job.title);
  const de = d.locator('#description-textarea #textbox');
  await de.click(); await de.fill(job.desc);
  await page.waitForTimeout(400);
  out.playlist = await plText();
  for (let n = 0; n < 4 && out.playlist !== job.playlist; n++) { await pickPlaylist(); out.playlist = await plText(); }
  await d.locator('tp-yt-paper-radio-button[name=VIDEO_MADE_FOR_KIDS_NOT_MFK]').click();
  await page.waitForTimeout(300);
  const title = (await t.innerText()).trim();
  let sending = true;
  for (let i = 0; i < 60 && sending; i++) {
    const p = (await d.locator('.progress-label').first().innerText().catch(() => '')) || '';
    out.progress = A.flat(p).slice(0, 40);
    if (p && !p.includes(T.uploading)) sending = false;
    else await page.waitForTimeout(1500);
  }
  const all = await d.innerText();
  const m = all.match(/youtu\.be\/([A-Za-z0-9_-]{11})/); out.id = m ? m[1] : null;
  out.file = all.includes(job.video.split('/').pop());
  if (!out.id || title !== job.title || out.playlist !== job.playlist || !out.file) { out.stop = 'details not as expected; left as a private draft'; return out; }
  // leaving the page now would cut the upload off: call up(page, job, true) again in this tab
  if (sending) { out.stop = 'the file is still going up; the dialog is left open'; return out; }
  const steps = [];
  for (let i = 0; i < 3; i++) { await d.locator('#next-button').click(); await page.waitForTimeout(1500); steps.push(await d.getAttribute('workflow-step')); }
  if (steps[2] !== 'REVIEW') { out.stop = 'not at the visibility step: ' + steps.join('>'); return out; }
  await d.locator('tp-yt-paper-radio-button[name=UNLISTED]').click();
  await page.waitForTimeout(500);
  const un = await d.locator('tp-yt-paper-radio-button[name=UNLISTED]').getAttribute('aria-checked');
  const pub = await d.locator('tp-yt-paper-radio-button[name=PUBLIC]').getAttribute('aria-checked');
  if (un !== 'true' || pub === 'true') { out.stop = 'visibility is not unlisted'; return out; }
  await d.locator('#done-button').click();
  const anyway = page.getByRole('button', {name: T.publishAnyway});
  const done = async () => { const b = await A.body(page); return b.includes(T.published) || b.includes(T.processing); };
  for (let w = 0; w < 30; w++) {
    await page.waitForTimeout(500);
    if (await anyway.first().isVisible().catch(() => false)) { await anyway.first().click(); out.beforeChecks = true; break; }
    if (await done()) break;
  }
  for (let w = 0; w < 40 && !out.ok; w++) { if (await done()) out.ok = true; else await page.waitForTimeout(500); }
  if (!out.ok) out.stop = 'no confirmation: look the id up with list() before doing anything again';
  return out;
},

// ---------------------------------------------------------------- captions

// The video's language on its translations page. Answers 'set', 'already set' or what went wrong.
setLang: async (page, languageLabel) => {
  const A = page.__ai, T = A.T;
  const shown = async () => (await A.body(page)).includes(T.videoLanguage.replace('{label}', languageLabel));
  const ok = page.getByRole('button', {name: T.confirm}).first();
  if (!(await ok.isVisible().catch(() => false))) return (await shown()) ? 'already set' : 'the page does not show this video language';
  const box = page.getByRole('checkbox', {name: T.channelDefault}).first();
  const trig = async () => ((await page.locator('ytcp-dropdown-trigger:visible').first().innerText().catch(() => '')) || '').trim();
  for (let n = 0; n < 3 && (await trig()) !== languageLabel; n++) {
    await page.getByText(T.setLanguage, {exact: true}).first().click().catch(() => {});
    await page.waitForTimeout(1500);
    const it = page.locator('tp-yt-paper-item:visible').filter({hasText: A.whole(languageLabel)}).first();
    if (await it.count()) { await it.scrollIntoViewIfNeeded(); await it.click(); await page.waitForTimeout(1200); }
  }
  if ((await trig()) !== languageLabel) return 'language not chosen';
  // after the choice, which ticks the box again
  if ((await box.getAttribute('aria-checked')) === 'true' && !(await A.tick(page, box, 'false'))) return 'channel default still ticked';
  if ((await trig()) !== languageLabel || (await ok.getAttribute('aria-disabled')) !== 'false') return 'language lost';
  await ok.click(); await page.waitForTimeout(3000);
  return (await shown()) ? 'set' : 'not confirmed';
},

// From the dialog with "continue": hand over the file, publish, wait for the toast `word`.
sendFile: async (page, path, word, openEditor) => {
  const A = page.__ai, T = A.T, L = (m) => A.L(page, m);
  L('send: wait for the file chooser');
  const [fc] = await Promise.all([page.waitForEvent('filechooser', {timeout: 15000}), page.getByRole('button', {name: T.continue}).last().click({timeout: 10000})]);
  await fc.setFiles(path); L('send: file set');
  await page.waitForTimeout(4000);
  // the original-language file is kept as a draft: it is published from the caption editor
  if (openEditor) { L('send: open editor'); await page.getByRole('button', {name: T.editCaptions}).first().click({timeout: 10000}); await page.waitForTimeout(3000); }
  let clicked = false;
  for (let w = 0; w < 60; w++) {
    if ((await A.body(page)).includes(word)) { L('send: ' + word); return true; }
    if (!clicked) {
      const ready = await page.evaluate((label) => {
        document.querySelectorAll('[data-ai-pub]').forEach(e => e.removeAttribute('data-ai-pub'));
        const b = [...document.querySelectorAll('button')].find(e => e.offsetParent && e.innerText.trim() === label);
        if (!b || b.getAttribute('aria-disabled') === 'true' || b.hasAttribute('disabled')) return false;
        b.setAttribute('data-ai-pub', '1'); return true;
      }, T.publish).catch(() => false);
      if (ready) { L('send: publish click'); await page.locator('button[data-ai-pub="1"]').first().click({timeout: 8000}).then(() => { clicked = true; }, () => L('send: click failed')); }
    }
    await page.waitForTimeout(500);
  }
  L('send: no confirmation'); return false;
},

capOriginal: async (page, path, label) => {
  const A = page.__ai, T = A.T;
  const b = page.getByRole('button', {name: T.uploadCaptions}).first();
  await b.waitFor({state: 'visible', timeout: 15000});
  A.L(page, 'original: click upload'); await b.click({timeout: 10000}); await page.waitForTimeout(1500);
  return await A.sendFile(page, path, T.captionDone.replace('{label}', label), true);
},

capTranslation: async (page, path, label) => {
  const A = page.__ai, T = A.T, L = (m) => A.L(page, m);
  L('translation: add language'); await page.getByRole('button', {name: T.addLanguage}).click({timeout: 10000}); await page.waitForTimeout(1500);
  const it = page.locator('tp-yt-paper-item:visible').filter({hasText: A.whole(label)}).first();
  await it.scrollIntoViewIfNeeded(); await it.click({timeout: 10000}); await page.waitForTimeout(2500);
  L('translation: add subtitles'); await page.getByRole('button', {name: T.add, exact: true}).last().click({timeout: 10000}); await page.waitForTimeout(2500);
  L('translation: upload file'); await page.getByText(T.uploadFile, {exact: true}).first().click({timeout: 10000}); await page.waitForTimeout(1500);
  return await A.sendFile(page, path, T.captionDone.replace('{label}', label), false);
},

// Both tracks of one video. Leave `original` or `translation` out to add only the other one;
// originalLabel is always needed (it is the video's language).
cap: async (page, c) => {
  const A = page.__ai, out = {id: c.id, ok: false}, L = (m) => A.L(page, c.id + ' ' + m);
  A.acceptDialogs(page);
  L('goto');
  await page.goto('https://studio.youtube.com/video/' + c.id + '/translations', {waitUntil: 'domcontentloaded', timeout: 45000});
  await page.waitForTimeout(6000);
  if (!page.url().includes(c.id)) { out.stop = 'wrong page: ' + page.url().slice(-60); return out; }
  out.language = await A.setLang(page, c.originalLabel); L('language: ' + out.language);
  if (out.language !== 'set' && out.language !== 'already set') { out.stop = 'language: ' + out.language; return out; }
  if (c.original) { out.original = await A.capOriginal(page, c.original, c.originalLabel); await page.waitForTimeout(2500); }
  if (c.translation) { out.translation = await A.capTranslation(page, c.translation, c.translationLabel); await page.waitForTimeout(1500); }
  out.ok = !!(c.original || c.translation) && out.original !== false && out.translation !== false;
  if (!out.ok) out.stop = 'a caption track was not confirmed';
  L('done original=' + out.original + ' translation=' + out.translation);
  return out;
},

// ---------------------------------------------------------------- delete

// Deletes one replaced video. keepIds: every id that must stay (the state file's current videoIds).
del: async (page, id, expectedTitle, keepIds) => {
  const A = page.__ai, T = A.T, L = (m) => A.L(page, id + ' ' + m);
  const end = (result, ok) => ({id, ok: !!ok, [ok ? 'result' : 'stop']: result});
  const title = A.flat(expectedTitle);
  if (!/^[A-Za-z0-9_-]{11}$/.test(id || '')) return end('refused: not a video id');
  if (!title) return end('refused: no expected title');
  if (!Array.isArray(keepIds) || !keepIds.length) return end('refused: no list of ids to keep');
  if (keepIds.includes(id)) return end('refused: this id is to be kept');
  A.acceptDialogs(page);
  await page.goto('https://studio.youtube.com/video/' + id + '/edit', {waitUntil: 'domcontentloaded', timeout: 45000});
  const menu = page.locator('#overflow-menu-button').first();
  await menu.waitFor({state: 'visible', timeout: 25000}).catch(() => {});
  await page.waitForTimeout(2500);
  if (!page.url().includes('/video/' + id + '/')) return end('gone or wrong page: ' + page.url().slice(-50));
  if (!(await menu.isVisible().catch(() => false))) return end('no options menu');
  const link = (await page.locator('a[href*="youtu.be/"]').first().getAttribute('href').catch(() => '')) || '';
  if (!link.endsWith('/' + id)) return end('link mismatch: ' + link);
  await menu.click({timeout: 10000}); await page.waitForTimeout(1200);
  await page.locator('tp-yt-paper-item:visible').filter({hasText: A.whole(T.delete)}).first().click({timeout: 10000});
  const dlg = page.locator('tp-yt-paper-dialog:visible').filter({hasText: T.deleteTitle}).first();
  await dlg.waitFor({state: 'visible', timeout: 15000}); await page.waitForTimeout(1200);
  const cancel = () => dlg.locator('button').filter({hasText: A.whole(T.cancel)}).first().click().catch(() => {});
  if (!A.flat(await dlg.innerText()).includes(title)) { await cancel(); return end('title mismatch, cancelled'); }
  if (!(await A.tick(page, dlg.locator('[role=checkbox]').first(), 'true'))) { await cancel(); return end('acknowledgement not ticked, cancelled'); }
  if (!page.url().includes('/video/' + id + '/')) return end('page changed');
  L('delete click');
  await dlg.locator('button').filter({hasText: A.whole(T.deleteForever)}).first().click({timeout: 8000});
  for (let w = 0; w < 40; w++) { await page.waitForTimeout(500); if ((await A.body(page)).includes(T.deleted)) { L('deleted'); return end('deleted', true); } }
  return end('no confirmation');
},

// ---------------------------------------------------------------- playlist and content list

// Removes the entries that deleted videos left in a playlist. Judge it by `left` (counted after a
// reload), not by `clicks`: every removal pulls the next hidden entry into view.
plTidy: async (page, playlistId, budgetMs) => {
  const A = page.__ai, T = A.T, out = {playlist: playlistId, ok: false, clicks: 0};
  const end = Date.now() + (typeof budgetMs === 'number' ? budgetMs : 55000);
  const rows = page.locator('ytcp-video-row');
  const dead = () => rows.filter({hasText: T.deletedVideo});
  const load = async () => {
    await page.goto('https://studio.youtube.com/playlist/' + playlistId + '/videos', {waitUntil: 'domcontentloaded', timeout: 45000});
    await rows.first().waitFor({state: 'visible', timeout: 30000}).catch(() => {});
    await page.waitForTimeout(5000);
    out.rows = await rows.count(); out.left = await dead().count();
  };
  A.acceptDialogs(page);
  await load();
  while (out.rows && out.left && Date.now() < end) {
    while (Date.now() < end) {
      if (!(await dead().count())) { await page.waitForTimeout(3000); if (!(await dead().count())) break; continue; }
      const row = dead().first();
      const txt = A.flat(await row.innerText().catch(() => ''));
      if (txt !== T.deletedVideo + ' ' + T.remove) { out.stop = 'unexpected row: ' + txt.slice(0, 80); return out; }
      await row.getByText(T.remove, {exact: true}).first().click({timeout: 8000}).catch(() => {});
      out.clicks++; await page.waitForTimeout(3000);
    }
    await load();
  }
  if (!out.rows) out.stop = 'the page shows no rows';
  else if (out.left) out.stop = 'time is up: call it again';
  else out.ok = true;
  return out;
},

// Every video of the channel as {id, title, visibility}; `foot` is Studio's own "x - y of z" line.
list: async (page) => {
  const A = page.__ai, out = {ok: false, foot: '', rows: []};
  if (!page.__aiChannel) { out.stop = 'set page.__aiChannel to the channel id first'; return out; }
  A.acceptDialogs(page);
  await page.goto('https://studio.youtube.com/channel/' + page.__aiChannel + '/videos/upload', {waitUntil: 'domcontentloaded', timeout: 45000});
  await page.waitForSelector('ytcp-video-row', {timeout: 30000}); await page.waitForTimeout(3000);
  const read = () => page.locator('ytcp-video-row').evaluateAll(els => els.map(e => {
    const a = e.querySelector('a#video-title');
    const vis = (e.querySelector('.tablecell-visibility') || {}).innerText || '';
    return {id: ((a && a.getAttribute('href')) || '').split('/')[2] || '', title: ((a && a.innerText) || '').trim(), visibility: vis.trim().split('\n')[0]};
  }));
  const seen = new Set();
  for (let n = 0; n < 50; n++) {
    const now = await read();
    for (const r of now) { if (!seen.has(r.id)) { seen.add(r.id); out.rows.push(r); } }
    out.foot = A.flat(await page.locator('.page-description').first().innerText().catch(() => ''));
    const next = page.locator('#navigate-after').first();
    const last = await next.evaluate(e => e.hasAttribute('disabled') || e.getAttribute('aria-disabled') === 'true').catch(() => true);
    if (last) { out.ok = true; return out; }
    await next.click();
    // the old rows stay for a while after the click: wait until the first one differs
    let turned = false;
    for (let w = 0; w < 30 && !turned; w++) { await page.waitForTimeout(500); const r = await read(); turned = r.length > 0 && r[0].id !== now[0].id; }
    if (!turned) { out.stop = 'the next page did not load'; return out; }
    await page.waitForTimeout(1500);
  }
  out.stop = 'more than 50 pages'; return out;
},

// ---------------------------------------------------------------- runner

// Calls fn(page, item) for each item without being awaited, so the tool call can end while it works.
// It stops at the first result without ok: true.
run: (page, fn, items) => {
  if (page.__aiBusy) return 'busy: nothing started';
  page.__aiBusy = true; page.__aiRes = []; page.__aiLog = [];
  (async () => {
    for (const item of items) {
      let r;
      try { r = await fn(page, item); } catch (e) { r = {item, ok: false, stop: 'error: ' + String((e && e.message) || e).slice(0, 200)}; }
      page.__aiRes.push(r);
      if (!r || r.ok !== true) { page.__ai.L(page, 'STOP ' + ((r && r.stop) || 'no result')); break; }
    }
    page.__aiBusy = false;
  })();
  return 'started';
},
})
