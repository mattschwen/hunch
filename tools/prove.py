"""Prove that the network in the font and the same network in plain arithmetic give the same numbers.

    python tools/prove.py

1. Every held-out sentence goes through HarfBuzz twice: once to measure the hidden sums off the
   font's widths, once more with those sums on the hidden axes to read the tones the avar table
   computes.  Both are compared with plain arithmetic on data/net/weights.json (src/net.py).
2. A sample of those sentences, with the numbers plain arithmetic gives, is written to
   build/net-proof.json, and into net-check.html: a page that repeats the comparison in whatever
   browser opens it.  That page says whether the browser applies avar version 2, and how far the
   font's numbers and the script's numbers are from the reference.

3. A few hundred texts the font replies to (questions, sums, lines broken off in a word), with the
   glyphs HarfBuzz gives each, are written to build/reply-proof.json.  tools/coretext_replies.swift
   holds CoreText to them, and checks there that no cluster has a space in it.

4. dist/hunch.js reads a line it has read before in two short pieces (netSums).  On every beginning
   of 500 held-out sentences, the two pieces must give the sums of the whole line.

Run it after src/build.py and tools/specimen.py (the page embeds the built font and dist/hunch.js).
"""
import base64
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'src'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import net                      # noqa: E402
import shape                    # noqa: E402
import train                    # noqa: E402

SAMPLE = 300

WRAP = ('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n</head>\n<body style="margin:0">\n')
PAGE = '''<title>Hunch network check</title>
<style>
@font-face { font-family: "Hunch"; font-weight: 400; src: url(data:font/woff2;base64,%(font)s) format("woff2"); font-display: block; }
%(colours)s
/* The sheet, the head and the foot are the website's (src/site.html): one wide sheet, the name at the left of the head
   and small dim links at the right, each part after a rule with a registration cross and its heading in a margin
   column.  The page's own words are set in Hunch with its replies off; the lines it checks keep their feeling. */
:root { --good: var(--m-calm); --bad: var(--m-anger); --s-1: 0.8125rem; --s0: 1rem; --s1: 1.25rem; --gap: clamp(2.5rem, 6vw, 4.5rem);
  --hunch: "Hunch", ui-monospace, "SF Mono", Menlo, Consolas, monospace; }
*, *::before, *::after { box-sizing: border-box; }
body { margin: 0; background: var(--paper); color: var(--ink); font-family: var(--hunch); font-size: var(--s0); line-height: 1.65;
  font-feature-settings: "calt" 0, "liga" 0, "kern" 0; -webkit-font-smoothing: antialiased; text-rendering: geometricPrecision; }
a { color: var(--mark); text-underline-offset: 0.2em; }
a:focus-visible, summary:focus-visible { outline: 2px solid var(--mark); outline-offset: 2px; }
.wrap { max-width: 70rem; margin: 0 auto;
  padding: clamp(1.25rem, 3vw, 2.5rem) max(16px, env(safe-area-inset-right, 0px)) 4rem max(16px, env(safe-area-inset-left, 0px)); }
.top { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: baseline; gap: 0.5rem 2rem; }
.top .name, footer .name { font-size: 1.5rem; letter-spacing: -0.01em; color: var(--ink); text-decoration: none; }
.top nav, footer nav { display: flex; flex-wrap: wrap; gap: 0.1rem 1.5rem; font-size: var(--s-1); }
.top nav a, footer nav a { color: var(--dim); text-decoration: none; display: inline-flex; align-items: center; min-height: 28px; }
.top nav a:hover, .top nav a[aria-current], footer nav a:hover { color: var(--ink); }
/* From one page of the site to the next the old page thins away as the new one comes up, and the
   name in the head stays where it is (as src/follow.css has it for the pages that follow the writing). */
@media (prefers-reduced-motion: no-preference) {
  @view-transition { navigation: auto; }
  ::view-transition-old(root), ::view-transition-new(root) { animation-duration: 0.45s; animation-timing-function: cubic-bezier(0.45, 0, 0.25, 1); }
  ::view-transition-group(hunch-name) { animation-duration: 0.6s; animation-timing-function: cubic-bezier(0.16, 1, 0.3, 1); }
  .top > .name { view-transition-name: hunch-name; }
}
.cover { display: flex; flex-direction: column; gap: clamp(1.1rem, 2.4vw, 1.9rem); margin-top: clamp(1.25rem, 2.6vw, 2.25rem); }
h1 { margin: 0; font-size: clamp(2.1rem, 6.4vw, 4.6rem); line-height: 1.04; font-weight: 400; letter-spacing: -0.02em; max-width: 20ch; overflow-wrap: anywhere; text-wrap: balance; }
p { margin: 0; max-width: 62ch; }
.big { font-size: clamp(1.2rem, 2.3vw, 1.65rem); line-height: 1.35; max-width: 46ch; }
.dim { color: var(--dim); }
.small { font-size: var(--s-1); }
.good { color: var(--good); } .bad { color: var(--bad); }
section, footer { position: relative; margin-top: var(--gap); padding-top: clamp(1.5rem, 3vw, 2.5rem); border-top: 1px solid var(--line); }
section::before, footer::before { content: ""; position: absolute; left: 0; top: -6px; width: 11px; height: 11px;
  background: linear-gradient(var(--ink), var(--ink)) center / 1.5px 100%% no-repeat, linear-gradient(var(--ink), var(--ink)) center / 100%% 1.5px no-repeat; }
h2 { font-size: clamp(1.2rem, 1.9vw, 1.5rem); line-height: 1.25; font-weight: 400; letter-spacing: -0.01em; margin: 0 0 0.9rem; text-wrap: balance; }
.body { display: flex; flex-direction: column; gap: 1rem; min-width: 0; }
@media (min-width: 981px) {
  section, footer { display: grid; grid-template-columns: 15rem minmax(0, 1fr); column-gap: clamp(2rem, 4vw, 3.5rem); align-items: start; }
  section > h2 { margin: 0; position: sticky; top: 1.25rem; }
  footer .name { grid-row: 1 / span 2; }
  footer p, footer nav { grid-column: 2; }
}
/* the verdict: one ruled row a finding, with the word for it in the margin of the row */
#out { margin: 0; padding: 0; list-style: none; max-width: 46rem; }
#out li { display: grid; grid-template-columns: 4.5ch minmax(0, 1fr); column-gap: 1.25rem; padding: 0.6rem 0; border-top: 1px solid var(--line); color: var(--ink); }
#out li:first-child { border-top: 0; padding-top: 0; }
#out li::before { content: "note"; font-size: var(--s-1); color: var(--dim); line-height: 2.03; }
#out li.good::before { content: "pass"; color: var(--good); }
#out li.bad::before { content: "fail"; color: var(--bad); }
#out li.bad { color: var(--bad); }
/* the lines: each as the font draws it, feeling and all, then what the font read in it by name, and how far that is
   from the arithmetic */
#lines { margin: 0; padding: 0; list-style: none; max-width: 46rem; }
#lines li { padding: 0.7rem 0 0.75rem; border-top: 1px solid var(--line); }
#lines li:first-child { border-top: 0; padding-top: 0; }
.line { display: block; font-size: var(--s1); line-height: 1.5; font-feature-settings: "calt" 0; overflow-wrap: anywhere; }
td.line { display: table-cell; font-size: inherit; }
.read { display: flex; flex-wrap: wrap; justify-content: space-between; gap: 0 1.5rem; font-size: var(--s-1); color: var(--dim); font-variant-numeric: tabular-nums; }
.read span:first-child::before { content: ""; display: inline-block; width: 0.5em; height: 0.5em; border-radius: 50%%; margin-right: 0.6em; background: var(--c, transparent); box-shadow: inset 0 0 0 1px var(--c, var(--line)); }
/* what is one press away, as on the website */
details.apart { border-top: 1px dashed var(--line); padding-top: 0.2rem; }
details.apart > summary { cursor: pointer; width: max-content; max-width: 100%%; padding: 0.55rem 0; font-size: var(--s-1); color: var(--dim); }
details.apart > summary:hover, details.apart[open] > summary { color: var(--ink); }
.scroll { overflow-x: auto; }
table { border-collapse: collapse; width: 100%%; font-size: var(--s-1); font-variant-numeric: tabular-nums; }
th, td { text-align: left; padding: 0.4rem 1.25rem 0.4rem 0; border-top: 1px solid var(--line); font-weight: 400; vertical-align: top; }
td:nth-child(2) { white-space: pre; }
thead th { color: var(--dim); border-top: 0; }
footer { font-size: var(--s-1); color: var(--dim); }
footer p { margin: 0 0 0.4rem; max-width: 56ch; }
@media print { .top nav, footer nav { display: none; } }
</style>
<script>
%(coloursjs)s
</script>
<div class="wrap">
<header class="top">
  <a class="name" href="index.html" aria-label="Hunch, home">hunch</a>
  <nav aria-label="The other pages"><a href="index.html">Home</a><a href="guide.html">Guide</a><a href="examples/">Examples</a><a href="notes.html">Notes</a><a href="specimen.html">Specimen</a><a href="net-check.html" aria-current="page">Network check</a></nav>
</header>
<main>
<div class="cover">
  <h1>Does the font add up?</h1>
  <p class="big">This page runs %(n)d sentences through the tone network inside the Hunch font, here in this browser, and compares each with plain arithmetic done when the font was built.</p>
  <p class="dim small">Nothing is sent anywhere. The font file is on this page, and so are the answers it is held to.</p>
</div>
<section aria-labelledby="h-out">
  <h2 id="h-out">The verdict</h2>
  <div class="body">
    <ul id="out"><li>Loading the font.</li></ul>
  </div>
</section>
<section aria-labelledby="h-lines">
  <h2 id="h-lines">The first lines</h2>
  <div class="body">
    <p class="dim small">Each line is drawn by the font in the feeling it read. Under it: every tone and reading the font put at 0.25 or more, and how far the font is from the arithmetic at most.</p>
    <ul id="lines"></ul>
    <details class="apart">
      <summary>Every number for these lines</summary>
      <div class="scroll"><table><thead><tr><th>Line</th><th>joy, calm, anger, sadness, fear, urgency, sarcasm; worry, contrast</th><th>Largest difference</th></tr></thead><tbody id="rows"></tbody></table></div>
    </details>
  </div>
</section>
</main>
<footer>
  <a class="name" href="index.html" aria-label="Hunch, home">hunch</a>
  <p>The same comparison is made when the font is built, through HarfBuzz and through CoreText. This page repeats it in whatever browser opens it.</p>
  <nav aria-label="The other pages, again"><a href="index.html">Home</a><a href="guide.html">Guide</a><a href="examples/">Examples</a><a href="notes.html">Notes</a><a href="specimen.html">Specimen</a></nav>
</footer>
</div>
<script>
%(script)s
</script>
<script>
(function () {
  var REF = %(ref)s;
  var NAMES = ['joy', 'calm', 'anger', 'sadness', 'fear', 'urgency', 'sarcasm', 'worry', 'contrast'];
  var INKS = ['joy', 'calm', 'anger', 'sad', 'fear', 'urgent', 'sarcasm'];      // the colour of each tone (tools/colours.py)
  var out = document.getElementById('out'), rows = document.getElementById('rows'), lines = document.getElementById('lines');
  function say(text, good) {
    var li = document.createElement('li');
    li.textContent = text;
    if (good !== undefined) { li.className = good ? 'good' : 'bad'; }
    out.appendChild(li);
  }
  function gap(a, b) { return Math.max.apply(null, a.map(function (v, i) { return Math.abs(v - b[i]); })); }
  function el(tag, cls, text) { var e = document.createElement(tag); if (cls) { e.className = cls; } e.textContent = text; return e; }
  function named(here) {            // what the font read at 0.25 or more, the largest first, by name
    var got = here.map(function (v, k) { return [v, k]; }).filter(function (p) { return p[0] >= 0.245; }).sort(function (a, b) { return b[0] - a[0]; });
    return got.length ? got.map(function (p) { return NAMES[p[1]] + ' ' + p[0].toFixed(2); }).join(', ') : 'nothing over 0.25';
  }
  function run() {
    var applied = Hunch.net.applied(), sumsOff = 0, worstFont = 0, worstScript = 0;
    out.textContent = ''; lines.textContent = ''; rows.textContent = '';
    REF.forEach(function (r, i) {
      var sums = Hunch.net.sums(r[0]), byScript = Hunch.net.outs(sums), byFont = applied ? Hunch.net.outsFromFont(sums) : null;
      var here = byFont || byScript, g = gap(here, r[2]), tr, td, li, read, top = 0;
      if (sums.join() !== r[1].join()) { sumsOff++; }
      worstScript = Math.max(worstScript, gap(Hunch.net.outs(r[1]), r[2]));
      if (byFont) { worstFont = Math.max(worstFont, gap(Hunch.net.outsFromFont(r[1]), r[2])); }
      if (i < 14) {
        li = document.createElement('li');
        li.appendChild(el('span', 'line', r[0]));
        read = el('div', 'read', '');
        read.appendChild(el('span', '', named(here)));
        read.appendChild(el('span', '', 'off by ' + g.toFixed(4)));
        INKS.forEach(function (_, k) { if (here[k] > here[top]) { top = k; } });
        if (here[top] >= 0.5) { read.style.setProperty('--c', 'var(--m-' + INKS[top] + ')'); }
        li.appendChild(read);
        lines.appendChild(li);
        tr = rows.insertRow();
        td = tr.insertCell(); td.className = 'line'; td.textContent = r[0];
        tr.insertCell().textContent = here.map(function (v) { return v.toFixed(2); }).join('  ');
        tr.insertCell().textContent = g.toFixed(4);
      }
    });
    say(applied ? 'This browser applies version 2 of the avar table: the font computes the tones itself.'
                : 'This browser does not apply version 2 of the avar table: the script computes the tones and sets the tone axes.');
    say('Layer one, the sums measured off the widths: ' + (REF.length - sumsOff) + ' of ' + REF.length + ' lines give exactly the reference sums.', sumsOff === 0);
    if (applied) { say('Layer two in the font: largest difference from the reference, over all lines and tones, ' + worstFont.toFixed(4) + '.', worstFont <= 0.002); }
    say('Layer two by script: largest difference from the reference ' + worstScript.toFixed(4) + '.', worstScript <= 0.002);
    // Every line was measured in fonts of its own, and none of them is needed again.  Chromium on a
    // Mac does not count what a font instance holds (2.7 MB each) against its collector, so the
    // page tells it there is memory to be had: a large buffer, never written to, dropped at once.
    if (/Chrome\\//.test(navigator.userAgent) && /Mac/.test(navigator.platform || navigator.userAgent)) {
      setTimeout(function () { try { return new ArrayBuffer(96 * 1048576).byteLength; } catch (e) { return 0; } }, 300);
    }
  }
  document.fonts.load('400 16px "Hunch"').then(function () { return document.fonts.ready; }).then(run, function () { say('The font did not load.', false); });
})();
</script>
'''


def reply_proof(held):
    """Texts the font replies to, and the glyphs HarfBuzz gives each with replies and feeling on.
    Also counted here, for HarfBuzz: texts with a cluster that has a space in it (there must be none:
    a line can only be broken between clusters)."""
    import random
    import uharfbuzz as hb
    from answers import all_answers, all_sums
    rng = random.Random(11)
    questions = [q for q, _ in rng.sample(all_answers(), 160)]
    sums = rng.sample(list(all_sums()), 60)
    texts = questions + ['well then, ' + q for q in questions[:40]]
    texts += ['%d %s %d =' % (a, sym, b) for a, sym, b, _ in sums[:30]] + ['%d%s%d=' % (a, sym, b) for a, sym, b, _ in sums[30:]]
    for text in rng.sample(held, 200):             # a line broken off: at a word's end, and inside a word
        words = text.split(' ')
        if len(words) > 2:
            k = rng.randint(2, len(words))
            texts.append(' '.join(words[:k]))
            texts.append(' '.join(words[:k - 1] + [words[k - 1][:max(1, len(words[k - 1]) // 2)]]))
    rows, joined = [], 0
    for text in texts:
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(shape.FONT, buf, {'calt': True, 'liga': True, 'kern': True})
        rows.append([text, [i.codepoint for i in buf.glyph_infos]])
        starts = sorted({i.cluster for i in buf.glyph_infos})
        joined += any(' ' in text[a:b] and b - a > 1 for a, b in zip(starts, starts[1:] + [len(text)]))
    with open(os.path.join(ROOT, 'build', 'reply-proof.json'), 'w', encoding='utf-8') as fh:
        json.dump(rows, fh, separators=(',', ':'))
    print('%d texts with replies through HarfBuzz' % len(rows))
    print('  a cluster with a space in it: %d of %d' % (joined, len(rows)))
    print('wrote build/reply-proof.json: build/coretext_replies holds CoreText to it')
    return joined


def split_proof(held, count=500):
    """dist/hunch.js reads a line it read at the key before in two short pieces: the beginning up to
    the space before the last word (kept), plus the last SPLIT words with the last word, less those
    SPLIT words alone.  On every beginning of `count` held-out sentences, that must give the sums the
    whole line gives.  -> how many beginnings differ."""
    import functools
    import re
    script = open(os.path.join(ROOT, 'dist', 'hunch.js'), encoding='utf-8').read()
    split = int(re.search(r'var SPLIT = (\d+);', script).group(1))
    if split < max(net.SCOPE, net.SCOPE_BUT):              # a word's correction can depend on a word this far back
        raise SystemExit('dist/hunch.js reads %d words back, but word order reaches %d (src/net.py)' % (split, max(net.SCOPE, net.SCOPE_BUT)))
    sums = functools.lru_cache(maxsize=None)(lambda text: tuple(shape.net_sums(text)))
    tried = differ = 0
    for text in held[:count]:
        for i in range(2, len(text) + 1):
            line = text[:i]
            cut = line.rfind(' ', 0, len(line) - 1)
            if cut <= 0:
                continue
            head = line[:cut + 1]
            words = head.split(' ')[:-1]
            if len(words) <= split:
                continue
            win = ' '.join(words[-split:]) + ' '
            two = tuple(a + b - c for a, b, c in zip(sums(head), sums(win + line[cut + 1:]), sums(win)))
            tried += 1
            differ += two != sums(line)
    print('%d beginnings of %d held-out sentences read in two pieces (SPLIT %d)' % (tried, min(count, len(held)), split))
    print('  sums different from the whole line read at once: %d' % differ)
    return differ


def main():
    tables = net.load(os.path.join(ROOT, 'data'))
    if not tables or not shape._meta['net']['trained']:
        raise SystemExit('no trained network in this build: run tools/train.py, then src/build.py')
    held = [text for text, _, _ in train.read() if train.part(text) == 'test']
    same_sums, worst, rows = 0, 0.0, []
    for text in held:
        want_sums = net.sums(tables, train.features(text))
        got_sums = shape.net_sums(text)
        want = net.forward(tables, want_sums)
        got = shape.net_tones(got_sums)
        same_sums += got_sums == want_sums
        worst = max(worst, max(abs(a - b) for a, b in zip(want, got)))
        rows.append([text, want_sums, [round(v, 5) for v in want]])
    print('%d held-out sentences through HarfBuzz' % len(held))
    print('  layer one (sums measured off the widths) equal to plain arithmetic: %d of %d' % (same_sums, len(held)))
    print('  layer two (tones from the avar table) largest difference from plain arithmetic: %.5f' % worst)
    step = max(1, len(rows) // SAMPLE)
    sample = rows[::step][:SAMPLE]
    extra = []
    # and one line for each way of reading that the held-out sentences seldom show: words in capitals, a misspelt
    # negation, swearing, chat slang, a word the font does not know, emoticons, stretched letters, a turn on "but".
    # Every engine must read these the same too.
    for text in ('I AM SO HAPPY', 'WHY is this STILL broken?!', "DON'T DO THAT", 'I dont like it at all',
                 'What the hell is happening you bitch!', 'omg we did it', 'I am watching Jesus of Nazareth',
                 'great job today :)', 'my flight got cancelled :(', 'nooooo not again', 'great view but the food was awful'):
        want_sums = net.sums(tables, train.features(text))
        if shape.net_sums(text) != want_sums:
            raise SystemExit('the font and plain arithmetic disagree on %r' % text)
        extra.append([text, want_sums, [round(v, 5) for v in net.forward(tables, want_sums)]])
    sample = extra + sample                               # (first: the CoreText check reads the first 60)
    os.makedirs(os.path.join(ROOT, 'build'), exist_ok=True)
    with open(os.path.join(ROOT, 'build', 'net-proof.json'), 'w', encoding='utf-8') as fh:
        json.dump(sample, fh, separators=(',', ':'))
    font = base64.b64encode(open(os.path.join(ROOT, 'dist', 'Hunch-Regular.woff2'), 'rb').read()).decode()
    script = open(os.path.join(ROOT, 'dist', 'hunch.js'), encoding='utf-8').read().replace('</script', '<\\/script')
    ref = json.dumps(sample, separators=(',', ':')).replace('</', '<\\/')
    import colours
    body = PAGE % {'font': font, 'script': script, 'ref': ref, 'n': len(sample),
                   'colours': colours.css(), 'coloursjs': colours.js()}
    with open(os.path.join(ROOT, 'build', 'net-check-body.html'), 'w', encoding='utf-8') as fh:
        fh.write(body)
    with open(os.path.join(ROOT, 'net-check.html'), 'w', encoding='utf-8') as fh:
        fh.write(WRAP + body + '</body>\n</html>\n')
    print('wrote build/net-proof.json and net-check.html (%d sentences): open the page in any browser' % len(sample))
    joined = reply_proof(held)
    split = split_proof(held)
    return 0 if same_sums == len(held) and worst <= 0.002 and not joined and not split else 1


if __name__ == '__main__':
    sys.exit(main())
