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
%(followcss)s
%(shellcss)s
/* The head, the field and the foot are those of every page (src/shell.css).  The answer to the question in the heading
   stands on a field of its own, green when every sum is right.  The page's own words are set in Hunch with its replies
   off; the lines it checks keep their feeling. */
:root { --good: var(--m-calm); --bad: var(--m-anger); }
.cover { padding: clamp(0.5rem, 1.2vw, 1.25rem) var(--edge-r) clamp(1.75rem, 3vw, 3rem) var(--edge-l); }
h1 { font-size: clamp(2.35rem, min(6.4vw, 11vh), 7rem); line-height: 0.98; letter-spacing: -0.03em; max-width: 13ch; overflow-wrap: anywhere; }
.says { display: flex; flex-direction: column; gap: 0.8rem; }
.big { font-size: var(--s1); line-height: 1.45; }
.good { color: var(--good); } .bad { color: var(--bad); }
/* the verdict, and under it one ruled row a finding, with the word for it in the margin of the row */
.verdict { padding: clamp(1.5rem, 3vw, 2.75rem) var(--edge-r) clamp(1.25rem, 2vw, 2rem) calc(var(--edge-l) + var(--hang)); min-height: 24rem; }
.verdict h2 { font-size: clamp(3rem, 11vw, 11rem); line-height: 1; letter-spacing: -0.03em; margin-left: calc(-1 * var(--hang)); }
#out { margin: clamp(1rem, 2.4vw, 2.25rem) 0 0; padding: 0; list-style: none; }
#out li { display: grid; grid-template-columns: 4.5ch minmax(0, 1fr); column-gap: 1.25rem; padding: 0.65rem 0; border-top: 1px solid color-mix(in oklab, var(--fg) 38%%, transparent); }
#out li::before { content: "note"; }
#out li.good::before { content: "pass"; } #out li.good { color: inherit; }
#out li.bad::before { content: "fail"; } #out li.bad { color: inherit; text-decoration: underline; text-decoration-thickness: 1px; text-underline-offset: 0.3em; }
@media (min-width: 1100px) { #out li { grid-template-columns: minmax(0, 1fr); } #out li { position: relative; } #out li::before { position: absolute; top: 0.65rem; left: calc(-1 * var(--hang)); } }
/* the lines: each as the font draws it, feeling and all, then what the font read in it by name, and how far that is
   from the arithmetic */
#lines { padding: 0; list-style: none; margin-bottom: 0; }
#lines li { display: grid; grid-template-columns: minmax(0, 1fr); gap: 0.1rem 2rem; align-items: baseline; padding: 0.75rem 0; border-top: 1px solid var(--line); }
@media (min-width: 980px) { #lines li { grid-template-columns: minmax(0, 1.25fr) minmax(0, 1fr); } }
.line { display: block; font-size: clamp(1.1rem, 1.6vw, 1.6rem); line-height: 1.5; font-feature-settings: "calt" 0; overflow-wrap: anywhere; }
td.line { display: table-cell; font-size: inherit; }
.read { display: flex; flex-wrap: wrap; justify-content: space-between; gap: 0 1.5rem; font-size: var(--s-1); color: var(--dim); font-variant-numeric: tabular-nums; }
.read span:first-child::before { content: ""; display: inline-block; width: 0.6rem; height: 0.6rem; border-radius: 50%%; margin-right: 0.6em; background: var(--c, transparent); box-shadow: inset 0 0 0 1px var(--c, var(--line)); }
th, td { text-align: left; padding: 0.45rem 1.25rem 0.45rem 0; border-top: 1px solid var(--line); vertical-align: top; }
td:nth-child(2) { white-space: pre; }
thead th { color: var(--dim); border-top: 0; }
</style>
<script>
%(coloursjs)s
</script>
%(head)s
<main>
<div class="cover head">
  <h1>Does the font add up?</h1>
  <div class="says">
    <p class="big">This page runs %(n)d sentences through the tone network inside the Hunch font, here in this browser, and compares each with plain arithmetic done when the font was built.</p>
    <p class="dim small">Nothing is sent anywhere. The font file is on this page, and so are the answers it is held to.</p>
  </div>
</div>
<section class="field verdict" id="field" aria-labelledby="h-out">
  <h2 id="h-out" role="status">Checking</h2>
  <ul id="out"><li>Loading the font.</li></ul>
</section>
<section class="part" aria-labelledby="h-lines">
  <div class="head"><h2 id="h-lines">The first lines</h2>
  <p>Each line is drawn by the font in the feeling it read. Beside it: every tone and reading the font put at 0.25 or more, and how far the font is from the arithmetic at most.</p></div>
  <ul id="lines"></ul>
  <details class="apart">
    <summary>Every number for these lines</summary>
    <div class="scroll"><table><thead><tr><th>Line</th><th>joy, calm, anger, sadness, fear, urgency, sarcasm; worry, contrast</th><th>Largest difference</th></tr></thead><tbody id="rows"></tbody></table></div>
  </details>
</section>
</main>
<footer class="foot">
  <p>The same comparison is made when the font is built, through HarfBuzz and through CoreText. This page repeats it in whatever browser opens it.</p>
  <nav aria-label="Where to next"><a href="guide.html#feel">Watch the network read a line</a><a href="specimen.html#net">How it works</a><a href="examples/05-network.html">Draw it on your own page</a><a href="#top">Back to the top</a></nav>
</footer>
<script>
%(shelljs)s
</script>
<script>
%(script)s
</script>
<script>
(function () {
  var REF = %(ref)s;
  var NAMES = ['joy', 'calm', 'anger', 'sadness', 'fear', 'urgency', 'sarcasm', 'worry', 'contrast'];
  var INKS = ['joy', 'calm', 'anger', 'sad', 'fear', 'urgent', 'sarcasm'];      // the colour of each tone (tools/colours.py)
  var out = document.getElementById('out'), rows = document.getElementById('rows'), lines = document.getElementById('lines');
  var field = document.getElementById('field'), verdict = document.getElementById('h-out'), wrong = 0;
  function say(text, good) {
    if (good === false) { wrong++; }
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
  function answer() {               // the question in the heading, answered
    verdict.textContent = wrong ? 'It does not.' : 'It does.';
    HunchShell.flood(field, wrong ? 'anger' : 'calm', HunchShell.end(verdict));
  }
  function run() {
    var applied = Hunch.net.applied(), sumsOff = 0, worstFont = 0, worstScript = 0;
    out.textContent = ''; lines.textContent = ''; rows.textContent = ''; wrong = 0;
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
    answer();
    // Every line was measured in fonts of its own, and none of them is needed again.  Chromium on a
    // Mac does not count what a font instance holds (2.7 MB each) against its collector, so the
    // page tells it there is memory to be had: a large buffer, never written to, dropped at once.
    if (/Chrome\\//.test(navigator.userAgent) && /Mac/.test(navigator.platform || navigator.userAgent)) {
      setTimeout(function () { try { return new ArrayBuffer(96 * 1048576).byteLength; } catch (e) { return 0; } }, 300);
    }
  }
  // (WebKit on a Mac may call the font loaded and still lay out without its word order: 3 of 28 times the page then said that
  // the font does not add up.  From the next frame on it is right.  A page nobody looks at draws no frame: it waits a moment.)
  function drawn() { return new Promise(function (go) { requestAnimationFrame(function () { requestAnimationFrame(go); }); setTimeout(go, 600); }); }
  document.fonts.load('400 16px "Hunch"').then(function () { return document.fonts.ready; }).then(drawn).then(run, function () { out.textContent = ''; say('The font did not load.', false); answer(); });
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
    whole line gives.  The specimen has a script of its own that does the same, and must reach as far
    back.  -> how many beginnings differ."""
    import functools
    import re
    for name in ('src/specimen.html', 'dist/hunch.js'):
        split = int(re.search(r'var SPLIT = (\d+);', open(os.path.join(ROOT, name), encoding='utf-8').read()).group(1))
        if split < max(net.SCOPE, net.SCOPE_BUT):          # a word's correction can depend on a word this far back
            raise SystemExit('%s reads %d words back, but word order reaches %d (src/net.py)' % (name, split, max(net.SCOPE, net.SCOPE_BUT)))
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
    import shell
    body = PAGE % {'font': font, 'script': script, 'ref': ref, 'n': len(sample),
                   'colours': colours.css(), 'coloursjs': colours.js(), 'followcss': shell.follow_css(),
                   'shellcss': shell.css(), 'shelljs': shell.js(), 'head': shell.head('check', flips=())}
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
