/* The network, drawn: the words of a line, the twelve hidden sums they fill, and the tones the sums set.
   It is drawn as an answer to one question, what made the line read as it does: the path to the strongest
   tone is drawn as ribbons, each as wide as its share, from the words through the sums to the tone; what
   pulls away from the tone is dashed, what feeds the others is thin, and the rest is left out.  Under the
   tones stand the network's readings (worry, contrast): outputs that no letter is drawn by.  It moves:
   ribbons, sums and bars ease to their new values, and a dot runs along each ribbon that a newly typed
   word has just fed.

   Word order shows too.  The font weighs a word differently after certain words, under a negation
   and at the start of a line.  The figure finds those cases by measuring (what a word adds where
   it stands, against what it adds on its own) and ties the word that changes the reading to the word
   that is changed.

   And it can be played.  Point at a word's mark and only that word's ribbons stay, with what the line would
   read as without it; press it, and the page may take the word out (onword).  Press a tone, and the page may
   push the line there (ontone; towards() finds how).  Run along the graphs, and the figure goes back key by key.

   Shared by the pages; tools/specimen.py puts it into them.

     HunchNetFigure(host, net, options)  -> { show(text), redraw(), push(sums, text), tell(says, undo, text) }
     HunchNetFigure.towards(net, text, j, options, done)
                                            what to change in a line so that it reads as tone j: it tries other
                                            words in the places of those it knows, a few ways to begin and to
                                            end, reads each off the font, keeps the best, and goes on from
                                            there, three changes at most.  done({ steps: [{ text, was, now }],
                                            tried, tones }).  options.max: the letters the line may have
     HunchNetFigure.panel(net, options)  -> { show(text), offer(), resume(), open(), close(), isOpen() }
                                            a small card in the corner; drag it by its heading.  With dock:
                                            true it stands along the right edge of a wide window instead
                                            (1100 px and more), and <html> has data-net-dock while it is
                                            open there, for the page to keep that room free.  button: a
                                            button of the page's own that opens and shuts it.  offer()
                                            opens it by itself where there is room, unless a reader has
                                            shut it before; resume() only where a reader left it open
     HunchNetFigure.timeline(host, options) -> { push(tones), clear(), last() }
                                            the seven tones as lines over the last readings (40 by
                                            default), those the line has named at their ends

   net      { up, down, vp, vn        layer two, as in data/net/weights.json
              sums(text)  -> [K]      the hidden sums, measured off the font
              tones(sums) -> [7]      the tones: from the font where it computes them, else by script
              reads(sums) -> [2]      the readings, the same way (left out: their rows stay empty)
              where()     -> 'font' or 'script' }
   options  { rows: the height of one row of the figure in px, or a function that gives it (34; 26 in a narrow host)
              narrow: true or false to fix the layout; left out, it follows the width of the host
              fall: true to hang the figure from the line itself, top to bottom and as wide as its host: the
                    words are the page's own, and the ribbons start under them; each tone ends in a graph of
                    its last readings, and the strongest is set in reverse
              at(i): for fall: where word i of the line stands, [its middle, half its width] in px from the
                    left of the host; or null, where the line does not stand over the figure (it wraps, or
                    it is not the last): then the figure names the words itself
              height: for fall: the height of the figure in px, or a function that gives it (360)
              margin: for fall: how far in from the left the figure starts, in px, or a function that gives
                    it (0); with 120 or more, what each row is stands in that margin
              onword(w, word): word w of the line was pressed (left out: a press keeps its ribbons in sight)
              ontone(j): for fall: tone j was pressed (left out: the tones are no buttons)
              onhold(on): for fall: a reader has begun, or ceased, to point at the figure }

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
  // A tone is named from 30 out of 100, and one that is named keeps its name down to 26: where the page takes its colour
  // (src/follow.js).  Under that a plain line has a little of this and that ("how are you doing today?" has 13 of anger).
  var NAMED = 0.3, KEPT = 0.26;
  var MAXW = 12, styled = false, kept = {}, keeping = 0;
  var still = !!(root.matchMedia && root.matchMedia('(prefers-reduced-motion: reduce)').matches);

  function css() {
    if (styled) { return; }
    styled = true;
    var s = doc.createElement('style');
    s.textContent =
      '.netfig svg{display:block;width:100%;height:auto;overflow:visible;transition:none}.netfig .nf-draw{position:relative}' +
      /* what can be pressed: buttons of the page, laid over the drawing */
      '.netfig .nf-hit{position:absolute;box-sizing:border-box;margin:0;padding:0;border:0;border-radius:3px;background:none;color:inherit;font:inherit;cursor:pointer;touch-action:manipulation;-webkit-tap-highlight-color:transparent}.netfig .nf-hit[hidden]{display:none}' +
      '.netfig .nf-hit:focus-visible,.netfig .nf-past:focus-visible{outline:2px solid var(--nf-ink,#111);outline-offset:1px}.netfig .nf-tone:hover{box-shadow:inset 0 0 0 1px var(--nf-ink,#111)}' +
      '.netfig .nf-past{position:absolute;cursor:ew-resize;touch-action:pan-y;-webkit-tap-highlight-color:transparent}' +
      '.netfig .cursor{fill:none;stroke:var(--nf-ink,#111);stroke-width:1.5}' +
      '.netfig .nf-undo{font:inherit;color:var(--nf-ink,#111);background:none;border:0;padding:4px .1em;margin:-4px 0 -4px .6em;line-height:1.3;text-decoration:underline;text-underline-offset:.25em;cursor:pointer}' +
      '.netfig .nf-undo:focus-visible{outline:2px solid var(--nf-ink,#111);outline-offset:2px}' +
      '.netfig g{transition:opacity .16s linear}.netfig g.off{opacity:.13}' +
      '.netfig text{font-family:"Hunch",ui-monospace,monospace;font-size:14px;font-feature-settings:"calt" 0,"liga" 0;font-variant-numeric:tabular-nums;fill:var(--nf-ink,currentColor)}' +
      '.netfig.wide text{font-size:17px}.netfig.small text{font-size:13px}.netfig text.hint{font-size:13px;fill:var(--nf-dim,#777)}' +
      '.netfig text.dimmed{fill:var(--nf-dim,#777)}.netfig text.counts,.netfig text.top{font-weight:700}' +
      '.netfig .nf-key{margin:0;max-width:none;font-size:13px;line-height:1.4;color:var(--nf-dim,#777)}' +
      /* room for the longest it says, whatever it says now (unseen, and as wide as nothing): or the page under it moves by a row */
      '.netfig .nf-key{display:flow-root}.netfig .nf-key::before{content:attr(data-room);visibility:hidden;float:left;width:100%;margin-right:-100%}' +
      /* the wires: a ribbon in full, with a rim of the ground so that it is seen to pass over another; the rest thin */
      '.netfig .wire,.netfig .case{fill:none;stroke-linecap:butt}.netfig .lead{stroke:var(--nf-lead,var(--nf-mark,#3442e8))}.netfig .case{stroke:var(--nf-paper,#fff)}' +
      '.netfig .also{stroke:var(--nf-ink,#111);stroke-opacity:.5}.netfig .against{stroke:var(--nf-ink,#111);stroke-opacity:.75;stroke-dasharray:5 5}.netfig .faint{stroke:var(--nf-ink,#111);stroke-opacity:.26}' +
      '.netfig .arc{fill:none;stroke:var(--nf-ink,currentColor);stroke-width:2;stroke-linecap:round;stroke-linejoin:round}' +
      '.netfig .unit{fill:var(--nf-paper,#fff);stroke:var(--nf-ink,#111);stroke-opacity:.5;stroke-width:1.5}' +
      '.netfig .lit{fill:var(--nf-lead,var(--nf-mark,#3442e8))}.netfig .lit.ring{fill:none;stroke:var(--nf-lead,var(--nf-mark,#3442e8))}' +
      '.netfig .lit.aside{fill:var(--nf-ink,#111);opacity:.42}.netfig .lit.ring.aside{fill:none;stroke:var(--nf-ink,#111)}' +
      '.netfig .track{fill:var(--nf-line,#ccc)}.netfig .tab{fill:var(--nf-line,#ccc);fill-opacity:.55}.netfig .track.top{fill:var(--nf-paper,#fff)}' +
      '.netfall .mark{fill:var(--nf-ink,#111)}.netfall .mark.dimmed{fill-opacity:.55}' +
      '.netfall .graph{fill:none;stroke:var(--nf-ink,#111);stroke-width:2;stroke-linejoin:round;stroke-linecap:round}.netfall .fill{fill:var(--nf-ink,#111);fill-opacity:.16}' +
      '.netfall .base{stroke:var(--nf-ink,#111);stroke-opacity:.5;stroke-width:1}' +
      '.netfall .level,.netfall .tab{fill:var(--nf-ink,#111);fill-opacity:1}.netfall text.top{fill:var(--nf-paper,#fff);font-weight:400}' +
      '.netfall text.val{font-size:22px}.netfall.small text.val{font-size:17px}' +
      /* (while a field floods, the rims and the empty discs turn with the ground they stand for) */
      '.netfall .unit{transition:fill .45s linear}.netfall .case{transition:stroke .45s linear}' +
      '.netfall.apart .nf-draw{margin-top:26px}.netfall .nf-key{padding-top:8px}' +
      '.netfig .grid{stroke:var(--nf-line,#ccc);stroke-width:1}' +
      '.netfig .tl{fill:none;stroke-linejoin:round;stroke-linecap:round}' +
      '.netfig .dot{fill:none;stroke:var(--nf-paper,#fff);stroke-width:5;stroke-linecap:round;stroke-dasharray:.001 3;opacity:0;animation:netfig-run .6s cubic-bezier(.4,0,.2,1) forwards}' +
      '.netfig .dot.later{animation-delay:.3s}' +
      '@keyframes netfig-run{0%{stroke-dashoffset:0;opacity:0}12%{opacity:1}85%{opacity:1}100%{stroke-dashoffset:-1;opacity:0}}' +
      '.netpanel-btn{position:fixed;right:16px;bottom:var(--nf-bottom,16px);z-index:40;display:flex;align-items:center;gap:.55em;font:inherit;font-size:13px;line-height:1;' +
        'padding:.7em 1em;border-radius:999px;border:1px solid var(--nf-line,#ccc);background:var(--nf-paper,#fff);color:var(--nf-ink,#111);cursor:pointer;' +
        'box-shadow:0 4px 18px rgba(0,0,0,.16)}' +
      '.netpanel-btn:hover{border-color:var(--nf-ink,#111)}' +
      '.netpanel-btn:focus-visible,.netpanel button:focus-visible{outline:2px solid var(--nf-mark,#3442e8);outline-offset:2px}' +
      '.netpanel-btn i{width:.6em;height:.6em;border-radius:50%;background:var(--nf-mark,#3442e8)}' +
      '.netpanel-btn[hidden]{display:none}' +
      /* (what floats over the page does not belong on paper: it would lie over the text of every sheet) */
      '@media print{.netpanel,.netpanel-btn,.netfig .nf-undo{display:none}}' +
      '.netpanel{position:fixed;right:16px;bottom:var(--nf-bottom,16px);z-index:41;box-sizing:border-box;width:min(340px,calc(100vw - 32px));padding:12px 14px 12px;' +
        'background:var(--nf-paper,#fff);color:var(--nf-ink,#111);border:1px solid var(--nf-line,#ccc);border-radius:14px;box-shadow:0 12px 44px rgba(0,0,0,.24);' +
        'transform:translateY(14px) scale(.97);transform-origin:100% 100%;opacity:0;visibility:hidden;' +
        'transition:transform .24s cubic-bezier(.2,.8,.2,1),opacity .18s ease,visibility 0s .24s}' +
      '.netpanel.open{transform:none;opacity:1;visibility:visible;transition:transform .24s cubic-bezier(.2,.8,.2,1),opacity .18s ease}' +
      '.netpanel header{display:flex;justify-content:space-between;align-items:center;gap:8px;font-size:13px;color:var(--nf-dim,#777);cursor:grab;touch-action:none;user-select:none;-webkit-user-select:none}' +
      '.netpanel header button{font:inherit;font-size:16px;line-height:1;width:28px;height:28px;margin:-4px -6px -4px 0;padding:0;border:0;border-radius:8px;background:none;color:var(--nf-dim,#777);cursor:pointer}' +
      '.netpanel header button:hover{color:var(--nf-ink,#111)}' +
      /* docked: the whole right edge of a wide window, beside the page and never over it (the page keeps --dock free while <html> has data-net-dock) */
      '@media (min-width:1100px){.netpanel.dock{left:auto!important;right:0!important;top:0!important;bottom:0!important;width:var(--nf-dock,23rem);padding:20px 22px;border:0;border-left:1px solid var(--nf-line,#ccc);border-radius:0;box-shadow:none;overflow-y:auto;' +
        'opacity:1;transform:translateX(100%);transition:transform .5s cubic-bezier(.16,1,.3,1),visibility 0s .5s}' +
      '.netpanel.dock.open{transform:none;transition:transform .5s cubic-bezier(.16,1,.3,1)}.netpanel.dock header{cursor:default;touch-action:auto}.netpanel.dock .nf-line{font-size:19px;margin:14px 0 2px}.netpanel.dock .nf-say{min-height:4.2em;margin-bottom:16px}}' +
      /* on a small window it is a sheet that comes up from the foot, under the writing */
      '@media (max-width:600px){.netpanel.dock{left:0!important;right:0!important;top:auto!important;bottom:0!important;width:auto;max-height:58vh;overflow-y:auto;border-width:1px 0 0;border-radius:0;padding:12px 16px calc(12px + env(safe-area-inset-bottom,0px));transform:translateY(100%);opacity:1;transition:transform .5s cubic-bezier(.16,1,.3,1),visibility 0s .5s}' +
      '.netpanel.dock.open{transform:none;transition:transform .5s cubic-bezier(.16,1,.3,1)}}' +
      '.netpanel .nf-line{font-family:"Hunch",ui-monospace,monospace;font-feature-settings:"calt" 0,"liga" 0;font-size:15px;line-height:1.5;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;margin:8px 0 2px;min-height:1.5em}' +
      '.netpanel .nf-say{font-size:13px;line-height:1.4;color:var(--nf-dim,#777);min-height:2.8em;margin:2px 0 10px;font-variant-numeric:tabular-nums}.netpanel .nf-say b{font-weight:700;color:var(--nf-ink,#111)}.netpanel .nf-key{margin:10px 0 14px}' +
      '@media (max-width:600px){.netpanel{left:8px;right:8px;width:auto}.netpanel-btn{right:12px}}' +
      '@media (prefers-reduced-motion:reduce){.netpanel,.netpanel.open,.netfall .unit,.netfall .case,.netfig g{transition:none}.netfig .dot{animation:none}}';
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
  // some thirty frames, and many of its ribbons, discs and bars are where they were: written all
  // the same, each is restyled by the browser on every one of those frames.
  function put(node, name, value) {
    var had = node.hunchPut || (node.hunchPut = {});
    value = String(value);
    if (had[name] !== value) { had[name] = value; node.setAttribute(name, value); }
  }
  function bare(word) { return word.replace(/[.,;:!?]+$/, '') || word; }
  function out(v) { return Math.round(100 * v); }      // (a strength, as the pages say it: out of 100)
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

  // The figure.  Three rows: the words of the line, the twelve hidden sums they fill, the tones (and the
  // two readings) the sums set.  Even so small a network has some 250 wires for a line of twelve words, and
  // drawn all alike they are a tangle, so it is drawn as an answer to one question: what made the line read
  // as it does?  The path to the strongest tone is drawn as ribbons.  A sum's ribbon to that tone is as wide
  // as its share in it, and is made of the ribbons of the words that filled the sum, each as wide as its
  // part: what comes in at the words is what arrives at the tone.  What pulls away from the tone is dashed;
  // what feeds another tone the line has, and a word's other strong wires, are thin.  The rest is left out.
  function Figure(host, net, options) {
    var o = options || {}, K = net.up.length, T = net.vp.length, FALL = !!o.fall, LEN = 40;
    var TT = Math.min(T, NAMES.length), LEAD = T > TT ? (FALL ? 0.4 : 0.8) : 0;        // TT tones, then the readings, a little apart
    // what moves: where each word stands (of the length of its row), how visible it is and how much it counts, how
    // full each sum is, how strong each tone, how visible each case of word order (two to a word)
    var WY = 0, WA = MAXW, WH = 2 * MAXW, AC = 3 * MAXW, TN = AC + K, AR = TN + T, N = AR + MAXW * 2;
    var cur = new Float32Array(N), goal = new Float32Array(N), arcFrom = [], halves = [], wires = {};
    var f = null, lastText = null, raf = 0, last = 0, prevWords = [], hist = [], apart = false, mute = [];      // (mute: the words whose names have no room)
    var EVEN = 'No tone is strong in this line, so no path stands out.';
    var seen = null, trace = null, pinned = null, note = null, back = -1, holding = false;      // what is drawn, and what of it a reader points at
    css();
    host.classList.add('netfig');
    if (FALL) { host.classList.add('netfall'); }

    // All in px of the page, so that type has the size it is given.
    function geometry() {
      var w = Math.max(260, Math.round(host.clientWidth || (FALL ? 960 : 340))), h, g, m, col;
      if (FALL) {
        h = (typeof o.height === 'function' ? o.height() : o.height || 360);
        m = typeof o.margin === 'function' ? o.margin() : o.margin || 0;
        if ((w - m) / (T + LEAD) < 72) { m = 0; }                            // (the margin is given up before the columns get narrow)
        g = { W: w, inset: m, notes: m >= 120, cols: w < 560 ? TT : T };
        col = (w - m) / (g.cols + (g.cols > TT ? LEAD : 0));
        g.col = col; g.small = col < 66;                                     // (small: the names take turns in two rows)
        g.gap = g.small ? 8 : 16;
        g.key = w < 560 ? 48 : 30;
        g.H = Math.round(h - g.key);
        g.lab = g.small ? 60 : 54;
        g.tall = Math.max(42, Math.round(g.H * 0.18));
        g.bar = g.H - g.lab - g.tall;
        g.R = g.small ? 10.5 : g.H < 250 ? 12.5 : 15;
        g.word = 2;
        g.hid = Math.round(g.bar * 0.5) + 2;
        g.budget = g.small ? 26 : Math.max(28, Math.min(42, Math.round(g.H * 0.14)));      // (a low figure has no room for broad bends)
        g.chars = 99;
        return g;
      }
      g = { W: w, inset: 0, wide: o.narrow === undefined ? w >= 600 : !o.narrow };
      g.pitch = (typeof o.rows === 'function' ? o.rows() : o.rows) || (g.wide ? 34 : 26);
      g.top = g.wide ? 34 : 28;
      g.H = g.top + g.pitch * K;
      g.R = Math.min(g.wide ? 13 : 9, g.pitch * 0.38);
      g.word = Math.round(w * (g.wide ? 0.19 : 0.27));
      g.hid = Math.round(w * (g.wide ? 0.47 : 0.52));
      g.bar = Math.round(w * (g.wide ? 0.72 : 0.7));
      g.letter = g.wide ? 10.2 : 8.4;
      g.chars = Math.floor((g.word + 2) / g.letter);
      g.budget = g.wide ? 44 : 26;
      g.row = (g.H - g.top + 4) / (T + LEAD);
      return g;
    }
    function along() { return FALL ? f.g.W : f.g.H - f.g.top; }
    function wordAt(v) { return FALL ? v * f.g.W : f.g.top + v * (f.g.H - f.g.top); }
    function unitAt(k) { return FALL ? f.g.inset + (f.g.W - f.g.inset) * (k + 0.5) / K : f.g.top + f.g.pitch * (k + 0.5); }
    function left(j) { return f.g.inset + f.g.col * (j + (j >= TT ? LEAD : 0)); }                 // of a tone's column
    function row(j) { return f.g.top + f.g.row * (j + (j >= TT ? LEAD : 0)); }                   // the top of a tone's row
    function toneAt(j) { return FALL ? left(j) + (f.g.col - f.g.gap) / 2 : row(j) + f.g.row / 2 - 2; }
    function outs(sums) {                      // every row's value: the tones, then the readings
      var all = net.tones(sums).slice(0, TT).concat(net.reads ? net.reads(sums) : []);
      while (all.length < T) { all.push(0); }
      return all;
    }
    // a wire: a curve that leaves one row at a right angle and comes to the next at a right angle
    function curve(a, d1, b, d2) {
      var m = (d1 + d2) / 2;
      a = a.toFixed(1); b = b.toFixed(1);
      return FALL ? 'M' + a + ' ' + d1 + 'C' + a + ' ' + m + ' ' + b + ' ' + m + ' ' + b + ' ' + d2
        : 'M' + d1 + ' ' + a + 'C' + m + ' ' + a + ' ' + m + ' ' + b + ' ' + d2 + ' ' + b;
    }
    function route(l) {                        // from a word to a sum (l.i, l.k), or from a sum to a tone (l.k, l.j)
      var g = f.g;
      return l.j === undefined ? curve(wordAt(cur[WY + l.i]) + l.s, FALL ? g.word : g.word + 26, unitAt(l.k) + l.e, g.hid)
        : curve(unitAt(l.k), g.hid, toneAt(l.j) + l.e, FALL ? g.bar - 7 : g.bar - 9);
    }

    // How to read the drawing (a narrow one says no more than it must), and what can be pressed in it.
    function follow(name, dashed) {
      return 'Follow the wide lines from the words to ' + name + (dashed && !(FALL && o.onword && f.g.W < 560) ? '; dashed ones pull away.' : '.');
    }

    function invite() {
      return FALL && o.onword ? ' Press a word\u2019s mark' + (o.ontone ? ' or a tone to try it.' : ' to lift it out.') : '';
    }

    function build() {
      var g = geometry(), top, i, k, j, x, y;
      f = { g: g, words: [], units: [], bars: [], names: [], arcs: [], vals: [], tabs: [], graphs: [], fills: [], labels: [], tracks: [] };
      wires = {};
      host.textContent = '';
      host.classList.toggle('small', !!g.small);
      host.classList.toggle('wide', !!g.wide);
      f.draw = tag('div', 'nf-draw', host);
      top = svg('svg', { viewBox: '0 0 ' + g.W + ' ' + g.H, width: g.W, height: g.H, 'aria-hidden': 'true' }, f.draw);
      f.key = tag('p', 'nf-key', host);
      f.says = tag('span', '', f.key);         // how to read it; or, while a reader points at something, what that does
      f.told = tag('span', '', f.key);         // what came of a press
      f.told.setAttribute('role', 'status');
      f.key.style.paddingLeft = g.inset + 'px';
      put(f.key, 'data-room', [follow('sarcasm', true), EVEN].sort(function (a, b) { return b.length - a.length; })[0] + invite());
      f.thin = svg('g', {}, top);
      f.lead = svg('g', {}, top);
      for (i = 0; i < MAXW * 2; i++) { f.arcs.push(svg('path', { 'class': 'arc', opacity: 0, d: 'M0 0' }, top)); }
      f.dots = svg('g', {}, top);
      for (i = 0; i < MAXW; i++) {
        if (FALL) {
          f.labels.push(svg('text', { x: 0, y: -7, 'text-anchor': 'middle', 'class': 'name', opacity: 0 }, top, ''));
          f.words.push(svg('rect', { x: 0, y: 0, width: 0, height: 2, 'class': 'mark', opacity: 0 }, top));
        } else { f.words.push(svg('text', { x: g.word, y: 0, 'text-anchor': 'end', opacity: 0 }, top, '')); }
      }
      for (k = 0; k < K; k++) {
        x = FALL ? unitAt(k) : g.hid; y = FALL ? g.hid : unitAt(k);
        i = svg('circle', { cx: x, cy: y, r: g.R, 'class': 'unit' }, top);
        f.units.push(svg('circle', { cx: x, cy: y, r: 0, 'class': 'lit', 'pointer-events': 'none' }, top));
        overs(i, 'sum', k);
      }
      hits();
      if (FALL) {
        for (j = 0; j < g.cols; j++) {         // a tone: its last readings as a graph, how strong it is now at the graph's end, its figure and its name
          x = left(j);
          y = g.bar + g.tall;
          k = g.col - g.gap;
          f.fills.push(svg('polygon', { points: '', 'class': 'fill' }, top));
          f.graphs.push(svg('polyline', { points: '', 'class': 'graph' }, top));
          svg('line', { x1: x, x2: x + k, y1: y, y2: y, 'class': 'base' }, top);
          f.bars.push(svg('rect', { x: x + k - (g.small ? 6 : 8), y: y, width: g.small ? 6 : 8, height: 0, 'class': 'level' }, top));
          i = (j < TT ? NAMES[j] : READS[j - TT]);
          if (g.small) {
            f.tabs.push(svg('path', { d: 'M' + (x - 2) + ' ' + (y + 4) + 'h' + (k + 4) + (j % 2 ? 'v36' : 'v20') + 'H' + (x + k / 2 + i.length * 3.9 + 3) + 'v18H' + (x + k / 2 - i.length * 3.9 - 3) + 'v-18' + 'H' + (x - 2) + 'z', 'class': 'tab', opacity: 0 }, top));      // (as wide as its column, and at the name as wide as the name: its neighbours stay clear)
            f.vals.push(svg('text', { x: x + k / 2, y: y + 21, 'text-anchor': 'middle', 'class': 'val' }, top, '0'));
            f.names.push(svg('text', { x: x + k / 2, y: y + (j % 2 ? 54 : 38), 'text-anchor': 'middle', 'class': 'name' }, top, i));
          } else {
            f.tabs.push(svg('rect', { x: x - 6, y: y + 4, width: k + 12, height: 49, rx: 2, 'class': 'tab', opacity: 0 }, top));
            f.vals.push(svg('text', { x: x, y: y + 27, 'class': 'val' }, top, '0'));
            f.names.push(svg('text', { x: x, y: y + 45, 'class': 'name' }, top, i));
          }
        }
        if (g.notes) {                         // in the margin, what each row is
          (g.hid < 94 ? [[4, ['a thick mark', 'counts more']], [g.hid - 5, ['twelve sums']], [g.bar + g.tall - 2, ['seven tones', 'and 2 readings']]]     // (a low figure: in fewer words)
            : [[8, ['the thicker the', 'mark, the more', 'the word counts']], [g.hid - 19, ['twelve sums,', 'filled by the', 'words above']], [g.bar + g.tall - 27, ['seven tones and', 'two readings,', '0 to 100']]]).forEach(function (n) {
            n[1].forEach(function (s, q) { svg('text', { x: 0, y: n[0] + 10 + q * 19, 'class': 'hint' }, top, s); });
          });
        }
        f.cursor = svg('path', { d: 'M0 0', 'class': 'cursor', opacity: 0 }, top);
        return;
      }
      svg('text', { x: g.word, y: 13, 'text-anchor': 'end', 'class': 'hint' }, top, 'words');
      svg('text', { x: g.hid, y: 13, 'text-anchor': 'middle', 'class': 'hint' }, top, 'sums');
      svg('text', { x: g.bar, y: 13, 'class': 'hint' }, top, 'tones');
      for (j = 0; j < T; j++) {                // a tone: its name, its figure, and under them a bar
        y = row(j);
        k = g.W - g.bar;
        f.tabs.push(svg('rect', { x: g.bar - 7, y: y - 1, width: k + 7, height: g.row - 3, rx: 2, 'class': 'tab', opacity: 0 }, top));
        f.names.push(svg('text', { x: g.bar, y: y + g.row * 0.5 - 1, 'class': 'name' }, top, j < TT ? NAMES[j] : READS[j - TT]));
        f.vals.push(svg('text', { x: g.W - 6, y: y + g.row * 0.5 - 1, 'text-anchor': 'end', 'class': 'val' }, top, '0'));
        f.tracks.push(svg('rect', { x: g.bar, y: y + g.row * 0.5 + 4, width: k - 6, height: g.wide ? 8 : 6, 'class': 'track' }, top));
        f.bars.push(svg('rect', { x: g.bar, y: y + g.row * 0.5 + 4, width: 0, height: g.wide ? 8 : 6, 'class': 'level', fill: j < TT ? HUES[j] : READ_HUE }, top));
      }
      if (T > TT) { svg('text', { x: g.bar, y: row(TT) - 6, 'class': 'hint' }, top, 'also read'); }
    }

    // ---- playing it ----
    // A word's mark, a tone and the graphs can be pointed at and pressed.  They are buttons of the page laid over the
    // drawing, so the keyboard and a screen reader have them too: one stop for the words and one for the tones, with
    // the arrow keys inside each.
    function overs(node, kind, i) {
      node.addEventListener('pointerenter', function (e) { if (e.pointerType !== 'touch') { point({ kind: kind, i: i }); } });
      node.addEventListener('pointerleave', function (e) { if (e.pointerType !== 'touch') { point(null); } });
    }
    function row_(name, n, kind, press) {
      var box = tag('div', '', f.draw), made = [], i;
      box.setAttribute('role', 'toolbar');
      box.setAttribute('aria-label', name);
      function one(i) {
        var b = tag('button', 'nf-hit nf-' + kind, box);
        b.type = 'button';
        b.tabIndex = i ? -1 : 0;
        overs(b, kind, i);
        b.addEventListener('focus', function () { made.forEach(function (o) { o.tabIndex = o === b ? 0 : -1; }); if (b.matches(':focus-visible')) { point({ kind: kind, i: i }); } });
        b.addEventListener('blur', function () { point(null); });
        b.addEventListener('click', function () { press(i); });
        made.push(b);
      }
      for (i = 0; i < n; i++) { one(i); }
      box.addEventListener('keydown', function (e) {
        var live = made.filter(function (b) { return !b.hidden; }), at = live.indexOf(doc.activeElement);
        var to = e.key === 'ArrowRight' || e.key === 'ArrowDown' ? at + 1 : e.key === 'ArrowLeft' || e.key === 'ArrowUp' ? at - 1 : e.key === 'Home' ? 0 : e.key === 'End' ? live.length - 1 : -2;
        if (at < 0 || to === -2) { return; }
        e.preventDefault();
        live[(to + live.length) % live.length].focus();
      });
      return made;
    }
    function hits() {
      var g = f.g, j;
      f.marks = row_('The words of the line', MAXW, 'word', function (i) {
        var w = seen.pick[i];
        if (o.onword) { point(null); o.onword(w, seen.all[w]); } else { pinned = pinned === i ? null : i; point(pinned === null ? null : { kind: 'word', i: i }); }
      });
      f.marks.forEach(function (b) { b.hidden = true; });
      if (!FALL) { return; }
      if (o.ontone) {
        f.tones = row_('The tones: push the line to one', TT, 'tone', function (j) { point(null); o.ontone(j); });
        for (j = 0; j < TT; j++) {
          f.tones[j].setAttribute('aria-label', 'Push the line to ' + NAMES[j]);
          f.tones[j].style.cssText = 'left:' + (left(j) - 6) + 'px;top:' + (g.bar + g.tall + 4) + 'px;width:' + (g.col - g.gap + 12) + 'px;height:' + (g.lab - 3) + 'px';
        }
      }
      f.past = tag('div', 'nf-past', f.draw);
      f.past.style.cssText = 'left:' + g.inset + 'px;top:' + (g.bar - 4) + 'px;width:' + (g.W - g.inset) + 'px;height:' + (g.tall + 6) + 'px';
      f.past.tabIndex = 0;
      f.past.setAttribute('role', 'slider');
      f.past.setAttribute('aria-label', 'Go back key by key');
      f.past.addEventListener('pointermove', function (e) { if (e.pointerType !== 'touch' || e.buttons) { goBack(keyAt(e.clientX - f.past.getBoundingClientRect().left + g.inset)); } });
      f.past.addEventListener('pointerdown', function (e) { goBack(keyAt(e.clientX - f.past.getBoundingClientRect().left + g.inset)); });
      ['pointerleave', 'pointerup', 'pointercancel'].forEach(function (kind) { f.past.addEventListener(kind, function (e) { if (kind === 'pointerleave' || e.pointerType === 'touch') { goBack(-1); } }); });
      f.past.addEventListener('blur', function () { goBack(-1); });
      f.past.addEventListener('keydown', function (e) {
        var n = hist.length, at = back < 0 ? n - 1 : back, to = e.key === 'ArrowLeft' || e.key === 'ArrowDown' ? at - 1 : e.key === 'ArrowRight' || e.key === 'ArrowUp' ? at + 1 : e.key === 'Home' ? 0 : e.key === 'End' ? n - 1 : -1;
        if (e.key === 'Escape') { goBack(-1); return; }
        if (['ArrowLeft', 'ArrowDown', 'ArrowRight', 'ArrowUp', 'Home', 'End'].indexOf(e.key) < 0) { return; }
        e.preventDefault();
        goBack(Math.max(0, Math.min(n - 1, to)));
      });
      slide();
    }
    // The first reading that belongs to the line as it is: the figure goes back no further, for the words of another
    // line do not stand over it.
    function since() {
      var n = hist.length, i = n;
      while (i > 0 && hist[i - 1].text !== undefined && lastText !== null && lastText.indexOf(hist[i - 1].text.replace(/\s+$/, '')) === 0) { i--; }
      return i;
    }
    function keyAt(x) {                        // the reading under a place on the graphs
      var g = f.g, j = 0, wide = g.col - g.gap - (g.small ? 8 : 11);
      while (j < g.cols - 1 && x >= left(j + 1) - g.gap / 2) { j++; }
      return Math.round((LEN - 1) * (x - left(j)) / wide) - (LEN - hist.length);
    }
    function slide() {
      var n = hist.length, i = since(), at = back < 0 ? n - 1 : back;
      if (!f.past) { return; }
      put(f.past, 'aria-valuemin', 1); put(f.past, 'aria-valuemax', Math.max(1, n - i)); put(f.past, 'aria-valuenow', Math.max(1, at - i + 1));
      put(f.past, 'aria-valuetext', n && hist[at] && hist[at].text ? hist[at].text : 'no line yet');
    }
    function goBack(i) {
      var g = f.g, n = hist.length, from = since(), x, d = '', j;
      if (i >= 0) { i = Math.max(from, Math.min(n - 1, i)); }
      if (i === back || (i >= 0 && n - from < 2)) { return; }
      back = i;
      if (i < 0) { put(f.cursor, 'opacity', 0); show(lastText); slide(); return; }
      show(hist[i].text, true);
      x = (g.col - g.gap - (g.small ? 8 : 11)) * (LEN - n + i) / (LEN - 1);
      for (j = 0; j < g.cols; j++) { d += 'M' + (left(j) + x).toFixed(1) + ' ' + (g.bar - 2) + 'V' + (g.bar + g.tall); }
      put(f.cursor, 'd', d); put(f.cursor, 'opacity', 1);
      say('Key ' + (i - from + 1) + ' of ' + (n - from) + ': \u201c' + hist[i].text + '\u201d');
      slide();
    }
    function say(words) { if (f.says.hunchWord !== words) { f.says.hunchWord = words; f.says.textContent = words; } }
    function strongest(tones) {
      var best = 0, j;
      for (j = 1; j < TT; j++) { if (tones[j] > tones[best]) { best = j; } }
      return tones[best] >= NAMED ? best : -1;
    }
    function without(w) {                      // what the line would read as with word w taken out of it
      var a = seen.lead, t = outs(net.sums(seen.all.filter(function (word, i) { return i !== w; }).join(' '))), b = strongest(t), was = seen.tones, name = '\u201c' + bare(seen.all[w]) + '\u201d';
      if (seen.all.length < 2) { return name + ' is the whole line.'; }
      if (a < 0 && b < 0) { return name + ' changes little: no tone is strong with it or without it.'; }
      if (a < 0) { return 'Without ' + name + ' it would read as ' + NAMES[b] + ', ' + out(t[b]) + '.'; }
      if (b < 0) { return 'Without ' + name + ' no tone is left: ' + NAMES[a] + ' falls from ' + out(was[a]) + ' to ' + out(t[a]) + '.'; }
      if (a !== b) { return 'Without ' + name + ' it would read as ' + NAMES[b] + ', ' + out(t[b]) + ', and not as ' + NAMES[a] + '.'; }
      if (Math.abs(t[a] - was[a]) < 0.03) { return name + ' changes little: ' + NAMES[a] + ' is ' + out(was[a]) + ' with it and ' + out(t[a]) + ' without.'; }
      return 'Without ' + name + ' ' + NAMES[a] + (t[a] < was[a] ? ' falls' : ' rises') + ' from ' + out(was[a]) + ' to ' + out(t[a]) + '.';
    }
    function and(list) { return list.length > 1 ? list.slice(0, -1).join(', ') + ' and ' + list[list.length - 1] : list[0]; }
    function aboutSum(k) {
      var by = seen.all.map(function (word, i) { return [seen.adds[i][k] * seen.sign[k], word]; }).filter(function (r) { return r[0] >= 12; })
        .sort(function (a, b) { return b[0] - a[0]; }).slice(0, 3).map(function (r) { return '\u201c' + bare(r[1]) + '\u201d'; });
      var to = NAMES.map(function (name, j) { return [seen.act[k] * (seen.sign[k] > 0 ? net.vp : net.vn)[j][k], name]; }).filter(function (r) { return r[0] >= 0.05; })
        .sort(function (a, b) { return b[0] - a[0]; }).slice(0, 2).map(function (r) { return r[1]; });
      if (!by.length || seen.act[k] < 0.02) { return 'This sum is close to nothing in this line.'; }
      return 'This sum is ' + (seen.sign[k] > 0 ? 'filled' : 'pulled below nothing') + ' by ' + and(by) + (to.length ? ', and feeds ' + and(to) : '') + '.';
    }
    // Point at something: what it has no part in falls back, and the sentence says what it does.
    function point(at) {
      trace = at || (pinned === null ? null : { kind: 'word', i: pinned });
      if (back >= 0) { return; }
      tracing();
    }
    function tracing() {
      var key, l, on, via = {}, t = trace;
      if (!f || !seen) { return; }
      if (t && t.kind === 'word' && t.i >= seen.pick.length) { t = trace = null; pinned = null; }
      if (t && t.kind === 'word') { for (key in wires) { if (wires[key].i === t.i && wires[key].gw > 1.5) { via[wires[key].k] = 1; } } }
      f.told.hidden = !!t;
      f.units.forEach(function (u, k) { put(u, 'opacity', !t || t.kind === 'tone' || (t.kind === 'sum' ? k === t.i : via[k]) ? 1 : 0.2); });
      for (key in wires) {
        l = wires[key];
        on = !t || t.kind === 'tone' || (t.kind === 'sum' ? l.k === t.i : l.j === undefined ? l.i === t.i : via[l.k] && key.charAt(0) !== 't');
        put(l.g, 'class', on ? '' : 'off');
      }
      if (!t) { say(note ? note.says : seen.rest); }
      else if (t.kind === 'word') { say(without(seen.pick[t.i]) + (o.onword ? ' Press to lift it out.' : '')); }
      else if (t.kind === 'sum') { say(aboutSum(t.i)); }
      else { say(t.i === seen.lead && seen.tones[t.i] >= 0.5 ? 'The line reads as ' + NAMES[t.i] + ' already. Press to push it further.' : 'Press to push the line to ' + NAMES[t.i] + '.'); }
    }
    // What came of a press, said in the sentence's place for as long as the line is that text; undo: what puts it back.
    function tell(says, undo, text) {
      var b;
      if (!f) { return; }
      note = says ? { says: says, undo: undo, text: text === undefined ? lastText : text } : null;
      f.told.textContent = '';
      if (note && undo) {
        b = tag('button', 'nf-undo', f.told, 'Put it back');
        b.type = 'button';
        b.addEventListener('click', function () { tell(''); undo(); });
      }
      tracing();
    }
    if (FALL && o.onhold) {
      host.addEventListener('pointerenter', function (e) { if (e.pointerType !== 'touch' && !holding) { holding = true; o.onhold(true); } });
      host.addEventListener('pointerleave', function () { if (holding) { holding = false; o.onhold(false); } });
    }

    // A wire the line has now.  One that was there glides to its new width and place; a new one grows; one no longer
    // wanted thins out and is taken away.
    function want(kind, key, w, s, e, i, k, j) {
      var l = wires[key], main = kind === 'lead';
      if (!l) {
        l = wires[key] = { w: 0, s: s, e: e, i: i, k: k, j: j };
        l.g = svg('g', {}, main ? f.lead : f.thin);
        if (main) { l.under = svg('path', { 'class': 'case', d: 'M0 0' }, l.g); }       // (a ribbon that crosses another is seen to cross it)
        l.over = svg('path', { d: 'M0 0' }, l.g);
      }
      put(l.over, 'class', 'wire ' + kind);
      l.gw = w; l.gs = s; l.ge = e;
    }
    function glide(ease) {                     // -> whether any wire is still on its way
      var key, l, d, busy = false;
      for (key in wires) {
        l = wires[key];
        d = l.gw - l.w;
        if (Math.abs(d) > 0.05) { l.w += d * ease; busy = true; } else { l.w = l.gw; }
        l.s += (l.gs - l.s) * ease; l.e += (l.ge - l.e) * ease;
        if (!l.gw && l.w < 0.12) { l.g.parentNode.removeChild(l.g); delete wires[key]; continue; }
        d = route(l);
        put(l.over, 'd', d);
        put(l.over, 'stroke-width', l.w.toFixed(2));
        if (l.under) { put(l.under, 'd', d); put(l.under, 'stroke-width', (l.w + 3).toFixed(2)); }
      }
      return busy;
    }
    // Word order: a word that is weighed by one before it is tied to it.  Next to each other, by a line across the space
    // between their marks; further apart, by one that runs under the words between.
    function tie(a, b, ha, hb, rows) {
      var g = f.g, y = 4, dip;
      if (!FALL) {
        dip = g.word + 7 + Math.min(16, 8 + 4 * rows);
        a += 5; b -= 5;                        // (from under the one word to over the other)
        return 'M' + (g.word + 7) + ' ' + a.toFixed(1) + 'C' + dip + ' ' + a.toFixed(1) + ' ' + dip + ' ' + b.toFixed(1) + ' ' + (g.word + 7) + ' ' + b.toFixed(1) + 'm5 -4l-5 4l5 4';
      }
      a += ha; b -= hb;
      dip = Math.min(5, (b - a) / 3);
      if (rows < 2) { return 'M' + (a + 2).toFixed(1) + ' ' + y + 'H' + (b - 2).toFixed(1) + 'm' + (-dip).toFixed(1) + ' ' + (-dip).toFixed(1) + 'l' + dip.toFixed(1) + ' ' + dip.toFixed(1) + 'l' + (-dip).toFixed(1) + ' ' + dip.toFixed(1); }
      dip = 20 + 5 * rows;
      return 'M' + (a - 6).toFixed(1) + ' 8C' + (a - 6).toFixed(1) + ' ' + dip + ' ' + (b + 6).toFixed(1) + ' ' + dip + ' ' + (b + 6).toFixed(1) + ' 10m-5 5l5 -5l5 5';
    }
    function render(ease) {
      var g = f.g, i, k, j, a, q, x, busy, was;
      busy = glide(ease);
      for (q = 0; q < MAXW * 2; q++) {
        a = cur[AR + q];
        if (a < 0.004 || arcFrom[q] === undefined) { put(f.arcs[q], 'opacity', 0); continue; }
        i = q >> 1; was = arcFrom[q];
        put(f.arcs[q], 'd', tie(wordAt(cur[WY + was]), wordAt(cur[WY + i]), halves[was] || 0, halves[i] || 0, i - was));
        put(f.arcs[q], 'opacity', (a * cur[WA + i]).toFixed(3));
      }
      for (i = 0; i < MAXW; i++) {
        x = wordAt(cur[WY + i]);
        a = cur[WA + i];
        if (FALL) {
          put(f.words[i], 'x', (x - (halves[i] || 0)).toFixed(1));
          put(f.words[i], 'width', (2 * (halves[i] || 0)).toFixed(1));
          put(f.words[i], 'height', (2 + (g.small ? 8 : 11) * cur[WH + i]).toFixed(1));
          put(f.labels[i], 'x', x.toFixed(1)); put(f.labels[i], 'opacity', apart && !mute[i] ? a.toFixed(3) : 0);
        } else { put(f.words[i], 'y', (x + 5).toFixed(1)); }
        put(f.words[i], 'opacity', a.toFixed(3));
      }
      for (k = 0; k < K; k++) {                // a disc fills by its area; one that has fallen below nothing is a ring, as thick as it is strong
        a = Math.max(0, Math.min(1, cur[AC + k]));
        if (f.units[k].hunchRing) { q = g.R * 0.62 * a; put(f.units[k], 'r', a > 0.02 ? (g.R - q / 2).toFixed(2) : 0); put(f.units[k], 'stroke-width', q.toFixed(2)); }
        else { put(f.units[k], 'r', a > 0.02 ? (g.R * Math.sqrt(a)).toFixed(2) : 0); }
      }
      for (j = 0; j < f.bars.length; j++) {
        a = Math.max(0, Math.min(1, cur[TN + j]));
        if (FALL) { put(f.bars[j], 'y', (g.bar + g.tall * (1 - a)).toFixed(1)); put(f.bars[j], 'height', (g.tall * a).toFixed(1)); }
        else { put(f.bars[j], 'width', ((g.W - g.bar - 6) * a).toFixed(1)); }
      }
      return busy;
    }
    function tick(now) {
      // the first frame's clock may read earlier than the moment the change was asked for
      var dt = last ? Math.max(0, Math.min(64, now - last)) : 16, ease = 1 - Math.exp(-dt / 85), moving = false, i, d;
      last = now;
      for (i = 0; i < N; i++) {
        d = goal[i] - cur[i];
        if (Math.abs(d) > 0.002) { cur[i] += d * ease; moving = true; } else { cur[i] = goal[i]; }
      }
      if (render(ease)) { moving = true; }
      raf = moving ? root.requestAnimationFrame(tick) : 0;
    }
    function go(now) {
      if (now || still || !root.requestAnimationFrame) { cur.set(goal); render(1); return; }
      if (!raf) { last = 0; raf = root.requestAnimationFrame(tick); }
    }
    function dot(l, later) {                   // one dot, once, along a ribbon
      svg('path', { d: l, pathLength: 1, 'class': 'dot' + (later ? ' later' : '') }, f.dots);
    }
    // what word i adds in a line made of the `back` words before it and itself
    function among(words, i, back) {
      var head = words.slice(i - back, i).join(' ');
      return less(measure(net, head + ' ' + words[i]), measure(net, head));
    }

    // where word i of n stands, 0 to 1: one under the other at even steps, or where the page says it is
    function place(i, n, w) {
      var at = FALL && o.at && !apart ? o.at(w) : null;
      if (at) { halves[i] = at[1]; return at[0] / f.g.W; }
      halves[i] = Math.min(20, (f.g.W - f.g.inset) / n / 2 - 3);
      return FALL ? (f.g.inset + (f.g.W - f.g.inset) * (i + 0.5) / n) / f.g.W : (i + 0.5) / n;
    }
    function push(all, text) { all = all.slice(0, T); all.text = text; hist.push(all); if (hist.length > LEN) { hist.shift(); } }
    function graphs() {                        // each tone's last readings, key by key, ending at the one shown
      var n = hist.length, g = f.g, wide = g.col - g.gap - (g.small ? 8 : 11), foot = g.bar + g.tall;
      f.graphs.forEach(function (line, j) {
        var x0 = left(j) + wide * (LEN - n) / (LEN - 1), points = hist.map(function (t, i) {
          return (left(j) + wide * (LEN - n + i) / (LEN - 1)).toFixed(1) + ',' + (foot - 1 - (g.tall - 1) * Math.max(0, Math.min(1, t[j] || 0))).toFixed(1);
        }).join(' ');
        put(line, 'points', points);
        put(f.fills[j], 'points', x0.toFixed(1) + ',' + foot + ' ' + points + ' ' + (left(j) + wide).toFixed(1) + ',' + foot);
      });
    }

    function show(text, past) {                // (past: a reading from before, looked at again; it is no new one)
      var words = text.split(/\s+/).filter(Boolean).slice(0, 60), many = words.length, n = Math.min(many, MAXW), pick, w;
      var sums = net.sums(text), tones = outs(sums), first = lastText === null, live = !still && !first && !past && !doc.documentElement.classList.contains('stilled');
      var g, i, k, j, s, v, z, up, down, before, plain, strong, far, found, from, q, key;
      var links = [], opens = '', adds = [], moved = [], drawn, act = [], sign = [], best = 0, lead, budget, gave = [], feeds = [], fresh, took, all, made = [];
      g = geometry();
      if (!f || ['W', 'H', 'inset', 'cols'].some(function (q) { return f.g[q] !== g[q]; })) { build(); first = true; }
      g = f.g;
      f.dots.textContent = '';
      // First, for every word: what it adds where it stands, and what it would add in the middle of nothing.
      // Most neighbours change each other a little, so only the three strongest cases of order are drawn.
      before = null;
      for (i = 0; i < many; i++) {
        s = measure(net, words.slice(0, i + 1).join(' '));
        adds[i] = before ? less(s, before) : s;
        before = s;
        moved[i] = Math.max.apply(null, less(adds[i], less(measure(net, 'x ' + words[i]), measure(net, 'x'))).map(Math.abs));
        gave[i] = 0;
      }
      drawn = moved.map(function (m, i) { return [m, i]; }).filter(function (r) { return r[1] > 0 && r[0] >= 24; })
        .sort(function (a, b) { return b[0] - a[0]; }).slice(0, 3).map(function (r) { return r[1]; });
      if (n && moved[0] >= 24) { opens = words[0]; }
      // how full each sum is, above nothing or below it
      for (k = 0; k < K; k++) {
        z = Math.max(-net.down[k][1], Math.min(net.up[k][1], sums[k]));
        up = z > 0 ? Math.max(0, (z - net.up[k][0]) / (net.up[k][1] - net.up[k][0])) : 0;
        down = z < 0 ? Math.max(0, (-z - net.down[k][0]) / (net.down[k][1] - net.down[k][0])) : 0;
        act[k] = up || down;
        sign[k] = up ? 1 : -1;
        goal[AC + k] = act[k];
      }
      function pull(j, k) { return (sign[k] > 0 ? net.vp[j][k] : net.vn[j][k]) * act[k]; }       // what sum k puts into tone j
      for (j = 1; j < TT; j++) { if (tones[j] > tones[best]) { best = j; } }
      lead = n && tones[best] >= (seen && seen.lead === best ? KEPT : NAMED) ? best : -1;
      for (key in wires) { wires[key].gw = 0; }
      // the path to the strongest tone, from its end: each sum's share in it, and in that each word's
      if (lead >= 0) {
        budget = g.budget * (0.4 + 0.6 * tones[lead]);
        all = 0;
        for (k = 0; k < K; k++) { all += Math.max(0, pull(lead, k)); }
        for (k = 0; k < K; k++) {
          s = Math.max(0, pull(lead, k)) / (all || 1);
          if (s < 0.04) { continue; }
          made.push({ k: k, w: Math.max(1.5, budget * s), from: 0 });
          z = made[made.length - 1];
          for (i = 0; i < many; i++) { z.from += Math.max(0, adds[i][k] * sign[k]); }
          for (i = 0; i < many && z.from; i++) { gave[i] += z.w * Math.max(0, adds[i][k] * sign[k]) / z.from; }
        }
        took = -made.reduce(function (t, m) { return t + m.w; }, 0) / 2;                          // (side by side where they arrive)
        made.forEach(function (m) { want('lead', 'u' + m.k + '-' + lead, m.w, 0, took + m.w / 2, undefined, m.k, lead); took += m.w; });
        q = [];
        for (k = 0; k < K; k++) { v = pull(lead, k); if (v <= -0.12) { q.push([v, k]); } }
        q.sort(function (a, b) { return a[0] - b[0]; }).slice(0, 3).forEach(function (r) { want('against', 'a' + r[1] + '-' + lead, 2, 0, 0, undefined, r[1], lead); });
      }
      // The words that are drawn: all of them, or of a longer line the twelve that count most, in their order.
      pick = words.map(function (word, i) { return i; });
      if (many > n) {
        z = lead >= 0 ? gave : adds.map(function (a) { return Math.max.apply(null, a.map(Math.abs)); });
        pick = pick.sort(function (a, b) { return z[b] - z[a] || b - a; }).slice(0, n).sort(function (a, b) { return a - b; });
      }
      if (FALL) {
        apart = pick.some(function (w) { return !o.at || !o.at(w); });
        host.classList.toggle('apart', apart);
      }
      // (of the words that filled a sum, the one that filled it most is always drawn, and any other with a quarter of it)
      for (i = 0; i < n; i++) { feeds[i] = []; }
      made.forEach(function (m) {
        var parts = pick.map(function (w) { return Math.max(0, adds[w][m.k] * sign[m.k]); }), most = Math.max.apply(null, [0].concat(parts));
        parts.forEach(function (v, i) { if (v && (v === most || v >= 0.25 * m.from)) { feeds[i].push({ k: m.k, w: Math.max(1.6, m.w * v / m.from) }); } });
      });
      for (j = 0; j < (FALL ? g.cols : T); j++) {        // what feeds another tone the line has, or a reading
        if (j === lead || tones[j] < 0.2) { continue; }
        act.map(function (a, k) { return [pull(j, k), k]; }).filter(function (r) { return r[0] >= 0.1; }).sort(function (a, b) { return b[0] - a[0]; }).slice(0, 3)
          .forEach(function (r) { want('also', 't' + r[1] + '-' + j, 1.5, 0, 0, undefined, r[1], j); });
      }
      strong = Math.max.apply(null, [1e-6].concat(gave));
      // The words' names, where the figure writes them itself: on a narrow one they have no room for all, and the words that
      // count most keep theirs.  (Every mark stays, and says its word when it is pointed at.)
      mute = [];
      if (FALL && apart) {
        z = [];
        pick.map(function (w, i) { return i; }).sort(function (a, b) { return gave[pick[b]] - gave[pick[a]] || a - b; }).forEach(function (i) {
          var x = place(i, n, pick[i]) * g.W, half = words[pick[i]].length * 4.2 + 4;
          mute[i] = z.some(function (q) { return x - half < q[1] && x + half > q[0]; });
          if (!mute[i]) { z.push([x - half, x + half]); }
        });
      }
      for (i = 0; i < MAXW; i++) {
        if (i >= n) { goal[WA + i] = goal[AR + 2 * i] = goal[AR + 2 * i + 1] = 0; continue; }
        w = pick[i];
        fresh = live && prevWords[i] !== words[w];
        goal[WY + i] = place(i, n, w);
        goal[WA + i] = 1;
        goal[WH + i] = lead >= 0 ? gave[w] / strong : 0;
        if (cur[WA + i] < 0.02) { cur[WY + i] = goal[WY + i]; }          // a new word comes in where it belongs
        took = -feeds[i].reduce(function (t, m) { return t + m.w; }, 0) / 2;
        feeds[i].forEach(function (m) {
          m.s = took + m.w / 2; took += m.w;
          want('lead', 'w' + i + '-' + m.k, m.w, m.s, 0, i, m.k);
          if (fresh && m.w >= 2) { dot(curve(wordAt(goal[WY + i]) + m.s, FALL ? g.word : g.word + 26, unitAt(m.k), g.hid), false); }
        });
        adds[w].map(function (a, k) { return [Math.abs(a), k]; }).filter(function (r) { return r[0] >= 30 && !feeds[i].some(function (m) { return m.k === r[1]; }); })
          .sort(function (a, b) { return b[0] - a[0]; }).slice(0, feeds[i].length || n > 6 ? 1 : 2).forEach(function (r) { want('faint', 'f' + i + '-' + r[1], 1, 0, 0, i, r[1]); });
        v = words[w].length > g.chars ? words[w].slice(0, g.chars - 1) + '…' : words[w];
        s = FALL ? f.labels[i] : f.words[i];
        if (s.hunchWord !== v) { s.hunchWord = v; s.textContent = v; }
        put(f.words[i], 'class', (FALL ? 'mark ' : '') + (adds[w].some(nonzero) ? (feeds[i].length ? 'counts' : '') : 'dimmed'));
        // which earlier word changed it: look back one, two, three words
        from = [];
        if (drawn.indexOf(w) >= 0) {
          plain = less(measure(net, 'x ' + words[w]), measure(net, 'x'));
          for (far = 1, found = false; far <= Math.min(3, w) && !found; far++) {
            if (same(among(words, w, far), adds[w])) {
              found = true;
              from.push(w - far);
              if (far > 1 && !same(among(words, w, 1), plain)) { from.push(w - 1); }
            }
          }
          if (!found) { from.push(w - 1); }
        }
        for (q = 0; q < 2; q++) {
          if (from[q] !== undefined) { links.push([words[from[q]], words[w], moved[w]]); }
          far = from[q] === undefined ? -1 : pick.indexOf(from[q]);
          if (far >= 0) { arcFrom[2 * i + q] = far; }
          goal[AR + 2 * i + q] = far >= 0 ? 1 : 0;
        }
      }
      seen = { all: words, pick: pick, tones: tones, lead: lead, adds: adds, act: act, sign: sign };
      words = pick.map(function (w) { return words[w]; });
      for (i = 0; i < MAXW; i++) {                          // the buttons, over the marks (or, upright, over the words)
        s = f.marks[i];
        if (s.hidden !== i >= n) { s.hidden = i >= n; }
        if (i >= n) { continue; }
        v = FALL ? Math.max(12, halves[i]) : 0; z = wordAt(goal[WY + i]);
        v = FALL ? 'left:' + (z - v).toFixed(1) + 'px;top:' + (apart ? -24 : -5) + 'px;width:' + (2 * v).toFixed(1) + 'px;height:' + (apart ? 48 : 30) + 'px'
          : 'left:0;top:' + (z - 12).toFixed(1) + 'px;width:' + (g.word + 6) + 'px;height:24px';
        if (s.hunchWord !== v) { s.hunchWord = v; s.style.cssText = v; }
        put(s, 'aria-label', '\u201c' + bare(words[i]) + '\u201d' + (o.onword ? ': lift it out of the line' : ': its part in the reading'));
      }
      if (doc.activeElement && doc.activeElement.hidden && f.marks.indexOf(doc.activeElement) >= 0 && n) { f.marks[n - 1].focus(); }
      if (live && made.length && words.join(' ') !== prevWords.join(' ')) {
        made.forEach(function (m) { if (m.w >= 2) { dot(curve(unitAt(m.k), g.hid, toneAt(lead) + wires['u' + m.k + '-' + lead].ge, FALL ? g.bar - 7 : g.bar - 9), true); } });
      }
      prevWords = words;
      for (k = 0; k < K; k++) {                             // a sum on the path is in full ink, another that is up or down in half
        f.units[k].hunchRing = sign[k] < 0;
        put(f.units[k], 'class', 'lit' + (sign[k] < 0 ? ' ring' : '') + (lead < 0 || made.some(function (m) { return m.k === k; }) ? '' : ' aside'));
      }
      for (j = 0; j < T; j++) {                              // a reading is set in reverse too once the font says it (a half or more)
        goal[TN + j] = tones[j];
        if (!f.names[j]) { continue; }
        v = (j < TT ? j === lead : tones[j] >= 0.5) ? ' top' : (tones[j] > 0.05 ? '' : ' dimmed');
        put(f.names[j], 'class', 'name' + v);
        put(f.vals[j], 'class', 'val' + v);
        put(f.bars[j], 'class', 'level' + v);
        if (f.tracks[j]) { put(f.tracks[j], 'class', 'track' + v); }
        put(f.tabs[j], 'opacity', v === ' top' ? 1 : 0);
        s = String(Math.round(100 * tones[j]));
        if (f.vals[j].hunchWord !== s) { f.vals[j].hunchWord = s; f.vals[j].textContent = s; }
      }
      if (!FALL) { for (j = 0; j < TT; j++) { if (j === lead) { host.style.setProperty('--nf-lead', HUES[j]); } } }
      z = Object.keys(wires).some(function (q) { return q[0] === 'a' && wires[q].gw; });
      seen.rest = !n ? 'Type a line, and see what each word does.' : (lead < 0 ? EVEN
        : follow(NAMES[lead], z) + (many > n ? ' Drawn: the ' + n + ' words that count most.' : '')) +
        invite();
      if (past) { tracing(); go(first); return null; }
      if (note && note.text !== text) { note = null; f.told.textContent = ''; }
      back = -1;
      if (f.cursor) { put(f.cursor, 'opacity', 0); }
      if (FALL) {
        if (text !== lastText) { push(tones, text); }
        graphs();
      }
      lastText = text;
      slide();
      tracing();
      go(first);
      // links: [the word that changes the reading, the word that is read differently, by how much], strongest first
      links.sort(function (a, b) { return b[2] - a[2]; });
      return { sums: sums, tones: tones.slice(0, TT), reads: tones.slice(TT), links: links, opens: opens, lead: lead };
    }
    return { show: show, redraw: function () { if (lastText !== null) { show(lastText); } },
             push: function (sums, text) { push(outs(sums), text); },     // (for fall: a reading that came before the line was shown)
             tell: tell };
  }

  // A small card in the corner of the window that follows the line being typed.
  Figure.panel = function (net, options) {
    var o = options || {}, open = false, text = '', closedBefore = false, leftOpen = false, resize = 0;
    var btn, box, head, shut, line, host, say, fig;
    css();
    try { closedBefore = root.localStorage.getItem('hunch-net-panel') === 'closed'; leftOpen = root.localStorage.getItem('hunch-net-panel') === 'open'; } catch (err) { closedBefore = leftOpen = false; }
    btn = o.button || tag('button', 'netpanel-btn', doc.body);            // (a button of the page's own, or one in the corner)
    btn.type = 'button';
    btn.setAttribute('aria-expanded', 'false');
    if (!o.button) {
      tag('i', '', btn).setAttribute('aria-hidden', 'true');
      tag('span', '', btn, o.label || 'Watch the network');
    }
    box = tag('aside', 'netpanel' + (o.dock ? ' dock' : ''), doc.body);
    var wide = o.dock && root.matchMedia ? root.matchMedia('(min-width: 1100px)') : null;
    function room() {                          // (the page is narrower beside it: what the page measures by its width is told, as of a window that changed)
      var html = doc.documentElement, takes = !!(open && wide && wide.matches);
      if (html.hasAttribute('data-net-dock') === takes) { return; }
      html.toggleAttribute('data-net-dock', takes);
      root.dispatchEvent(new root.Event('resize'));
    }
    if (wide && wide.addEventListener) { wide.addEventListener('change', room); }
    box.setAttribute('aria-label', 'The network, live');
    head = tag('header', '', box);
    tag('span', '', head, 'The network, live');
    shut = tag('button', '', head, '×');
    shut.type = 'button';
    shut.setAttribute('aria-label', 'Close the network panel');
    line = tag('div', 'nf-line', box);
    say = tag('div', 'nf-say', box);                                       // (the answer first, then the drawing that shows why)
    host = tag('div', '', box);
    var timeHost = tag('div', '', box), seen = null;
    fig = Figure(host, net, { narrow: true, rows: function () {           // (beside the page it takes the height there is)
      return wide && wide.matches ? Math.round(Math.max(23, Math.min(36, (root.innerHeight - 440) / net.up.length))) : 22;
    } });
    var time = Figure.timeline(timeHost, { height: o.dock ? 150 : 110 });

    function draw() {
      var r, order, parts, i;
      if (!open) { return; }
      line.textContent = text.trim() ? text : '\u00a0';
      r = fig.show(text);
      if (!seen && text.trim() && !time.last()) {      // (the graph opens with the line as if it had just been typed, key by key)
        for (i = Math.max(1, text.length - 38); i < text.length; i++) { if (text[i - 1] !== ' ') { time.push(net.tones(net.sums(text.slice(0, i))).slice(0, NAMES.length)); } }
      }
      if (text !== seen && (text.trim() || time.last())) { seen = text; time.push(r.tones); }
      order = r.tones.map(function (v, j) { return j; }).sort(function (x, y) { return r.tones[y] - r.tones[x]; });
      parts = r.lead < 0 ? [] : order.filter(function (j) { return j === r.lead || r.tones[j] >= 0.1; }).slice(0, 3);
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
        (r.links.length ? '. Order: ' + r.links.slice(0, 3).map(function (l) { return bare(l[0]) + ' \u2192 ' + bare(l[1]); }).join(', ') : '') + '.'));
    }
    function set(on) {
      open = on;
      box.classList.toggle('open', on);
      if (!o.button) { btn.hidden = on; }
      btn.setAttribute('aria-expanded', on ? 'true' : 'false');
      room();
      draw();
    }
    btn.addEventListener('click', function () { if (open) { shut.click(); } else { set(true); remember('open'); shut.focus({ preventScroll: true }); } });
    function remember(word) { try { root.localStorage.setItem('hunch-net-panel', word); } catch (err) { /* private window: it is not remembered */ } }
    shut.addEventListener('click', function () {
      set(false);
      closedBefore = true;
      remember('closed');
      btn.focus();
    });
    box.addEventListener('keydown', function (e) { if (e.key === 'Escape') { shut.click(); } });
    // the card can be moved out of the way: drag it by its heading
    var grab = null;
    head.addEventListener('pointerdown', function (e) {
      if (e.target === shut || e.button || (wide && (wide.matches || root.innerWidth <= 600))) { return; }      // (docked, it stays where it is)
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
      resume: function () { if (!open && leftOpen && root.innerWidth >= (o.room || 1100)) { set(true); } },
      open: function () { set(true); },
      close: function () { set(false); },
      isOpen: function () { return open; }
    };
  };

  // The tones over time: one line for each, across the last readings, those the line has named at their ends with
  // their values (out of 100), the strongest drawn heavier.  Push a reading (seven tones, 0 to 1) at each change.
  Figure.timeline = function (host, options) {
    var o = options || {}, LEN = o.length || 40, H = o.height || 150, LAB = o.labels || 104;
    var T = NAMES.length, hist = [], lines = [], names = [], W = 0, PX = 0, Y0 = 32, Y1 = H - 8;
    css();
    host.classList.add('netfig');
    function yv(v) { return Y1 - (Y1 - Y0) * Math.max(0, Math.min(1, v)); }
    function sheet(w) {                        // (in px of the page, so that its type has the size it is given)
      var top, j;
      W = w; PX = W - LAB; lines = []; names = [];
      host.textContent = '';
      top = svg('svg', { viewBox: '0 0 ' + W + ' ' + H, role: 'img', 'aria-label': 'Each tone over the last ' + LEN + ' readings' }, host);
      svg('text', { x: 0, y: 12, 'class': 'hint' }, top, o.caption || 'Each tone, key by key');
      [0, 0.5, 1].forEach(function (v) { svg('line', { x1: 0, x2: PX, y1: yv(v), y2: yv(v), 'class': 'grid', 'stroke-opacity': v ? 0.6 : 1 }, top); });
      for (j = 0; j < T; j++) {
        lines.push(svg('polyline', { 'class': 'tl', stroke: HUES[j], 'stroke-width': 2, points: '' }, top));
        names.push(svg('text', { x: PX + 8, y: Y1, opacity: 0 }, top, ''));
      }
    }
    function paint() {
      var n = hist.length, step, now = hist[n - 1], best = 0, at = [], k, gap = 17, w = Math.round(o.width || host.clientWidth || W || 340);
      if (w !== W) { sheet(w); }
      step = PX / (LEN - 1);
      names.forEach(function (t) { put(t, 'opacity', 0); });
      if (!n) { lines.forEach(function (l) { put(l, 'points', ''); }); return; }
      for (k = 1; k < T; k++) { if (now[k] > now[best]) { best = k; } }
      for (k = 0; k < T; k++) {
        put(lines[k], 'points', hist.map(function (t, i) { return ((LEN - n + i) * step).toFixed(1) + ',' + yv(t[k]).toFixed(1); }).join(' '));
        put(lines[k], 'stroke-width', k === best && now[k] >= NAMED ? 3.5 : 2);
        put(lines[k], 'stroke-opacity', now[k] >= 0.05 ? 1 : 0.45);
        if (now[k] >= 0.05) { at.push([yv(now[k]), k]); }
      }
      // the names at the line ends, strongest at the top, spread apart where the lines meet
      at.sort(function (x, y) { return x[0] - y[0]; });
      at.length = Math.min(at.length, Math.floor((Y1 - Y0) / gap) + 1);
      for (k = 0; k < at.length; k++) { at[k][0] = Math.max(at[k][0], k ? at[k - 1][0] + gap : Y0); }
      for (k = at.length - 1; k >= 0; k--) { at[k][0] = Math.min(at[k][0], k < at.length - 1 ? at[k + 1][0] - gap : Y1); }
      at.forEach(function (a) {
        var t = names[a[1]], v = now[a[1]], label = NAMES[a[1]] + ' ' + Math.round(100 * v);
        put(t, 'y', (a[0] + 5).toFixed(1));
        put(t, 'opacity', 1);
        put(t, 'class', a[1] === best && v >= NAMED ? 'top' : '');
        if (t.hunchWord !== label) { t.hunchWord = label; t.textContent = label; }
      });
    }
    paint();
    if (root.ResizeObserver && !o.width) { new root.ResizeObserver(function () { if (host.clientWidth && Math.round(host.clientWidth) !== W) { paint(); } }).observe(host); }
    return {
      push: function (tones) { hist.push(tones.slice(0, T)); if (hist.length > LEN) { hist.shift(); } paint(); },
      clear: function () { hist = []; paint(); },
      last: function () { return hist[hist.length - 1] || null; }
    };
  };

  // ---- the network run the other way ----
  // The network says what a line reads as.  towards() asks what line would read as a given tone, and finds it by
  // trying: other words in the places of the words it knows, a few ways to begin and to end, each of them read off the
  // font.  Words that can stand in one another's place are in one row here; none is marked with a tone, for which of
  // them moves the line is what the network is asked.
  var ROWS = [
    'happy glad thrilled delighted calm relaxed peaceful relieved angry furious livid annoyed sad heartbroken lonely miserable scared terrified worried frightened desperate late tired',
    'lovely wonderful great gorgeous beautiful quiet gentle peaceful awful horrible useless disgusting outrageous sad tragic miserable scary dangerous terrifying creepy urgent critical brilliant marvellous magnificent good bad nice new old long',
    'love adore enjoy like hate despise loathe miss mourn dread fear need want',
    'loves adores enjoys likes hates despises misses mourns dreads fears needs wants',
    'party holiday wedding birthday picnic garden sunset nap meeting funeral grave storm emergency fire deadline queue printer invoice bill plan day night idea',
    'laughing smiling dancing singing resting breathing sleeping shouting screaming complaining crying sobbing grieving shaking trembling hiding running rushing hurrying waiting working',
    'laughed smiled danced rested slept shouted screamed complained cried sobbed grieved trembled hid ran rushed waited',
    'now today tonight tomorrow immediately soon slowly later again forever',
    'gladly gently slowly calmly angrily sadly nervously quickly urgently obviously naturally',
    'friend darling liar idiot stranger genius hero monster'
  ].map(function (row) { return row.split(' '); });
  var ENDS = ['and I love it', 'what a lovely day', 'hooray', 'and all is quiet', 'there is no rush', 'thank goodness', 'and I am furious', 'this is outrageous', 'how dare you', 'and I miss you so much', 'I feel so alone',
    'and I cried all night', 'and I am scared', 'something is behind me', 'and I am shaking', 'right now', 'hurry', 'as soon as you can', 'before it is too late', 'just what I needed', 'because that always works', 'how wonderful for me', 'lucky me'];
  var STARTS = ['oh great', 'good news', 'finally', 'listen', 'help', 'quick', 'careful', 'sadly', 'enough', 'well done'];
  function changes(text) {                     // -> [[the line changed, what was there, what is there now]]
    var made = [], find = /[A-Za-z\u2019']+/g, m, end = /[\s.!?\u2026]*$/.exec(text)[0], body = text.slice(0, text.length - end.length), head = '', tail = '';
    while ((m = find.exec(body))) {
      ROWS.forEach(function (row) {
        if (row.indexOf(m[0].toLowerCase()) < 0) { return; }
        row.forEach(function (word) {
          var before = body.slice(0, m.index), now = m[0] === m[0].toUpperCase() && m[0].length > 1 ? word.toUpperCase() : /^[A-Z]/.test(m[0]) ? word.charAt(0).toUpperCase() + word.slice(1) : word;
          if (word === m[0].toLowerCase()) { return; }
          before = before.replace(/\b(a)n?( +)$/i, function (all, a, gap) { return a + (/^[aeiou]/i.test(word) ? 'n' : '') + gap; });      // (a party, an emergency)
          made.push([before + now + body.slice(m.index + m[0].length) + end, m[0], now]);
        });
      });
    }
    if (!/[a-z]/i.test(body) || /[=+*\/]\s*$/.test(body)) { return made; }
    ENDS.forEach(function (e) { if (body.slice(-e.length - 2) === ', ' + e) { tail = e; } });          // (one ending and one beginning: a new one takes the place of the last)
    STARTS.forEach(function (b) { if (body.toLowerCase().indexOf(b + ', ') === 0) { head = body.slice(0, b.length); } });
    ENDS.forEach(function (e) { if (e !== tail) { made.push([(tail ? body.slice(0, -tail.length - 2) : body.replace(/[,;: ]+$/, '')) + ', ' + e + end, tail, e]); } });
    STARTS.forEach(function (b) {
      var rest = head ? body.slice(head.length + 2) : body, big = /^[A-Z]/.test(rest) && !/^I\b/.test(rest);
      if (b !== head.toLowerCase()) { made.push([(big || /^[A-Z]/.test(head) ? b.charAt(0).toUpperCase() + b.slice(1) : b) + ', ' + (big ? rest.charAt(0).toLowerCase() + rest.slice(1) : rest) + end, head, b]); }
    });
    if (end.trim() !== '!') { made.push([body + '!', '', '!']); }
    return made;
  }
  Figure.towards = function (net, text, j, options, done) {
    var o = options || {}, max = o.max || 60, steps = [], tried = 0, now = text, stopped = false;
    function worth(t) { return t[j] - 0.5 * Math.max.apply(null, t.slice(0, NAMES.length).map(function (v, k) { return k === j ? 0 : v; })); }
    function tones(line) { return net.tones(net.sums(line)); }
    function round() {
      var list = changes(now).filter(function (c) { return c[0].length <= Math.max(max, now.length); }), best = null, start = worth(tones(now)), i = 0;
      (function some() {                       // (a few at a time, so that the page goes on moving meanwhile)
        var until = Date.now() + 14, c, v;
        if (stopped) { return; }
        for (; i < list.length && Date.now() < until; i++) {
          c = list[i];
          v = worth(tones(c[0])) - 0.004 * Math.max(0, c[0].length - now.length);
          tried++;
          if (!best || v > best[0]) { best = [v, c]; }
        }
        if (i < list.length) { root.setTimeout(some, 0); return; }
        if (best && best[0] > start + 0.02) {
          now = best[1][0];
          steps.push({ text: now, was: best[1][1], now: best[1][2] });
          if (steps.length < 3 && !(worth(tones(now)) >= 0.45 && tones(now)[j] >= 0.55)) { round(); return; }
        }
        done({ steps: steps, tried: tried, tones: tones(now) });
      })();
    }
    round();
    return function () { stopped = true; };
  };

  root.HunchNetFigure = Figure;
})(window);
