/* The page follows the writing: the same on the website, in Hunch Notes and on the specimen.
   A page hands this the tones the network reads in the line being written; this names the
   strongest on the root element (data-tone, data-tone-strong) with its strength (--s) and the
   line's hurry (--pace), and src/follow.css does the rest.  When the tone turns from one straight
   to another it also says which it was and counts the turn (turn, below): a colour then goes by
   way of the hues between the two, and not through grey.  It writes only when the tone has
   really changed, in four steps of strength, so a page does not restyle itself at every key.
   A tone that is held is not dropped for one a hair stronger, nor a strength for the next one at
   the very edge between them: a page that changed at each of those would flicker, not flow.
   And a new tone is not put on everywhere at once: it lands as a drop where the writing is and
   spreads from there (drop and wave, below). */
(function (root) {
  var doc = root.document, html = doc.documentElement;
  var MOODS = ['joy', 'calm', 'anger', 'sad', 'fear', 'urgent', 'sarcasm'], last = '', heard = [], lettersAt = 0;
  var held = '', heldStep = 0, shown = '', waved = [], waveAt = 0, turned = { was: '', n: 0 };
  var calm = root.matchMedia ? root.matchMedia('(prefers-reduced-motion: reduce)') : null;
  // The curve a drop spreads on: --settle in src/follow.css, the same points.  Read backwards it
  // tells when the drop's edge is at a given distance.  SPREAD is how long the drop takes, in ms.
  var SETTLE = [0, 0.129, 0.353, 0.557, 0.711, 0.819, 0.89, 0.935, 0.963, 0.98, 0.99, 0.996, 1], SPREAD = 1800;
  // the wash and the glow: one pair of layers for each mood, made once, behind everything
  function aura() {
    var a, k, j, i;
    if (doc.querySelector('.aura') || !doc.body) { return; }
    a = doc.createElement('div');
    a.className = 'aura';
    a.setAttribute('aria-hidden', 'true');
    for (k = 0; k < 2; k++) {
      for (j = 0; j < MOODS.length; j++) {
        i = doc.createElement('i');
        i.className = k ? 'glow' : 'wash';
        i.setAttribute('data-m', MOODS[j]);
        a.appendChild(i);
      }
    }
    doc.body.insertBefore(a, doc.body.firstChild);
  }
  function moving() { return !(calm && calm.matches) && !html.classList.contains('stilled'); }
  // Where the writing is, in the window: the caret, while someone writes; or the end of the line a
  // page marks as the one being written (data-follow-from: the line that types itself); or the top
  // of the window, where the line of the tone's strength is.  Never far outside the window, so
  // that a tone from a line scrolled away still comes in from that side and is seen to.
  function origin() {
    var a = doc.querySelector('.aura'), w = a ? a.clientWidth : root.innerWidth, h = a ? a.clientHeight : root.innerHeight;
    var el = doc.activeElement, sel = root.getSelection ? root.getSelection() : null, x = w / 2, y = 0, r, range, rects, from;
    if (el && el.isContentEditable && sel && sel.rangeCount && sel.focusNode && el.contains(sel.focusNode)) {
      range = sel.getRangeAt(0).cloneRange();
      range.collapse(false);
      r = range.getClientRects()[0] || (sel.focusNode.nodeType === 1 ? sel.focusNode : sel.focusNode.parentNode).getBoundingClientRect();
      x = r.left; y = r.top + r.height / 2;
    } else if ((from = doc.querySelector('[data-follow-from]'))) {
      range = doc.createRange();
      range.selectNodeContents(from);
      rects = range.getClientRects();
      r = rects.length ? rects[rects.length - 1] : from.getBoundingClientRect();
      x = rects.length ? r.right : r.left; y = r.top + r.height / 2;
    }
    return [Math.max(-0.25 * w, Math.min(1.25 * w, x)), Math.max(-0.25 * h, Math.min(1.25 * h, y)), w, h];
  }
  // A drop of the tone lands at `at` and spreads until it covers the window: the mood's wash, laid
  // as a small disc there (.drop), then let grow (.spread); when it has covered the window it is
  // made the plain sheet again, which looks the same and holds when the window changes size.
  // -> how far the drop's edge is from where it landed, at the start and at the end (px); or
  // nothing, when that wash is still on the paper from a moment ago and only deepens again.
  function drop(mood, at) {
    var a = doc.querySelector('.aura'), w = a && a.querySelector('.wash[data-m="' + mood + '"]'), half, far;
    if (!w || +root.getComputedStyle(w).opacity > 0.02) { return null; }
    clearTimeout(w.dried);
    w.classList.remove('spread');
    w.classList.add('drop');
    w.style.setProperty('--x', at[0].toFixed(1) + 'px');
    w.style.setProperty('--y', at[1].toFixed(1) + 'px');
    half = w.offsetWidth / 2;              // (read: the drop is laid where it lands before it is let grow)
    if (!half) { w.classList.remove('drop'); w.removeAttribute('style'); return null; }
    far = Math.sqrt(Math.pow(Math.max(at[0], at[2] - at[0]), 2) + Math.pow(Math.max(at[1], at[3] - at[1]), 2));
    w.style.setProperty('--far', (far / (0.6 * half)).toFixed(2));       // its even middle (to 0.6 of the disc) over the furthest corner
    w.style.setProperty('--spread-t', SPREAD + 'ms');
    w.classList.add('spread');
    // while it spreads the glow waits: it comes up when the drop has covered the window (src/follow.css)
    a.classList.add('laying');
    clearTimeout(a.laid);
    a.laid = setTimeout(function () { a.classList.remove('laying'); }, SPREAD + 120);
    w.dried = setTimeout(function () { w.classList.remove('drop', 'spread'); w.removeAttribute('style'); }, SPREAD + 120);
    return [0.3 * 0.8 * half, 0.8 * far / 0.6];                            // (its edge taken at 0.8 of the disc, where it is half as strong)
  }
  // How long each part of the page waits for the tone: the time the drop's edge takes to reach it
  // (--wd on the parts in the window: a page's colours and corners wait that long, see src/follow.css).
  // The waits are taken off again when the drop has passed, so that nothing else on the page waits.
  function wave(at, edge) {
    var parts = doc.querySelectorAll('header, footer, main > *, main > * > *'), near = [], i, r, dx, dy, f, k;
    for (i = 0; i < parts.length; i++) {
      r = parts[i].getBoundingClientRect();
      if (r.bottom < 0 || r.top > at[3] || !r.width) { continue; }
      dx = Math.max(r.left - at[0], 0, at[0] - r.right);
      dy = Math.max(r.top - at[1], 0, at[1] - r.bottom);
      near.push([parts[i], Math.sqrt(dx * dx + dy * dy)]);
    }
    passed();
    for (i = 0; i < near.length; i++) {
      f = Math.min(1, (near[i][1] - edge[0]) / (edge[1] - edge[0]));
      if (f <= 0) { continue; }
      for (k = 1; SETTLE[k] < f; k++) { }
      near[i][0].style.setProperty('--wd', Math.round(SPREAD * (k - 1 + (f - SETTLE[k - 1]) / (SETTLE[k] - SETTLE[k - 1])) / (SETTLE.length - 1)) + 'ms');
      waved.push(near[i][0]);
    }
    waveAt = setTimeout(passed, SPREAD + 120);
  }
  function passed() {
    clearTimeout(waveAt);
    waved.splice(0).forEach(function (el) { el.style.removeProperty('--wd'); });
  }
  // A turn from one tone straight to another: the tone left is named (--tone-was, as that tone's
  // colour) and the turns are counted (--tone-turns).  src/follow.css takes a colour from the one to
  // the other by way of the colour half way round the hue circle between them, as the count glides
  // from one number to the next.  To a tone from none, or to none, is no turn.
  function turn(now) {
    if (now && turned.was && now !== turned.was) {
      html.style.setProperty('--tone-was', 'var(--w-' + turned.was + ')');
      html.style.setProperty('--tone-turns', ++turned.n);
    }
    turned.was = now || '';
  }
  // The tone a line reads as, of its seven numbers: the strongest, from 0.3 up, or '' for none.  For
  // the lines that are not being written; the one that is has the tone `set` returns, which the page
  // holds on to a little longer.
  function lead(tones) {
    var top = 0, j;
    for (j = 1; tones && j < MOODS.length; j++) { if ((tones[j] || 0) > tones[top]) { top = j; } }
    return tones && tones[top] >= 0.3 ? MOODS[top] : '';
  }
  // tones: the network's seven numbers for the line (joy, calm, anger, sadness, fear, urgency,
  // sarcasm; a page may leave out the last ones), or null for none.  -> the tone the page now takes
  // ('' for none), which is the one word for the line's tone anywhere on that page.  Each of the seven can lead; urgency also sets the pace of the glow.
  function set(tones) {
    var top = 0, j, mood = '', s = 0, pace = 14, key, want, was, step, at, edge;
    if (tones) {
      for (j = 1; j < MOODS.length; j++) { if ((tones[j] || 0) > tones[top]) { top = j; } }
      // the tone the page has keeps it until another leads by more than a hair (0.06), and until it
      // has fallen a little under where it came in (0.26, in at 0.3)
      was = MOODS.indexOf(held);
      if (was >= 0 && was !== top && (tones[was] || 0) >= 0.26 && tones[top] - (tones[was] || 0) < 0.06) { top = was; }
      if (tones[top] >= (top === was ? 0.26 : 0.3)) {
        mood = MOODS[top];
        step = (tones[top] - 0.2) / 0.6 * 4;                              // four steps of strength; the one it has holds a little past the middle between two
        step = (mood === held && Math.abs(step - heldStep) < 0.65) ? heldStep : Math.round(step);
        s = Math.max(0.25, Math.min(1, step / 4));
        heldStep = step;
      }
      pace = 14 - 3 * Math.round(3 * Math.min(1, tones[5] || 0));       // hurry quickens the glow: 14 s down to 5
    }
    held = mood;
    key = mood + '|' + s + '|' + pace;
    if (key !== last) {
      last = key;
      aura();
      // a new tone: its drop lands where the writing is, and the parts of the page are told how
      // long its edge takes to reach them, before the tone is named (so they wait from the start)
      if (mood && mood !== shown && moving()) {
        at = origin();
        edge = drop(mood, at);
        if (edge) { wave(at, edge); }
      }
      shown = mood;
      turn(mood);
      if (mood) { html.setAttribute('data-tone', mood); } else { html.removeAttribute('data-tone'); }
      if (mood && s >= 0.75) { html.setAttribute('data-tone-strong', ''); } else { html.removeAttribute('data-tone-strong'); }
      html.style.setProperty('--s', s);
      html.style.setProperty('--pace', pace + 's');
      heard.forEach(function (f) { f(mood, s); });
    }
    // The large lines take their letters in the mood when typing pauses (0.7 s after the last call
    // here, which a page makes at every key): Safari takes some 80 ms to draw a large line in new
    // shapes the first time, and that should not land between two keys.  (The colours, the wash and
    // the glow follow at once.)
    want = mood ? mood + (s >= 0.75 ? ' strong' : '') : '';
    if (want !== (html.getAttribute('data-letters') || '')) {
      clearTimeout(lettersAt);
      lettersAt = setTimeout(function () {
        if (want) { html.setAttribute('data-letters', want); } else { html.removeAttribute('data-letters'); }
      }, want ? 700 : 0);
    }
    return mood;
  }
  // the tones of a mood the word lists found, for a page reading without the network
  function of(mood, strength) {
    var j = MOODS.indexOf(mood), t = [0, 0, 0, 0, 0, 0, 0];
    if (j >= 0) { t[j] = Math.max(0, Math.min(1, strength)); }
    return t;
  }
  root.HunchFollow = { set: set, of: of, lead: lead, moods: MOODS, onChange: function (f) { heard.push(f); },
                       still: function (on) { html.classList.toggle('stilled', !!on); if (on) { passed(); } } };
  // where the browser can glide a number or a colour of a page's own, a colour turns by way of the
  // hues between (the rules under :root.turns in src/follow.css and in the pages)
  if (root.CSS && root.CSS.registerProperty && root.CSS.supports && root.CSS.supports('color', 'color-mix(in oklch, red, blue)') &&
      root.CSS.supports('width', 'calc(sin(90deg) * 1px)')) { html.classList.add('turns'); }
  if (doc.readyState === 'loading') { doc.addEventListener('DOMContentLoaded', aura); } else { aura(); }
})(window);
