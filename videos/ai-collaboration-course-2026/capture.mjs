import {createRequire} from 'node:module';
import fs from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath, pathToFileURL} from 'node:url';

const project = path.dirname(fileURLToPath(import.meta.url));
const require = createRequire(path.resolve(project, '../../skills/codex-harness/smoke/package.json'));
const puppeteer = require('puppeteer-core');
const revision = process.env.VIDEO_REVISION || '';
if (revision && !/^[a-z0-9-]+$/.test(revision)) throw new Error('Invalid revision');
const work = path.join(project, 'work', revision);
const manifest = process.argv[2] || 'shots';
if (!['shots','looks'].includes(manifest)) throw new Error('Invalid manifest');
const shots = JSON.parse(await fs.readFile(path.join(work, `${manifest}.json`), 'utf8'));
const prefixes = process.argv.slice(3);
const browser = await puppeteer.launch({executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless: true, args: ['--allow-file-access-from-files', '--disable-dev-shm-usage']});
const page = await browser.newPage();
await page.setViewport({width: 1920, height: 1080, deviceScaleFactor: 1});
let reports = [];
if (prefixes.length || revision === 'v3') {
  reports = JSON.parse(await fs.readFile(path.join(work, `${manifest}-layout-qa.json`), 'utf8'));
}
try {
  for (const shot of shots) {
    if (revision === 'v3' && shot.kind !== 'chat') continue;
    if (prefixes.length && !prefixes.some(prefix => shot.id.startsWith(prefix))) continue;
    const source = path.join(work, `plates/${shot.id}.html`);
    await page.goto(pathToFileURL(source).href, {waitUntil: 'load'});
    await page.evaluate(async () => {
      await document.fonts.load('400 48px DeltaTC', '協作思考');
      await document.fonts.load('700 48px DeltaTC', '協作思考');
      await document.fonts.ready;
      if (window.uiReady) await window.uiReady;
    });
    const result = await page.evaluate(() => {
      const errors = [];
      for (const element of document.querySelectorAll('[data-fit],.annotation,.flow,.rewrite')) {
        if (element.scrollHeight > element.clientHeight + 2 || element.scrollWidth > element.clientWidth + 2) {
          errors.push({element: element.className, scroll: [element.scrollWidth, element.scrollHeight], client: [element.clientWidth, element.clientHeight]});
        }
      }
      for (const element of document.images) {
        if (!element.complete || !element.naturalWidth) errors.push({image: element.src});
      }
      const heading = document.querySelector('.heading');
      const content = document.querySelector('.content');
      if (heading && content && heading.getBoundingClientRect().bottom > content.getBoundingClientRect().top - 10) {
        errors.push({overlap: 'heading/content'});
      }
      const dialogue = document.querySelector('.dialogue');
      const footer = document.querySelector('.chat-bottom');
      if (dialogue && footer && dialogue.getBoundingClientRect().bottom > footer.getBoundingClientRect().top - 12) {
        errors.push({overlap: 'dialogue/footer'});
      }
      if (window.uiMetrics && !window.uiMetrics.focusVisible) errors.push({clippedFocus: window.uiMetrics});
      return {errors, fonts: document.fonts.check('400 48px DeltaTC') && document.fonts.check('700 48px DeltaTC'), ...(window.uiMetrics ? {ui: window.uiMetrics} : {})};
    });
    reports = reports.filter(record => record.id !== shot.id);
    reports.push({id: shot.id, ...result});
    if (['v3', 'v4'].includes(revision) && shot.id === 'S35-01') {
      const client = await page.createCDPSession();
      await client.send('DOM.enable');
      await client.send('CSS.enable');
      const {root} = await client.send('DOM.getDocument');
      const {nodeId} = await client.send('DOM.querySelector', {nodeId: root.nodeId, selector: '[data-current="true"] .message-text'});
      const fonts = await client.send('CSS.getPlatformFontsForNode', {nodeId});
      await fs.writeFile(path.join(work, 'font-qa.json'), JSON.stringify(fonts, null, 2));
      await client.detach();
    }
    await page.screenshot({path: path.join(work, `plates/${shot.id}.png`)});
    if (['v2', 'v3', 'v4'].includes(revision)) {
      const motion = [];
      for (let i = 0; i < (shot.motion || []).length; i++) {
        const event = shot.motion[i];
        const element = await page.$(event.selector);
        if (!element) throw new Error(`${shot.id}: missing ${event.selector}`);
        const box = await element.boundingBox();
        const x = Math.max(0, Math.floor(box.x) - 2), y = Math.max(0, Math.floor(box.y) - 2);
        const width = Math.min(1920 - x, Math.ceil(box.x + box.width) - x + 2);
        const height = Math.min(1080 - y, Math.ceil(box.y + box.height) - y + 2);
        const target = path.join(work, `plates/${shot.id}-semantic-${i}.png`);
        await page.screenshot({path: target, clip: {x,y,width,height}});
        motion.push({...event, x, y, width, height, path: target});
      }
      const selectors = (shot.motion || []).map(item => item.selector);
      if (selectors.length) await page.addStyleTag({content: selectors.join(',') + '{visibility:hidden!important}'});
      await page.screenshot({path: path.join(work, `plates/${shot.id}-base.png`)});
      await fs.writeFile(path.join(work, `plates/${shot.id}-motion.json`), JSON.stringify(motion, null, 2));
    } else {
    const backgroundStyle = await page.addStyleTag({content: '.content,.cover-panel{visibility:hidden}'});
    await page.screenshot({path: path.join(work, `plates/${shot.id}-base.png`)});
    await backgroundStyle.evaluate(element => element.remove());
    await page.addStyleTag({content: 'html,body,.frame,.cover{background:transparent!important}.brandline,.eyebrow,.logo,.heading,.foot,.count,.caption-zone,.rail,.cover-photo,.concept-label{visibility:hidden}.cover.white:after{display:none}'});
    await page.screenshot({path: path.join(work, `plates/${shot.id}-layer.png`), omitBackground: true});
    }
    console.log(`${shot.id} ${result.errors.length ? JSON.stringify(result.errors) : 'OK'}`);
  }
} finally {
  await browser.close();
  await fs.writeFile(path.join(work, `${manifest}-layout-qa.json`), JSON.stringify(reports, null, 2));
}
if (reports.some(record => record.errors.length || !record.fonts)) process.exitCode = 1;
