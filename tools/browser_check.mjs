// The pages in a real browser: do they load, read, answer, move, and stay fast?
//
//   node tools/browser_check.mjs
//
// Serves site/ from a port of its own, starts a headless Chrome of its own, runs the checks, prints
// a line for each, and exits 1 if one failed.  Needs Node 22 or later and Google Chrome (set CHROME
// to the path of another Chromium).  Run tools/specimen.py first: it is site/ that is checked.
// Nothing is sent anywhere but to the page on this machine.
import { spawn } from 'node:child_process';
import { createServer } from 'node:http';
import { readFile, mkdtemp, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { dirname, extname, join, normalize } from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = process.env.HUNCH_SITE_DIR || join(dirname(fileURLToPath(import.meta.url)), '..', 'site');   // (another folder: to compare two versions)
const CHROME = process.env.CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const TYPES = { '.html': 'text/html; charset=utf-8', '.css': 'text/css', '.js': 'text/javascript', '.woff2': 'font/woff2', '.ttf': 'font/ttf', '.png': 'image/png' };
const sleep = ms => new Promise(r => setTimeout(r, ms));
const results = [];
function check(name, ok, detail) {
  results.push(ok);
  console.log((ok ? 'ok   ' : 'FAIL ') + name + (detail ? ': ' + detail : ''));
}

// ---- a file server for site/, and a browser ------------------------------------------------
const server = createServer(async (req, res) => {
  let path = normalize(decodeURIComponent(new URL(req.url, 'http://x').pathname)).replace(/^[/\\]+/, '') || 'index.html';
  if (path.endsWith('/')) { path += 'index.html'; }
  try {
    if (path.includes('..')) { throw new Error('outside'); }
    // (dist/ is served too, for the minimal example that ships beside the script)
    const body = await readFile(path.startsWith('dist/') ? join(ROOT, '..', path) : join(ROOT, path));
    res.writeHead(200, { 'Content-Type': TYPES[extname(path)] || 'application/octet-stream' });
    res.end(body);
  } catch (e) { res.writeHead(404); res.end('not found'); }
});
await new Promise(r => server.listen(0, '127.0.0.1', r));
const base = 'http://127.0.0.1:' + server.address().port + '/';
const profile = await mkdtemp(join(tmpdir(), 'hunch-check-'));
const port = 9300 + Math.floor(Math.random() * 600);
const chrome = spawn(CHROME, ['--headless=new', '--remote-debugging-port=' + port, '--user-data-dir=' + profile, '--no-first-run',
  '--no-default-browser-check', '--disable-extensions', '--window-size=1200,900', 'about:blank'], { stdio: 'ignore' });
let failed = false;
try {
  let target = null;
  for (let i = 0; i < 60 && !target; i++) {
    await sleep(250);
    try { target = (await (await fetch('http://127.0.0.1:' + port + '/json/list')).json()).find(t => t.type === 'page'); } catch (e) { /* not up yet */ }
  }
  if (!target) { throw new Error('the browser did not start (' + CHROME + '): set CHROME to a Chromium'); }
  const ws = new WebSocket(target.webSocketDebuggerUrl);
  await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej; });
  let id = 0;
  const waiting = new Map(), thrown = [];
  ws.onmessage = m => {
    const d = JSON.parse(m.data);
    if (d.id && waiting.has(d.id)) { waiting.get(d.id)(d); waiting.delete(d.id); }
    if (d.method === 'Runtime.exceptionThrown') { thrown.push((d.params.exceptionDetails.exception || {}).description || d.params.exceptionDetails.text); }
  };
  const send = (method, params = {}) => new Promise(res => { const n = ++id; waiting.set(n, res); ws.send(JSON.stringify({ id: n, method, params })); });
  // run an expression in the page (it may be a promise) and bring its value back
  const page = async (expression) => {
    const r = await send('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true });
    if (r.result.exceptionDetails) { throw new Error((r.result.exceptionDetails.exception || {}).description || r.result.exceptionDetails.text); }
    return r.result.result.value;
  };
  const open = async (file, wait) => { thrown.length = 0; await send('Page.navigate', { url: base + file }); await sleep(wait || 2500); };
  const type = async (text, gap) => { for (const ch of text) { await send('Input.insertText', { text: ch }); await sleep(gap || 50); } };
  const key = async (name, code, text) => {
    await send('Input.dispatchKeyEvent', Object.assign({ type: 'keyDown', key: name, code: name, windowsVirtualKeyCode: code }, text ? { text: text } : {}));
    await send('Input.dispatchKeyEvent', { type: 'keyUp', key: name, code: name, windowsVirtualKeyCode: code });
  };
  // put the caret at the end of an element (a line of an editable text)
  const caret = sel => page(`(() => { const l = document.querySelector(${JSON.stringify(sel)}); const ed = l.closest('[contenteditable]') || l; ed.focus();
    const r = document.createRange(); r.selectNodeContents(l); r.collapse(false); const s = getSelection(); s.removeAllRanges(); s.addRange(r); return true; })()`);
  // How the frames went for some milliseconds: the longest, and how many took over 50 ms.  (The
  // first quarter second is left out: the browser is still taking the request for this in.)
  const frames = ms => page(`new Promise(res => { let worst = 0, slow = 0, n = 0, last = 0, t0 = performance.now();
    requestAnimationFrame(function f(t) { const d = last && t - t0 > 250 ? t - last : 0; if (d) { n++; worst = Math.max(worst, d); if (d > 50) slow++; } last = t;
      if (t - t0 < ${ms}) requestAnimationFrame(f); else res({ worst: Math.round(worst), slow: slow, fps: Math.round(1000 * n / (t - t0 - 250)) }); }); })`);
  const STEPS = `(l => ['--hunch-uc', '--hunch-us', '--hunch-uj'].some(k => l.style.getPropertyValue(k)))`;
  await send('Page.enable');
  await send('Runtime.enable');

  // ---- the website ---------------------------------------------------------------------------
  await open('index.html', 3000);
  await page('Hunch.ready');
  check('the website loads without a script error', thrown.length === 0, thrown[0]);
  const said = await page(`Hunch.read('who are you?')`);
  check('the font answers a question', said.trim() === 'a font with a hunch.', JSON.stringify(said));
  const fix = await page(`Hunch.read('I will definately')`);
  check('the font corrects a misspelling', /definitely/.test(fix), JSON.stringify(fix));
  const mood = await page(`Hunch.mood(Hunch.feel('I hate this')).mood`);
  check('the font reads a mood', mood === 'anger', mood);
  const net = await page(`(() => { let worst = 0; for (const t of ['oh great, another meeting', 'I am so happy to see you', 'send it asap, the deadline is today']) {
    const s = Hunch.net.sums(t), a = Hunch.net.outsFromFont(s), b = Hunch.net.outs(s); if (!a) { return -1; } a.forEach((v, i) => { worst = Math.max(worst, Math.abs(v - b[i])); }); } return worst; })()`);
  check('the network in the font agrees with plain arithmetic', net >= 0 && net < 0.005, net < 0 ? 'this browser does not apply avar 2' : 'largest difference ' + net.toFixed(4));
  const reads = await page(`(() => { const r = t => Hunch.net.reads(Hunch.net.sums(t)); return { tones: Hunch.net.tones(Hunch.net.sums('so happy')).length,
    worried: r('what if the test comes back positive?'), plain: r('what time does the film start?'), mixed: r('I love my job but I am so tired.') }; })()`);
  check('the font reads worry and contrast beside its seven tones, and draws no letter by them',
    reads.tones === 7 && reads.worried[0] >= 0.5 && reads.plain[0] < 0.5 && reads.plain[1] < 0.5 && reads.mixed[1] >= 0.5, JSON.stringify(reads));
  check('text the script drives is drawn un-hinted', await page(`getComputedStyle(document.querySelector('.hunch')).textRendering`) === 'geometricprecision');
  // a new instance of the font: what the hinting program in the font is there for (see prep in src/build.py)
  const cost = await page(`(() => { const box = document.createElement('div'); document.body.appendChild(box); const times = [];
    for (let i = 0; i < 40; i++) { const d = document.createElement('div'); d.style.fontFamily = 'Hunch'; d.style.fontVariationSettings = '"KICK" ' + ((i + 1) / 43).toFixed(4) + ', "TIMC" 0.123'; d.textContent = 'x';
      box.appendChild(d); const t = performance.now(); void d.offsetWidth; times.push(performance.now() - t); } box.remove(); times.sort((a, b) => a - b); return times[20]; })()`);
  check('a new instance of the font is cheap to make', cost < 1.5, cost.toFixed(2) + ' ms (2.7 ms without the hinting program; slower on a slower machine)');
  await page(`document.getElementById('try').scrollIntoView()`);
  await sleep(3500);
  const pad = await page(`(() => { const ls = [...document.getElementById('pad').children]; const step = ${STEPS}; const mv = ls.filter(step);
    const key = e => { const c = getComputedStyle(e); return [c.fontVariationSettings, c.textRendering, c.fontSize].join('|'); };
    const keeps = new Set([...document.querySelectorAll('.hunch-keep')].map(key));
    return { lines: ls.length, stepping: mv.length, kept: mv.filter(l => keeps.has(key(l))).length, lanes: [...new Set(mv.map(l => l.hunchOff))].sort().join(','),
      css: ls.reduce((p, l) => p + l.getAnimations().filter(a => /^hunch-/.test(a.animationName || '')).length, 0) }; })()`);
  check('lines of the pad move', pad.stepping > 0, pad.stepping + ' of ' + pad.lines + ' lines, in lanes ' + pad.lanes);
  check('every moving line is in a kept font', pad.stepping > 0 && pad.kept === pad.stepping, pad.kept + ' of ' + pad.stepping);
  check('the clocks are the script\'s, not CSS animations', pad.css === 0, pad.css + ' animations');
  const turn = await page(`new Promise(res => { const l = [...document.getElementById('pad').children].find(${STEPS}); const seen = new Set(); const t0 = performance.now();
    (function f(t) { seen.add(['--hunch-uc', '--hunch-us', '--hunch-uj'].map(k => l.style.getPropertyValue(k)).join(' ')); if (t - t0 < 1450) requestAnimationFrame(f); else res({ n: seen.size, g: l.hunchClock.use }); })(t0); })`);
  check('a line takes the steps of its grain in one turn', turn.n >= turn.g - 1 && turn.n <= turn.g + 2, turn.n + ' settings at ' + turn.g + ' steps to a turn');
  await caret('#pad > :last-child');
  const typing = frames(3400);
  await sleep(300);
  await type(' I am so happy today, what a day this is', 60);
  const f = await typing;
  check('typing in the pad drops no frame', f.slow === 0, f.fps + ' frames a second, longest ' + f.worst + ' ms');
  check('typing made no script error', thrown.length === 0, thrown[0]);

  // ---- the notes page ---------------------------------------------------------------------------
  await open('notes.html', 3000);
  await page('Hunch.ready');
  await caret('#ed > :last-child');
  await key('Enter', 13, '\r');                  // a line of its own: the page opens with a note already in it
  await sleep(200);
  await type('who are you?', 50);
  await sleep(700);
  await key('Tab', 9);
  await sleep(700);
  const note = await page(`[...document.getElementById('ed').children].map(l => l.textContent.trim()).filter(t => /who are you/.test(t))`);
  check('Tab takes the reply in the notes page', note.includes('who are you? a font with a hunch.'), JSON.stringify(note[note.length - 1] || ''));
  // the page's own gliding colours are shut out of the box of kept fonts (keepShut): else every kept copy is restyled on every frame of a glide
  const shut = await page(`(() => { const k = document.querySelector('.hunch-keep'); if (!k) { return { kept: 0 }; } const st = k.parentNode.style; return { kept: document.querySelectorAll('.hunch-keep').length, tone: st.getPropertyValue('--tone'), wash: st.getPropertyValue('--wash-amount'), own: st.getPropertyValue('--hunch-uc') }; })()`);
  check('the notes page\'s tone colour stops at the kept fonts', shut.kept > 0 && shut.tone === 'initial' && shut.wash === 'initial' && !shut.own, shut.kept + ' kept, --tone "' + shut.tone + '", --wash-amount "' + shut.wash + '"');
  check('the notes page has no script error', thrown.length === 0, thrown[0]);

  // ---- the guide: every chapter's line answers, and Tab takes a reply ---------------------------
  await open('guide.html', 3000);
  await page('Hunch.ready');
  await sleep(800);
  const outs = await page(`[...document.querySelectorAll('.ch')].filter(c => c.querySelector('.out')).map(c => c.id + ': ' + c.querySelector('.out').textContent.trim())`);
  const silent = outs.filter(o => /: $/.test(o));
  check('the guide answers in every chapter', outs.length >= 8 && silent.length === 0, silent.length ? 'silent: ' + silent.join(', ') : outs.length + ' chapters');
  await caret('#ask .try');
  await sleep(500);
  await key('Tab', 9);
  await sleep(800);
  const asked = await page(`document.querySelector('#ask .try').textContent`);
  check('Tab takes the reply in the guide', asked === "are you a font? yes. the one you're reading.", JSON.stringify(asked));
  check('the guide has no script error', thrown.length === 0, thrown[0]);
  const gnet = await page(`(() => { const l = document.querySelectorAll('#timeline polyline').length; return { l, reads: document.getElementById('reads-as').textContent }; })()`);
  check('the guide draws the network and a line for each tone', gnet.l === 7 && /out of 100|even/.test(gnet.reads), gnet.l + ' lines, reads as "' + gnet.reads + '"');

  // ---- the examples, as the website carries them (site/examples/) -----------------------------------
  const exErrors = [];
  for (const file of ['index', '01-just-the-font', '02-one-tag', '03-mood-colours', '04-chat-box', '05-network', '06-read-back']) {
    const before = thrown.length;
    await open('examples/' + file + '.html', 2500);
    if (thrown.length > before) { exErrors.push(file + ': ' + thrown[thrown.length - 1]); }
  }
  check('the seven example pages load without a script error', exErrors.length === 0, exErrors[0] || 'seven pages');
  await open('examples/02-one-tag.html', 3000);
  await page('Hunch.ready');
  await caret('div.box');
  await sleep(500);
  await key('Tab', 9);
  await sleep(800);
  const ex2 = await page(`document.querySelector('div.box').textContent`);
  check('Tab takes the reply in example 2', ex2 === 'thank you for', JSON.stringify(ex2));
  await open('examples/04-chat-box.html', 3000);
  await page('Hunch.ready');
  const ex4 = await page(`(async () => { document.getElementById('compose').textContent = 'this is unacceptable, I am so angry'; document.getElementById('send').click(); await new Promise(r => setTimeout(r, 1500)); const li = document.querySelector('#thread li'); return li ? li.getAttribute('data-hunch-mood') + ' / ' + li.querySelector('small').textContent : 'nothing sent'; })()`);
  check('example 4 sends a message, and the font reads its mood', /^anger/.test(ex4), ex4);
  await open('examples/05-network.html', 3500);
  await page('Hunch.ready');
  await sleep(600);
  const ex5 = await page(`({ reads: document.getElementById('reads').textContent, lines: document.querySelectorAll('#timeline polyline').length, tones: [...document.querySelectorAll('#figure text')].filter(t => /^(joy|calm|anger|sadness|fear|urgency|sarcasm)$/.test(t.textContent)).length })`);
  check('example 5 draws the network and reads the line', ex5.tones === 7 && ex5.lines === 7 && /sarcasm/.test(ex5.reads), JSON.stringify(ex5));

  // ---- the specimen page (its own script) -------------------------------------------------------
  await open('specimen.html', 4000);
  check('the specimen page loads without a script error', thrown.length === 0, thrown[0]);
  // (a stray "}" in its style sheet once dropped the rule that gives the page its width and its edges, and no check saw it)
  const frame = await page(`(() => { const cs = getComputedStyle(document.querySelector('.sheet')); return { max: cs.maxWidth, edge: parseFloat(cs.paddingLeft), display: cs.display }; })()`);
  check('the specimen page has its frame', frame.max !== 'none' && frame.edge >= 16 && frame.display === 'flex', 'max width ' + frame.max + ', edge ' + frame.edge + ' px, ' + frame.display);
  await page(`document.getElementById('pad').scrollIntoView({ block: 'center' })`);
  await sleep(2500);
  const told = () => page(`(() => { const l = [...document.querySelectorAll('#pad .ln')].find(x => /what time is it/.test(x.textContent)); return l ? l.className : 'no such line'; })()`);
  const before = await told();
  await caret('#pad .ln');
  await type(' so', 60);
  await sleep(400);
  const after = await told();
  check('a line that shows the time keeps it when another is typed in', /\btold\b/.test(before) && /\btold\b/.test(after), 'before "' + before + '", after "' + after + '"');
  const moving = await page(`[...document.querySelectorAll('#pad .ln')].filter(l => ['--uc', '--us', '--uj'].some(k => l.style.getPropertyValue(k))).length`);
  check('lines of the specimen\'s pad follow a clock', moving > 0, moving + ' lines');
  // stepped by the script: no clock runs as a CSS animation, and a moving line shows more than one set of numbers in half a second
  const stepped = await page(`new Promise(res => { const pad = document.getElementById('pad'), l = [...pad.children].find(x => x.hunchOn); const seen = {}, t0 = performance.now();
    if (!l) { res({ css: -1, sets: 0 }); return; }
    requestAnimationFrame(function f(t) { seen[['--uc', '--us', '--uj'].map(k => l.style.getPropertyValue(k)).join(' ')] = 1;
      if (t - t0 < 500) { requestAnimationFrame(f); } else { res({ css: pad.getAnimations().filter(a => a.animationName).length + l.getAnimations().filter(a => a.animationName).length, sets: Object.keys(seen).length }); } }); })`);
  check('the specimen steps its lines from the script', stepped.css === 0 && stepped.sets >= 2 && stepped.sets <= 20, stepped.sets + ' sets of numbers in half a second, ' + stepped.css + ' CSS animations');
  const accent = await page(`(() => { const k = document.querySelector('.pad.keep'), sheet = document.getElementById('sheet'); const was = sheet.style.getPropertyValue('--mark'); sheet.style.transition = 'none'; sheet.style.setProperty('--mark', '#c2222c'); const out = { box: k ? getComputedStyle(k).getPropertyValue('--mark').trim() : 'no box', pad: getComputedStyle(document.getElementById('pad')).getPropertyValue('--mark').trim() }; if (was) { sheet.style.setProperty('--mark', was); } else { sheet.style.removeProperty('--mark'); } out.back = getComputedStyle(sheet).getPropertyValue('--mark').trim(); sheet.style.transition = ''; return out; })()`);
  // (red reads back in OKLab from what is on the sheet: it has the accent through a mixture, src/follow.css)
  check('the specimen\'s accent colour stops at its kept copies', /52, 66, 232|#3442e8/.test(accent.box) && /194, 34, 44|#c2222c|oklab\(0\.527\d* 0\.176\d* 0\.080\d*\)/.test(accent.pad), 'set to red on the sheet: in the box ' + accent.box + ', in the pad ' + accent.pad);

  // ---- the minimal example beside the script (dist/example.html) ------------------------------
  await open('dist/example.html', 3500);
  await page('Hunch.ready');
  check('the minimal example loads without a script error', thrown.length === 0, thrown[0]);
  const marked = await page(`(() => { const all = [...document.querySelectorAll('[data-hunch]')]; return { all: all.length, driven: all.filter(e => e.classList.contains('hunch')).length }; })()`);
  check('every element marked data-hunch is driven', marked.all > 0 && marked.driven === marked.all, marked.driven + ' of ' + marked.all);
  await sleep(1500);
  const happy = await page(`(() => { const p = [...document.querySelectorAll('p[data-hunch]')].find(e => /so happy/.test(e.textContent)); return { steps: ${STEPS}(p), still: ${STEPS}(document.querySelector('[data-hunch-motion="off"]')),
    rendering: getComputedStyle(p).textRendering, bold: getComputedStyle(document.querySelector('p[data-hunch] strong')).fontWeight, boldLoaded: document.fonts.check('700 20px Hunch') }; })()`);
  check('a happy line of the example moves, and the one switched off does not', happy.steps && !happy.still, 'moves ' + happy.steps + ', switched off moves ' + happy.still);
  check('the example is drawn un-hinted, with nothing on the page asking for it', happy.rendering === 'geometricprecision', happy.rendering);
  check('the bold face loads where bold is used', happy.bold === '700' && happy.boldLoaded, 'weight ' + happy.bold + ', loaded ' + happy.boldLoaded);
  await page(`document.getElementById('fix').click()`);
  await sleep(800);
  const letter = await page(`[...document.getElementById('letter').children].map(l => l.textContent).join(' / ')`);
  check('the example\'s button fixes the marked words', !/teh|could of/.test(letter) && /about the delay/.test(letter) && /could have/.test(letter), JSON.stringify(letter.slice(0, 90)));
  check('the example has no script error after that', thrown.length === 0, thrown[0]);
  // the page someone copies from: a first heading, a main part, every text box named, and a button that stops what moves
  const exTold = await page(`(() => { const pads = [...document.querySelectorAll('[contenteditable], input, textarea')];
    return { h1: document.querySelectorAll('h1').length, main: document.querySelectorAll('main').length, lang: document.documentElement.lang,
      unnamed: pads.filter(e => !e.getAttribute('aria-label') || (e.isContentEditable && e.getAttribute('role') !== 'textbox')).length, pads: pads.length }; })()`);
  await page(`document.getElementById('still').click()`);
  await sleep(700);
  const exStill = await page(`({ alive: document.querySelectorAll('.hunch.hunch-alive:not(.hunch-keep)').length, label: document.getElementById('still').textContent })`);
  await page(`document.getElementById('still').click()`);
  await sleep(700);
  const exAgain = await page(`({ alive: document.querySelectorAll('.hunch.hunch-alive:not(.hunch-keep)').length, off: document.querySelector('[data-hunch-motion="off"]').classList.contains('hunch-alive') })`);
  check('the example has a heading, a main part, a name for every text box, and a button that stops and starts its motion', exTold.h1 === 1 && exTold.main === 1 && exTold.lang === 'en' && exTold.unnamed === 0 && exStill.alive === 0 && exStill.label === 'Start motion' && exAgain.alive > 5 && !exAgain.off,
    JSON.stringify(exTold) + '; stopped: ' + exStill.alive + ' alive; started: ' + exAgain.alive + ' alive, the one switched off ' + (exAgain.off ? 'now moves' : 'still off'));
  // a long line that ends in a question the font answers, in a box of every width from 20 to 60
  // letters: every row ends at a space and none runs past the box, with the script's rule (a word
  // may break) and without it.  Up to font 5.51 the question was one cluster, which no browser
  // can break: without the rule the row ran past in 33 of these 41 boxes, with it a word was cut.
  const longLine = await page(`(() => { const text = 'well then, tell me this: what is the capital of Peru?';
    const mk = (n, wrap) => { const d = document.createElement('div'); d.className = 'hunch';
      d.style.cssText = 'font-family: Hunch; font-size: 20px; width: ' + (n * 12) + 'px; position: absolute; left: 0; top: 0; visibility: hidden; white-space: pre-wrap; font-feature-settings: "calt", "liga", "kern";' + wrap;
      d.textContent = text; document.body.appendChild(d);
      const node = d.firstChild, r = document.createRange(), rows = []; let top = null;
      for (let i = 0; i < text.length; i++) { r.setStart(node, i); r.setEnd(node, i + 1); const q = r.getClientRects()[0]; if (!q) { continue; }
        if (top === null || Math.abs(q.top - top) > 5) { rows.push(''); top = q.top; } rows[rows.length - 1] += text[i]; }
      const out = { past: d.scrollWidth - d.clientWidth > 1, cut: rows.slice(0, -1).some(s => !/\\s$/.test(s)), rule: getComputedStyle(d).overflowWrap }; d.remove(); return out; };
    const res = { rule: '', past: 0, cut: 0, loosePast: 0, looseCut: 0 };
    for (let n = 20; n <= 60; n++) { const held = mk(n, ''), loose = mk(n, 'overflow-wrap: normal;'); res.rule = held.rule;
      res.past += held.past; res.cut += held.cut; res.loosePast += loose.past; res.looseCut += loose.cut; }
    return res; })()`);
  check('a long line ending in a question breaks at its spaces and stays in its box, in 41 box widths', longLine.rule === 'break-word' && longLine.past + longLine.cut + longLine.loosePast + longLine.looseCut === 0,
    'with the script\'s rule: past its box in ' + longLine.past + ', a word cut in ' + longLine.cut + '; without it: past in ' + longLine.loosePast + ', a word cut in ' + longLine.looseCut);
  // and on a phone: nothing pushed off the page, and no reply of its samples cut off
  await send('Emulation.setDeviceMetricsOverride', { width: 375, height: 812, deviceScaleFactor: 2, mobile: false });
  await open('dist/example.html', 3000);
  const exPhone = await page(`(() => { const vw = document.documentElement.clientWidth, wide = [], cut = [];
    document.querySelectorAll('main *').forEach(e => { const b = e.getBoundingClientRect(); if (b.width && b.right > vw + 1) { wide.push(e.tagName.toLowerCase() + ' ' + e.textContent.trim().slice(0, 16)); } });
    document.querySelectorAll('p[data-hunch]').forEach(e => { const reply = Hunch.read(e.textContent, false); if (!reply) { return; } const r = document.createRange(); r.selectNodeContents(e); const rects = [...r.getClientRects()].filter(x => x.width > 0), px = parseFloat(getComputedStyle(e).fontSize), rows = new Set(rects.map(x => Math.round(x.top / 4))).size, end = Math.max.apply(null, rects.map(x => x.right));
      if (rows > 1 || end + reply.length * 0.6 * px > vw + 1) { cut.push(e.textContent.slice(0, 16) + (rows > 1 ? ' (wraps)' : ' (reply cut)')); } });
    return { wide, cut, type: parseFloat(getComputedStyle(document.body).fontSize) }; })()`);
  await send('Emulation.clearDeviceMetricsOverride');
  check('on a phone the example pushes nothing off the page and cuts no sample\'s reply', exPhone.wide.length === 0 && exPhone.cut.length === 0, exPhone.wide.length ? 'too wide: ' + exPhone.wide.slice(0, 3).join(', ') : exPhone.cut.length ? 'reply cut or sample wrapped: ' + exPhone.cut.join(', ') : 'type ' + exPhone.type + ' px at 375 px');

  // ---- the check page ---------------------------------------------------------------------------
  await open('net-check.html', 500);
  let text = '';
  for (let i = 0; i < 40 && !/\d+ of \d+ lines/.test(text); i++) { await sleep(500); text = await page(`document.body.innerText.replace(/\\s+/g, ' ')`); }
  const m = text.match(/(\d+) of (\d+) lines/);
  check('the check page finds the font and plain arithmetic agree', !!m && m[1] === m[2] && +m[2] > 0, m ? m[0] : 'no result on the page');

  // ---- on a phone, and with less motion asked for --------------------------------------------
  await send('Emulation.setDeviceMetricsOverride', { width: 375, height: 812, deviceScaleFactor: 2, mobile: false });
  const narrow = {};
  for (const file of ['index.html', 'notes.html', 'specimen.html', 'net-check.html', 'guide.html']) {
    await open(file, 2500);
    narrow[file] = await page(`(() => { const vw = document.documentElement.clientWidth; const small = [];
      document.querySelectorAll('button, a[href], input[type=checkbox], summary').forEach(e => { const el = (e.type === 'checkbox' && e.closest('label')) ? e.closest('label') : e; const b = el.getBoundingClientRect();
        if (!b.width || getComputedStyle(el).visibility === 'hidden' || (e.tagName === 'A' && e.parentElement.tagName === 'P')) { return; }
        if (b.height < 24 || b.width < 24) { small.push((e.textContent || e.id || '').trim().slice(0, 16) + ' ' + Math.round(b.width) + 'x' + Math.round(b.height)); } });
      return { sideways: document.documentElement.scrollWidth - vw, small }; })()`);
  }
  const wide = Object.keys(narrow).filter(f => narrow[f].sideways > 0), tiny = Object.keys(narrow).filter(f => narrow[f].small.length);
  check('no page scrolls sideways at 375 px', wide.length === 0 && thrown.length === 0, wide.length ? wide.join(', ') : 'five pages');
  check('nothing to tap is under 24 px at 375 px', tiny.length === 0, tiny.length ? tiny.map(f => f + ': ' + narrow[f].small.slice(0, 3).join(', ')).join('; ') : 'five pages (links inside a sentence not counted)');
  // the line being written is not under the floating button for the network
  await open('specimen.html', 3000);
  await page(`(() => { const pad = document.getElementById('pad'); pad.scrollIntoView({ block: 'end' }); })()`);
  await caret('#pad .ln:last-child');
  let under = 0;
  for (let i = 0; i < 8; i++) {
    await send('Input.dispatchKeyEvent', { type: 'keyDown', key: 'Enter', code: 'Enter', windowsVirtualKeyCode: 13, text: '\r' });
    await send('Input.dispatchKeyEvent', { type: 'keyUp', key: 'Enter', code: 'Enter', windowsVirtualKeyCode: 13 });
    await type('a line of the note ' + i, 5);
    await sleep(200);
    under = Math.max(under, await page(`(() => { const pad = document.getElementById('pad'), b = document.querySelector('.netpanel-btn'); if (!b || b.hidden) { return 0; } const pill = b.getBoundingClientRect(); const s = getSelection(); let n = s.anchorNode; while (n && n.parentNode !== pad) { n = n.parentNode; } if (!n) { return 0; } const rg = document.createRange(); rg.selectNodeContents(n); return [...rg.getClientRects()].filter(r => r.bottom > pill.top + 1 && r.top < pill.bottom - 1 && r.right > pill.left).length; })()`));
  }
  check('the line being written is never under the floating button (specimen, 375 px)', under === 0, under + ' rows under it at most, over 8 lines typed');
  // a reply has no width and cannot wrap: where it does not fit it is said in words, and a button takes it (a phone has no Tab key)
  const replyAt = async (w) => {
    await send('Emulation.setDeviceMetricsOverride', { width: w, height: 800, deviceScaleFactor: 2, mobile: false });
    await open('index.html', 2500);
    await caret('#pad > div:nth-child(3)');
    await sleep(700);
    return page(`(() => { const pad = document.getElementById('pad'), h = Hunch.of(pad); return { line: pad.children[2].textContent, reply: h.reply(), cut: h.cut(), says: document.getElementById('pad-says').textContent, type: parseFloat(getComputedStyle(pad).fontSize) }; })()`);
  };
  const wideReply = await replyAt(1440), phoneReply = await replyAt(375), smallReply = await replyAt(320);
  check('the line the website opens with shows its whole reply, on a desk and on a phone', wideReply.cut === 0 && phoneReply.cut === 0 && / a font with a hunch\.$/.test(wideReply.reply) && !wideReply.says,
    'cut by ' + wideReply.cut + ' at 1440 px (type ' + wideReply.type.toFixed(1) + ' px), by ' + phoneReply.cut + ' at 375');
  check('where a reply is cut off it is said in words under the pad', smallReply.cut > 0 && /Hunch says: a font with a hunch\./.test(smallReply.says), 'at 320 px: cut by ' + smallReply.cut + ', "' + smallReply.says + '"');
  const spot = await page(`(() => { const b = document.getElementById('take').getBoundingClientRect(); return [b.left + b.width / 2, b.top + b.height / 2]; })()`);
  await send('Input.dispatchMouseEvent', { type: 'mousePressed', x: spot[0], y: spot[1], button: 'left', clickCount: 1 });
  await send('Input.dispatchMouseEvent', { type: 'mouseReleased', x: spot[0], y: spot[1], button: 'left', clickCount: 1 });
  await sleep(900);
  const tookIt = await page(`({ line: document.getElementById('pad').children[2].textContent, inPad: document.activeElement === document.getElementById('pad') })`);
  check('a button takes the reply, and the caret stays in the pad', tookIt.line === 'who are you? a font with a hunch.' && tookIt.inPad, JSON.stringify(tookIt.line) + (tookIt.inPad ? '' : ', the caret left the pad'));
  // the specimen (its own script) says a cut reply under its pad too, and says nothing there when the reply fits
  const specSays = async (w) => {
    await send('Emulation.setDeviceMetricsOverride', { width: w, height: 800, deviceScaleFactor: 2, mobile: false });
    await open('specimen.html', 3000);
    await caret('#pad .ln:last-child');
    await send('Input.dispatchKeyEvent', { type: 'keyDown', key: 'Enter', code: 'Enter', windowsVirtualKeyCode: 13, text: '\r' });
    await send('Input.dispatchKeyEvent', { type: 'keyUp', key: 'Enter', code: 'Enter', windowsVirtualKeyCode: 13 });
    await type('how are you?', 10);
    await sleep(1200);
    return page(`(() => { const e = document.getElementById('says'); return { text: e.textContent, shown: !e.hidden && e.getBoundingClientRect().height > 0 }; })()`);
  };
  const narrowSays = await specSays(320), wideSays = await specSays(1440);
  check('the specimen says a cut reply under its pad, and nothing when it fits', narrowSays.shown && /Hunch says: fine\. a little thin\./.test(narrowSays.text) && !wideSays.shown && !wideSays.text,
    'at 320 px "' + narrowSays.text + '"' + (narrowSays.shown ? '' : ' (not shown)') + ', at 1440 "' + wideSays.text + '"');
  // the specimen on the narrowest phones: no text cut off, and the line under its name shows its whole reply
  const CUTS = `(() => { const vis = e => { const c = getComputedStyle(e); return c.display !== 'none' && c.visibility !== 'hidden' && !e.closest('[hidden], .hunch-keep, .keep, .vh, [aria-hidden=true]'); };
    const cut = []; document.querySelectorAll('button, a, label, h1, h2, h3, p, li, td, th, kbd, span, div').forEach(e => { if (!vis(e) || e.isContentEditable || e.hasAttribute('data-hunch')) { return; }
      const cs = getComputedStyle(e); if (![...e.childNodes].some(n => n.nodeType === 3 && n.nodeValue.trim())) { return; }
      if ((cs.overflowX === 'hidden' || cs.overflowX === 'clip') && e.scrollWidth > e.clientWidth + 2) { cut.push(e.textContent.trim().slice(0, 18)); } });
    const h = document.querySelector('.hello'); let reply = 0;
    if (h) { const px = parseFloat(getComputedStyle(h).fontSize), r = document.createRange(); r.selectNodeContents(h); reply = Math.max(0, Math.ceil((r.getBoundingClientRect().right + 21 * 0.6 * px - (h.getBoundingClientRect().left + h.clientWidth) - 1) / (0.6 * px))); }
    return { cut, reply, sideways: document.documentElement.scrollWidth - document.documentElement.clientWidth }; })()`;
  const narrowSpec = {};
  for (const w of [320, 360]) {
    await send('Emulation.setDeviceMetricsOverride', { width: w, height: 800, deviceScaleFactor: 2, mobile: false });
    await open('specimen.html', 2500);
    narrowSpec[w] = await page(CUTS);
  }
  check('on the narrowest phones the specimen cuts off no text, and its opening line shows its whole reply', [320, 360].every(w => narrowSpec[w].cut.length === 0 && narrowSpec[w].reply === 0 && narrowSpec[w].sideways <= 0),
    [320, 360].map(w => w + ' px: ' + (narrowSpec[w].cut.length ? 'cut "' + narrowSpec[w].cut.slice(0, 3).join('", "') + '"' : 'no text cut') + ', reply ' + (narrowSpec[w].reply ? 'cut by ' + narrowSpec[w].reply : 'whole')).join('; '));
  // a reader's own spacing (line height 1.5, letters 0.12 em apart, words 0.16 em, 2 em after a paragraph): nothing cut off or pushed off the page
  await send('Emulation.setDeviceMetricsOverride', { width: 375, height: 812, deviceScaleFactor: 2, mobile: false });
  const spaced = {};
  for (const file of ['index.html', 'notes.html', 'specimen.html', 'net-check.html']) {
    await open(file, 2500);
    await page(`(() => { const st = document.createElement('style'); st.textContent = '* { line-height: 1.5 !important; letter-spacing: 0.12em !important; word-spacing: 0.16em !important; } p { margin-bottom: 2em !important; }'; document.head.appendChild(st); })()`);
    await sleep(900);
    spaced[file] = await page(CUTS);
  }
  const squeezed = Object.keys(spaced).filter(f => spaced[f].cut.length || spaced[f].sideways > 0);
  check('with a reader\'s wider spacing no text is cut off or pushed off the page', squeezed.length === 0 && thrown.length === 0,
    squeezed.length ? squeezed.map(f => f + ': ' + (spaced[f].sideways > 0 ? 'scrolls sideways ' + spaced[f].sideways + ' px; ' : '') + spaced[f].cut.slice(0, 3).join(', ')).join('; ') : 'four pages at 375 px');
  await send('Emulation.clearDeviceMetricsOverride');

  await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-reduced-motion', value: 'reduce' }] });
  const calm = {};
  for (const file of ['index.html', 'notes.html', 'specimen.html']) {
    await open(file, 3500);
    calm[file] = await page(`new Promise(res => { const vars = ['--hunch-uc', '--hunch-us', '--hunch-uj', '--uc', '--us', '--uj'];
      const snap = () => { let n = 0; document.querySelectorAll('[style]').forEach(e => { if (!e.closest('.hunch-keep, .keep') && vars.some(k => e.style.getPropertyValue(k))) { n++; } }); return n; };
      const texts = () => [...document.querySelectorAll('[data-hunch], #pad .ln')].slice(0, 40).map(e => e.textContent).join('|');
      const t1 = texts(), t0 = performance.now(); let stepping = snap();
      requestAnimationFrame(function f(t) { stepping = Math.max(stepping, snap()); if (t - t0 < 1500) { requestAnimationFrame(f); return; }
        res({ stepping, typed: texts() !== t1, running: document.getAnimations().filter(a => a.playState === 'running').length, kept: document.querySelectorAll('.hunch-keep, .pad.keep > *').length }); }); })`);
  }
  const moved = Object.keys(calm).filter(f => calm[f].stepping || calm[f].typed || calm[f].running), keeping = Object.keys(calm).filter(f => calm[f].kept);
  check('with less motion asked for, nothing steps, glides or types itself', moved.length === 0 && thrown.length === 0, moved.length ? moved.map(f => f + ' ' + JSON.stringify(calm[f])).join('; ') : 'three pages');
  check('and no fonts are kept for steps that never come', keeping.length === 0, keeping.length ? keeping.map(f => f + ': ' + calm[f].kept).join(', ') : 'three pages');
  await send('Emulation.setEmulatedMedia', { features: [] });

  // ---- stopping what moves -----------------------------------------------------------------------
  // (anything that moves for more than a few seconds should be something a reader can stop)
  const MOVING = `new Promise(res => { const vars = ['--hunch-uc', '--hunch-us', '--hunch-uj'];
    const snap = () => [...document.querySelectorAll('[style*="--hunch-u"]')].filter(e => !e.classList.contains('hunch-keep')).map(e => vars.map(k => e.style.getPropertyValue(k)).join()).join('|');
    const live = document.getElementById('live'), seen = new Set(), said = new Set(), t0 = performance.now();
    requestAnimationFrame(function f(t) { seen.add(snap()); if (live) { said.add(live.textContent); }
      if (t - t0 < 1600) { requestAnimationFrame(f); return; }
      res({ alive: document.querySelectorAll('.hunch.hunch-alive:not(.hunch-keep)').length, driven: document.querySelectorAll('.hunch:not(.hunch-keep)').length, pictures: seen.size, texts: said.size, kept: document.querySelectorAll('.hunch-keep').length }); }); })`;
  await open('index.html', 3000);
  await page(`document.getElementById('pad').scrollIntoView({ block: 'center' })`);
  await sleep(2500);
  const moving1 = await page(MOVING);
  await page(`document.getElementById('still-all').click()`);
  await sleep(700);
  const stopped = await page(MOVING);
  const labels = await page(`document.getElementById('still-all').textContent + ' / ' + document.getElementById('hold').textContent`);
  await page(`document.getElementById('still-all').click()`);
  await sleep(2500);
  const moving2 = await page(MOVING);
  check('one button stops every moving letter on the website, and starts them again', moving1.pictures > 3 && stopped.alive === 0 && stopped.pictures === 1 && stopped.texts === 1 && stopped.kept === 0 && labels === 'Start motion / Play' && moving2.alive === moving2.driven && moving2.pictures > 3 && thrown.length === 0,
    'moving: ' + moving1.pictures + ' pictures in 1.6 s; stopped: ' + stopped.alive + ' of ' + stopped.driven + ' alive, ' + stopped.pictures + ' picture, ' + stopped.kept + ' kept (' + labels + '); again: ' + moving2.pictures + ' pictures');
  await open('notes.html', 3500);
  const note1 = await page(MOVING);
  await page(`document.getElementById('hold-still').click()`);
  await sleep(700);
  const noteStill = await page(MOVING);
  await page(`document.getElementById('hold-still').click()`);
  await sleep(2500);
  const note2 = await page(MOVING);
  await page(`(() => { try { localStorage.clear(); } catch (e) {} })()`);
  check('the notes page holds its letters still, and lets them go again', note1.pictures > 3 && noteStill.alive === 0 && noteStill.pictures === 1 && noteStill.kept === 0 && note2.alive === 1 && note2.pictures > 3 && thrown.length === 0,
    'moving: ' + note1.pictures + ' pictures in 1.6 s, ' + note1.kept + ' fonts kept; still: ' + noteStill.pictures + ' picture, ' + noteStill.kept + ' kept; again: ' + note2.pictures + ' pictures');
  const tab = async (shift) => {
    await send('Input.dispatchKeyEvent', { type: 'rawKeyDown', key: 'Tab', code: 'Tab', windowsVirtualKeyCode: 9, modifiers: shift ? 8 : 0 });
    await send('Input.dispatchKeyEvent', { type: 'keyUp', key: 'Tab', code: 'Tab', windowsVirtualKeyCode: 9, modifiers: shift ? 8 : 0 });
    await sleep(120);
  };
  const walk = {};
  for (const file of ['index.html', 'notes.html', 'specimen.html']) {
    await open(file, 2800);
    await page(`(() => { try { localStorage.clear(); } catch (e) {} scrollTo(0, 0); if (document.activeElement && document.activeElement.blur) { document.activeElement.blur(); } })()`);
    const stops = []; let first = '', same = 0, prev = '';
    for (let i = 0; i < 60; i++) {
      await tab(false);
      const s = await page(`(() => { const e = document.activeElement; if (!e || e === document.body || e === document.documentElement) { return null; }
        if (!e.__n) { e.__n = (window.__n = (window.__n || 0) + 1); }
        const ring = x => { const c = getComputedStyle(x); return c.outlineStyle !== 'none' && parseFloat(c.outlineWidth) > 0; };
        let shown = ring(e) || (e.nextElementSibling && ring(e.nextElementSibling)) || e.isContentEditable;      // (in a text being edited the caret shows where the focus is)
        if (!shown) { const a = getComputedStyle(e).borderTopColor; e.blur(); const b = getComputedStyle(e).borderTopColor; e.focus({ preventScroll: true }); shown = a !== b; }
        const box = ((e.type === 'checkbox' && e.closest('label')) || e).getBoundingClientRect();
        const name = (e.getAttribute('aria-label') || (e.labels && e.labels[0] && e.labels[0].textContent) || e.textContent || e.id || '').trim().replace(/\\s+/g, ' ').slice(0, 24);
        return { n: e.__n, name, shown: !!shown, seen: box.width > 0 && box.height > 0 && box.bottom > 0 && box.top < innerHeight }; })()`);
      if (!s) { break; }
      if (!first) { first = s.n; } else if (s.n === first && stops.length > 2) { break; }
      same = s.n === prev ? same + 1 : 0; prev = s.n;
      if (same > 3) { stops.push({ ...s, stuck: true }); break; }
      stops.push(s);
    }
    walk[file] = stops;
  }
  const lost = [], stuck = [];
  Object.keys(walk).forEach(f => walk[f].forEach(s => { if (!s.shown || !s.seen) { lost.push(f + ': ' + s.name); } if (s.stuck) { stuck.push(f + ': ' + s.name); } }));
  const stopsIn = Object.keys(walk).map(f => walk[f].length);
  check('with Tab alone the focus can always be seen, and never sticks', lost.length === 0 && stuck.length === 0 && stopsIn[0] > 20 && stopsIn[1] > 5 && stopsIn[2] > 20 && thrown.length === 0,
    lost.length ? 'not seen: ' + lost.slice(0, 4).join('; ') : stuck.length ? 'stuck at ' + stuck.join('; ') : stopsIn.join(', ') + ' stops on the website, the notes page and the specimen');
  // Tab takes a reply where there is one and leaves the pad where there is none; Shift+Tab always leaves
  await open('index.html', 2500);
  await caret('#pad > div:nth-child(3)');
  await sleep(300);
  await tab(false); await sleep(700);
  const afterOne = await page(`({ line: document.getElementById('pad').children[2].textContent, inPad: document.activeElement === document.getElementById('pad') })`);
  await tab(false); await sleep(300);
  const afterTwo = await page(`document.activeElement === document.getElementById('pad')`);
  await caret('#pad > div:nth-child(2)');
  await tab(true); await sleep(300);
  const afterBack = await page(`document.activeElement === document.getElementById('pad')`);
  check('Tab takes a reply, then leaves the pad; Shift+Tab leaves at once', afterOne.line === 'who are you? a font with a hunch.' && afterOne.inPad && !afterTwo && !afterBack,
    JSON.stringify(afterOne.line) + ', then ' + (afterTwo ? 'still in the pad' : 'out') + '; Shift+Tab: ' + (afterBack ? 'still in the pad' : 'out'));
  // things to press that are called the same do the same
  const names = {};
  for (const file of ['index.html', 'notes.html', 'specimen.html']) {
    await open(file, 2200);
    names[file] = await page(`(() => { const by = {}; document.querySelectorAll('button, a[href], summary, input[type=checkbox]').forEach(e => { if (e.closest('[hidden], .hunch-keep, .keep') || getComputedStyle(e).display === 'none') { return; }
      const name = (e.getAttribute('aria-label') || (e.labels && e.labels[0] && e.labels[0].textContent) || e.textContent || '').trim().replace(/\\s+/g, ' ');
      const does = e.getAttribute('href') || e.getAttribute('data-try') || e.getAttribute('data-t') || e.id || e.textContent.trim();
      (by[name] = by[name] || {})[does] = 1; });
      return Object.keys(by).filter(n => !n || Object.keys(by[n]).length > 1).map(n => (n || '(no name)') + ' x' + Object.keys(by[n]).length); })()`);
  }
  const alike = Object.keys(names).filter(f => names[f].length);
  check('no two things to press are called the same and do different things', alike.length === 0, alike.length ? alike.map(f => f + ': ' + names[f].slice(0, 4).join(', ')).join('; ') : 'three pages');

  // ---- what a screen reader is told ---------------------------------------------------------------
  const srTold = {};
  for (const file of ['index.html', 'notes.html', 'specimen.html', 'net-check.html']) {
    await open(file, 2500);
    srTold[file] = await page(`(() => { const vis = e => { const c = getComputedStyle(e); return c.display !== 'none' && c.visibility !== 'hidden' && !e.closest('[hidden], .hunch-keep, .keep'); };
      const lv = [...document.querySelectorAll('h1, h2, h3, h4')].filter(vis).map(h => +h.tagName[1]); let skips = 0; for (let i = 1; i < lv.length; i++) { if (lv[i] > lv[i - 1] + 1) { skips++; } }
      const pads = [...document.querySelectorAll('[contenteditable=true]')].filter(vis);
      const pics = [...document.querySelectorAll('[role=img]')].filter(vis);
      return { lang: document.documentElement.lang, title: document.title, h1: lv.filter(n => n === 1).length, skips, main: document.querySelectorAll('main, [role=main]').length,
        unnamedPads: pads.filter(e => e.getAttribute('role') !== 'textbox' || !e.getAttribute('aria-label')).length, pads: pads.length,
        unnamedPics: pics.filter(e => !e.getAttribute('aria-label')).length,
        hiddenFocus: [...document.querySelectorAll('[aria-hidden=true] a[href], [aria-hidden=true] button, [aria-hidden=true] [tabindex]')].filter(e => vis(e) && e.tabIndex >= 0).length }; })()`);
  }
  const untold = Object.keys(srTold).filter(f => { const t = srTold[f]; return t.lang !== 'en' || !t.title || t.h1 !== 1 || t.skips || t.main !== 1 || t.unnamedPads || t.unnamedPics || t.hiddenFocus; });
  check('every page has a language, a title, one main part, one first heading and no heading skipped; every pad and drawing has a name', untold.length === 0,
    untold.length ? untold.map(f => f + ' ' + JSON.stringify(srTold[f])).join('; ') : 'four pages, ' + Object.keys(srTold).reduce((a, f) => a + srTold[f].pads, 0) + ' pads');
  // a writing helper of the reader's own (Grammarly) draws a badge and underlines over the pad, across the font's replies
  // and marks: every pad of the site asks it to stay out, by the three names its versions have looked for
  const open2 = [];
  for (const file of ['index.html', 'notes.html', 'guide.html', 'specimen.html']) {
    await open(file, 1500);
    open2.push([file, ...await page(`(() => { const pads = [...document.querySelectorAll('[contenteditable=true]')];
      return [pads.length, pads.filter(e => ['data-gramm', 'data-gramm_editor', 'data-enable-grammarly'].some(a => e.getAttribute(a) !== 'false')).length]; })()`)]);
  }
  check('every pad of the site asks a writing helper not to draw over it', open2.every(([, n, not]) => n > 0 && not === 0),
    open2.map(([f, n, not]) => f + ' ' + (n - not) + ' of ' + n).join(', '));
  // the website's samples: what the font adds is drawn, so it is also said, in text nobody sees
  await open('index.html', 3000);
  const cards = await page(`[...document.querySelectorAll('.does .show')].map(e => [e.textContent, (e.nextSibling && e.nextSibling.className === 'vh') ? e.nextSibling.textContent.trim() : ''])`);
  const mute = cards.filter(c => !c[1]);
  check('each sample on the website says what the font adds to it', cards.length >= 8 && mute.length === 0 && cards[0][0] === 'thank y' && /^\(Hunch adds: ou for(; read as joy)?\)$/.test(cards[0][1]),     // (since 5.53 the network hears thanks as glad)
    mute.length ? 'nothing said after: ' + mute.map(c => c[0]).join(', ') : cards.length + ' samples; "' + cards[0][0] + '" ' + cards[0][1]);
  // The strip under the line that types itself: the font file to scale, with the parts lit that the line used.
  // Each patch must be as wide as its share of the file, and what is lit must be what the font did to the line:
  // a reply lights "what it says", a tone lights the network and the tones.  The line is stopped and stepped
  // with its own Pause button (stopped, it stands whole), so all eight lines are seen.
  const strip = await page(`(async () => { const f = document.getElementById('file'), hold = document.getElementById('hold'), live = document.getElementById('live');
    if (!f || !hold || !live) { return null; }
    const wait = ms => new Promise(r => setTimeout(r, ms)), bar = [...f.querySelectorAll('.bar i')], all = bar.reduce((n, i) => n + Number(i.style.flexGrow), 0);
    const wide = bar.reduce((n, i) => n + i.getBoundingClientRect().width, 0);
    const off = Math.max(...bar.map(i => Math.abs(i.getBoundingClientRect().width / wide - Number(i.style.flexGrow) / all)));
    const key = [...f.querySelectorAll('.key li')].map(li => [li.dataset.part, parseInt(li.querySelector('b').textContent, 10), li.querySelector('a').getAttribute('href')]);
    const seen = [];
    if (hold.getAttribute('aria-pressed') !== 'true') { hold.click(); }
    for (let n = 0; n < 8; n++) {
      await wait(120);
      const text = live.textContent, tones = Hunch.net.fromFont(Hunch.net.sums(text)) || Hunch.net.tones(Hunch.net.sums(text));
      seen.push([text, f.getAttribute('data-live'), !!Hunch.of(live).reply().trim(), Math.max(...tones) >= 0.3]);
      if (n === 7) { await wait(700); }
      else { hold.click(); hold.click(); }
    }
    const lit = Object.fromEntries(bar.map(i => [i.dataset.part, Number(getComputedStyle(i).opacity)]));
    hold.click();
    return { off, key, seen, lit, targets: key.every(k => document.querySelector(k[2])) };
  })()`);
  const stripWrong = strip ? strip.seen.filter(([, live, says, tone]) => live !== 'letters' + (says ? ' says' : '') + (tone ? ' reads tones' : '')) : [];
  const stripLast = strip ? strip.seen[7][1].split(' ') : [];
  check('the strip under the first line is the font file to scale, and lights the parts each line used',
    !!strip && strip.off < 0.01 && strip.key.length === 4 && strip.targets && Math.abs(strip.key.reduce((n, k) => n + k[1], 0) - 99.5) <= 1.5 &&
    new Set(strip.seen.map(x => x[0])).size === 8 && stripWrong.length === 0 &&
    strip.seen.some(x => x[2] && !x[3]) && strip.seen.some(x => x[3]) &&
    Object.entries(strip.lit).every(([part, o]) => part === 'rest' ? o < 0.5 : (stripLast.includes(part) ? o === 1 : o < 0.5)),
    !strip ? 'no strip' : 'widths off by at most ' + (100 * strip.off).toFixed(2) + '% of the bar; ' + strip.key.map(k => k[0] + ' ' + k[1] + '%').join(', ') + '; ' +
      (stripWrong.length ? 'wrongly lit: ' + stripWrong.map(x => '"' + x[0] + '" ' + x[1]).join('; ') : strip.seen.filter(x => x[2]).length + ' lines lit a reply, ' + strip.seen.filter(x => x[3]).length + ' a tone'));
  // the two blocks to copy: each button copies the block named on it
  const copies = await page(`[...document.querySelectorAll('button[data-copies]')].map(b => [b.getAttribute('data-copies'), (document.getElementById(b.getAttribute('data-copies')) || {}).textContent || ''])`);
  check('the page offers its snippet and the lines that fetch the source, each with a button that copies it',
    copies.length === 2 && /data-hunch/.test(copies[0][1]) && /^git clone https:\/\/github\.com\/mattschwen\/hunch\.git\ncd hunch\nmake setup && make play$/.test(copies[1][1]),
    copies.map(c => c[0] + ': ' + c[1].split('\n').length + ' lines').join(', '));
  // (4.5 to 1, or 3 to 1 for type of 24 px and up: WCAG AA.  Labels hung outside a bar are judged
  // against the page, not the bar they belong to.)
  const CONTRAST = `(() => { const cv = document.createElement('canvas'); cv.width = cv.height = 1; const cx = cv.getContext('2d', { willReadFrequently: true });
    const rgba = c => { cx.clearRect(0, 0, 1, 1); cx.fillStyle = '#000'; cx.fillStyle = c; cx.fillRect(0, 0, 1, 1); const d = cx.getImageData(0, 0, 1, 1).data; return [d[0], d[1], d[2], d[3] / 255]; };
    const over = (t, u) => [t[0] * t[3] + u[0] * (1 - t[3]), t[1] * t[3] + u[1] * (1 - t[3]), t[2] * t[3] + u[2] * (1 - t[3]), 1];
    const lum = c => { const f = v => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }; return 0.2126 * f(c[0]) + 0.7152 * f(c[1]) + 0.0722 * f(c[2]); };
    const ratio = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); };
    const page = (() => { const b = rgba(getComputedStyle(document.body).backgroundColor), r = rgba(getComputedStyle(document.documentElement).backgroundColor); const base = r[3] > 0 ? r : [255, 255, 255, 1]; return b[3] > 0 ? over(b, base) : base; })();
    const backOf = e => { const st = []; for (let a = e; a && a !== document.body; a = a.parentElement) { if (a !== e && a.matches('.bars i, .tent i')) { continue; } const c = rgba(getComputedStyle(a).backgroundColor); if (c[3] > 0) { st.push(c); if (c[3] >= 0.999) { break; } } }
      let base = (st.length && st[st.length - 1][3] >= 0.999) ? st.pop() : page; for (let i = st.length - 1; i >= 0; i--) { base = over(st[i], base); } return base; };
    const low = [], seen = {}; const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); let n, count = 0;
    while ((n = w.nextNode())) { const t = n.nodeValue.trim(), e = n.parentElement; if (!t || !e || e.closest('script, style, .hunch-keep, .keep, .vh, [hidden], .passes, .separations')) { continue; }     // (the print's ink passes and the separations are pictures, not text to read)
      const cs = getComputedStyle(e); if (cs.visibility === 'hidden' || cs.display === 'none' || parseFloat(cs.opacity) === 0) { continue; }
      const b = e.getBoundingClientRect(); if (!b.width || !b.height) { continue; } count++;
      const bg = backOf(e), fg = over(rgba(cs.color), bg), r = ratio(fg, bg), px = parseFloat(cs.fontSize), need = (px >= 24 || (parseInt(cs.fontWeight, 10) >= 700 && px >= 18.66)) ? 3 : 4.5;
      if (r < need) { const k = cs.color + bg.map(Math.round).join(); if (!seen[k]) { seen[k] = 1; low.push(r.toFixed(2) + ' "' + t.slice(0, 20) + '"'); } } }
    return { count, low, paper: lum(page) }; })()`;
  const dim = {};
  // (since 5.71 every page starts in plum whatever the system asks for; the light look is a reader's pick of white)
  for (const scheme of ['light', 'dark']) {
    await page(`(() => { try { ${scheme === 'light' ? "localStorage.setItem('hunch-colours', 'white')" : "localStorage.removeItem('hunch-colours')"}; } catch (e) {} return true; })()`);
    for (const file of ['index.html', 'notes.html', 'specimen.html', 'net-check.html']) {
      await open(file, 2500);
      dim[scheme + ' ' + file] = await page(CONTRAST);
    }
  }
  await page(`(() => { try { localStorage.removeItem('hunch-colours'); } catch (e) {} return true; })()`);
  const faint = Object.keys(dim).filter(k => dim[k].low.length), read = Object.keys(dim).reduce((a, k) => a + dim[k].count, 0);
  // (and the two schemes were really two: a light page behind the text in one, a dark one in the other)
  const twoSchemes = Object.keys(dim).every(k => /^light/.test(k) ? dim[k].paper > 0.5 : dim[k].paper < 0.1);
  check('all text stands out from what is behind it, light and dark', faint.length === 0 && read > 800 && twoSchemes && thrown.length === 0,
    faint.length ? faint.map(k => k + ': ' + dim[k].low.slice(0, 3).join(', ')).join('; ') : !twoSchemes ? 'the dark look was not dark, or the light not light' : read + ' pieces of text read, on four pages in two looks');

  // ---- a reader's own colours forced on the page (high contrast) ---------------------------------
  // A filled shape takes the page's colour there and is gone, unless it is drawn in one of the system's own.
  await send('Emulation.setEmulatedMedia', { features: [{ name: 'forced-colors', value: 'active' }] });
  await open('specimen.html', 2800);
  const hc = await page(`(() => { const bg = e => getComputedStyle(e).backgroundColor, paper = bg(document.body);
    const sw = [...document.querySelectorAll('.switch')].map(l => ({ on: l.querySelector('input').checked, track: bg(l.querySelector('span')), knob: getComputedStyle(l.querySelector('span'), '::after').backgroundColor }));
    const on = sw.find(x => x.on), off = sw.find(x => !x.on);
    return { forced: matchMedia('(forced-colors: active)').matches, on, off, paper, bars: [...document.querySelectorAll('.bars i:not(.gap), .tent i')].filter(e => bg(e) === paper).length, fills: [...document.querySelectorAll('.meter i')].filter(e => getComputedStyle(e, '::after').backgroundColor === paper).length }; })()`);
  await open('notes.html', 2500);
  const hcNotes = await page(`[...document.querySelectorAll('.eq i')].filter(e => getComputedStyle(e).backgroundColor === getComputedStyle(document.body).backgroundColor).length`);
  await send('Emulation.setEmulatedMedia', { features: [] });
  check('with colours forced, a switch still shows whether it is on, and no bar or meter is blank', hc.forced && !!hc.on && !!hc.off && hc.on.track !== hc.off.track && hc.on.knob !== hc.on.track && hc.off.knob !== hc.paper && hc.bars === 0 && hc.fills === 0 && hcNotes === 0,
    !hc.forced ? 'colours were not forced' : 'on: ' + (hc.on ? hc.on.track + ' with ' + hc.on.knob : 'none') + '; off: ' + (hc.off ? hc.off.track + ' with ' + hc.off.knob : 'none') + '; blank bars ' + (hc.bars + hc.fills + hcNotes));

  // ---- on paper ---------------------------------------------------------------------------------------
  const paper = {};
  for (const file of ['index.html', 'notes.html', 'specimen.html']) {
    await send('Emulation.setEmulatedMedia', { media: 'screen' });
    await open(file, 3000);
    if (file === 'notes.html') { await page(`(() => { const ed = document.getElementById('ed'); let h = ''; for (let i = 0; i < 70; i++) { h += '<div>line ' + i + ' of a long note, I am so happy</div>'; } ed.innerHTML = h; ed.dispatchEvent(new Event('input', { bubbles: true })); })()`); await sleep(1500); }
    const MID = `[...document.querySelectorAll('[style*="--hunch-u"], [style*="--uc"], [style*="--us"]')].filter(e => !e.closest('.hunch-keep, .keep') && (getComputedStyle(e).fontVariationSettings.match(/"TIM[CS]" [-\\d.]+|"JITR" [-\\d.]+/g) || []).some(x => !/ 0$/.test(x))).length`;
    const onScreen = await page(MID);
    await send('Emulation.setEmulatedMedia', { media: 'print' });
    await sleep(600);
    paper[file] = await page(`(() => { const shown = e => { const c = getComputedStyle(e); return c.display !== 'none' && c.visibility !== 'hidden' && e.getBoundingClientRect().width > 4; }; const ed = document.getElementById('ed');
      return { mid: ${MID}, floating: [...document.querySelectorAll('body *')].filter(e => shown(e) && getComputedStyle(e).position === 'fixed' && !e.closest('.hunch-keep, .keep')).length,
        ink: getComputedStyle(document.documentElement).getPropertyValue('--paper').trim() + ' ' + getComputedStyle(document.documentElement).getPropertyValue('--ink').trim(), note: ed ? ed.scrollHeight : 0, sheet: document.documentElement.scrollHeight, buttons: ed ? [...document.querySelectorAll('button')].filter(shown).length : 0 }; })()`);
    paper[file].onScreen = onScreen;
  }
  await send('Emulation.setEmulatedMedia', { media: '' });
  await page(`(() => { try { localStorage.clear(); } catch (e) {} })()`);
  const caught = Object.keys(paper).filter(f => paper[f].mid || paper[f].floating), movedOnScreen = Object.keys(paper).reduce((a, f) => a + paper[f].onScreen, 0);
  check('printed, every line stands still and nothing floats over the sheet', caught.length === 0 && movedOnScreen > 3 && thrown.length === 0,
    caught.length ? caught.map(f => f + ': ' + paper[f].mid + ' lines mid-step, ' + paper[f].floating + ' floating').join('; ') : movedOnScreen + ' lines mid-step on screen, none on paper');
  const pale = Object.keys(paper).filter(f => paper[f].ink !== '#ffffff #0e1430');
  check('printed, a page is dark ink on white paper whatever its colours on the screen', pale.length === 0 && Object.keys(paper).length === 3,
    pale.length ? pale.map(f => f + ': ' + paper[f].ink).join('; ') : 'three pages that start in plum');
  check('the notes page prints the whole note and nothing to press', paper['notes.html'].note > 1500 && paper['notes.html'].sheet >= paper['notes.html'].note && paper['notes.html'].buttons === 0,
    'a note ' + paper['notes.html'].note + ' px high on a sheet of ' + paper['notes.html'].sheet + ' px, ' + paper['notes.html'].buttons + ' buttons');

  // ---- colours to try, and a page that follows the writing ---------------------------------------
  // (with the system asking for a light page: the pages start in plum all the same)
  await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: 'light' }] });
  await send('Emulation.setDeviceMetricsOverride', { width: 1200, height: 900, deviceScaleFactor: 1, mobile: false });
  await open('index.html', 1500);
  await page(`(() => { try { localStorage.removeItem('hunch-colours'); } catch (e) {} return true; })()`);
  await open('index.html', 3000);
  // plum to begin with; eleven variations, each a button with a name; the one chosen is kept, and the other pages take it
  const look = await page(`(() => { const r = document.documentElement, sw = [...document.querySelectorAll('#colours .sw')];
    const paper = () => getComputedStyle(r).getPropertyValue('--paper').trim();
    const first = { paper: paper(), pressed: sw.filter(b => b.getAttribute('aria-pressed') === 'true').map(b => b.getAttribute('data-colours')).join(), named: sw.every(b => b.getAttribute('aria-label')) };
    const got = sw.map(b => { b.click(); return [b.getAttribute('data-colours'), paper() === b.style.getPropertyValue('--p').trim() && b.getAttribute('aria-pressed') === 'true' && sw.filter(x => x.getAttribute('aria-pressed') === 'true').length === 1]; });
    sw.find(b => b.getAttribute('data-colours') === 'cream').click();
    return { first, got, kept: localStorage.getItem('hunch-colours') }; })()`);
  const taken = {};
  for (const file of ['specimen.html', 'notes.html', 'net-check.html']) {
    await open(file, 1500);
    taken[file] = await page(`document.documentElement.getAttribute('data-colours') + ' ' + getComputedStyle(document.documentElement).getPropertyValue('--paper').trim()`);
  }
  const wrongLook = look.got.filter(g => !g[1]).map(g => g[0]), wrongTaken = Object.keys(taken).filter(k => taken[k] !== 'cream #fbf7ef');
  check('the page starts in plum, and a reader can pick any of eleven colour variations, which the other pages take too',
    look.first.paper === '#170d1e' && look.first.pressed === 'plum' && look.first.named && look.got.length === 11 && !wrongLook.length && look.kept === 'cream' && !wrongTaken.length && thrown.length === 0,
    look.first.paper !== '#170d1e' ? 'the paper is ' + look.first.paper : wrongLook.length ? 'not taken on the page: ' + wrongLook.join(', ') : wrongTaken.length ? 'not taken by ' + wrongTaken.join(', ')
      : look.got.length + ' variations; "cream" kept and taken by the three other pages');
  // Every variation, at rest and in each of the seven tones a page can take from the writing.  On the
  // website the paper is set as it is under the middle of the glow (the wash and the glow laid over
  // it): the most the tone ever tints it (WASH and GLOW in tools/colours.py, which checks the same by
  // arithmetic).  The layers themselves are hidden for that, so that they are not counted twice.
  const colPy = await readFile(join(ROOT, '..', 'tools', 'colours.py'), 'utf8');
  const tint = Math.round(100 * (parseFloat(/^WASH = ([\d.]+)/m.exec(colPy)[1]) + parseFloat(/^GLOW = ([\d.]+)/m.exec(colPy)[1])));
  const variations = look.got.map(g => g[0]), tones5 = ['', 'joy', 'calm', 'anger', 'sad', 'fear', 'urgent', 'sarcasm'], dull = [];
  let readAll = 0, looked = 0;
  // (The website, the notes and the specimen follow the writing; the check page does not.)
  for (const [file, attr] of [['index.html', 'data-tone'], ['notes.html', 'data-tone'], ['specimen.html', 'data-tone'], ['net-check.html', '']]) {
    await open(file, 2500);
    if (file === 'index.html') { await page(`document.getElementById('hold').click()`); await sleep(300); }      // the line at the top waits: nothing else sets the tone
    await page(`(() => { const st = document.createElement('style'); st.textContent = ':root, body, body *, body::before, body::after { transition: none !important; }'; document.head.appendChild(st); return true; })()`);
    for (const name of variations) {
      for (const tone of (attr ? tones5 : [''])) {
        await page(`(() => { const r = document.documentElement; r.setAttribute('data-colours', ${JSON.stringify(name)});
          if (${JSON.stringify(attr)}) { if (${JSON.stringify(tone)}) { r.setAttribute(${JSON.stringify(attr)}, ${JSON.stringify(tone)}); } else { r.removeAttribute(${JSON.stringify(attr)}); } }
          if (${JSON.stringify(attr)}) { r.setAttribute('data-tone-strong', ''); r.style.setProperty('--s', ${JSON.stringify(tone)} ? 1 : 0); const a = document.querySelector('.aura'); if (a) { a.style.display = 'none'; }
            document.body.style.backgroundColor = ${JSON.stringify(tone)} ? 'color-mix(in srgb, var(--paper), var(--tone) ${tint}%)' : '';
            if (${JSON.stringify(file)} === 'notes.html') { if (${JSON.stringify(tone)}) { r.setAttribute('data-mood', ${JSON.stringify(tone)}); } else { r.removeAttribute('data-mood'); } }
            const sheet = ${JSON.stringify(file)} === 'specimen.html' && document.querySelector('.sheet');
            if (sheet) { if (${JSON.stringify(tone)}) { sheet.style.setProperty('--mark', 'color-mix(in oklab, var(--m-' + ${JSON.stringify(tone)} + '), var(--ink) 35%)'); } else { sheet.style.removeProperty('--mark'); } } }
          return true; })()`);
        const got = await page(CONTRAST);
        readAll += got.count; looked++;
        if (got.low.length) { dull.push(file.replace('.html', '') + ' in ' + name + (tone ? ', ' + tone : '') + ': ' + got.low.slice(0, 2).join(', ')); }
      }
    }
  }
  check('all text stands out in every colour variation, at rest and in every tone', dull.length === 0 && looked === 3 * 11 * 8 + 11 && readAll > 100 * looked && thrown.length === 0,      // (a page whose text was not found would read few)
    dull.length ? dull.length + ' looks with faint text: ' + dull.slice(0, 4).join('; ') : readAll + ' pieces of text read in ' + looked + ' looks; the paper tinted as far as ' + tint + '% on the website');

  // the whole page takes the tone of the line being written, and nothing on it changes size
  await page(`(() => { try { localStorage.removeItem('hunch-colours'); } catch (e) {} return true; })()`);
  await open('index.html', 3000);
  const pageNow = () => page(`(() => { const r = document.documentElement, cs = getComputedStyle(r), go = document.querySelector('.btn.go'), h1 = document.querySelector('h1'), big = document.querySelector('.big');
    const most = sel => Math.max(...[...document.querySelectorAll(sel)].map(e => parseFloat(getComputedStyle(e).opacity)));
    return { tone: r.getAttribute('data-tone') || '', ground: most('.aura .wash'), accent: getComputedStyle(go).backgroundColor, round: getComputedStyle(go).borderTopLeftRadius,
      h1: getComputedStyle(h1).fontVariationSettings, sizes: [h1.offsetHeight, big.offsetHeight, go.offsetWidth, go.offsetHeight].join(), says: document.getElementById('tone-name').textContent,
      line: getComputedStyle(document.body, '::after').scale, glow: most('.aura .glow') }; })()`);
  const write = async text => { await page(`(() => { const p = document.getElementById('pad'); p.innerHTML = '<div><br></div>'; return true; })()`); await caret('#pad > div'); await type(text, 15); await sleep(1500); };
  await write('the table is made of wood');
  const plain0 = await pageNow();
  await write('I am so happy to see you');
  const glad = await pageNow();
  await write('oh great, another meeting');
  const wry = await pageNow();
  await write('the table is made of wood');
  const plain1 = await pageNow();
  await page(`document.getElementById('tone').click()`);
  await write('I am so happy to see you');
  const off = await pageNow();
  const follows = glad.tone === 'joy' && glad.says === 'joy' && glad.ground > 0 && plain0.ground === 0 && glad.accent !== plain0.accent && glad.round !== plain0.round && /"NNON" 1|"NJOY" 0\.[1-9]/.test(glad.h1) && !/"NNON" 1/.test(plain0.h1) && wry.tone === 'sarcasm' && wry.says === 'sarcasm' && wry.h1 !== glad.h1 &&
    glad.glow > 0 && plain0.glow === 0 && glad.line !== plain0.line;
  check('the whole page takes the tone of the line being written (sarcasm too): paper, glow, accent, corners, and the letters of its large lines',
    follows && plain0.tone === '' && plain1.tone === '' && plain1.ground === plain0.ground && glad.sizes === plain0.sizes && off.tone === '' && off.says === 'off' && off.ground === plain0.ground && thrown.length === 0,
    !follows ? 'a happy line left the page as it was: ' + JSON.stringify(glad) : glad.sizes !== plain0.sizes ? 'something changed size: ' + plain0.sizes + ' to ' + glad.sizes
      : (plain1.tone || off.tone) ? 'the tone stayed: ' + plain1.tone + off.tone : 'a happy line: wash ' + glad.ground + ', glow ' + glad.glow + ', button ' + plain0.accent + ' to ' + glad.accent + ', corners ' + plain0.round + ' to ' + glad.round + ', large lines drawn by the line\'s network; a sarcastic line: ' + wry.tone + '; a plain line: as before; switched off: as before');
  // Hunch Notes and the specimen follow the writing as fully: wash, glow, and their name in the mood of the line
  const othersFollow = {};
  for (const [file, ed, line, name] of [['notes.html', '#ed', '#ed > div', 'h1'], ['specimen.html', '#pad', '#pad .ln', '.wordmark']]) {
    await open(file, 3000);
    await page(`(() => { const l = document.querySelector(${JSON.stringify(line)}); l.textContent = ''; return true; })()`);
    await caret(line);
    await type('I am so happy to see you', 15);
    await sleep(1800);
    othersFollow[file] = await page(`(() => { const r = document.documentElement, most = sel => Math.max(0, ...[...document.querySelectorAll(sel)].map(e => parseFloat(getComputedStyle(e).opacity)));
      return { tone: r.getAttribute('data-tone') || '', wash: most('.aura .wash'), glow: most('.aura .glow'), name: getComputedStyle(document.querySelector(${JSON.stringify(name)})).fontFeatureSettings.replace(/"/g, '') }; })()`);
  }
  const lagging = Object.keys(othersFollow).filter(k => { const o = othersFollow[k]; return !(o.tone === 'joy' && o.wash > 0 && o.glow > 0 && /ss1\d|ss20/.test(o.name)); });
  check('Hunch Notes and the specimen take the tone of the line too, their names in its mood', lagging.length === 0 && thrown.length === 0,
    lagging.length ? lagging.map(k => k + ': ' + JSON.stringify(othersFollow[k])).join('; ') : Object.keys(othersFollow).map(k => k.replace('.html', '') + ' ' + othersFollow[k].tone + ', wash ' + othersFollow[k].wash + ', name ' + othersFollow[k].name).join('; '));
  // and before anyone writes, of the line that types itself at the top (its fourth line is a happy one)
  await open('index.html', 1000);
  let demo = '';
  for (let i = 0; i < 60 && !demo; i++) { await sleep(600); demo = await page(`document.documentElement.getAttribute('data-tone') || ''`); }
  check('until someone writes, the page follows the line that types itself', demo !== '' && thrown.length === 0, demo ? 'it took the tone "' + demo + '"' : 'no tone in 36 seconds');

  // ---- like water ---------------------------------------------------------------------------------
  // A new tone is not put on the whole paper at once.  It lands as a drop where the writing is and
  // spreads from there (src/follow.js); the parts of the page wait for its edge; and when it has
  // passed, nothing of it is left on the page but the tone.  Stopped, or with less motion asked
  // for, no drop is laid and nothing waits.  (What the page shows at the moment it takes a tone is
  // put by in window.__landed.)
  await open('index.html', 2500);
  const dropLanding = () => page(`(() => { window.__landed = null; const r = document.documentElement; const o = new MutationObserver(() => { const t = r.getAttribute('data-tone'); if (!t) { return; } o.disconnect();
    const d = document.querySelector('.aura .wash.drop.spread'), p = document.getElementById('pad').getBoundingClientRect();
    window.__landed = { tone: t, drop: d ? d.getAttribute('data-m') : '', x: d ? Math.round(parseFloat(d.style.getPropertyValue('--x'))) : -1, y: d ? Math.round(parseFloat(d.style.getPropertyValue('--y'))) : -1,
      pad: [p.left, p.top, p.right, p.bottom].map(Math.round), waits: document.querySelectorAll('[style*="--wd"]').length }; });
    o.observe(r, { attributes: true, attributeFilter: ['data-tone'] }); return true; })()`);
  const dropLands = async () => { await write('the table is made of wood'); await dropLanding(); await write('I am so happy to see you'); return page('window.__landed'); };
  const dropLanded = await dropLands();
  await sleep(1200);
  const dropPassed = await page(`(() => { const a = document.querySelector('.aura'); return { drops: a.querySelectorAll('.drop').length, waits: document.querySelectorAll('[style*="--wd"]').length, styled: a.querySelectorAll('[style]').length,
    layers: a.querySelectorAll('.wash').length + '+' + a.querySelectorAll('.glow').length, wash: Math.max(...[...a.querySelectorAll('.wash')].map(e => parseFloat(getComputedStyle(e).opacity))) }; })()`);
  const dropInPad = dropLanded && dropLanded.x >= dropLanded.pad[0] - 2 && dropLanded.x <= dropLanded.pad[2] + 2 && dropLanded.y >= dropLanded.pad[1] && dropLanded.y <= dropLanded.pad[3];
  check('a new tone lands as a drop where the writing is and spreads from there; the page waits for its edge, and nothing is left of it after',
    !!dropLanded && dropLanded.drop === dropLanded.tone && dropInPad && dropLanded.waits > 0 && dropPassed.drops === 0 && dropPassed.waits === 0 && dropPassed.styled === 0 && dropPassed.wash > 0 && dropPassed.layers === '7+7' && thrown.length === 0,
    thrown.length ? 'the page threw: ' + thrown[0] : !dropLanded ? 'the page took no tone' : 'a drop of ' + (dropLanded.drop || 'nothing') + ' at ' + dropLanded.x + ', ' + dropLanded.y + ' (the pad: ' + dropLanded.pad.join(', ') + '), ' + dropLanded.waits + ' parts waiting; after: ' + JSON.stringify(dropPassed));
  await page(`document.getElementById('still-all').click()`);
  const dropStopped = await dropLands();
  await page(`document.getElementById('still-all').click()`);
  await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-reduced-motion', value: 'reduce' }] });
  const dropLess = await dropLands();
  await send('Emulation.setEmulatedMedia', { features: [] });
  check('stopped, or with less motion asked for, the tone comes at once: no drop is laid and nothing waits',
    !!dropStopped && !!dropStopped.tone && !dropStopped.drop && dropStopped.waits === 0 && !!dropLess && !!dropLess.tone && !dropLess.drop && dropLess.waits === 0 && thrown.length === 0,
    'stopped: ' + JSON.stringify(dropStopped) + '; less motion: ' + JSON.stringify(dropLess));
  // A tone the page has is kept until another leads by more than a hair, and until it has fallen a
  // little under where it came in: a page that changed at each of those would flicker, not flow.
  const toneHolds = await page(`(() => { const f = window.HunchFollow, t = (j, s, k, u) => { const a = [0, 0, 0, 0, 0, 0, 0]; a[j] = s; if (k !== undefined) { a[k] = u; } return a; };
    f.set(null); return [f.set(t(0, 0.5)), f.set(t(0, 0.5, 3, 0.54)), f.set(t(0, 0.5, 3, 0.6)), f.set(t(3, 0.28)), f.set(t(3, 0.2)), f.set(t(0, 0.28))].join(); })()`);
  check('a tone the page has is not dropped for one a hair stronger, nor at the very edge of where it came in', toneHolds === 'joy,joy,sad,sad,,',
    'joy at 0.5; sadness at 0.54 beside it; at 0.6; alone at 0.28; at 0.2; joy at 0.28: "' + toneHolds + '"');
  // The curves: a colour arrives on one that is off at once (never "ease", which starts slowly at
  // every key), a corner on the drop's, and the seven inks are mixed in OKLab on the way.
  const flowCurves = await page(`(() => { const a = document.querySelector('main a:not(.btn)'), pre = document.querySelector('pre'), cs = getComputedStyle(a);
    return { ink: cs.transitionTimingFunction, time: cs.transitionDuration, corner: getComputedStyle(pre).transitionTimingFunction.slice(0, 7), mixed: getComputedStyle(document.documentElement).getPropertyValue('--w-joy').trim().slice(0, 19) }; })()`);
  check('colours arrive on the flowing curve, corners on the drop\'s, and the inks mix in OKLab',
    flowCurves.ink.split('), ').every(c => c.replace(/\)$/, '') === 'cubic-bezier(0.16, 1, 0.3, 1') && flowCurves.time.split(', ')[0] === '1.1s' && flowCurves.corner === 'linear(' && flowCurves.mixed === 'color-mix(in oklab,', JSON.stringify(flowCurves));
  // From one tone straight to another a colour goes by way of the hues between, and not through
  // grey (src/follow.css).  From sad to joy the button, a link and the line across the top are read
  // at every frame.  In a straight line through OKLab each keeps a tenth to a fifth of the colour it
  // has at the duller end; pulled towards the hue between, four tenths or more.  It ends on the tone
  // all the same; and a turn cut short by the next (back to sad, and 120 ms in on to calm) does not
  // jump: no step in a frame much larger than in a whole turn.
  const WATCH = `const sleep = ms => new Promise(r => setTimeout(r, ms));
    const lin = c => c <= 0.04045 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4);
    const lab = (r, g, b) => { const l = Math.cbrt(0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b), m = Math.cbrt(0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b), s = Math.cbrt(0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b);
      return [0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s, 1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s, 0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s]; };
    const read = text => { const n = (text.match(/-?\\d*\\.?\\d+(e-?\\d+)?%?/g) || []).map(x => /%$/.test(x) ? parseFloat(x) / 100 : parseFloat(x));
      return /^oklab/.test(text) ? [n[0], n[1], n[2]] : /^color\\(srgb/.test(text) ? lab(lin(n[0]), lin(n[1]), lin(n[2])) : lab(lin(n[0] / 255), lin(n[1] / 255), lin(n[2] / 255)); };
    const chroma = x => Math.hypot(x[1], x[2]), far = (x, y) => Math.hypot(x[0] - y[0], x[1] - y[1], x[2] - y[2]);
    const now = () => { const o = {}; for (const k in things) { o[k] = read(things[k]()); } return o; };
    const watch = async (ms, at, then) => { const rows = {}, t0 = performance.now(); let done = !then; for (const k in things) { rows[k] = []; }
      while (performance.now() - t0 < ms) { await new Promise(requestAnimationFrame); if (!done && performance.now() - t0 > at) { done = true; then(); } const o = now(); for (const k in o) { rows[k].push(o[k]); } }
      return rows; };
    const kept = (row, a, b) => +(Math.min(...row.map(chroma)) / Math.min(chroma(a), chroma(b))).toFixed(2), step = row => Math.max(0, ...row.slice(1).map((x, i) => far(x, row[i])));`;
  const turns = await page(`(async () => { ${WATCH}
    const f = window.HunchFollow, t = j => { const a = [0, 0, 0, 0, 0, 0, 0]; a[j] = 0.9; return a; }, root = document.documentElement;
    const things = { button: () => getComputedStyle(document.querySelector('.btn.go')).backgroundColor, link: () => getComputedStyle(document.querySelector('.lede b')).color, line: () => getComputedStyle(document.body, '::after').backgroundColor };
    f.set(null); await sleep(1500);
    f.set(t(3)); await sleep(3200);
    const sad = now(), n0 = +getComputedStyle(root).getPropertyValue('--turns');
    f.set(t(0)); const one = await watch(3200);
    const joy = now(), n1 = +getComputedStyle(root).getPropertyValue('--turns');
    f.set(t(3)); const two = await watch(3200, 120, () => f.set(t(1)));
    const calm = now(), out = { can: root.classList.contains('turns'), counted: n1 - n0, was: root.style.getPropertyValue('--tone-was'), kept: {}, arrived: {}, jump: {} };
    f.set(t(0)); await sleep(200); f.set(null); await sleep(200); f.set(t(2));
    out.none = +getComputedStyle(root).getPropertyValue('--turns') - n1 - 3;        // (three more turns by then: to sad, to calm, to joy.)  Then none, then anger: to none and from none is no turn
    f.set(null);
    for (const k in things) { out.kept[k] = kept(one[k], sad[k], joy[k]); out.arrived[k] = +far(one[k][one[k].length - 1], joy[k]).toFixed(4) + +far(two[k][two[k].length - 1], calm[k]).toFixed(4); out.jump[k] = +(step(two[k]) / step(one[k])).toFixed(2); }
    return out; })()`);
  check('from one tone straight to another a colour goes by way of the hues between, and not through grey',
    turns.can && turns.counted === 1 && turns.none === 0 && /--w-sad/.test(turns.was) && Object.values(turns.kept).every(k => k >= 0.4) && Object.values(turns.arrived).every(d => d < 0.004) && turns.jump.line < 3 && thrown.length === 0,
    thrown.length ? 'the page threw: ' + thrown[0] : !turns.can ? 'this browser was not found able to (no :root.turns)' : 'from sad to joy, of the colour at the duller end: the button keeps ' + turns.kept.button + ', the words in the accent ' + turns.kept.link + ', the line across the top ' + turns.kept.line +
      ' (a straight line: 0.1 to 0.2); ' + turns.counted + ' turn counted, ' + turns.none + ' to or from no tone; cut short by another turn, the largest step in a frame is ' + turns.jump.line + ' times that of a whole turn');
  // Hunch Notes and the guide (the tone glides on the body) and the specimen (the accent, on the
  // sheet) turn the same way: something set in the tone, put on each page for the moment, is read.
  const turnsToo = {};
  for (const [file, where, colour] of [['notes.html', 'body > :not(.aura):not(script):not(style)', 'var(--tone)'], ['guide.html', 'body > :not(.aura):not(script):not(style)', 'var(--tone-text)'], ['specimen.html', '#sheet > main', 'var(--mark)']]) {
    await open(file, 3000);
    await page(`(() => { const i = document.createElement('i'); i.id = 'turn-probe'; i.style.color = ${JSON.stringify(colour)}; document.querySelector(${JSON.stringify(where)}).appendChild(i); return true; })()`);
    if (file === 'specimen.html') {             // its accent follows the line being written: a sad line, then a happy one in its place
      await page(`(() => { const l = document.querySelector('#pad .ln'); l.textContent = ''; return true; })()`);
      await caret('#pad .ln');
      await type('I miss you so much it hurts', 15);
      await sleep(2500);
    }
    turnsToo[file] = await page(`(async () => { ${WATCH}
      const root = document.documentElement, f = window.HunchFollow, things = { probe: () => getComputedStyle(document.getElementById('turn-probe')).color };
      const mood = async m => { root.setAttribute('data-mood', m); f.turn('mood', m); f.set(f.of(m, 1)); };
      const line = text => { const l = document.querySelector('#pad .ln'), r = document.createRange(), s = getSelection(); r.selectNodeContents(l); s.removeAllRanges(); s.addRange(r); document.execCommand('insertText', false, text); };
      const spec = ${JSON.stringify(file === 'specimen.html')};
      if (!spec) { await mood('sad'); await sleep(2600); }
      const sad = now();
      if (spec) { line('I am so happy to see you'); } else { await mood('joy'); }
      const one = await watch(2600), joy = now();
      return { can: root.classList.contains('turns'), kept: kept(one.probe, sad.probe, joy.probe), moved: +far(sad.probe, joy.probe).toFixed(3), tone: root.getAttribute('data-tone') || '' }; })()`);
  }
  const turnsNot = Object.keys(turnsToo).filter(k => !(turnsToo[k].can && turnsToo[k].moved > 0.1 && turnsToo[k].kept >= 0.4));
  check('Hunch Notes, the guide and the specimen turn by way of the hues between too', turnsNot.length === 0 && thrown.length === 0,
    thrown.length ? 'a page threw: ' + thrown[0] : Object.keys(turnsToo).map(k => k.replace('.html', '') + ' keeps ' + turnsToo[k].kept + ' of its colour from sad to joy' + (turnsToo[k].moved > 0.1 ? '' : ' (but the colour did not change: ' + turnsToo[k].moved + ')')).join('; '));
  // From one page of the site to the next, the old page thins away as the new one comes up, and
  // the name in the head stays: each page asks for it and names one thing, and the browser does it.
  const pageFlows = {};
  for (const file of ['index.html', 'guide.html', 'specimen.html', 'notes.html', 'net-check.html', 'examples/index.html', 'examples/04-chat-box.html']) {
    await open(file, 1500);
    pageFlows[file] = await page(`(() => { let asks = 0; for (const s of document.styleSheets) { for (const r of s.cssRules) { for (const q of (r.cssRules || [])) { if (/^@view-transition/.test(q.cssText)) { asks++; } } } }
      return { asks: asks, named: [...document.querySelectorAll('body *')].filter(e => getComputedStyle(e).viewTransitionName === 'hunch-name').length }; })()`);
  }
  const revealSeen = await send('Page.addScriptToEvaluateOnNewDocument', { source: `addEventListener('pagereveal', e => { window.__flowed = e.viewTransition ? 1 : 0; });` });
  await open('index.html', 1500);
  await page(`(() => { document.querySelector('a[href="guide.html"]').click(); return true; })()`);
  await sleep(2000);
  const pageFlowed = await page(`({ at: location.pathname, flowed: window.__flowed })`);
  await send('Page.removeScriptToEvaluateOnNewDocument', { identifier: revealSeen.result.identifier });
  const pageUnasked = Object.keys(pageFlows).filter(f => pageFlows[f].asks < 1 || pageFlows[f].named !== 1);
  check('from one page of the site to the next the old page thins away as the new one comes up, and the name in the head stays',
    pageUnasked.length === 0 && /guide\.html$/.test(pageFlowed.at) && pageFlowed.flowed === 1 && thrown.length === 0,
    pageUnasked.length ? pageUnasked.map(f => f + ': ' + JSON.stringify(pageFlows[f])).join('; ') : Object.keys(pageFlows).length + ' pages ask for it and name one thing each; from the home page to ' + pageFlowed.at + ': ' + (pageFlowed.flowed === 1 ? 'the browser did it' : 'no transition (' + pageFlowed.flowed + ')'));

  // ---- a reply the font cannot draw: the script draws it -------------------------------------------
  // A question split over two rows is no question to the font, which is handed a row at a time.  The
  // script reads the line whole: it writes the reply after the line, takes it away at the next key,
  // and adds nothing to a line the font can answer itself.
  await open('index.html', 3000);
  await write('well then, tell me this: what is the capital of Peru?');
  const split = await page(`(() => { const p = document.getElementById('pad'), l = p.firstElementChild, r = document.createRange(); r.selectNodeContents(l);
    return { said: l.getAttribute('data-hunch-said'), drawn: getComputedStyle(l, '::after').content, wide: getComputedStyle(l, '::after').width, rows: new Set([...r.getClientRects()].map(q => Math.round(q.top))).size,
      reply: Hunch.of(p).reply(), high: l.offsetHeight }; })()`);
  await type(' ', 10);
  const gone = await page(`document.getElementById('pad').firstElementChild.getAttribute('data-hunch-said')`);
  await key('Backspace', 8);
  await sleep(500);
  const back = await page(`[document.getElementById('pad').firstElementChild.getAttribute('data-hunch-said'), document.getElementById('pad').firstElementChild.offsetHeight]`);
  await key('Tab', 9);
  await sleep(500);
  const took = await page(`[document.getElementById('pad').firstElementChild.textContent, document.getElementById('pad').firstElementChild.getAttribute('data-hunch-said')]`);
  await write('who are you?');
  const whole = await page(`[document.getElementById('pad').firstElementChild.getAttribute('data-hunch-said'), Hunch.of(document.getElementById('pad')).reply()]`);
  check('a question split over two rows has its reply drawn by the script, which a key takes away and Tab takes',
    split.rows === 2 && split.said === ' lima.' && /lima/.test(split.drawn) && split.wide === '0px' && split.reply === ' lima.' && gone === null && back[0] === ' lima.' && back[1] === split.high &&
      / Peru\? lima\.$/.test(took[0]) && took[1] === null && whole[0] === null && whole[1] === ' a font with a hunch.' && thrown.length === 0,
    split.rows !== 2 ? 'the line is on ' + split.rows + ' rows' : split.said !== ' lima.' ? 'nothing drawn: ' + JSON.stringify(split) : gone !== null ? 'still there after a key' : back[0] !== ' lima.' ? 'not drawn again'
      : !/ lima\.$/.test(took[0]) ? 'Tab did not take it: ' + took[0] : whole[0] !== null ? 'drawn where the font draws its own' : 'on two rows: "' + split.said + '" after the line, no room taken; gone at a key, back, taken with Tab; none added to a question on one row');
  await send('Emulation.clearDeviceMetricsOverride');
  ws.close();
} catch (e) {
  failed = true;
  console.log('FAIL could not finish: ' + e.message);
}
chrome.kill();
server.close();
await sleep(300);
await rm(profile, { recursive: true, force: true }).catch(() => {});
const bad = results.filter(ok => !ok).length + (failed ? 1 : 0);
console.log(bad + ' failed of ' + (results.length + (failed ? 1 : 0)));
process.exit(bad ? 1 : 0);
