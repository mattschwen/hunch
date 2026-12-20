"""Draw the README's pictures with the font itself.

    python tools/readme_art.py          -> docs/art/<name>.svg and <name>-dark.svg

Every letter in these pictures is an outline taken from dist/Hunch-Regular.ttf, shaped by HarfBuzz
with the same features a browser uses, so every reply in them is what the font says: nothing is
typed in by hand but the words a writer would type.  The typing is animated with CSS (as a GitHub
README allows inside an SVG); a reader who asks for less motion sees the last frame, still.

  logo     "Hunc" is typed, the font finishes its own name, Tab takes it; then a question
  hero     a short conversation: questions answered, words finished, a misspelling fixed, a sum
  tones    one line in each of the seven tones at full strength, moving on the font's own clocks
  footer   the font signs off
"""
import os
import re
import sys

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = os.path.join(ROOT, 'dist', 'Hunch-Regular.ttf')
OUT = os.path.join(ROOT, 'docs', 'art')
TT = TTFont(FONT)
TT_NAMES = TT.getGlyphOrder()                    # the file keeps short production names (glyph01234)
GLYF = TT['glyf']
# the names the build gave each glyph (gh.* is the hairline voice, sqrun* the wave under a misspelling),
# written by src/build.py beside the font
META = next((p for p in (os.path.join(ROOT, 'build', 'meta.json'), os.path.join(ROOT, 'dist', 'hunch-meta.json'))
             if os.path.exists(p)), None)
if not META:
    sys.exit('the glyph names are missing (build/meta.json, dist/hunch-meta.json): build the font (make fonts)')
import json                                      # noqa: E402
ORDER = json.load(open(META))['order']
if len(ORDER) != len(TT_NAMES):
    sys.exit('%s is from another build of the font: build it again (make fonts)' % os.path.relpath(META, ROOT))
GID = {n: i for i, n in enumerate(ORDER)}
FACE = hb.Face(hb.Blob.from_file_path(FONT))
FEATURES = {'calt': True, 'liga': True, 'kern': True}

THEMES = {
    '': {'ink': '#11162e', 'ghost': '#11162e', 'ghost_op': 0.72, 'wave': '#d6303a', 'caret': '#4263eb',
         'label': '#6b7190', 'key': '#11162e'},
    '-dark': {'ink': '#e8ebf6', 'ghost': '#e8ebf6', 'ghost_op': 0.72, 'wave': '#ff6b6b', 'caret': '#91a7ff',
              'label': '#9aa1bd', 'key': '#e8ebf6'},
}
# the tones, a line that reads strongly that way (design/BRIEF.md), and the colour pages give each
TONES = [('joy', 'NJOY', '#e8a100', 'so happy to see you'),
         ('calm', 'NCLM', '#1fa37a', 'tea, and no plans'),
         ('anger', 'NANG', '#e6333b', 'absolutely furious'),
         ('sadness', 'NSAD', '#3b70e0', 'the first winter'),
         ('fear', 'NFEA', '#8c4fe0', 'who is out there?'),
         ('urgency', 'NURG', '#f76707', 'boarding now, run!'),
         ('sarcasm', 'NSAR', '#c2255c', 'oh great, a meeting')]


class CompactPen(SVGPathPen):
    """An outline as a short SVG path: relative moves, whole font units, no spaces a parser can do without."""

    def __init__(self):
        super().__init__(None)
        self.ops, self.cur, self.start = [], (0, 0), (0, 0)

    def _rel(self, *pts):
        out = []
        x0, y0 = self.cur
        for x, y in pts:
            out += [round(x) - x0, round(y) - y0]
        self.cur = (round(pts[-1][0]), round(pts[-1][1]))
        return out

    def _moveTo(self, p):
        self.ops.append(('m', self._rel(p)))
        self.start = self.cur

    def _lineTo(self, p):
        self.ops.append(('l', self._rel(p)))

    def _qCurveToOne(self, c, p):
        x0, y0 = self.cur
        cx, cy = round(c[0]) - x0, round(c[1]) - y0
        self.ops.append(('q', [cx, cy] + self._rel(p)))

    def _curveToOne(self, c1, c2, p):
        x0, y0 = self.cur
        a = [round(c1[0]) - x0, round(c1[1]) - y0, round(c2[0]) - x0, round(c2[1]) - y0]
        self.ops.append(('c', a + self._rel(p)))

    def _closePath(self):
        self.ops.append(('z', []))
        self.cur = self.start

    _endPath = _closePath

    def d(self):
        out, last = [], ''
        for op, nums in self.ops:
            text = ''
            for n in nums:
                text += ('%d' % n) if (n < 0 or not text) else ' %d' % n
            out.append((op if op != last or op in 'mz' else ' ' if text and text[0] != '-' else '') + text)
            last = op
        return ''.join(out)


def shaped(text, axes=None, feats=None):
    """[(glyph id, x, y)] in font units, and the line's advance."""
    font = hb.Font(FACE)
    font.set_variations(dict(axes or {}))
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font, buf, FEATURES if feats is None else feats)
    out, x = [], 0
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        out.append((info.codepoint, x + pos.x_offset, pos.y_offset))
        x += pos.x_advance
    return out, x


def pieces(name, dx=0, dy=0):
    """A glyph as the parts to colour: a marked word is its letters (ink) and its wave (red)."""
    g = GLYF[TT_NAMES[GID[name]]]
    if re.match(r'^m\d+(\.c)?$', name) and g.isComposite():
        out = []
        for c in g.components:
            out += pieces(ORDER[TT_NAMES.index(c.glyphName)], dx + c.x, dy + c.y)
        return out
    if name == 'sq' or name.startswith('sqrun'):
        cls = 'wave'
    elif name.startswith(('gh.', 'lv.')):
        cls = 'ghost'
    else:
        cls = 'ink'
    return [(name, dx, dy, cls)]


class Picture:
    def __init__(self, width, height, title):
        self.width, self.height, self.title = width, height, title
        self.defs = {}           # path -> id
        self.drawn = {}          # (glyph, axes) -> (id, path)
        self.items = {}          # element key -> list of [start, end) in ms
        self.order = []

    def glyph(self, name, axes):
        """The id of the outline of a glyph at these axes; an outline drawn the same way is stored once."""
        key = (name, tuple(sorted(axes.items())))
        if key not in self.drawn:
            font = hb.Font(FACE)
            font.set_variations(dict(axes))
            pen = CompactPen()
            font.draw_glyph_with_pen(GID[name], pen)
            d = pen.d()
            if d and d not in self.defs:
                self.defs[d] = 'g%d' % len(self.defs)
            self.drawn[key] = (self.defs.get(d), d)
        return self.drawn[key]

    def line(self, text, origin, size, axes=None, feats=None, caret=False):
        """The elements of one line as drawn: [(key)] for show(), and the caret's x in pixels."""
        axes = dict(axes or {})
        glyphs, adv = shaped(text, axes, feats)
        ox, oy = origin
        k = size / 1000.0
        out = []
        for gid, x, y in glyphs:
            for name, dx, dy, cls in pieces(ORDER[gid]):
                gid_, d = self.glyph(name, axes)
                if d:
                    out.append(('use', gid_, round(ox + (x + dx) * k, 2), round(oy - (y + dy) * k, 2), k, cls))
        if caret:
            out.append(('caret', round(ox + adv * k + size * 0.06, 2), round(oy - size * 0.74, 2),
                        round(size * 0.08, 2), round(size * 0.94, 2)))
        return out, adv * k

    def show(self, elements, start, end):
        for e in elements:
            if e not in self.items:
                self.items[e] = []
                self.order.append(e)
            spans = self.items[e]
            if spans and spans[-1][1] == start:
                spans[-1][1] = end
            else:
                spans.append([start, end])

    def svg(self, theme, total, still=None):
        """total: the length of the loop in ms.  still: the moment shown to a reader who wants no motion."""
        c = THEMES[theme]
        still = total if still is None else still
        frames, styles = {}, []
        body = []
        for e in self.order:
            spans = self.items[e]
            sig = tuple(tuple(s) for s in spans)
            if sig not in frames:
                frames[sig] = 'k%d' % len(frames)
            on = any(a <= still - 1 < b or (b == total and still == total) for a, b in spans)
            cls = '%s a%s' % ('caret' if e[0] == 'caret' else e[5], ' on' if on else '')
            anim = frames[sig]
            if e[0] == 'use':
                gid, x, y, k = e[1:5]
                fill = ' fill="%s"' % e[6] if len(e) > 6 else ''
                body.append('<use href="#%s" transform="translate(%s %s) scale(%s %s)"%s class="%s" style="animation-name:%s"/>'
                            % (gid, x, y, k, -k, fill, cls, anim))
            else:
                _, x, y, w, h = e
                body.append('<g class="blink"><rect x="%s" y="%s" width="%s" height="%s" rx="%s" class="%s" style="animation-name:%s"/></g>'
                            % (x, y, w, h, round(w / 2, 2), cls, anim))
        eps = 0.001
        for sig, name in frames.items():
            pts = [(0.0, 0)]
            for a, b in sig:
                pa, pb = 100.0 * a / total, 100.0 * b / total
                if pa > 0:
                    pts.append((max(pa - eps, 0.0), 0))
                pts.append((pa, 1))
                if pb < 100:
                    pts.append((pb, 1))
                    pts.append((min(pb + eps, 100.0), 0))
                else:
                    pts.append((100.0, 1))
            if pts[-1][0] < 100:
                pts.append((100.0, pts[-1][1]))
            seen, rows = set(), []
            for p, v in pts:
                key = '%.3f' % p
                if key in seen:
                    rows[-1] = '%s%%{opacity:%d}' % (key, v)
                    continue
                seen.add(key)
                rows.append('%s%%{opacity:%d}' % (key, v))
            styles.append('@keyframes %s{%s}' % (name, ''.join(rows)))
        css = ('.a{opacity:0;animation-duration:%dms;animation-timing-function:linear;animation-iteration-count:infinite}'
               '.ink{fill:%s}.ghost{fill:%s;fill-opacity:%s}.wave{fill:%s}.caret{fill:%s}.label{fill:%s}'
               '.blink{animation:blink 1060ms steps(1) infinite}@keyframes blink{50%%{opacity:0}}'
               '@media (prefers-reduced-motion:reduce){.a,.blink{animation:none}.a.on{opacity:1}}'
               % (total, c['ink'], c['ghost'], c['ghost_op'], c['wave'], c['caret'], c['label'])) + ''.join(styles)
        used = {e[1] for e in self.order if e[0] == 'use'}
        defs = ''.join('<path id="%s" d="%s"/>' % (gid, d) for d, gid in self.defs.items() if gid in used)
        return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" role="img">'
                '<title>%s</title><style>%s</style><defs>%s</defs>%s</svg>\n'
                % (self.width, self.height, self.width, self.height, escape(self.title), css, defs, ''.join(body)))


def escape(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def taken(text, reply):
    """What a line becomes when Tab takes its reply (the rule of dist/hunch.js)."""
    if '→' not in reply:
        return text + reply
    fix = reply.split('→', 1)[1].strip()
    word = re.search(r"[A-Za-z'’]+$", text)
    return text[:word.start()] + fix if word else text


def reply_of(text):
    """The reply as text: the hairline glyphs after the typed ones, read back like dist/hunch.js."""
    sys.path.insert(0, os.path.join(ROOT, 'tools'))
    from shape import shape
    return shape(text)[0]


def play(pic, lines, t=0, gap=520):
    """lines: (text, size, origin, tab).  Types each line, holds its reply, takes it with Tab if asked.
    Returns the time when the last line is done."""
    for text, size, origin, tab in lines:
        for n in range(1, len(text) + 1):                # typing: a key every 70 ms, a little more at a space
            step = 140 if text[n - 1] == ' ' else 70
            pic.show(pic.line(text[:n], origin, size, caret=True)[0], t, t + step)
            t += step
        hold = 1500 if tab else 900
        pic.show(pic.line(text, origin, size, caret=True)[0], t, t + hold)
        t += hold
        if tab:                                          # the hairline thickens to ink (INKS), then is typed
            for inks in (0.35, 0.7, 1.0):
                pic.show(pic.line(text, origin, size, axes={'INKS': inks}, caret=True)[0], t, t + 60)
                t += 60
            text = taken(text, reply_of(text))
            pic.show(pic.line(text, origin, size, caret=True)[0], t, t + 400)
            t += 400
        lines_done = pic.line(text, origin, size)[0]
        yield lines_done, t
        t += gap


def build_logo():
    width, height = 760, 210
    pic = Picture(width, height, 'Hunch: the font finishes its own name, and says what a hunch is')
    big, small = 92, 22
    _, adv = shaped('Hunch')
    x_big = (width - adv * big / 1000.0) / 2
    q = "what is a hunch?"
    full = q + reply_of(q)
    x_small = (width - len(full) * 0.6 * small) / 2
    lines = [('Hunc', big, (x_big, 112), True), (q, small, (x_small, 172), False)]
    finals, t = [], 300
    for elements, t in play(pic, lines, t):
        finals.append((elements, t))
    total = t + 3200
    for elements, done in finals:
        pic.show(elements, done, total)
    return pic, total


def build_hero():
    size, lead, margin = 24, 46, 30
    script = [('are you a font?', False), ('thank y', True), ('12 + 9 =', False), ('I will definately', True),
              ('I feel so alone.', False), ('it went better than e', True), ('what is the capital of Peru?', False)]
    width = 780
    height = margin * 2 + lead * (len(script) - 1) + size
    pic = Picture(width, height, 'A conversation with the font: what is typed is solid, what Hunch says is hairline')
    lines = [(text, size, (margin, margin + size * 0.8 + i * lead), tab) for i, (text, tab) in enumerate(script)]
    finals, t = [], 400
    for elements, t in play(pic, lines, t, gap=350):
        finals.append((elements, t))
    total = t + 3600
    for elements, done in finals:
        pic.show(elements, done, total)
    return pic, total


def build_footer():
    size, lead, margin = 24, 46, 30
    script = [('this is amazing!', False), ('thanks for reading, have a nice d', True)]
    width = 780
    height = margin * 2 + lead * (len(script) - 1) + size
    pic = Picture(width, height, 'The font signs off: told this is amazing, it is glad to hear it, and it wishes you a nice day')
    lines = [(text, size, (margin, margin + size * 0.8 + i * lead), tab) for i, (text, tab) in enumerate(script)]
    finals, t = [], 300
    for elements, t in play(pic, lines, t, gap=350):
        finals.append((elements, t))
    total = t + 3600
    for elements, done in finals:
        pic.show(elements, done, total)
    return pic, total


def build_tones(frames=12, period=1400):
    """Each line at its tone's full strength, moving through one turn of the font's clocks (TIMC, TIMS
    and JITR, driven as dist/hunch.js drives them), in frames."""
    import math
    size, lead, margin, label_w = 26, 50, 30, 150
    longest = max(shaped(text, feats={'calt': False, 'liga': False, 'kern': False})[1] for _, _, _, text in TONES)
    width = round(margin * 2 + label_w + longest * size / 1000.0 + size)
    height = margin * 2 + lead * (len(TONES) - 1) + size
    pic = Picture(width, height, 'One line in each of the seven tones, drawn and moved by the font at full strength')
    plain = {'calt': False, 'liga': False, 'kern': False}
    step = period / frames
    for i, (name, axis, colour, text) in enumerate(TONES):
        y = margin + size * 0.8 + i * lead
        lab, _ = pic.line(name, (margin, y), size * 0.66, feats=plain)
        pic.show([e[:5] + ('tone', colour) for e in lab], 0, period)
        for f in range(frames):
            t = f * step / 1000.0
            w = 2 * math.pi * t / (period / 1000.0)
            axes = {axis: 1.0, 'TIMC': round((1 - math.cos(w)) / 2, 3), 'TIMS': round(math.sin(w), 3),
                    'JITR': round(math.sin(2 * math.pi * t / 0.17), 3)}
            els, _ = pic.line(text, (margin + label_w, y), size, axes=axes, feats=plain)
            pic.show(els, round(f * step), round((f + 1) * step))
    return pic, period


def main():
    os.makedirs(OUT, exist_ok=True)
    made = []
    for name, build in (('logo', build_logo), ('hero', build_hero), ('footer', build_footer)):
        pic, total = build()
        for theme in THEMES:
            path = os.path.join(OUT, name + theme + '.svg')
            with open(path, 'w', encoding='utf-8') as fh:
                fh.write(pic.svg(theme, total))
            made.append(path)
    pic, total = build_tones()
    for theme in THEMES:
        path = os.path.join(OUT, 'tones' + theme + '.svg')
        with open(path, 'w', encoding='utf-8') as fh:
            fh.write(pic.svg(theme, total, still=0))
        made.append(path)
    for path in made:
        print('%-28s %4d KB' % (os.path.relpath(path, ROOT), os.path.getsize(path) // 1000))


if __name__ == '__main__':
    main()
