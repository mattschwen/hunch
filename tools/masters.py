"""The letters a type designer draws, as UFO sources (Glyphs, FontLab, RoboFont and others open them).

    python tools/masters.py              write design/masters/default.ufo and design/reference/<tone>.ufo
                                         from the built font (run src/build.py first)
    python tools/masters.py check        read design/masters/default.ufo back as if it were a tone, and
                                         check every letter matches the built font point for point

default.ufo is every typed letter as the font draws it at rest: the starting point.  To draw a tone,
copy it to design/masters/<tone>.ufo (joy, calm, anger, sad, fear, urgent, sarcasm) and move the
points: the build blends from the default letter to the drawn one as the network reads more of that
tone.  Nothing may be added or taken away, and the order of the points must stay (see design/BRIEF.md).

design/reference/<tone>.ufo is what the font does now, worked out in code: since 5.58 each tone's own pen
and proportions (src/pens.py).  It is there to look at, and to be bettered.
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, 'src'), os.path.join(ROOT, 'tools')]
from fontTools.ttLib import TTFont                     # noqa: E402
from fontTools.ufoLib import UFOWriter                 # noqa: E402

import net                                             # noqa: E402

DESIGN = os.path.join(ROOT, 'design')


class Glyph:
    def __init__(self, width, unicodes):
        self.width, self.unicodes = width, unicodes


def letters(font):
    """The typed letters, digits and marks that the tones move: simple outlines reached from ASCII."""
    glyf, cmap = font['glyf'], font.getBestCmap()
    names = []
    for code in range(0x21, 0x7F):
        name = cmap.get(code)
        if name and name not in names and not glyf[name].isComposite() and glyf[name].numberOfContours > 0:
            names.append(name)
    return names


def contours(glyph):
    """[(points, on-curve flags)] of a TrueType outline, in its stored order."""
    out, start = [], 0
    for end in glyph.endPtsOfContours:
        out.append((list(glyph.coordinates[start:end + 1]), [bool(f & 1) for f in glyph.flags[start:end + 1]]))
        start = end + 1
    return out


def draw(rings):
    """A function that draws these contours onto a point pen, point for point and in order."""
    def into(pen):
        for pts, on in rings:
            pen.beginPath()
            for i, (pt, o) in enumerate(zip(pts, on)):
                prev_on = on[i - 1]
                pen.addPoint((int(pt[0]), int(pt[1])), segmentType=('line' if prev_on else 'qcurve') if o else None)
            pen.endPath()
    return into


def write(path, font, names, moved=None):
    """A UFO of these letters; moved: {name: [(dx, dy)]} to add to the points (for the reference tones)."""
    writer = UFOWriter(path, structure='package')
    cmap = font.getBestCmap()
    rev = {}
    for code, name in cmap.items():
        rev.setdefault(name, []).append(code)
    glyphs = writer.getGlyphSet()
    hmtx, glyf = font['hmtx'], font['glyf']
    for name in names:
        rings = contours(glyf[name])
        if moved and name in moved:
            d, i, out = moved[name], 0, []
            for pts, on in rings:
                out.append(([(x + d[i + k][0], y + d[i + k][1]) for k, (x, y) in enumerate(pts)], on))
                i += len(pts)
            rings = out
        glyphs.writeGlyph(name, Glyph(hmtx[name][0], sorted(rev.get(name, []))), draw(rings))
    glyphs.writeContents()
    head, os2 = font['head'], font['OS/2']
    info = type('Info', (), {})()
    info.familyName, info.styleName = 'Hunch', os.path.basename(path)[:-4]
    info.unitsPerEm, info.xHeight, info.capHeight = head.unitsPerEm, os2.sxHeight, os2.sCapHeight
    info.ascender, info.descender = os2.sTypoAscender, os2.sTypoDescender
    writer.writeInfo(info)
    writer.writeLayerContents()
    writer.close()


def stand_in(glyph, tone, stem, name=None):
    """The deltas a tone gives a letter at full strength (the static part, not the motion): since 5.58 the pen of
    that tone (src/pens.py), point for point; for a glyph the pens do not draw, net.SHAPE's formula."""
    from glyphs import GLYPHS
    import glyphs_ext  # noqa: F401
    import pens
    if name in GLYPHS and GLYPHS[name][1]:
        try:
            _, faces = pens.compile_faces(pens.faces(name, GLYPHS[name][1]))
            if len(faces[tone]) == len(glyph.coordinates):
                return [(x1 - x0, y1 - y0) for (x0, y0), (x1, y1) in zip(glyph.coordinates, faces[tone])]
        except AssertionError:
            pass
    weight, lean, rise = net.SHAPE[tone]
    grow = weight * stem / 2
    return [(round(nx * grow + lean * (y - 250)), round(ny * grow + rise * max(0, y)))
            for (x, y), (nx, ny) in zip(glyph.coordinates, net.normals(glyph))]


def main():
    font = TTFont(os.path.join(ROOT, 'dist', 'Hunch-Regular.ttf'))
    names = letters(font)
    import shutil
    import draw as drawing
    import outlines
    os.makedirs(os.path.join(DESIGN, 'masters'), exist_ok=True)
    os.makedirs(os.path.join(DESIGN, 'reference'), exist_ok=True)
    path = os.path.join(DESIGN, 'masters', 'default.ufo')
    shutil.rmtree(path, ignore_errors=True)
    write(path, font, names)
    stem = drawing.S * outlines.BASE
    for _, tone in net.TONES:
        ref = os.path.join(DESIGN, 'reference', tone + '.ufo')
        shutil.rmtree(ref, ignore_errors=True)
        write(ref, font, names, {n: stand_in(font['glyf'][n], tone, stem, n) for n in names})
    print('%d letters -> design/masters/default.ufo; the faces of %d tones -> design/reference/'
          % (len(names), len(net.TONES)))


def check():
    """Read default.ufo back through the build's own reader, as if it were a tone: every letter must be
    taken, and every point must be where the built font has it."""
    import build
    font = TTFont(os.path.join(ROOT, 'dist', 'Hunch-Regular.ttf'))
    names = letters(font)
    glyf = font['glyf']
    tones, keep = net.TONES, build.MASTERS
    try:
        net.TONES = [('NJOY', 'default')]                 # read default.ufo as a "tone"
        drawn, report = build.masters(glyf, names)
    finally:
        net.TONES = tones
    taken, refused = report.get('default', (0, []))
    moved = [n for n in drawn if drawn[n]['default'] != [tuple(map(int, p)) for p in glyf[n].coordinates]]
    print('%d of %d letters read back; %d refused; %d not where the font has them' % (taken, len(names), len(refused), len(moved)))
    ok = taken == len(names) and not refused and not moved
    # A drawn letter is used: a sarcastic "o" moved 20 units right becomes the sarcasm delta of "o";
    # and a letter with a point missing is refused, not blended into nonsense.
    import shutil
    import tempfile
    from fontTools.pens.recordingPen import RecordingPointPen
    from fontTools.ufoLib import UFOReader
    tmp = tempfile.mkdtemp()
    try:
        sarc = os.path.join(tmp, 'sarcasm.ufo')
        shutil.copytree(os.path.join(DESIGN, 'masters', 'default.ufo'), sarc)
        reader = UFOReader(sarc).getGlyphSet()
        writer = UFOWriter(sarc).getGlyphSet()
        for name, how in (('o', 'move'), ('e', 'drop')):
            pen = RecordingPointPen()
            reader.readGlyph(name, None, pen)
            rings, cur = [], None
            for op, args, kw in pen.value:
                if op == 'beginPath':
                    cur = []
                elif op == 'addPoint':
                    cur.append((args[0], kw.get('segmentType', args[1] if len(args) > 1 else None)))
                elif op == 'endPath':
                    rings.append(cur)
            if how == 'move':
                rings = [[((x + 20, y), t) for (x, y), t in ring] for ring in rings]
            else:
                rings[0] = rings[0][:-1]

            def put(pen, rings=rings):
                for ring in rings:
                    pen.beginPath()
                    for pt, t in ring:
                        pen.addPoint(pt, segmentType=t)
                    pen.endPath()
            writer.writeGlyph(name, Glyph(600, []), put)
        writer.writeContents()
        build.MASTERS = tmp
        drawn, report = build.masters(glyf, names)
    finally:
        build.MASTERS = keep
        shutil.rmtree(tmp, ignore_errors=True)
    taken, refused = report.get('sarcasm', (0, []))
    tuples = net.tone_tuples(glyf['o'], 14, 100, ({'TIMC': (0, 1, 1)},) * 5, drawn.get('o'))
    sar = [t for t in tuples if set(t.axes) == {'NSAR'}]
    used = bool(sar) and all(c == (20, 0) for c in sar[0].coordinates[:len(glyf['o'].coordinates)])
    print('a drawn sarcastic "o" is its sarcasm, 20 units right: %s; a drawn "e" with a point missing is refused: %s'
          % (used, refused == ['e']))
    return 0 if ok and used and refused == ['e'] and taken == len(names) - 1 else 1


if __name__ == '__main__':
    sys.exit(check() if sys.argv[1:2] == ['check'] else main())
