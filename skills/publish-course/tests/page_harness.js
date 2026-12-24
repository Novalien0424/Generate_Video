// Runs a built course page's script against a small fake DOM (no browser, no network) and prints
// what a viewer would see as JSON. Used by test_site.py; needs only node.
//
//   node page_harness.js DIR/index.html '{"search": "?lang=zh-TW", "hash": "#s2-01",
//        "storage": {"lang": "s2"}, "languages": ["zh-TW"],
//        "actions": [{"track": "s2"}, {"cc": "en"}, {"hash": "s1-02"}, {"play": true},
//                    {"card": "s1-03"}, {"press": "next"}]}'
//
// storage keys are given without the page's "course:<slug>:" prefix.
'use strict';
const fs = require('fs');
const vm = require('vm');

const page = fs.readFileSync(process.argv[2], 'utf8');
const sc = JSON.parse(process.argv[3] || '{}');

class El {
  constructor(tag) {
    this.tagName = String(tag).toUpperCase();
    this.childNodes = [];
    this.attrs = {};
    this.dataset = {};
    this.className = '';
    this.hidden = false;
    this.id = '';
    this._text = '';
    this.parentElement = null;
    this.listeners = {};
    this.offsetTop = 0; this.offsetHeight = 0; this.clientHeight = 0; this.scrollTop = 0;
    const self = this;
    this.classList = {
      add(c) { if (!self.classList.contains(c)) self.className = (self.className + ' ' + c).trim(); },
      contains(c) { return self.className.split(/\s+/).includes(c); }
    };
  }
  get children() { return this.childNodes; }
  get firstElementChild() { return this.childNodes[0] || null; }
  get previousElementSibling() {
    const p = this.parentElement; if (!p) return null;
    const i = p.childNodes.indexOf(this); return i > 0 ? p.childNodes[i - 1] : null;
  }
  get textContent() { return this._text + this.childNodes.map((c) => c.textContent).join(''); }
  set textContent(v) { for (const c of this.childNodes) c.parentElement = null; this.childNodes = []; this._text = String(v); }
  set innerHTML(v) { this.textContent = ''; this._html = String(v); }
  get innerHTML() { return this._html || ''; }
  append(...nodes) {
    for (const n of nodes) {
      if (typeof n === 'string') { this._text += n; continue; }
      if (n.parentElement) n.remove();
      n.parentElement = this;
      this.childNodes.push(n);
    }
  }
  remove() {
    const p = this.parentElement; if (!p) return;
    p.childNodes.splice(p.childNodes.indexOf(this), 1); this.parentElement = null;
  }
  setAttribute(k, v) { if (k === 'id') this.id = String(v); else this.attrs[k] = String(v); }
  getAttribute(k) { return k === 'id' ? this.id : (k in this.attrs ? this.attrs[k] : null); }
  removeAttribute(k) { delete this.attrs[k]; }
  addEventListener(type, fn) { (this.listeners[type] = this.listeners[type] || []).push(fn); }
  click() { for (const f of this.listeners.click || []) f({}); }
  focus() {}
  scrollIntoView() {}
  getBoundingClientRect() { return { top: 0, bottom: 0 }; }
  descendants() { const out = []; for (const c of this.childNodes) { out.push(c, ...c.descendants()); } return out; }
  querySelectorAll(sel) { return this.descendants().filter((n) => matches(n, sel)); }
  querySelector(sel) { return this.querySelectorAll(sel)[0] || null; }
}

function attrOf(n, name) {
  if (name === 'id') return n.id || null;
  if (name === 'class') return n.className || null;
  if (name.startsWith('data-')) {
    const k = name.slice(5).replace(/-([a-z])/g, (m, c) => c.toUpperCase());
    return k in n.dataset ? String(n.dataset[k]) : null;
  }
  return n.getAttribute(name);
}
function matches(n, sel) {
  return sel.split(',').some((part) => {
    const s = part.trim();
    const tag = (s.match(/^[a-zA-Z]+/) || [])[0];
    if (tag && n.tagName !== tag.toUpperCase()) return false;
    for (const m of s.matchAll(/\.([\w-]+)/g)) if (!n.classList.contains(m[1])) return false;
    for (const m of s.matchAll(/#([\w-]+)/g)) if (n.id !== m[1]) return false;
    for (const m of s.matchAll(/\[([\w-]+)(?:="([^"]*)")?\]/g)) {
      const v = attrOf(n, m[1]);
      if (v === null || (m[2] !== undefined && v !== m[2])) return false;
    }
    return true;
  });
}

// the static body, up to the data script
const body = new El('body');
{
  const html = page.slice(page.indexOf('<body>') + 6, page.indexOf('<script id="course-data"'));
  const VOID = new Set(['meta', 'link', 'img', 'br', 'input', 'hr']);
  const stack = [body];
  const re = /<(\/?)([a-zA-Z0-9]+)([^>]*?)(\/?)>|([^<]+)/g;
  let m;
  while ((m = re.exec(html))) {
    const top = stack[stack.length - 1];
    if (m[5] !== undefined) { if (m[5].trim()) top.append(m[5]); continue; }
    if (m[1]) { if (stack.length > 1) stack.pop(); continue; }
    const n = new El(m[2]);
    for (const a of m[3].matchAll(/([\w:-]+)(?:="([^"]*)")?/g)) {
      const [, k, v = ''] = a;
      if (k === 'id') n.id = v;
      else if (k === 'class') n.className = v;
      else if (k === 'hidden') n.hidden = true;
      else if (k.startsWith('data-')) n.dataset[k.slice(5).replace(/-([a-z])/g, (x, c) => c.toUpperCase())] = v;
      else n.attrs[k] = v;
    }
    top.append(n);
    if (!m[4] && !VOID.has(m[2].toLowerCase())) stack.push(n);
  }
}
const dataEl = new El('script');
dataEl.id = 'course-data';
dataEl.textContent = page.match(/<script id="course-data" type="application\/json">([\s\S]*?)<\/script>/)[1];
body.append(dataEl);

const slug = (() => { try { return JSON.parse(dataEl.textContent).slug || 'course'; } catch (e) { return 'course'; } })();
const store = {};
for (const [k, v] of Object.entries(sc.storage || {})) store['course:' + slug + ':' + k] = String(v);
const location = { search: sc.search || '', hash: sc.hash || '' };
const winListeners = {};
const window = {
  location,
  matchMedia: () => ({ matches: false }),
  localStorage: { getItem: (k) => (k in store ? store[k] : null), setItem: (k, v) => { store[k] = String(v); } },
  history: { replaceState: (a, b, url) => { location.hash = url; } },
  addEventListener: (type, fn) => { (winListeners[type] = winListeners[type] || []).push(fn); },
  innerHeight: 800
};
const document = {
  title: '',
  documentElement: { lang: '' },
  getElementById: (id) => (id === 'course-data' ? dataEl : body.descendants().find((n) => n.id === id) || null),
  createElement: (tag) => new El(tag),
  querySelectorAll: (sel) => body.querySelectorAll(sel)
};
const langs = sc.languages || ['zh-TW'];
const navigator = { languages: langs, language: langs[0] };

const code = page.match(/<script>([\s\S]*?)<\/script>/)[1];
vm.runInNewContext(code, { window, document, navigator, URLSearchParams, console });

const $ = (id) => document.getElementById(id);
for (const a of sc.actions || []) {
  if (a.track !== undefined) $('switch').querySelectorAll('button').find((b) => b.dataset.key === a.track).click();
  else if (a.cc !== undefined) $('cc').querySelectorAll('button').find((b) => b.dataset.cc === a.cc).click();
  else if (a.hash !== undefined) { location.hash = '#' + a.hash; for (const f of winListeners.hashchange || []) f({}); }
  else if (a.card) $('episodes').querySelector('[data-key="' + a.card + '"]').click();
  else if (a.press) $(a.press).click();
  else if (a.play) $('player').querySelector('.play').click();
}

const pressed = (box) => {
  const b = box && box.querySelectorAll('button').find((x) => x.getAttribute('aria-pressed') === 'true');
  return b ? (b.dataset.key !== undefined ? b.dataset.key : b.dataset.cc) : null;
};
const cc = $('cc');
const current = $('episodes').querySelector('.card[aria-current="true"]');
const none = $('episodes').querySelector('.none');
const iframe = $('player').querySelector('iframe');
const own = {};
for (const [k, v] of Object.entries(store)) own[k.slice(('course:' + slug + ':').length)] = v;
process.stdout.write(JSON.stringify({
  track: pressed($('switch')),
  switchHidden: $('switch').hidden,
  switchLabel: $('switch').getAttribute('aria-label'),
  switchName: $('sw-name') ? $('sw-name').textContent : null,
  switchButtons: $('switch').querySelectorAll('button').map((b) => b.textContent),
  switchMain: $('switch').querySelectorAll('button').map((b) => (b.querySelector('.sw-main') || b).textContent),
  switchNotes: $('switch').querySelectorAll('button').map((b) => { const n = b.querySelector('.sw-sub'); return n && !n.hidden ? n.textContent : null; }),
  switchTips: $('switch').querySelectorAll('button').map((b) => b.getAttribute('title')),
  cc: cc ? { hidden: cc.hidden, name: $('cc-name').textContent, labels: cc.querySelectorAll('button').map((b) => b.textContent), pressed: pressed(cc) } : null,
  title: $('title').textContent,
  lang: document.documentElement.lang,
  cards: $('episodes').querySelectorAll('.card').map((c) => c.dataset.key),
  current: current ? current.dataset.key : null,
  nowTitle: $('now-title').textContent,
  meta: $('meta').textContent,
  summary: $('now-sum') && !$('now-sum').hidden ? $('now-sum').textContent : null,
  // the list as shown: a part's heading as [line, title], an episode as its key
  rows: $('episodes').children.map((li) => (li.classList.contains('part') ? li.children.map((c) => c.textContent)
    : (li.querySelector('.card') || { dataset: {} }).dataset.key || null)),
  tiles: $('episodes').querySelectorAll('.card').map((c) => ({
    tag: c.tagName, soon: c.classList.contains('soon'), name: c.getAttribute('aria-label'),
    slate: (c.querySelector('.slate') || { textContent: null }).textContent,
    img: !!c.querySelector('img'), chip: (c.querySelector('.chip') || { textContent: null }).textContent,
    sum: (c.querySelector('.sum') || { textContent: null }).textContent
  })),
  slate: ($('player').querySelector('.slate') || { getAttribute: () => null }).getAttribute('aria-label'),
  links: ['transcript', 'youtube'].filter((k) => !$(k).hidden),
  empty: none ? none.textContent : ($('player').querySelector('.empty') || { textContent: null }).textContent,
  hash: location.hash,
  iframe: iframe ? iframe.src : null,
  storage: own
}) + '\n');
