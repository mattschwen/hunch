"""Stroke-skeleton drawing kit for Hunch.

Every glyph is a list of elements: centre-line strokes (class P) and filled
shapes.  Outlines come from expanding the strokes with Skia, optionally
clipping each stroke to a box (gives flat cuts on diagonals), then merging.

Stroke contrast: the skeleton is stretched vertically by 1/CONTRAST before it
is stroked and squashed back afterwards, so horizontal strokes come out
thinner than vertical stems, the way a drawn sans does it.
"""
from pathops import Path, PathOp, LineCap, LineJoin, op

UPM = 1000
W = 600            # advance of every base glyph
S = 84             # vertical stem thickness
CONTRAST = 0.88    # horizontal thickness / vertical thickness
K = 0.62           # corner squareness: 0.5523 = ellipse, higher = squarer


def lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def corner_cubic(p0, c, p1, k=None):
    """Quarter turn from p0 to p1 that bulges toward corner c."""
    k = K if k is None else k
    return (p0, lerp(p0, c, k), lerp(p1, c, k), p1)


def _split(cub, t):
    p0, p1, p2, p3 = cub
    a, b, c = lerp(p0, p1, t), lerp(p1, p2, t), lerp(p2, p3, t)
    d, e = lerp(a, b, t), lerp(b, c, t)
    f = lerp(d, e, t)
    return (p0, a, d, f), (f, e, c, p3)


def subcubic(cub, t0, t1):
    """Piece of a cubic between parameters t0 and t1 (t0 < t1)."""
    left, _ = _split(cub, t1)
    if t0 <= 0:
        return left
    _, right = _split(left, t0 / t1)
    return right


class P:
    """A centre-line path.  Methods chain."""

    def __init__(self):
        self.segs = []      # ('M', pt) | ('L', pt) | ('B', c1, c2, pt) | ('Z',)
        self.cur = None

    # -- construction -------------------------------------------------
    def M(self, x, y):
        self.segs.append(('M', (x, y)))
        self.cur = (x, y)
        return self

    def L(self, x, y):
        self.segs.append(('L', (x, y)))
        self.cur = (x, y)
        return self

    def B(self, x1, y1, x2, y2, x, y):
        self.segs.append(('B', (x1, y1), (x2, y2), (x, y)))
        self.cur = (x, y)
        return self

    def C(self, cx, cy, x, y, k=None):
        """Turn through corner (cx, cy) and arrive at (x, y)."""
        _, c1, c2, p = corner_cubic(self.cur, (cx, cy), (x, y), k)
        return self.B(c1[0], c1[1], c2[0], c2[1], p[0], p[1])

    def Ct(self, cx, cy, x, y, t, k=None):
        """Like C but stop part way (0 < t < 1): an open terminal."""
        cub = subcubic(corner_cubic(self.cur, (cx, cy), (x, y), k), 0, t)
        return self.B(cub[1][0], cub[1][1], cub[2][0], cub[2][1], cub[3][0], cub[3][1])

    @classmethod
    def arc0(cls, p0, c, p1, t, k=None):
        """Start part way (at t) along the turn p0 -> c -> p1, travel to p1."""
        cub = subcubic(corner_cubic(p0, c, p1, k), t, 1)
        self = cls()
        self.M(cub[0][0], cub[0][1])
        return self.B(cub[1][0], cub[1][1], cub[2][0], cub[2][1], cub[3][0], cub[3][1])

    def Z(self):
        self.segs.append(('Z',))
        return self

    # -- transforms ---------------------------------------------------
    def map(self, fn):
        out = P()
        for s in self.segs:
            out.segs.append((s[0],) + tuple(fn(pt) for pt in s[1:]))
        return out

    def mirror(self, axis=W / 2):
        return self.map(lambda p: (2 * axis - p[0], p[1]))

    def rot180(self, cx, cy):
        return self.map(lambda p: (2 * cx - p[0], 2 * cy - p[1]))

    def shift(self, dx, dy):
        return self.map(lambda p: (p[0] + dx, p[1] + dy))

    def scale(self, sx, sy, ox=0, oy=0):
        return self.map(lambda p: (ox + (p[0] - ox) * sx, oy + (p[1] - oy) * sy))

    # -- output -------------------------------------------------------
    def to_skia(self, ysc=1.0):
        sk = Path()
        for s in self.segs:
            if s[0] == 'M':
                sk.moveTo(s[1][0], s[1][1] * ysc)
            elif s[0] == 'L':
                sk.lineTo(s[1][0], s[1][1] * ysc)
            elif s[0] == 'B':
                sk.cubicTo(s[1][0], s[1][1] * ysc, s[2][0], s[2][1] * ysc, s[3][0], s[3][1] * ysc)
            else:
                sk.close()
        return sk


class Stroke:
    # most: the thickest a tone's pen may draw this stroke in the Regular, where strokes stand close (@, *);
    # bar: how much thicker its level parts are in a pen that draws them as hairlines (z, which stands on two)
    def __init__(self, path, w=None, clip=None, join='miter', most=None, bar=None):
        self.path, self.w, self.clip, self.join, self.most, self.bar = path, w, clip, join, most, bar


class Fill:
    def __init__(self, path):
        self.path = path


def st(path, w=None, clip=None, join='miter', most=None, bar=None):
    return Stroke(path, w, clip, join, most, bar)


def blob(cx, cy, rx, ry=None, k=0.72):
    """Filled superellipse: the dot shape used across the face."""
    ry = rx if ry is None else ry
    p = (P().M(cx, cy - ry)
         .C(cx - rx, cy - ry, cx - rx, cy, k).C(cx - rx, cy + ry, cx, cy + ry, k)
         .C(cx + rx, cy + ry, cx + rx, cy, k).C(cx + rx, cy - ry, cx, cy - ry, k).Z())
    return Fill(p)


def ring(cx, cy, rx, ry, k=None):
    return (P().M(cx, cy - ry)
            .C(cx - rx, cy - ry, cx - rx, cy, k).C(cx - rx, cy + ry, cx, cy + ry, k)
            .C(cx + rx, cy + ry, cx + rx, cy, k).C(cx + rx, cy - ry, cx, cy - ry, k).Z())


def _rect(x0, y0, x1, y1):
    r = Path()
    r.moveTo(x0, y0); r.lineTo(x1, y0); r.lineTo(x1, y1); r.lineTo(x0, y1); r.close()
    return r


_JOIN = {'miter': LineJoin.MITER_JOIN, 'round': LineJoin.ROUND_JOIN, 'bevel': LineJoin.BEVEL_JOIN}


def outline(elements, style='regular', weight=1.0, soft=False):
    """Turn glyph elements into one merged Skia path (y up, font units).

    style 'regular': the text face.  weight scales every stroke; soft rounds
                     the stroke ends and corners.
    style 'ghost':   hairline twin used for what the font says back.
    """
    contrast = CONTRAST if style == 'regular' else 1.0
    cap = LineCap.ROUND_CAP if soft else LineCap.BUTT_CAP
    acc = Path()
    for el in elements:
        if isinstance(el, Fill):
            pts = [pt for seg in el.path.segs for pt in seg[1:]]
            cx = (min(p[0] for p in pts) + max(p[0] for p in pts)) / 2
            cy = (min(p[1] for p in pts) + max(p[1] for p in pts)) / 2
            # dots follow the weight; a hairline face has small solid dots
            k = weight ** 0.6 if style == 'regular' else GHOST_DOT
            piece = el.path.scale(k, k, cx, cy).to_skia()
        else:
            w = (el.w or S) * weight if style == 'regular' else GHOST_W
            piece = el.path.to_skia(1.0 / contrast)
            piece.stroke(w, cap, LineJoin.ROUND_JOIN if soft else _JOIN[el.join], 12)
            piece.convertConicsToQuads(0.1)
            if contrast != 1.0:
                piece = piece.transform(1, 0, 0, contrast, 0, 0)
            if el.clip:
                piece = op(piece, _rect(*el.clip), PathOp.INTERSECTION)
        acc = op(acc, piece, PathOp.UNION)
    acc.convertConicsToQuads(0.1)
    acc.simplify(fix_winding=True, keep_starting_points=False, clockwise=True)
    return acc


GHOST_W = 38       # hairline thickness of the ghost face (30 until 5.59: it broke up at text size)
GHOST_DOT = 0.44   # its dots, relative to the text face's dots
