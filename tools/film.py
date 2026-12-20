"""Render a short animated clip of the font at work, without a browser.

    python tools/film.py            -> dist/hunch-demo.gif

Text is shaped with HarfBuzz at a position on the font's motion axes, each glyph's
outline is taken at that same position, and the frame is painted with Pillow.
So the clip shows exactly what the font file does: the typing, the replies, the
moods, the clock.  Nothing here knows what the font will answer: where the clip
"presses Tab" or proofreads, it reads the reply back out of the font by measuring,
the way a page does (tools/shape.py: read_back, proofread).
"""
import datetime
import json
import math
import os
import sys

import pathops
import uharfbuzz as hb
from fontTools.pens.basePen import BasePen
from PIL import Image, ImageChops, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shape import proofread, read_back      # noqa: E402

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
_METAS = [os.path.join(ROOT, 'build', 'meta.json'), os.path.join(ROOT, 'dist', 'hunch-meta.json')]
ORDER = json.load(open(next((p for p in _METAS if os.path.exists(p)), _METAS[-1])))['order']
BLOB = hb.Blob.from_file_path(os.path.join(ROOT, 'dist', 'Hunch-Regular.ttf'))
FACE = hb.Face(BLOB)

SS = 3                       # supersampling
SIZE = 30                    # text size in output pixels
LINE = 54
WIDTH, MARGIN = 900, 34
PAPER, INK = (241, 243, 248), (14, 20, 48)
TINT = {'joy': (245, 163, 0), 'calm': (31, 163, 122), 'anger': (230, 51, 59), 'sad': (59, 112, 224),
        'fear': (140, 79, 224)}
TINT_ALPHA = (0.28, 0.48, 0.68)
FEATURES = {'calt': True, 'liga': True, 'kern': True, 'ss02': True}


class Flatten(BasePen):
    """Collects a glyph outline as polygons."""

    def __init__(self):
        super().__init__(None)
        self.polys, self.cur = [], []

    def _moveTo(self, p):
        self.cur = [p]

    def _lineTo(self, p):
        self.cur.append(p)

    def _qCurveToOne(self, c, p):
        x0, y0 = self.cur[-1]
        for i in range(1, 6):
            t = i / 5
            self.cur.append(((1 - t) ** 2 * x0 + 2 * (1 - t) * t * c[0] + t * t * p[0],
                             (1 - t) ** 2 * y0 + 2 * (1 - t) * t * c[1] + t * t * p[1]))

    def _curveToOne(self, c1, c2, p):
        x0, y0 = self.cur[-1]
        for i in range(1, 8):
            t = i / 7
            a, b, c, d = (1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t * t, t ** 3
            self.cur.append((a * x0 + b * c1[0] + c * c2[0] + d * p[0], a * y0 + b * c1[1] + c * c2[1] + d * p[1]))

    def _closePath(self):
        if len(self.cur) > 2:
            self.polys.append(self.cur)
        self.cur = []

    _endPath = _closePath


def colour_of(name):
    """Ink colour and opacity for a glyph, mirroring the font's colour layer."""
    alpha = 1.0
    if name.startswith(('gh.', 'lv.', 'hl.')):
        alpha = {'f1': 0.68, 'f2': 0.46}.get(name.rsplit('.', 1)[-1], 1.0)
    if name.endswith('.c'):
        if name.startswith('emo.'):                 # a typed face: full strength of its mood
            rgb = (TINT['anger'] if 'angry' in name else
                   TINT['sad'] if any(k in name for k in ('frown', 'cry', 'broken')) else TINT['joy'])
            return tuple(round(INK[i] * (1 - TINT_ALPHA[2]) + rgb[i] * TINT_ALPHA[2]) for i in range(3)), alpha
        for style, rgb in TINT.items():
            tag = name.split('.')[1]
            if tag.startswith(style):
                a = TINT_ALPHA[int(tag[len(style)]) - 1]
                return tuple(round(INK[i] * (1 - a) + rgb[i] * a) for i in range(3)), alpha
    return INK, alpha


def draw_line(img, text, y, axes, extra=(), x=MARGIN, plain=False):
    font = hb.Font(FACE)
    font.set_variations(axes)
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    feats = {'calt': False, 'liga': False, 'kern': False} if plain else dict(FEATURES)
    feats.update({tag: True for tag in extra})
    hb.shape(font, buf, feats)
    k = SIZE * SS / 1000.0
    pen_x = x * SS
    base = y * SS
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        name = ORDER[info.codepoint]
        flat, whole = Flatten(), pathops.Path()
        font.draw_glyph_with_pen(info.codepoint, whole.getPen(glyphSet=None))
        whole.simplify(fix_winding=True)      # one outline of strokes laid over one another, and over themselves
        whole.draw(flat)
        ox, oy = pen_x + pos.x_offset * k, base - pos.y_offset * k
        pen_x += pos.x_advance * k
        if not flat.polys:
            continue
        pts = [[(ox + px * k, oy - py * k) for px, py in poly] for poly in flat.polys]
        # a folded contour has no area: a real rasteriser paints nothing for it, so neither do we
        pts = [poly for poly in pts
               if abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(poly, poly[1:] + poly[:1]))) > 4]
        if not pts:
            continue
        x0 = int(min(p[0] for poly in pts for p in poly)) - 2
        y0 = int(min(p[1] for poly in pts for p in poly)) - 2
        x1 = int(max(p[0] for poly in pts for p in poly)) + 3
        y1 = int(max(p[1] for poly in pts for p in poly)) + 3
        if x1 <= x0 or y1 <= y0 or x0 > img.width or x1 < 0:
            continue
        mask = Image.new('L', (x1 - x0, y1 - y0), 0)
        for poly in pts:                      # even-odd: counters cut out of bowls (nothing overlaps by now)
            layer = Image.new('L', mask.size, 0)
            ImageDraw.Draw(layer).polygon([(px - x0, py - y0) for px, py in poly], fill=255)
            mask = ImageChops.logical_xor(mask.convert('1'), layer.convert('1')).convert('L')
        rgb, alpha = colour_of(name)
        if alpha < 1:
            mask = mask.point(lambda v: int(v * alpha))
        img.paste(rgb, (x0, y0), mask)


def frame(lines, axes_for, height, key=None):
    """key: (row, label) draws a key cap at the right of that row, in the font's hairline voice."""
    img = Image.new('RGB', (WIDTH * SS, height * SS), PAPER)
    for i, (text, extra) in enumerate(lines):
        if text:
            draw_line(img, text, MARGIN + SIZE + i * LINE, axes_for(i), extra)
    if key:
        row, label = key
        w = (len(label) * 0.6 + 1.0) * SIZE
        x1, y0 = WIDTH - MARGIN, MARGIN + row * LINE - 2
        box = [(x1 - w) * SS, y0 * SS, x1 * SS, (y0 + SIZE + 12) * SS]
        ImageDraw.Draw(img).rounded_rectangle(box, radius=5 * SS, outline=INK, width=2 * SS)
        draw_line(img, label, MARGIN + SIZE + row * LINE, {}, ('ss04',), x=x1 - w + 0.5 * SIZE, plain=True)
    return img.resize((WIDTH, height), Image.LANCZOS)


def taken(text, reply):
    """What a line becomes when its reply is taken (the same rule as hunch.js)."""
    if '\u2192' not in reply:
        return text + reply
    fix = reply.split('\u2192', 1)[1].strip()
    head = text.rstrip("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'")
    return head.rstrip() if fix == 'once' else head + fix


def main():
    now = datetime.datetime.now()
    told = {'CLOK': 1, 'HRTN': now.hour // 10, 'HRON': now.hour % 10, 'MNTN': now.minute // 10,
            'MNON': now.minute % 10, 'WDAY': now.weekday(), 'MNTH': now.month - 1, 'DAYT': now.day // 10,
            'DAYO': now.day % 10, 'YRTN': now.year % 100 // 10, 'YRON': now.year % 10}
    # (what is typed, what happens at the pause, what is typed after that)
    script = [('thank y', 'tab', ' your help'), ('I am so happy to see you!', None, ''), ('who are you?', 'tab', ''),
              ('what is the date?', None, ''), ('i could of gone, its a shame', 'fix', ''), ('84/7=', 'tab', '')]
    after = ['this is terrible and I hate it', 'I feel so alone.', 'send it asap, this is *really* good (I think)',
             'nice work :) see you <3 or not >:(']
    rows = len(script) + len(after)
    height = MARGIN * 2 + rows * LINE
    frames, durations = [], []
    period = 1.4
    clock_t = 0.0

    def clock(t, kick=0.0):
        w = 2 * math.pi * t / period
        ax = dict(told)
        ax.update({'TIMC': (1 - math.cos(w)) / 2, 'TIMS': math.sin(w),
                   'JITR': math.sin(2 * math.pi * t / 0.17), 'KICK': kick})
        return ax

    done = []

    def shot(current, ms, kick=0.0, key=None, inks=0.0):
        nonlocal clock_t
        lines = [(t, ()) for t in done] + [(current, ())] + [('', ())] * (rows - len(done) - 1)
        active, now = len(done), clock_t

        def axes(i):
            ax = clock(now, kick if i == active else 0.0)
            ax['INKS'] = inks if i == active else 0.0
            return ax
        frames.append(frame(lines, axes, height, (active, key) if key else None))
        durations.append(ms)
        clock_t += ms / 1000

    def type_out(line, start=0):
        for n in range(start + 1, len(line) + 1):
            shot(line[:n], 170 if line[n - 1] == ' ' else 85, 0.55)

    # part one: lines are typed.  At a pause a key is pressed, and the line takes what the font said.
    early = None
    for line, key, more in script:
        type_out(line)
        for _ in range(5):
            shot(line, 90)
        if key:
            for _ in range(3):
                shot(line, 90, key=key)
            if key == 'tab':                            # the hairline thickens to ink, then it is typed
                for inks in (0.25, 0.6, 1.0):
                    shot(line, 60, key=key, inks=inks)
            line = taken(line, read_back(line)[1]) if key == 'tab' else proofread(line)
            shot(line, 90, 1.0, key=key)                # the taken reply lands as typed text
            for _ in range(4):
                shot(line, 90)
        if more:
            type_out(line + more, len(line))
            line += more
            for _ in range(4):
                shot(line, 90)
        early = early or len(frames) - 12
        done.append(line)

    # part two: more lines appear and everything keeps moving for two turns of the clock
    lines = [(t, ()) for t in done + after]
    steps = 28
    for n in range(steps * 2):
        now = clock_t
        frames.append(frame(lines, lambda i: clock(now), height))
        durations.append(50)
        clock_t += period / steps

    out = os.path.join(ROOT, 'dist', 'hunch-demo.gif')
    pal = frames[-1].quantize(colors=64, method=Image.Quantize.MEDIANCUT)
    quant = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in frames]
    quant[0].save(out, save_all=True, append_images=quant[1:], duration=durations, loop=0, optimize=False)
    print(out, len(frames), 'frames', os.path.getsize(out) // 1000, 'KB', '%dx%d' % (WIDTH, height))
    os.makedirs(os.path.join(ROOT, 'build'), exist_ok=True)
    frames[-1].save(os.path.join(ROOT, 'build', 'film-last.png'))
    frames[early].save(os.path.join(ROOT, 'build', 'film-early.png'))


if __name__ == '__main__':
    main()
