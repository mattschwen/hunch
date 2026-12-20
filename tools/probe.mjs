// The pages, checked in any browser without driving it: Safari, Firefox, Chrome, or Safari on an
// iPhone in the Simulator.  This serves site/ and a test page (tools/probe.html) on this machine,
// opens the test page in the browser named, and waits for the page to post what it found.
//
//   node tools/probe.mjs safari          (or firefox, chrome)
//   node tools/probe.mjs ios             prints the address; open it in the Simulator's Safari
//
// The test page loads each page of the site in a frame of its own and checks it from the inside:
// replies, moods, the network, motion, the page following the writing, typing, colours.  For
// memory it asks this server to weigh the browser's web content processes before and after it
// makes 200 more instances of the font (no browser lets a page weigh its own fonts).
// Last, the window walks from page to page by the site's own links, to see the change of page
// (tools/probe-walk.js, which this server adds to each page of the site: it does nothing until
// the test page hands over, and it sends the report).  ?walk=0 on the address leaves the walk out.
// Results are printed, and written to build/probe/<browser>.json.  Exits 1 if a check failed.
import { createServer } from 'node:http';
import { readFile, writeFile, mkdir } from 'node:fs/promises';
import { execSync, spawn } from 'node:child_process';
import { dirname, extname, join, normalize } from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = dirname(fileURLToPath(import.meta.url));
const ROOT = join(HERE, '..');
const SITE = join(ROOT, 'site');
const which = process.argv[2] || 'none';
const TYPES = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.woff2': 'font/woff2', '.ttf': 'font/ttf', '.png': 'image/png', '.json': 'application/json' };
// the processes that hold a browser's pages, by the path of their program
const CONTENT = {
  safari: a => /com\.apple\.WebKit\.WebContent/.test(a) && !/CoreSimulator/.test(a),
  ios: a => /com\.apple\.WebKit\.WebContent/.test(a) && /CoreSimulator/.test(a),
  firefox: a => /Firefox\.app\/Contents\/MacOS\/plugin-container/.test(a),
  chrome: a => /Google Chrome Helper \(Renderer\)/.test(a),
};
function weigh() {
  const test = CONTENT[which];
  if (!test) { return null; }
  let mb = 0, n = 0;
  for (const line of execSync('ps -axo rss=,args=', { maxBuffer: 1 << 26 }).toString().split('\n')) {
    const m = /^\s*(\d+)\s+(.*)$/.exec(line);
    if (m && test(m[2])) { mb += parseInt(m[1], 10) / 1024; n++; }
  }
  return { mb: Math.round(mb), processes: n };
}

const marks = {};
let done = null;
const finished = new Promise(r => { done = r; });
const server = createServer(async (req, res) => {
  const url = new URL(req.url, 'http://x');
  try {
    if (url.pathname === '/mark') {
      marks[url.searchParams.get('label')] = weigh();
      res.writeHead(200, { 'content-type': 'application/json', 'cache-control': 'no-store' });
      res.end(JSON.stringify(marks));
      return;
    }
    if (url.pathname === '/report' && req.method === 'POST') {
      let body = '';
      for await (const chunk of req) { body += chunk; }
      res.writeHead(200, { 'content-type': 'text/plain' });
      res.end('thanks');
      done(JSON.parse(body));
      return;
    }
    let path = decodeURIComponent(url.pathname);
    if (path === '/') { path = '/index.html'; }
    let file;
    if (path === '/probe.html' || path === '/speed.html' || path === '/control.html' || path === '/probe-walk.js') { file = join(HERE, path.slice(1)); }
    else if (path.startsWith('/bench/')) { file = normalize(join(ROOT, 'build', path)); if (!file.startsWith(join(ROOT, 'build', 'bench'))) { throw new Error('outside'); } }
    else if (path.startsWith('/dist/')) { file = normalize(join(ROOT, path)); if (!file.startsWith(join(ROOT, 'dist'))) { throw new Error('outside'); } }
    else { file = normalize(join(SITE, path)); if (!file.startsWith(SITE)) { throw new Error('outside'); } }
    let data = await readFile(file);
    if (file.startsWith(SITE) && extname(file) === '.html') {       // the walk from page to page (see the head of this file)
      data = Buffer.from(data.toString('utf8').replace('<head>', '<head><script src="/probe-walk.js"></script>'));
    }
    res.writeHead(200, { 'content-type': TYPES[extname(file)] || 'application/octet-stream', 'cache-control': 'no-store' });
    res.end(data);
  } catch (e) {
    res.writeHead(404); res.end('not here');
  }
});
await new Promise(r => server.listen(0, '127.0.0.1', r));
const page = process.argv[3] || '/probe.html';      // another page that posts to /report, for looking closer
const address = 'http://localhost:' + server.address().port + page + (page.includes('?') ? '&' : '?') + 'browser=' + which + '&t=' + Date.now();
console.log('probe at ' + address);
const APPS = { safari: 'Safari', firefox: 'Firefox', chrome: 'Google Chrome' };
if (APPS[which]) { spawn('open', ['-a', APPS[which], address], { stdio: 'ignore' }); }

const timer = setTimeout(() => done(null), 8 * 60 * 1000);
const got = await finished;
clearTimeout(timer);
server.close();
if (!got) { console.log('no report in eight minutes'); process.exit(1); }
got.marks = marks;
if (marks.base && marks.plus200) {
  got.perInstanceMB = Math.round(100 * (marks.plus200.mb - marks.base.mb) / 200) / 100;
}
await mkdir(join(ROOT, 'build', 'probe'), { recursive: true });
await writeFile(join(ROOT, 'build', 'probe', which + '.json'), JSON.stringify(got, null, 1));
console.log(got.ua);
for (const r of got.results || []) { console.log((r.ok ? 'ok   ' : 'FAIL ') + r.name + ': ' + r.detail); }
if (got.perInstanceMB !== undefined) {
  console.log('memory: web content ' + marks.base.mb + ' MB with the website open; ' + marks.plus200.mb + ' MB with 200 more instances of the font: ' + got.perInstanceMB + ' MB an instance');
}
if (!got.results) { console.log(JSON.stringify(got, null, 1)); process.exit(0); }
const bad = got.results.filter(r => !r.ok).length;
console.log(bad + ' failed of ' + got.results.length);
process.exit(bad ? 1 : 0);
