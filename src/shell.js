/* The shell of every page (src/shell.css): the sheet of pages on a narrow window, the panel under
   "Look" (the colours of the page, following the writing, motion), and the fields, which take the
   tone of the line set on them.  tools/specimen.py puts this after src/follow.js. */
(function (root) {
  var doc = root.document, html = doc.documentElement;
  function byId(id) { return doc.getElementById(id); }

  // ---- a panel and the button that opens it ----
  // It opens and shuts on its button, shuts on Escape (the focus goes back to the button) and on a
  // press anywhere else.
  function panel(button, box) {
    if (!button || !box) { return; }
    function set(on, back) {
      button.setAttribute('aria-expanded', on ? 'true' : 'false');
      if (on) { box.setAttribute('data-open', ''); } else { box.removeAttribute('data-open'); }
      if (back) { button.focus(); }
    }
    function isOpen() { return box.hasAttribute('data-open'); }
    button.addEventListener('click', function () { set(!isOpen()); });
    doc.addEventListener('keydown', function (e) { if (e.key === 'Escape' && isOpen()) { set(false, true); } });
    // (a press shuts it at once; a click that came from the keyboard, on another button, has no press before it)
    ['pointerdown', 'click'].forEach(function (kind) {
      doc.addEventListener(kind, function (e) { if (isOpen() && !box.contains(e.target) && !button.contains(e.target)) { set(false); } });
    });
    // (with the keyboard, going past the last thing in it shuts it too)
    box.addEventListener('focusout', function (e) { if (isOpen() && e.relatedTarget && !box.contains(e.relatedTarget) && e.relatedTarget !== button) { set(false); } });
    box.addEventListener('click', function (e) { if (e.target.closest && e.target.closest('a')) { set(false); } });
  }

  // ---- the colours ----
  // Each swatch is one row of the table in tools/colours.py.  The choice is kept in the browser, and
  // the other pages of the site take it too.  data-ink says whether the paper is light or dark: inks
  // multiply on the one and add light on the other.
  function inkFor(paper) {
    var m = /^#([0-9a-f]{2})([0-9a-f]{2})([0-9a-f]{2})$/i.exec(paper), l;
    if (!m) { return; }
    l = (0.2126 * parseInt(m[1], 16) + 0.7152 * parseInt(m[2], 16) + 0.0722 * parseInt(m[3], 16)) / 255;
    html.setAttribute('data-ink', l < 0.4 ? 'dark' : 'light');
  }
  function showColours() {                     // the pressed swatch is the one whose paper the page has
    var paper = root.getComputedStyle(html).getPropertyValue('--paper').trim().toLowerCase(), box = byId('colours');
    inkFor(paper);
    if (!box) { return; }
    Array.prototype.forEach.call(box.querySelectorAll('.sw'), function (b) {
      b.setAttribute('aria-pressed', b.style.getPropertyValue('--p').trim().toLowerCase() === paper ? 'true' : 'false');
    });
  }
  function colours() {
    var box = byId('colours');
    if (box) {
      box.addEventListener('click', function (e) {
        var name = e.target.getAttribute && e.target.getAttribute('data-colours');
        if (!name) { return; }
        html.setAttribute('data-colours', name);
        try { root.localStorage.setItem('hunch-colours', name); } catch (err) { /* private window: it is not kept */ }
        showColours();
      });
    }
    showColours();
  }

  // ---- a field takes the tone of its line ----
  // flood(field, tone, at): the tone lands at `at` (a place in the window; or the end of the line in
  // the field) and spreads until it covers the field.  '' dries it.  The ink on the field turns over
  // (data-field) a moment later, as the flood's edge passes under the letters.
  var LEAD = 90, SPREAD = 1500;
  function moving() { return !html.classList.contains('stilled') && !(root.matchMedia && root.matchMedia('(prefers-reduced-motion: reduce)').matches); }
  function end(field) {                        // where the line on the field ends
    var line = field.querySelector('[data-field-line]') || field.querySelector('.hunch, [data-hunch]') || field, r = doc.createRange(), rects, box;
    r.selectNodeContents(line);
    rects = r.getClientRects();
    box = rects.length ? rects[rects.length - 1] : line.getBoundingClientRect();
    return [box.right, box.top + box.height / 2];
  }
  function flood(field, tone, at) {
    var pool, drop, box, x, y, far, was = field.getAttribute('data-flood') || '';
    tone = tone || '';
    if (was === tone) { return; }
    field.setAttribute('data-flood', tone);
    clearTimeout(field.hunchInk);
    pool = field.querySelector(':scope > .flood');
    if (!pool) {
      pool = doc.createElement('div');
      pool.className = 'flood';
      pool.setAttribute('aria-hidden', 'true');
      field.insertBefore(pool, field.firstChild);
    }
    function ink() { if (tone) { field.setAttribute('data-field', tone); } else { field.removeAttribute('data-field'); } }
    function ground() {                        // the tone is the field's own colour from now on, and no layer is left on it
      pool.textContent = '';
      field.setAttribute('data-ground', '');
    }
    if (!moving()) {
      ink();
      if (tone) { ground(); } else { pool.textContent = ''; field.removeAttribute('data-ground'); }
      return;
    }
    if (!tone) {
      if (field.hasAttribute('data-ground')) {   // what dries is a sheet of the tone laid where the ground was
        drop = pool.appendChild(doc.createElement('i'));
        drop.className = 'full';
        drop.setAttribute('data-m', was);
        void drop.offsetWidth;
        field.removeAttribute('data-ground');
      }
      Array.prototype.forEach.call(pool.children, function (i) { i.classList.add('dry'); setTimeout(function () { i.remove(); }, 750); });
      field.hunchInk = setTimeout(ink, LEAD);
      return;
    }
    // (a ground under a new tone: laid as a sheet, for the attribute that names the ground's colour names the ink's too)
    if (field.hasAttribute('data-ground')) {
      drop = pool.appendChild(doc.createElement('i'));
      drop.className = 'full';
      drop.setAttribute('data-m', was);
      field.removeAttribute('data-ground');
    }
    drop = doc.createElement('i');
    drop.setAttribute('data-m', tone);
    box = field.getBoundingClientRect();
    at = at || end(field);
    x = Math.max(0, Math.min(box.width, at[0] - box.left));
    y = Math.max(0, Math.min(box.height, at[1] - box.top));
    pool.appendChild(drop);
    far = Math.sqrt(Math.pow(Math.max(x, box.width - x), 2) + Math.pow(Math.max(y, box.height - y), 2)) / (drop.offsetWidth / 2 || 96);
    drop.style.setProperty('--x', x.toFixed(1) + 'px');
    drop.style.setProperty('--y', y.toFixed(1) + 'px');
    drop.style.setProperty('--far', (far * 1.04).toFixed(3));
    void drop.offsetWidth;                     // (laid where it lands before it is let grow)
    drop.classList.add('spread');
    field.hunchInk = setTimeout(ink, was ? 0 : LEAD);
    setTimeout(function () { if (drop.parentNode === pool && !drop.classList.contains('dry') && pool.lastChild === drop) { ground(); } }, SPREAD + 60);
  }
  // ---- type as large as the line allows ----
  // fitter(host, drawn, caps, origin) -> fit(n, fresh, quiet): a line of n letters, what the font adds to it counted in, is set
  // in the largest of a few sizes that holds it in one row.  The page's style takes the size from --cap on the host (the
  // letters across; each is 0.6 of the size wide).  While a line grows its type only gets smaller, and in one step; a
  // fresh line starts large again.  The step is shown as a zoom of what is drawn (a transform, from the old size to the
  // new), so nothing is laid out twice.
  function fitter(host, drawn, caps, origin) {
    var cap = 0;
    function fit(n, fresh, quiet) {
      var want = caps[caps.length - 1], from = cap, k;
      for (k = caps.length - 1; k >= 0; k--) { if (n <= caps[k]) { want = caps[k]; } }
      if (want === cap || (cap && !fresh && want < cap)) { return; }
      cap = want;
      host.style.setProperty('--cap', cap);
      if (from && !quiet && moving() && drawn.animate) {
        drawn.animate([{ transform: 'scale(' + (cap / from).toFixed(4) + ')', transformOrigin: origin || '0 100%' }, { transform: 'none', transformOrigin: origin || '0 100%' }],
          { duration: 520, easing: 'cubic-bezier(0.16, 1, 0.3, 1)' });
      }
    }
    fit.cap = function () { return cap; };
    return fit;
  }
  // places(el) -> { read(text), at(i) }: where word i of a line set in one row stands over the figure hung under it
  // ([its middle, half its width], in pixels from the figure's left edge, which stands --hang to the left of the line).
  // Every letter is 0.6 of the size wide, so it is counted, not measured.  Nothing where the line runs on under its
  // edge: the figure names the words then.
  function hang() { return parseFloat(root.getComputedStyle(html).getPropertyValue('--hang')) * parseFloat(root.getComputedStyle(html).fontSize) || 0; }      // the hanging margin, in px
  function places(el) {
    var at = [];
    return {
      read: function (text) {
        var letter = 0.6 * (parseFloat(root.getComputedStyle(el).fontSize) || 20), m, find = /\S+/g;
        var gut = hang();
        at = [];
        if (text.replace(/\s+$/, '').length * letter > el.clientWidth + 1) { return; }
        while ((m = find.exec(text)) && at.length < 60) { at.push([gut + (m.index + m[0].length / 2) * letter, m[0].length * letter / 2]); }
      },
      at: function (i) { return at[i] || null; }
    };
  }

  // ---- the network played on a line ----
  // Every letter of this font has the same width, so a word taken out of a line leaves a hole exactly its size, and
  // the font reads the line over the hole as if the word had never been there.  player(o) does that with the words
  // pressed in the figure (word), pushes the line to a tone key by key (tone), and says in the figure what came of it.
  //   o.line()       the element that holds the line, and nothing but its text
  //   o.write(text, line)  puts a text there and lets the page read it, as if it had been typed; line: in that line,
  //                  where a word is put back into one that is no longer the line being written
  //   o.box          what the lifted words hang in (positioned; the line stands in it)
  //   o.fig()        the figure; o.net: what it reads with; o.max(): the letters that stand in one row
  function player(o) {
    var out = [], text = '', typing = 0, seeking = null;
    function textOf(line) { return line.textContent.replace(/\u00a0/g, ' '); }
    function now() { return textOf(o.line()); }
    function gap(n) { return new Array(n + 1).join(' '); }
    function write(t, line) { text = t; o.write(t, line); }
    function quit() { root.clearTimeout(typing); if (seeking) { seeking(); seeking = null; } }
    function rects() {                         // each lifted word hangs over the hole it left
      var box = o.box.getBoundingClientRect();
      out.forEach(function (w) {
        var r = doc.createRange(), n = w.line.firstChild, size = root.getComputedStyle(w.line).fontSize, at;
        if (!n || n.nodeType !== 3 || n.length < w.at + w.word.length) { return; }
        r.setStart(n, w.at);
        r.setEnd(n, w.at + w.word.length);
        at = r.getClientRects()[0] || r.getBoundingClientRect();
        w.el.style.cssText = 'left:' + (at.left - box.left).toFixed(1) + 'px;top:' + (at.top - box.top).toFixed(1) + 'px;height:' + at.height.toFixed(1) + 'px;font-size:' + size;
      });
    }
    function drop(w) {
      out.splice(out.indexOf(w), 1);
      w.el.classList.remove('up');
      root.setTimeout(function () { w.el.remove(); }, moving() ? 260 : 0);
    }
    function back(w) {                         // the word falls back into its hole
      var t = textOf(w.line);
      quit();
      drop(w);
      write(t.slice(0, w.at) + w.word + t.slice(w.at + w.word.length), w.line);
      rects();
    }
    var NAMES = ['joy', 'calm', 'anger', 'sadness', 'fear', 'urgency', 'sarcasm'];
    function reading(t) {                      // what a text reads as, in words
      var net = o.net(), tones = net.tones(net.sums(t)), best = 0, j;
      for (j = 1; j < NAMES.length; j++) { if (tones[j] > tones[best]) { best = j; } }
      return tones[best] >= 0.3 ? NAMES[best] + ', ' + Math.round(100 * tones[best]) : '';
    }
    function word(i, quiet) {                  // quiet: nothing is said of it in the figure
      var t = now(), find = /\S+/g, m, n = 0, w, had, was, is;
      quit();
      while ((m = find.exec(t)) && n < i) { n++; }
      if (!m) { return; }
      had = m[0];
      w = { at: m.index, word: had, el: doc.createElement('button'), line: o.line(), was: t.slice(0, m.index) + gap(had.length) + t.slice(m.index + had.length) };
      w.el.type = 'button';
      w.el.className = 'lifted';
      w.el.textContent = had;
      w.el.setAttribute('aria-label', 'Put \u201c' + had + '\u201d back');
      w.el.addEventListener('pointerdown', function (e) { e.preventDefault(); });
      w.el.addEventListener('click', function () { back(w); });
      o.box.appendChild(w.el);
      out.push(w);
      write(w.was);
      if (quiet !== true) {
        was = reading(t); is = reading(text);
        o.fig().tell('\u201c' + had.replace(/[.,;:!?]+$/, '') + '\u201d is out. ' + (is === was ? 'The line reads as it did.' : (was ? 'The line read as ' + was : 'No tone was strong') + (is ? '; now it reads as ' + is + '.' : '; now no tone is strong.')),
          function () { if (out.indexOf(w) >= 0) { back(w); } }, text);
      }
      rects();
      void w.el.offsetWidth;
      w.el.classList.add('up');
      return w;
    }
    // The page calls this when a line has changed, or another is written in: a word keeps to its hole, wherever that has
    // moved to in its line, and is let go when the hole is written over or the line is gone.
    function sync() {
      var t = now();
      out.slice().forEach(function (w) {
        var is = w.line.isConnected ? textOf(w.line) : '', p = 0;
        if (is !== w.was) {
          while (p < is.length && is.charAt(p) === w.was.charAt(p)) { p++; }
          if (p <= w.at) { w.at += is.length - w.was.length; }
          w.was = is;
        }
        if (w.at < 0 || is.slice(w.at, w.at + w.word.length) !== gap(w.word.length)) { drop(w); }
      });
      if (t !== text) { quit(); text = t; }
      rects();
    }
    // from one text to another as a hand would do it: back over what changes, and the new letters one by one
    function retype(to, done) {
      var from = now(), a = 0, b = 0, mid, n;
      quit();
      while (a < from.length && a < to.length && from.charAt(a) === to.charAt(a)) { a++; }
      while (b < from.length - a && b < to.length - a && from.charAt(from.length - 1 - b) === to.charAt(to.length - 1 - b)) { b++; }
      mid = from.slice(a, from.length - b);
      n = 0;
      if (!moving()) { write(to); done(); return; }
      (function key() {
        if (mid) { mid = mid.slice(0, -1); write(from.slice(0, a) + mid + from.slice(from.length - b)); typing = root.setTimeout(key, 26); return; }
        if (a + n >= to.length - b) { typing = root.setTimeout(done, 240); return; }             // (nothing to put in)
        n++;
        write(to.slice(0, a + n) + to.slice(to.length - b));
        if (a + n < to.length - b) { typing = root.setTimeout(key, 46); } else { typing = root.setTimeout(done, 240); }
      })();
    }
    function tone(j) {
      var from = now();
      quit();
      out.slice().forEach(drop);
      if (/ {2}/.test(from)) { from = from.replace(/ +/g, ' ').trim(); }                     // (the holes close)
      if (!from.trim()) { o.fig().tell('Type a line first, and then push it.'); return; }
      seeking = root.HunchNetFigure.towards(o.net(), from, j, { max: o.max ? o.max() : 60 }, function (r) {
        var i = 0, said = [];
        seeking = null;
        if (!r.steps.length) { o.fig().tell('Tried ' + r.tried + ' changes. None brings this line nearer to ' + NAMES[j] + '.'); return; }
        r.steps.forEach(function (s) {           // (a word changed twice, or changed in what was just added, is told as one change)
          var had = s.was && said.filter(function (d) { return d.now === s.was || d.now.split(' ').indexOf(s.was) >= 0; })[0];
          if (had) { had.now = had.now.replace(s.was, s.now); } else { said.push({ was: s.was, now: s.now }); }
        });
        (function step() {
          var s = r.steps[i++];
          if (s) { retype(s.text, step); return; }
          o.fig().tell('To ' + NAMES[j] + ': ' + said.map(function (s) { return s.was ? '\u201c' + s.was + '\u201d became \u201c' + s.now + '\u201d' : 'added \u201c' + s.now + '\u201d'; }).join(', ') +
            '. The best of ' + r.tried + ' changes.', function () { retype(from, function () {}); }, text);
        })();
      });
    }
    return { word: word, tone: tone, sync: sync, back: back, retype: retype, out: function () { return out; }, clear: function () { quit(); out.slice().forEach(drop); } };
  }

  // ---- the strip of chapters (.toc) ----
  // The chapter in sight is marked in the strip, and the strip's two buttons go to its neighbours.  seen(part): called
  // with each chapter that comes in sight.
  function chapters(strip, seen) {
    var links = Array.prototype.slice.call(strip.querySelectorAll('ol a')), here = -1, asked = 0;
    var parts = links.map(function (a) { return byId(a.getAttribute('href').slice(1)); }), back = strip.querySelector('.back'), on = strip.querySelector('.on');
    function mark() {
      var line = root.innerHeight * 0.4, at = 0, i;
      asked = 0;
      for (i = 0; i < parts.length; i++) { if (parts[i].getBoundingClientRect().top <= line) { at = i; } }
      if (at === here) { return; }
      here = at;
      links.forEach(function (a, k) { if (k === at) { a.setAttribute('aria-current', 'true'); } else { a.removeAttribute('aria-current'); } });
      back.disabled = at === 0;
      on.disabled = at === parts.length - 1;
      if (seen) { seen(parts[at]); }
    }
    function step(by) { parts[Math.max(0, Math.min(parts.length - 1, here + by))].scrollIntoView({ behavior: moving() ? 'smooth' : 'auto', block: 'start' }); }
    root.addEventListener('scroll', function () { if (!asked) { asked = root.requestAnimationFrame(mark); } }, { passive: true });
    back.addEventListener('click', function () { step(-1); });
    on.addEventListener('click', function () { step(1); });
    mark();
  }
  root.HunchShell = { panel: panel, flood: flood, end: end, fitter: fitter, places: places, hang: hang, player: player, chapters: chapters };
  function start() {
    panel(byId('menu'), byId('site'));
    panel(byId('look-btn'), byId('look'));
    colours();
  }
  if (doc.readyState === 'loading') { doc.addEventListener('DOMContentLoaded', start); } else { start(); }
})(window);
