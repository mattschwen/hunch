/* The network, drawn: the words of a line on the left, the hidden units in the middle, the seven
   tones on the right, the one it reads most strongly named in bold.  Under the tones stand the
   network's readings (worry, contrast): outputs that no letter is drawn by, in the ink's own colour.  It moves: wires, units and bars ease to their new values, and a dot runs
   along each wire that a newly typed word has just fed.

   Word order shows too.  The font weighs a word differently after certain words, under a negation
   and at the start of a line.  The figure finds those cases by measuring (what a word adds where
   it stands, against what it adds on its own) and draws an arc from the word that changes the
   reading to the word that is changed.

   Shared by the specimen page and Hunch Notes; tools/specimen.py puts it into both.

     HunchNetFigure(host, net, options)  -> { show(text), redraw() }
     HunchNetFigure.panel(net, options)  -> { show(text), offer(), open(), close(), isOpen() }
                                            a small card in the corner; drag it by its heading
     HunchNetFigure.timeline(host, options) -> { push(tones), clear(), last() }
                                            the seven tones as lines over the last readings (40 by
                                            default), each named at its end with its value

   net      { up, down, vp, vn        layer two, as in data/net/weights.json
              sums(text)  -> [K]      the hidden sums, measured off the font
              tones(sums) -> [7]      the tones: from the font where it computes them, else by script
              reads(sums) -> [2]      the readings, the same way (left out: their rows stay empty)
              where()     -> 'font' or 'script' }
   options  { rows: height of one row of the figure in its own units (26; 18 for the small panel)
              narrow: true or false to fix the layout; left out, it follows the width of the host }

   Colours come from five custom properties, which a page sets on .netfig and .netpanel:
   --nf-ink, --nf-dim, --nf-line, --nf-paper, --nf-mark.  The mood hues are --m-joy and so on.
   --nf-bottom lifts the card and its button clear of anything a page keeps at the foot of the window.  */
(function (root) {
  'use strict';
  var doc = root.document, SVG = 'http://www.w3.org/2000/svg';
  var NAMES = ['joy', 'calm', 'anger', 'sadness', 'fear', 'urgency', 'sarcasm'];     // in the order of the network's tones
  var HUES = ['var(--m-joy, #c98a00)', 'var(--m-calm, #1fa37a)', 'var(--m-anger, #e6333b)', 'var(--m-sad, #3b70e0)', 'var(--m-fear, #8c4fe0)',
              'var(--m-urgent, #e8590c)', 'var(--m-sarcasm, #c2255c)'];
  var READS = ['worry', 'contrast'], READ_HUE = 'var(--nf-ink, currentColor)';       // the readings: rows after the tones
  var MAXW = 12, styled = false, kept = {}, keeping = 0;
  var still = !!(root.matchMedia && root.matchMedia('(prefers-reduced-motion: reduce)').matches);

  function css() {
    if (styled) { return; }
    styled = true;
    var s = doc.createElement('style');
    s.textContent =
      '.netfig svg{display:block;width:100%;height:auto}' +
      '.netfig text{font-family:"Hunch",ui-monospace,monospace;font-size:13px;font-feature-settings:"calt" 0,"liga" 0;fill:var(--nf-ink,currentColor)}' +
      '.netfig text.cap{fill:var(--nf-dim,#777);font-size:11px;letter-spacing:.06em;text-transform:uppercase}' +
      '.netfig text.dimmed{fill:var(--nf-dim,#777)}' +
      '.netfig text.turned{fill:var(--nf-mark,#3442e8)}' +
      '.netfig text.top{font-weight:700}' +
      '.netfig .grid{stroke:var(--nf-line,#ccc);stroke-width:1}' +
      '.netfig .tl{fill:none;stroke-linejoin:round;stroke-linecap:round}' +
      '.netpanel .nf-say b{font-weight:700;color:var(--nf-ink,#111)}' +
      '.netfig .arc{fill:none;stroke:var(--nf-ink,currentColor);stroke-width:1.3;stroke-linecap:round}' +
      '.netfig .plus{stroke:var(--nf-mark,#3442e8);fill:none}' +
      '.netfig .minus{stroke:var(--nf-dim,#777);fill:none;stroke-dasharray:3 3}' +
      '.netfig .unit{fill:var(--nf-paper,#fff);stroke:var(--nf-line,#ccc)}' +
      '.netfig .lit{fill:var(--nf-mark,#3442e8)}' +
      '.netfig .litdown{fill:var(--nf-dim,#777)}' +
      '.netfig .track{fill:var(--nf-line,#ccc)}' +
      '.netfig .dot{fill:none;stroke:var(--nf-mark,#3442e8);stroke-linecap:round;stroke-dasharray:.001 3;opacity:0;animation:netfig-run .55s cubic-bezier(.4,0,.2,1) forwards}' +
      '.netfig .dot.neg{stroke:var(--nf-dim,#777)}' +
      '.netfig .dot.later{animation-delay:.26s}' +
      '@keyframes netfig-run{0%{stroke-dashoffset:0;opacity:0}12%{opacity:1}85%{opacity:1}100%{stroke-dashoffset:-1;opacity:0}}' +
      '.netpanel-btn{position:fixed;right:16px;bottom:var(--nf-bottom,16px);z-index:40;display:flex;align-items:center;gap:.55em;font:inherit;font-size:13px;line-height:1;' +
        'padding:.7em 1em;border-radius:999px;border:1px solid var(--nf-line,#ccc);background:var(--nf-paper,#fff);color:var(--nf-ink,#111);cursor:pointer;' +
        'box-shadow:0 4px 18px rgba(0,0,0,.16)}' +
      '.netpanel-btn:hover{border-color:var(--nf-ink,#111)}' +
      '.netpanel-btn:focus-visible,.netpanel button:focus-visible{outline:2px solid var(--nf-mark,#3442e8);outline-offset:2px}' +
      '.netpanel-btn i{width:.6em;height:.6em;border-radius:50%;background:var(--nf-mark,#3442e8)}' +
      '.netpanel-btn[hidden]{display:none}' +
      /* (what floats over the page does not belong on paper: it would lie over the text of every sheet) */
      '@media print{.netpanel,.netpanel-btn{display:none}}' +
      '.netpanel{position:fixed;right:16px;bottom:var(--nf-bottom,16px);z-index:41;box-sizing:border-box;width:min(340px,calc(100vw - 32px));padding:12px 14px 12px;' +
        'background:var(--nf-paper,#fff);color:var(--nf-ink,#111);border:1px solid var(--nf-line,#ccc);border-radius:14px;box-shadow:0 12px 44px rgba(0,0,0,.24);' +
        'transform:translateY(14px) scale(.97);transform-origin:100% 100%;opacity:0;visibility:hidden;' +
        'transition:transform .24s cubic-bezier(.2,.8,.2,1),opacity .18s ease,visibility 0s .24s}' +
      '.netpanel.open{transform:none;opacity:1;visibility:visible;transition:transform .24s cubic-bezier(.2,.8,.2,1),opacity .18s ease}' +
      '.netpanel header{display:flex;justify-content:space-between;align-items:center;gap:8px;font-size:11px;letter-spacing:.06em;text-transform:uppercase;color:var(--nf-dim,#777);cursor:grab;touch-action:none;user-select:none;-webkit-user-select:none}' +
      '.netpanel header button{font:inherit;font-size:16px;line-height:1;width:28px;height:28px;margin:-4px -6px -4px 0;padding:0;border:0;border-radius:8px;background:none;color:var(--nf-dim,#777);cursor:pointer}' +
      '.netpanel header button:hover{color:var(--nf-ink,#111)}' +
      '.netpanel .nf-line{font-family:"Hunch",ui-monospace,monospace;font-feature-settings:"calt" 0,"liga" 0;font-size:15px;line-height:1.5;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;margin:8px 0 2px;min-height:1.5em}' +
      '.netpanel .nf-say{font-size:12px;line-height:1.4;color:var(--nf-dim,#777);min-height:1.4em;margin-top:4px;font-variant-numeric:tabular-nums}' +
      '@media (max-width:600px){.netpanel{left:8px;right:8px;width:auto}.netpanel-btn{right:12px}}' +
      '@media (prefers-reduced-motion:reduce){.netpanel,.netpanel.open{transition:none}.netfig .dot{animation:none}}';
    doc.head.appendChild(s);
  }
  function svg(name, attrs, parent, text) {
    var node = doc.createElementNS(SVG, name), k;
    for (k in attrs) { node.setAttribute(k, attrs[k]); }
    if (text !== undefined) { node.textContent = text; }
    parent.appendChild(node);
    return node;
  }
  function tag(name, cls, parent, text) {
    var node = doc.createElement(name);
    if (cls) { node.className = cls; }
    if (text !== undefined) { node.textContent = text; }
    if (parent) { parent.appendChild(node); }
    return node;
  }
  // Write an attribute only if its value has changed.  The figure eases to each new reading over
  // some thirty frames, and most of its 150 lines, dots and bars are where they were: written all
  // the same, each is restyled by the browser on every one of those frames.
  function put(node, name, value) {
    var had = node.hunchPut || (node.hunchPut = {});
    value = String(value);
    if (had[name] !== value) { had[name] = value; node.setAttribute(name, value); }
  }
  function nonzero(v) { return v !== 0; }
  function less(a, b) { return a.map(function (v, k) { return v - b[k]; }); }
  function same(a, b) { return a.every(function (v, k) { return v === b[k]; }); }
  function measure(net, text) {              // the hidden sums of a text, measured once and kept
    var key = '$' + text;
    if (!kept[key]) {
      if (keeping > 1500) { kept = {}; keeping = 0; }
      kept[key] = net.sums(text);
      keeping++;
    }
    return kept[key];
  }

  function Figure(host, net, options) {
    var o = options || {}, K = net.up.length, T = net.vp.length, rowH = o.rows || 26, R = rowH >= 24 ? 9 : 6.5;
    var TT = Math.min(T, NAMES.length), LEAD = T > TT ? 0.6 : 0;        // TT tones, then the readings, a little apart
    var H = rowH * K + 46, span = H - 58;
    // everything that moves is one number from 0 to 1: where each word stands and how visible it is,
    // how strong each wire is, how far each unit and each tone has risen
    // how strong each arc of word order is (two to a word: the word just before, and one further back)
    var WY = 0, WA = MAXW, SA = 2 * MAXW, AC = SA + MAXW * K, SB = AC + K, TN = SB + K * T, AR = TN + T, N = AR + MAXW * 2;
    var cur = new Float32Array(N), goal = new Float32Array(N), arcFrom = [];
    var f = null, lastText = null, raf = 0, last = 0, prevWords = [], prevAct = [];
    css();
    host.classList.add('netfig');

    function geometry() {                      // a narrow figure keeps its lettering readable on a phone
      var narrow = o.narrow !== undefined ? o.narrow : host.clientWidth < 480;
      return narrow ? { narrow: true, W: 360, word: 96, hid: 186, bar: 258, barW: 24, chars: 10 }       // (barW: room for the name contrast)
                    : { narrow: false, W: 560, word: 142, hid: 295, bar: 428, barW: 60, chars: 15 };
    }
    function hy(k) { return 38 + span * k / (K - 1); }
    function ty(j) { return 48 + (H - 78) * (j + (j >= TT ? LEAD : 0)) / (T - 1 + LEAD); }
    function outs(sums) {                      // every row's value: the tones, then the readings
      var all = net.tones(sums).slice(0, TT).concat(net.reads ? net.reads(sums) : []);
      while (all.length < T) { all.push(0); }
      return all;
    }

    function build() {
      var g = geometry(), top, ga, gb, i, k, j;
      f = { g: g, words: [], a: [], b: [], units: [], bars: [], names: [], arcs: [] };
      host.textContent = '';
      top = svg('svg', { viewBox: '0 0 ' + g.W + ' ' + H, role: 'presentation' }, host);
      svg('text', { x: g.word, y: 12, 'text-anchor': 'end', 'class': 'cap' }, top, 'words');
      svg('text', { x: g.hid, y: 12, 'text-anchor': 'middle', 'class': 'cap' }, top, 'hidden sums');
      svg('text', { x: g.bar, y: 12, 'class': 'cap' }, top, 'tones');
      ga = svg('g', {}, top);
      gb = svg('g', {}, top);
      for (i = 0; i < MAXW * 2; i++) { f.arcs.push(svg('path', { 'class': 'arc', 'stroke-opacity': 0, d: 'M0 0' }, top)); }
      f.dots = svg('g', {}, top);
      for (i = 0; i < MAXW; i++) {
        for (k = 0; k < K; k++) {                         // the wires start past a narrow lane, where the arcs of word order run
          f.a.push(svg('line', { x1: g.word + 22, y1: 0, x2: g.hid - R, y2: hy(k), 'class': 'plus', 'stroke-opacity': 0 }, ga));
        }
        f.words.push(svg('text', { x: g.word, y: 0, 'text-anchor': 'end', opacity: 0 }, top, ''));
      }
      for (k = 0; k < K; k++) {
        for (j = 0; j < T; j++) {
          f.b.push(svg('line', { x1: g.hid + R, y1: hy(k), x2: g.bar - 8, y2: ty(j), 'class': 'plus', 'stroke-opacity': 0 }, gb));
        }
      }
      for (k = 0; k < K; k++) {
        svg('circle', { cx: g.hid, cy: hy(k), r: R, 'class': 'unit' }, top);
        f.units.push(svg('circle', { cx: g.hid, cy: hy(k), r: 0, 'class': 'lit' }, top));
      }
      for (j = 0; j < T; j++) {
        svg('rect', { x: g.bar, y: ty(j) - 3, width: g.barW, height: 6, rx: 1, 'class': 'track' }, top);
        f.bars.push(svg('rect', { x: g.bar, y: ty(j) - 3, width: 0, height: 6, rx: 1, fill: j < TT ? HUES[j] : READ_HUE }, top));
        f.names.push(svg('text', { x: g.bar + g.barW + 6, y: ty(j) + 4 }, top, j < TT ? NAMES[j] : READS[j - TT]));
      }
      if (T > TT) { svg('text', { x: g.bar, y: ty(TT) - 12, 'class': 'cap' }, top, 'readings'); }
    }

    function wire(node, s, fade, widest, y) {
      if (s * fade < 0.004) {
        if (node.hunchOn) { put(node, 'stroke-opacity', 0); node.hunchOn = false; }
        return;
      }
      node.hunchOn = true;
      if (y !== undefined) { put(node, 'y1', y); }
      put(node, 'stroke-width', (0.4 + widest * s).toFixed(2));
      put(node, 'stroke-opacity', (Math.min(1, s * 8) * (0.25 + 0.6 * s) * fade).toFixed(3));
    }
    function bow(x, y1, y2, rows) {           // an arc beside the words, from one row to another; a longer one stands further out
      var out = x + Math.min(15, 6 + 4 * rows);
      return 'M' + x + ' ' + y1.toFixed(1) + ' C' + out + ' ' + y1.toFixed(1) + ' ' + out + ' ' + y2.toFixed(1) + ' ' + x + ' ' + y2.toFixed(1);
    }
    function render() {
      var g = f.g, i, k, j, y, a, act, q;
      for (q = 0; q < MAXW * 2; q++) {
        a = cur[AR + q];
        if (a < 0.004 || arcFrom[q] === undefined) {
          if (f.arcs[q].hunchOn) { put(f.arcs[q], 'stroke-opacity', 0); f.arcs[q].hunchOn = false; }
          continue;
        }
        f.arcs[q].hunchOn = true;
        put(f.arcs[q], 'd', bow(g.word + 6, 38 + span * cur[WY + arcFrom[q]], 38 + span * cur[WY + (q >> 1)], (q >> 1) - arcFrom[q]));
        put(f.arcs[q], 'stroke-opacity', (0.85 * a * cur[WA + (q >> 1)]).toFixed(3));
      }
      for (i = 0; i < MAXW; i++) {
        y = (38 + span * cur[WY + i]).toFixed(1);
        a = cur[WA + i];
        put(f.words[i], 'y', (38 + span * cur[WY + i] + 4).toFixed(1));
        put(f.words[i], 'opacity', a.toFixed(3));
        for (k = 0; k < K; k++) { wire(f.a[i * K + k], cur[SA + i * K + k], a, 2.6, y); }
      }
      for (k = 0; k < K; k++) {
        act = cur[AC + k];
        put(f.units[k], 'r', (act > 0.01 ? R * (0.22 + 0.78 * Math.min(1, act)) : 0).toFixed(2));
        for (j = 0; j < T; j++) { wire(f.b[k * T + j], cur[SB + k * T + j], 1, 3); }
      }
      for (j = 0; j < T; j++) { put(f.bars[j], 'width', Math.max(0, g.barW * cur[TN + j]).toFixed(2)); }
    }
    function tick(now) {
      // the first frame's clock may read earlier than the moment the change was asked for
      var dt = last ? Math.max(0, Math.min(64, now - last)) : 16, ease = 1 - Math.exp(-dt / 75), moving = false, i, d;
      last = now;
      for (i = 0; i < N; i++) {
        d = goal[i] - cur[i];
        if (Math.abs(d) > 0.002) { cur[i] += d * ease; moving = true; } else { cur[i] = goal[i]; }
      }
      render();
      raf = moving ? root.requestAnimationFrame(tick) : 0;
    }
    function go() {
      if (still || !root.requestAnimationFrame) { cur.set(goal); render(); return; }
      if (!raf) { last = 0; raf = root.requestAnimationFrame(tick); }
    }
    function dot(x1, y1, x2, y2, plus, s, later) {       // one dot, once, along a wire
      svg('line', { x1: x1, y1: y1.toFixed(1), x2: x2, y2: y2.toFixed(1), pathLength: 1,
                    'class': 'dot' + (plus ? '' : ' neg') + (later ? ' later' : ''), 'stroke-width': (4 + 3.5 * s).toFixed(1) }, f.dots);
    }
    // what word i adds in a line made of the `back` words before it and itself
    function among(words, i, back) {
      var head = words.slice(i - back, i).join(' ');
      return less(measure(net, head + ' ' + words[i]), measure(net, head));
    }

    function show(text) {
      var words = text.split(/\s+/).filter(Boolean).slice(0, MAXW), n = words.length;
      var sums = net.sums(text), tones = outs(sums), first = lastText === null, live = !still && !first;
      var g, i, k, j, w, s, v, z, up, down, act, each, fresh, changed, before, plain, turned, strong, back, found, from, q;
      var links = [], opens = '', adds = [], moved = [], drawn;
      if (!f || f.g.narrow !== geometry().narrow) { build(); }
      g = f.g;
      f.dots.textContent = '';
      // First, for every word: what it adds where it stands, and what it would add in the middle of nothing.
      // Most neighbours change each other a little, so only the three strongest cases of order are drawn.
      before = null;
      for (i = 0; i < n; i++) {
        s = measure(net, words.slice(0, i + 1).join(' '));
        adds[i] = before ? less(s, before) : s;
        before = s;
        moved[i] = Math.max.apply(null, less(adds[i], less(measure(net, 'x ' + words[i]), measure(net, 'x'))).map(Math.abs));
      }
      drawn = moved.map(function (m, i) { return [m, i]; }).filter(function (r) { return r[1] > 0 && r[0] >= 24; })
        .sort(function (a, b) { return b[0] - a[0]; }).slice(0, 3).map(function (r) { return r[1]; });
      if (n && moved[0] >= 24) { opens = words[0]; }
      for (i = 0; i < MAXW; i++) {
        if (i >= n) {
          goal[WA + i] = 0;
          goal[AR + 2 * i] = goal[AR + 2 * i + 1] = 0;
          for (k = 0; k < K; k++) { goal[SA + i * K + k] = 0; }
          continue;
        }
        each = adds[i];
        strong = moved[i];
        turned = drawn.indexOf(i) >= 0;
        from = [];
        if (turned) {                                      // which earlier word changed it: look back one, two, three words
          plain = less(measure(net, 'x ' + words[i]), measure(net, 'x'));
          for (back = 1, found = false; back <= Math.min(3, i) && !found; back++) {
            if (same(among(words, i, back), each)) {
              found = true;
              from.push(i - back);
              if (back > 1 && !same(among(words, i, 1), plain)) { from.push(i - 1); }
            }
          }
          if (!found) { from.push(i - 1); }
        }
        for (q = 0; q < 2; q++) {
          if (from[q] !== undefined) {
            if (live && (goal[AR + 2 * i + q] === 0 || arcFrom[2 * i + q] !== from[q])) {
              svg('path', { d: bow(g.word + 6, 38 + span * from[q] / (n - 1), 38 + span * i / (n - 1), i - from[q]),
                            pathLength: 1, 'class': 'dot', 'stroke-width': 5 }, f.dots);
            }
            arcFrom[2 * i + q] = from[q];
            goal[AR + 2 * i + q] = Math.min(1, 0.4 + strong / 100);
            links.push([words[from[q]], words[i], strong]);
          } else {
            goal[AR + 2 * i + q] = 0;
          }
        }
        fresh = prevWords[i] !== words[i];
        goal[WY + i] = n > 1 ? i / (n - 1) : 0.5;
        goal[WA + i] = 1;
        if (cur[WA + i] < 0.02) { cur[WY + i] = goal[WY + i]; }          // a new word fades in where it belongs
        v = words[i].length > g.chars ? words[i].slice(0, g.chars - 1) + '…' : words[i];
        if (f.words[i].hunchWord !== v) { f.words[i].hunchWord = v; f.words[i].textContent = v; }
        put(f.words[i], 'class', turned || (!i && opens) ? 'turned' : (each.some(nonzero) ? '' : 'dimmed'));
        for (k = 0; k < K; k++) {
          w = each[k];
          s = Math.abs(w) >= 14 ? Math.min(1, Math.abs(w) / 127) : 0;
          goal[SA + i * K + k] = s;
          if (s) { put(f.a[i * K + k], 'class', w > 0 ? 'plus' : 'minus'); }
          if (live && fresh && s >= 0.2) { dot(g.word + 22, 38 + span * goal[WY + i], g.hid - R, hy(k), w > 0, s, false); }
        }
      }
      prevWords = words;
      for (k = 0; k < K; k++) {
        z = Math.max(-net.down[k][1], Math.min(net.up[k][1], sums[k]));
        up = z > 0 ? Math.max(0, (z - net.up[k][0]) / (net.up[k][1] - net.up[k][0])) : 0;
        down = z < 0 ? Math.max(0, (-z - net.down[k][0]) / (net.down[k][1] - net.down[k][0])) : 0;
        act = up || down;
        changed = Math.abs(act - (prevAct[k] || 0)) > 0.04;
        prevAct[k] = act;
        goal[AC + k] = act;
        if (act > 0) { put(f.units[k], 'class', up ? 'lit' : 'litdown'); }
        for (j = 0; j < T; j++) {
          v = up ? net.vp[j][k] * up : net.vn[j][k] * down;
          s = Math.abs(v) >= 0.04 ? Math.min(1, Math.abs(v)) : 0;
          goal[SB + k * T + j] = s;
          if (s) { put(f.b[k * T + j], 'class', v > 0 ? 'plus' : 'minus'); }
          if (live && changed && s >= 0.12) { dot(g.hid + R, hy(k), g.bar - 8, ty(j), v > 0, s, true); }
        }
      }
      var best = 0;
      for (j = 1; j < TT; j++) { if (tones[j] > tones[best]) { best = j; } }
      for (j = 0; j < T; j++) {                              // a reading is named in bold once the font says it (a half or more)
        goal[TN + j] = tones[j];
        put(f.names[j], 'class', (j < TT ? j === best && tones[j] >= 0.1 : tones[j] >= 0.5) ? 'top' : (tones[j] > 0.05 ? '' : 'dimmed'));
      }
      lastText = text;
      go();
      // links: [the word that changes the reading, the word that is read differently, by how much], strongest first
      links.sort(function (a, b) { return b[2] - a[2]; });
      return { sums: sums, tones: tones.slice(0, TT), reads: tones.slice(TT), links: links, opens: opens };
    }
    return { show: show, redraw: function () { if (lastText !== null) { show(lastText); } } };
  }

  // A small card in the corner of the window that follows the line being typed.
  Figure.panel = function (net, options) {
    var o = options || {}, open = false, text = '', closedBefore = false, resize = 0;
    var btn, box, head, shut, line, host, say, fig;
    css();
    try { closedBefore = root.localStorage.getItem('hunch-net-panel') === 'closed'; } catch (err) { closedBefore = false; }
    btn = tag('button', 'netpanel-btn', doc.body);
    btn.type = 'button';
    btn.setAttribute('aria-expanded', 'false');
    tag('i', '', btn).setAttribute('aria-hidden', 'true');
    tag('span', '', btn, o.label || 'Watch the network');
    box = tag('aside', 'netpanel', doc.body);
    box.setAttribute('aria-label', 'The network, live');
    head = tag('header', '', box);
    tag('span', '', head, 'The network, live');
    shut = tag('button', '', head, '×');
    shut.type = 'button';
    shut.setAttribute('aria-label', 'Close the network panel');
    line = tag('div', 'nf-line', box);
    host = tag('div', '', box);
    say = tag('div', 'nf-say', box);
    var timeHost = tag('div', '', box), seen = null;
    fig = Figure(host, net, { rows: 18, narrow: true });
    var time = Figure.timeline(timeHost, { width: 360, height: 96 });

    function draw() {
      var r, order, parts;
      if (!open) { return; }
      line.textContent = text.trim() ? text : '\u00a0';
      r = fig.show(text);
      if (text !== seen) { seen = text; time.push(r.tones); }
      order = r.tones.map(function (v, j) { return j; }).sort(function (x, y) { return r.tones[y] - r.tones[x]; });
      parts = order.filter(function (j) { return r.tones[j] >= 0.1; }).slice(0, 3);
      say.textContent = '';
      if (!text.trim()) { say.textContent = 'Type a line.'; return; }
      // the category first: what the line reads as, then what else is in it
      say.appendChild(doc.createTextNode(parts.length ? 'Reads as ' : 'Reads as even: no tone is strong'));
      if (parts.length) {
        tag('b', '', say, NAMES[parts[0]] + ' ' + Math.round(100 * r.tones[parts[0]]));
        if (parts.length > 1) {
          say.appendChild(doc.createTextNode(', with ' + parts.slice(1).map(function (j) { return NAMES[j] + ' ' + Math.round(100 * r.tones[j]); }).join(', ')));
        }
      }
      READS.forEach(function (name, j) {
        if ((r.reads[j] || 0) >= 0.5) { say.appendChild(doc.createTextNode('; ' + name + ' ' + Math.round(100 * r.reads[j]))); }
      });
      say.appendChild(doc.createTextNode('. ' + (net.where && net.where() === 'script' ? 'Computed by the script' : 'Computed by the font') +
        (r.links.length ? '. Order: ' + r.links.slice(0, 3).map(function (l) { return l[0] + ' \u2192 ' + l[1]; }).join(', ') : '') + '.'));
    }
    function set(on) {
      open = on;
      box.classList.toggle('open', on);
      btn.hidden = on;
      btn.setAttribute('aria-expanded', on ? 'true' : 'false');
      draw();
    }
    btn.addEventListener('click', function () { set(true); shut.focus(); });
    shut.addEventListener('click', function () {
      set(false);
      closedBefore = true;
      try { root.localStorage.setItem('hunch-net-panel', 'closed'); } catch (err) { /* private window: it is not remembered */ }
      btn.focus();
    });
    box.addEventListener('keydown', function (e) { if (e.key === 'Escape') { shut.click(); } });
    // the card can be moved out of the way: drag it by its heading
    var grab = null;
    head.addEventListener('pointerdown', function (e) {
      if (e.target === shut || e.button) { return; }
      var r = box.getBoundingClientRect();
      grab = { x: e.clientX - r.left, y: e.clientY - r.top };
      head.setPointerCapture(e.pointerId);
      e.preventDefault();
    });
    head.addEventListener('pointermove', function (e) {
      if (!grab) { return; }
      var w = box.offsetWidth, h = box.offsetHeight;
      box.style.left = Math.max(4, Math.min(root.innerWidth - w - 4, e.clientX - grab.x)) + 'px';
      box.style.top = Math.max(4, Math.min(root.innerHeight - h - 4, e.clientY - grab.y)) + 'px';
      box.style.right = 'auto';
      box.style.bottom = 'auto';
    });
    function drop() { grab = null; }
    head.addEventListener('pointerup', drop);
    head.addEventListener('pointercancel', drop);
    root.addEventListener('resize', function () { root.clearTimeout(resize); resize = root.setTimeout(draw, 150); });
    return {
      show: function (t) { text = t; draw(); },
      // open by itself, once, where there is room beside the text and the reader has not closed it before
      offer: function () { if (!open && !closedBefore && root.innerWidth >= (o.room || 1100)) { set(true); } },
      open: function () { set(true); },
      close: function () { set(false); },
      isOpen: function () { return open; }
    };
  };

  // The tones over time: one line for each, across the last readings, named at its end with its value
  // (out of 100), the strongest drawn heavier.  Push a reading (seven tones, 0 to 1) at each change.
  Figure.timeline = function (host, options) {
    var o = options || {}, LEN = o.length || 40, W = o.width || 560, H = o.height || 150, LAB = o.labels || 104;
    var T = NAMES.length, hist = [], lines = [], names = [], top, PX = W - LAB, Y0 = 18, Y1 = H - 6, j;
    css();
    host.classList.add('netfig');
    host.textContent = '';
    top = svg('svg', { viewBox: '0 0 ' + W + ' ' + H, role: 'img', 'aria-label': 'Each tone over the last ' + LEN + ' readings' }, host);
    function yv(v) { return Y1 - (Y1 - Y0) * Math.max(0, Math.min(1, v)); }
    svg('text', { x: 0, y: 11, 'class': 'cap' }, top, o.caption || 'tones, key by key');
    [0, 0.5, 1].forEach(function (v) { svg('line', { x1: 0, x2: PX, y1: yv(v), y2: yv(v), 'class': 'grid', 'stroke-opacity': v ? 0.5 : 1 }, top); });
    for (j = 0; j < T; j++) {
      lines.push(svg('polyline', { 'class': 'tl', stroke: HUES[j], 'stroke-width': 1.4, points: '' }, top));
      names.push(svg('text', { x: PX + 8, y: Y1, opacity: 0 }, top, ''));
    }
    function paint() {
      // (names a little apart from each other: 13 px type needs at least 13 between baselines)
      var n = hist.length, step = PX / (LEN - 1), now = hist[n - 1], best = 0, at = [], k, gap = Math.max(13, Math.min(16, (Y1 - Y0) / (T - 1)));
      if (!n) { lines.forEach(function (l) { put(l, 'points', ''); }); names.forEach(function (t) { put(t, 'opacity', 0); }); return; }
      for (k = 1; k < T; k++) { if (now[k] > now[best]) { best = k; } }
      for (k = 0; k < T; k++) {
        put(lines[k], 'points', hist.map(function (t, i) { return ((LEN - n + i) * step).toFixed(1) + ',' + yv(t[k]).toFixed(1); }).join(' '));
        put(lines[k], 'stroke-width', k === best && now[k] >= 0.1 ? 2.8 : 1.4);
        put(lines[k], 'stroke-opacity', now[k] >= 0.05 || k === best ? 1 : 0.35);
        at.push([yv(now[k]), k]);
      }
      // the names at the line ends, spread apart where the lines meet
      at.sort(function (x, y) { return x[0] - y[0]; });
      for (k = 0; k < T; k++) { at[k][0] = Math.max(at[k][0], k ? at[k - 1][0] + gap : Y0); }
      for (k = T - 1; k >= 0; k--) { at[k][0] = Math.min(at[k][0], k < T - 1 ? at[k + 1][0] - gap : Y1); }
      at.forEach(function (a) {
        var t = names[a[1]], v = now[a[1]], label = NAMES[a[1]] + ' ' + Math.round(100 * v);
        put(t, 'y', (a[0] + 4).toFixed(1));
        put(t, 'opacity', v >= 0.05 || a[1] === best ? 1 : 0.45);
        put(t, 'class', a[1] === best && v >= 0.1 ? 'top' : '');
        if (t.hunchWord !== label) { t.hunchWord = label; t.textContent = label; }
      });
    }
    return {
      push: function (tones) { hist.push(tones.slice(0, T)); if (hist.length > LEN) { hist.shift(); } paint(); },
      clear: function () { hist = []; paint(); },
      last: function () { return hist[hist.length - 1] || null; }
    };
  };

  root.HunchNetFigure = Figure;
})(window);
