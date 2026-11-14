import {createRequire} from 'node:module';
import fs from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath, pathToFileURL} from 'node:url';

const project = path.dirname(fileURLToPath(import.meta.url));
const require = createRequire(path.resolve(project, '../../skills/codex-harness/smoke/package.json'));
const puppeteer = require('puppeteer-core');
const manifest = process.argv[2] || 'shots';
const shots = JSON.parse(await fs.readFile(path.join(project, `work/${manifest}.json`), 'utf8'));
const prefixes = process.argv.slice(3);
const browser = await puppeteer.launch({executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless: true, args: ['--allow-file-access-from-files', '--disable-dev-shm-usage']});
const page = await browser.newPage();
await page.setViewport({width: 1920, height: 1080, deviceScaleFactor: 1});
let reports = [];
if (prefixes.length) {
  reports = JSON.parse(await fs.readFile(path.join(project, `work/${manifest}-layout-qa.json`), 'utf8'));
}
try {
  for (const shot of shots) {
    if (prefixes.length && !prefixes.some(prefix => shot.id.startsWith(prefix))) continue;
    const source = path.join(project, `work/plates/${shot.id}.html`);
    await page.goto(pathToFileURL(source).href, {waitUntil: 'networkidle0'});
    await page.evaluate(async () => {
      await document.fonts.load('400 48px DeltaTC', '協作思考');
      await document.fonts.load('700 48px DeltaTC', '協作思考');
      await document.fonts.ready;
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
      return {errors, fonts: document.fonts.check('400 48px DeltaTC') && document.fonts.check('700 48px DeltaTC')};
    });
    reports = reports.filter(record => record.id !== shot.id);
    reports.push({id: shot.id, ...result});
    await page.screenshot({path: path.join(project, `work/plates/${shot.id}.png`)});
    const backgroundStyle = await page.addStyleTag({content: '.content,.cover-panel{visibility:hidden}'});
    await page.screenshot({path: path.join(project, `work/plates/${shot.id}-base.png`)});
    await backgroundStyle.evaluate(element => element.remove());
    await page.addStyleTag({content: 'html,body,.frame,.cover{background:transparent!important}.brandline,.eyebrow,.logo,.heading,.foot,.count,.caption-zone,.rail,.cover-photo,.concept-label{visibility:hidden}.cover.white:after{display:none}'});
    await page.screenshot({path: path.join(project, `work/plates/${shot.id}-layer.png`), omitBackground: true});
    console.log(`${shot.id} ${result.errors.length ? JSON.stringify(result.errors) : 'OK'}`);
  }
} finally {
  await browser.close();
  await fs.writeFile(path.join(project, `work/${manifest}-layout-qa.json`), JSON.stringify(reports, null, 2));
}
if (reports.some(record => record.errors.length || !record.fonts)) process.exitCode = 1;
