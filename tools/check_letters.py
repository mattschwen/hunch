#!/usr/bin/env python3
"""check_letters.py: every letter in every tone and both weights, drawn from src/ (no font is built).

Two things may not happen to a letter when a tone's pen draws it:

  a counter closes or tears open   the e of fear, the infinity sign of 5.71, whose loops were solid
  a crack opens inside a stroke    where two pieces of it meet and their edges do not

    python tools/check_letters.py [src]
"""
import math
import os
import sys

import pathops
from fontTools.pens.basePen import decomposeQuadraticSegment
from fontTools.pens.recordingPen import RecordingPen

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(ROOT, 'src'))
import glyphs_ext   # noqa: E402,F401  (adds its drawings to GLYPHS)
import pens         # noqa: E402
from glyphs import GLYPHS   # noqa: E402

# the counters a letter has, whoever draws it; a character that is not here has none
# how many counters each character has, whoever draws it; one that is not here has none
COUNTERS = {
    1: 'abdegopqADOPQR0469#@ÆŒðÐĐđþÞàáâãäāăèéêëēėěğģòóôõöōőůÀÁÂÃÄĀĂĎÒÓÔÕÖŌŐŔŘŮďŖąĄę˚¢§©ªº°¼¾',
    2: 'B8$%&æœøØåÅ®∞',
    3: '‰'}
WEIGHTS = (('Regular', 1.0), ('Bold', 1.38))
CRACK, SEEN = 6, 8      # a hole less than 6 units across is a crack; one of less than 8 square units is never seen


def drawings(char, codes, els, base):
    """A character's outlines by tone, as the build draws them: [(flags, contour ends, {face: points})]."""
    if ord(char) < 128:
        glyph, rest = pens.compile_faces(pens.faces(*els, base))
        rest = dict(rest, default=glyph.coordinates)
    else:                                       # only the 94 characters of ASCII move with a tone
        glyph = pens.single(els[1], base=base)
        rest = {'default': glyph.coordinates}
    return glyph.flags, glyph.endPtsOfContours, rest


def outline(flags, ends, points):
    """The outline as one path without overlaps: what is left inside it is a counter or a crack."""
    path, start = pathops.Path(), 0
    pen = path.getPen()
    for end in ends:
        c = [(points[i], flags[i] & 1) for i in range(start, end + 1)]
        start = end + 1
        on = next((i for i, p in enumerate(c) if p[1]), None)
        if on is None:
            pen.qCurveTo(*[p for p, _ in c], None)
            pen.closePath()
            continue
        c = c[on:] + c[:on + 1]
        pen.moveTo(tuple(c[0][0]))
        off = []
        for p, is_on in c[1:]:
            if not is_on:
                off.append(tuple(p))
            elif off:
                pen.qCurveTo(*off, tuple(p))
                off = []
            else:
                pen.lineTo(tuple(p))
        pen.closePath()
    return pathops.simplify(path, fix_winding=True, keep_starting_points=False)


def polygons(path):
    rec, out = RecordingPen(), []
    path.draw(rec)
    for verb, a in rec.value:
        if verb == 'moveTo':
            out.append([a[0]])
        elif verb == 'lineTo':
            out[-1].append(a[0])
        elif verb == 'qCurveTo':
            if a[-1] is None:                   # a contour of curves alone starts between its last two points
                a = a[:-1]
                a += (((a[-1][0] + a[0][0]) / 2, (a[-1][1] + a[0][1]) / 2),)
                out.append([a[-1]])
            for c, e in decomposeQuadraticSegment(a):
                p = out[-1][-1]
                for t in (0.25, 0.5, 0.75, 1):
                    k = ((1 - t) ** 2, 2 * t * (1 - t), t * t)
                    out[-1].append(tuple(k[0] * p[i] + k[1] * c[i] + k[2] * e[i] for i in (0, 1)))
    return [p for p in out if len(p) > 2]


def holes(path):
    """(counters, cracks) of a drawing."""
    found = []
    for p in polygons(path):
        pairs = list(zip(p, p[1:] + p[:1]))
        found.append((sum(a[0] * b[1] - b[0] * a[1] for a, b in pairs) / 2, sum(math.dist(a, b) for a, b in pairs)))
    if not found:
        return 0, 0
    ink = max(found, key=lambda f: abs(f[0]))[0]
    wide = [2 * abs(a) / max(length, 1) for a, length in found if a * ink < 0 and abs(a) >= SEEN]
    return sum(w >= CRACK for w in wide), sum(w < CRACK for w in wide)


def main():
    want = {c: n for n, chars in COUNTERS.items() for c in chars}
    seen, bad = 0, []
    for name, (codes, els) in GLYPHS.items():
        chars = [chr(c) for c in codes if c > 32] if els else []
        if not chars:
            continue
        for weight, base in WEIGHTS:
            flags, ends, faces = drawings(chars[0], codes, (name, els), base)
            for face, points in faces.items():
                seen += 1
                counters, cracks = holes(outline(flags, ends, [tuple(p) for p in points]))
                where = '%s %s, %s' % (weight, 'plain' if face == 'default' else face, chars[0])
                if counters != want.get(chars[0], 0):
                    bad.append('%s: %d counters, not %d' % (where, counters, want.get(chars[0], 0)))
                if cracks:
                    bad.append('%s: %d cracks inside its strokes' % (where, cracks))
    for line in bad:
        print('FAIL', line)
    print('%d drawings: every counter open, no crack in a stroke' % seen if not bad else
          '%d drawings, %d faults' % (seen, len(bad)))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
