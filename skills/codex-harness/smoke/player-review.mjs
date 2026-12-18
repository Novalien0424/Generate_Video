// Opt-in offline DOM/media smoke: node skills/codex-harness/smoke/player-review.mjs [Chrome path]
import assert from 'node:assert/strict';
import {execFileSync} from 'node:child_process';
import {mkdtemp, rm, writeFile} from 'node:fs/promises';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import puppeteer from 'puppeteer-core';

const html = new URL('../player_review.html', import.meta.url);
const executablePath = process.argv[2] || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const scratch = await mkdtemp(join(tmpdir(), 'player-review-smoke-'));
let browser;

function fixture(name, width, height, duration) {
  const path = join(scratch, `${name}.webm`);
  execFileSync('ffmpeg', [
    '-v', 'error', '-nostdin', '-f', 'lavfi', '-i', `testsrc2=s=${width}x${height}:r=12:d=${duration}`,
    '-f', 'lavfi', '-i', `sine=frequency=440:duration=${duration}`,
    '-shortest', '-c:v', 'libvpx-vp9', '-b:v', '180k', '-c:a', 'libopus', path,
  ]);
  return {path, width, height};
}

try {
  const cutA = fixture('a', 320, 180, 1.25);
  const cutB = fixture('b', 180, 320, 1);
  const replacement = fixture('replacement', 240, 240, 0.75);
  browser = await puppeteer.launch({
    executablePath,
    headless: true,
    userDataDir: join(scratch, 'chrome-profile'),
    args: ['--disable-background-networking', '--disable-component-update', '--disable-sync', '--mute-audio'],
  });
  const page = await browser.newPage();
  await page.setViewport({width: 1200, height: 1000});
  const httpRequests = [];
  const pageErrors = [];
  page.on('pageerror', error => pageErrors.push(error.message));
  await page.setRequestInterception(true);
  page.on('request', request => {
    if (/^https?:/i.test(request.url())) {
      httpRequests.push(request.url());
      void request.abort();
    } else {
      void request.continue();
    }
  });
  await page.goto(html.href, {waitUntil: 'load'});

  const state = () => page.$eval('#video', video => ({
    src: video.currentSrc,
    width: video.videoWidth,
    height: video.videoHeight,
    time: video.currentTime,
    duration: video.duration,
    paused: video.paused,
    ended: video.ended,
    muted: video.muted,
    loop: video.loop,
    fit: getComputedStyle(video).objectFit,
  }));
  const size = selector => page.$eval(selector, element => {
    const {width, height} = element.getBoundingClientRect();
    return [width, height];
  });
  async function checkPosition() {
    const layout = await page.evaluate(() => {
      const stage = document.querySelector('#stage').getBoundingClientRect();
      const slot = document.querySelector('#slot').getBoundingClientRect();
      const video = document.querySelector('#video').getBoundingClientRect();
      return {
        horizontalError: Math.abs(stage.x + stage.width / 2 - slot.x - slot.width / 2),
        verticalError: Math.abs(stage.y + stage.height / 2 - slot.y - slot.height / 2),
        videoRect: [video.x, video.y, video.width, video.height],
        slotRect: [slot.x, slot.y, slot.width, slot.height],
      };
    });
    assert.ok(layout.horizontalError <= 1 && layout.verticalError <= 1, 'slot centered in the stage');
    assert.deepEqual(layout.videoRect, layout.slotRect, 'video covers the slot box');
  }
  const waitForCut = clip => page.waitForFunction((width, height) => {
    const video = document.querySelector('#video');
    return video.videoWidth === width && video.videoHeight === height && video.readyState >= 2 &&
      video.paused && video.currentTime < 0.05;
  }, {timeout: 10000}, clip.width, clip.height);
  async function load(input, clip) {
    await (await page.$(input)).uploadFile(clip.path);
    await waitForCut(clip);
  }
  async function changeNumber(selector, value) {
    await page.$eval(selector, (element, number) => {
      element.value = String(number);
      element.dispatchEvent(new Event('change', {bubbles: true}));
    }, value);
  }
  async function waitPlaying() {
    await page.waitForFunction(() => {
      const video = document.querySelector('#video');
      return !video.paused && video.currentTime > 0.1 && !video.ended;
    }, {timeout: 5000});
  }
  async function reset() {
    await page.click('#reset');
    await page.waitForFunction(() => {
      const video = document.querySelector('#video');
      return video.paused && video.currentTime < 0.05;
    }, {timeout: 5000});
  }
  async function playToEnd(repeat) {
    await reset();
    await page.select('#repeat', String(repeat));
    await page.evaluate(() => {
      const probe = window.smokePlayback = {endedCount: 0, wraps: 0, last: 0};
      const video = document.querySelector('#video');
      if (!window.smokeEndedHandler) {
        window.smokeEndedHandler = () => { window.smokePlayback.endedCount++; };
        video.addEventListener('ended', window.smokeEndedHandler);
      }
      window.smokeTimer = setInterval(() => {
        if (video.paused || video.seeking) return;
        if (probe.last - video.currentTime > video.duration * 0.5) probe.wraps++;
        probe.last = video.currentTime;
      }, 20);
    });
    await page.click('#play');
    await page.waitForFunction(() => {
      const video = document.querySelector('#video');
      return window.smokePlayback.endedCount >= 1 && video.ended && video.paused;
    }, {timeout: 15000});
    // A delayed restart should not masquerade as the final play ending.
    await new Promise(resolve => setTimeout(resolve, 400));
    const playback = await page.evaluate(() => {
      clearInterval(window.smokeTimer);
      return window.smokePlayback;
    });
    assert.equal(playback.wraps, repeat - 1, 'native playback wraps');
    assert.equal(playback.endedCount, 1, 'one native ended event on the final play');
    const stopped = await state();
    assert.equal(stopped.paused, true);
    assert.equal(stopped.ended, true);
    assert.equal(stopped.loop, false);
    assert.ok(Math.abs(stopped.time - stopped.duration) < 0.05, 'stops at the actual media end');
    const timing = await page.$eval('#timing', el => el.textContent);
    assert.equal(parseFloat(timing), Number((repeat * stopped.duration).toFixed(2)), 'all passes counted');
    assert.match(timing, /s of playback.*dropped frames/);
  }

  assert.deepEqual(await size('#slot'), [342, 257], 'initial slot CSS pixels');
  assert.equal(await page.$eval('#fit', element => element.value), 'cover');
  assert.equal(await page.$eval('#repeat', element => element.value), '1');
  assert.equal((await state()).muted, true);
  await load('#fileA', cutA);
  const initial = await state();
  assert.equal(initial.fit, 'cover');
  assert.match(initial.src, /^blob:/);
  assert.deepEqual(await size('#video'), [342, 257]);
  assert.equal(await page.$eval('#cutA', element => element.getAttribute('aria-pressed')), 'true');
  await checkPosition();

  await page.click('#play');
  await waitPlaying();
  await page.click('#play');
  await page.waitForFunction(() => document.querySelector('#video').paused);
  const paused = await state();
  assert.ok(paused.time > 0.1);
  await page.select('#fit', 'contain');
  await changeNumber('#width', 240);
  await changeNumber('#height', 180);
  assert.deepEqual(await size('#slot'), [240, 180]);
  assert.deepEqual(await size('#video'), [240, 180]);
  await checkPosition();
  const resized = await state();
  assert.equal(resized.fit, 'contain');
  assert.equal(resized.src, paused.src, 'geometry changes keep the active cut');
  assert.equal(resized.paused, true);
  assert.ok(Math.abs(resized.time - paused.time) < 0.05, 'geometry changes preserve playhead');
  await page.select('#fit', 'cover');
  assert.equal((await state()).fit, 'cover');
  await page.click('#mute');
  assert.equal((await state()).muted, false);
  await page.click('#mute');
  assert.equal((await state()).muted, true);
  await playToEnd(1);
  await playToEnd(3);

  const questionsOpen = () => page.$eval('#question', details => details.open);
  assert.equal(await questionsOpen(), false, 'first viewing has no leading questions');
  await page.click('#question summary');
  assert.equal(await questionsOpen(), true);
  assert.match(await page.$eval('#question', el => el.innerText), /What happened\?/);
  await load('#fileB', cutB);
  assert.equal(await questionsOpen(), false, 'changing cuts hides the questions');
  const b = await state();
  assert.notEqual(b.src, initial.src, 'loading B selects B');
  assert.equal(await page.$eval('#cutB', element => element.getAttribute('aria-pressed')), 'true');
  await changeNumber('#width', 180);
  await changeNumber('#height', 320);
  assert.deepEqual(await size('#slot'), [180, 320]);
  await page.click('#cutA');
  await waitForCut(cutA);
  await page.click('#play');
  await waitPlaying();
  await page.click('#cutA');
  await waitForCut(cutA);
  await page.click('#play');
  await waitPlaying();
  await page.click('#cutB');
  await waitForCut(cutB);
  assert.deepEqual(await size('#slot'), [180, 320], 'switching cut preserves the slot geometry');
  await page.click('#play');
  await waitPlaying();
  await reset();
  const bad = join(scratch, 'bad.webm');
  await writeFile(bad, 'broken synthetic media');
  await (await page.$('#fileB')).uploadFile(bad);
  await page.waitForFunction(() => {
    const message = document.querySelector('#message');
    return message.textContent.trim() && message.offsetParent !== null && document.querySelector('#play').disabled;
  }, {timeout: 10000});
  await page.click('#cutA');
  await waitForCut(cutA);
  await load('#fileB', replacement);
  assert.notEqual((await state()).src, b.src, 'replacement has a fresh media source');
  await page.click('#cutA');
  await waitForCut(cutA);
  await page.click('#cutB');
  await waitForCut(replacement);

  await page.setViewport({width: 390, height: 884});
  await changeNumber('#width', 342);
  await changeNumber('#height', 257);
  await checkPosition();
  await page.click('#question summary');
  assert.ok(await page.$eval('#question', el => el.scrollWidth <= el.clientWidth), 'review fits phone width');
  await page.click('#question summary');
  await changeNumber('#width', 640);
  await changeNumber('#height', 360);
  assert.deepEqual(await size('#slot'), [640, 360], 'oversized slot remains at true CSS size');
  const scroll = await page.evaluate(() => {
    const stage = document.querySelector('#stage'), slot = document.querySelector('#slot');
    const leftVisible = slot.getBoundingClientRect().left >= stage.getBoundingClientRect().left - 1;
    stage.scrollLeft = stage.scrollWidth;
    const rightVisible = slot.getBoundingClientRect().right <= stage.getBoundingClientRect().right + 1;
    return {leftVisible, rightVisible, overflow: stage.scrollWidth > stage.clientWidth};
  });
  assert.deepEqual(scroll, {leftVisible: true, rightVisible: true, overflow: true});

  assert.deepEqual(httpRequests, [], 'no attempted HTTP(S) page requests');
  assert.deepEqual(pageErrors, [], 'no uncaught page errors');
  console.log('player review: geometry, fit, pause/reset/mute, 0 and 2 wraps, cuts, bad media, hidden and mobile review prompts, zero HTTP(S) requests');
} finally {
  try {
    if (browser) await browser.close();
  } finally {
    await rm(scratch, {recursive: true, force: true});
  }
}
