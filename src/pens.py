"""The tone faces: one skeleton, eight pens (since 5.58).

A letter of Hunch is a set of centre-line strokes (src/glyphs.py).  Until 5.57 a tone moved the finished
outline: a little heavier, a lean, a lift, the same formula for every tone (SHAPE in src/net.py), so every
tone looked like the same typeface.  Here each tone draws the skeleton again with a pen and proportions of
its own, so at full strength each is a typeface of its own:

    default   the text face: a little contrast, strokes thinner where they leave a stem, curved ends cut at an
              angle (since 5.59)
    joy      a round pen, heavy: round ends, a taller x-height, round curves, letters    rounded and bubbly
              that bounce
    calm      a broad nib at 30 degrees: thick and thin by direction, tapered, wide    airy, written
    anger     a square pen, black: spiked ends, squarer curves, a forward lean         black and sharp
    sad       a hairline that drags: tapering ends, a small x-height, a sag            thin and low
    fear      a thin pen that shakes: narrow, leaning back, the points tremble        thin and shaky
    urgent    a condensed pen, hard italic                                              fast
    sarcasm   a pointed pen: thick stems and diagonals, hairline bars, ball ends,    mock-elegant
              raised

A variable font can only blend between drawings with the same points in the same order.  So the strokes are
not merged (Skia's union gives a different outline for every weight): each stroke is its own contour,
expanded here by a rule that gives the same number of points whatever the pen.  The overlaps are flagged
(OVERLAP_SIMPLE), as variable fonts do.  The curves of all eight are turned into TrueType's quadratics
together (cu2qu's curves_to_quadratic), which keeps them point for point.  A designer's drawing in
design/masters still takes the place of a generated face.

Since 5.59 every other glyph drawn at text weight goes through the default pen too (single, called by
tt_glyph in src/outlines.py): accented letters, symbols, the word-list mood sets and the volume ramps.  So an
é matches its e.  Only the hairline voice of the replies is still stroked by Skia (src/draw.py).
"""
import hashlib
import math

from fontTools.cu2qu import curves_to_quadratic
from fontTools.ttLib.tables import ttProgram
from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphCoordinates, flagOnCurve, flagOverlapSimple

from draw import Stroke, Fill, S, CONTRAST
from glyphs import XH, CAP, ASC, DESC

KAPPA = 0.5523
H = S * CONTRAST                     # a horizontal stroke of the text face
# Each face: the pen ('v' and 'h': how thick a stroke is travelling up and travelling across, 'p' under 2 to keep
# diagonals heavy; or a broad 'nib' at an 'angle', with a 'hair' line; 'taper' thins the ends), the ends ('round',
# 'spike'), and the skeleton's proportions ('xh' units added to the x-height, 'width', 'slant', curve 'full'ness,
# 'droop', 'rise', 'bounce': each letter lifted or dropped, 'tremble'), and the dots ('dot').
FACES = {
    'default': {'pen': {'v': S, 'h': S * 0.78}, 'cap': {'angle': 16}, 'full': 1.06, 'joint': 0.42},
    'joy': {'pen': {'v': 118, 'h': 114}, 'cap': {'round': 1}, 'xh': 44, 'width': 1.06, 'full': 0.8, 'dot': 1.4,
            'bounce': 34},
    'calm': {'pen': {'nib': 100, 'angle': 30, 'hair': 30, 'taper': 0.25}, 'cap': {'round': 0.3}, 'xh': -14,
             'width': 1.1, 'full': 0.95},
    'anger': {'pen': {'v': 150, 'h': 118}, 'cap': {'spike': 0.4}, 'width': 0.9, 'full': 1.3, 'slant': 0.08},
    'sad': {'pen': {'v': 48, 'h': 40, 'taper': 0.35}, 'cap': {'round': 0.6}, 'xh': -70, 'width': 0.9, 'droop': 0.06,
            'slant': -0.03},
    'fear': {'pen': {'v': 56, 'h': 46, 'taper': 0.3}, 'cap': {'spike': 0.18}, 'xh': -30, 'width': 0.74, 'slant': -0.13,
             'tremble': 24},
    'urgent': {'pen': {'v': 112, 'h': 80}, 'xh': 10, 'width': 0.84, 'full': 1.15, 'slant': 0.32},
    'sarcasm': {'pen': {'v': 134, 'h': 44, 'p': 1.3}, 'cap': {'round': 1}, 'xh': -24, 'width': 1.04, 'full': 1.05,
                'dot': 1.3, 'rise': 0.05},
}
# The marks on letters (é, ñ, ő) are small: at a letter's weight a ring closes and a tilde is a lump.  So the heavy tones
# draw them with a lighter and more even pen, and fear shakes them less.  What is not here is as in FACES.
MARK_FACES = {
    'joy': {'pen': {'v': 100, 'h': 92}},
    'calm': {'pen': {'nib': 48, 'angle': 30, 'hair': 44, 'taper': 0.15}},
    'anger': {'pen': {'v': 102, 'h': 88}, 'cap': {'spike': 0.2}, 'full': 1.1},
    'fear': {'tremble': 7},
    'urgent': {'pen': {'v': 92, 'h': 78}},
    'sarcasm': {'pen': {'v': 104, 'h': 60, 'p': 1.3}},
}
HEAVIEST = 1.66 * S                  # a stem thicker than this clogs a 600-unit cell


def add(a, b): return (a[0] + b[0], a[1] + b[1])
def sub(a, b): return (a[0] - b[0], a[1] - b[1])
def mul(a, k): return (a[0] * k, a[1] * k)
def lerp(a, b, t): return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def norm(v):
    L = math.hypot(*v)
    return (v[0] / L, v[1] / L) if L > 1e-9 else (0.0, 0.0)


def left(v): return (-v[1], v[0])


def isect(p, d, q, e):
    den = d[0] * e[1] - d[1] * e[0]
    if abs(den) < 1e-6:
        return None
    t = ((q[0] - p[0]) * e[1] - (q[1] - p[1]) * e[0]) / den
    return (p[0] + d[0] * t, p[1] + d[1] * t)


def reverse(c):
    """A closed contour [start, seg, ...] run the other way round.  seg: ('L', end) or ('C', c1, c2, end)."""
    nodes = [c[0]] + [sg[-1] for sg in c[1:]]
    out = [nodes[-1]]
    for i in range(len(c) - 1, 0, -1):
        sg = c[i]
        out.append(('C', sg[2], sg[1], nodes[i - 1]) if sg[0] == 'C' else ('L', nodes[i - 1]))
    return out


def area(c):
    nodes = [c[0]] + [sg[-1] for sg in c[1:]]
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(nodes, nodes[1:] + nodes[:1])) / 2


def pieces(path):
    """A skeleton path -> ([(p0, c1, c2, p3, 'L' or 'B')], closed?)."""
    out, cur, start, closed = [], None, None, False
    for s in path.segs:
        if s[0] == 'M':
            cur = start = s[1]
        elif s[0] == 'L':
            out.append((cur, lerp(cur, s[1], 1 / 3), lerp(cur, s[1], 2 / 3), s[1], 'L'))
            cur = s[1]
        elif s[0] == 'B':
            out.append((cur, s[1], s[2], s[3], 'B'))
            cur = s[3]
        elif s[0] == 'Z':
            if math.dist(cur, start) > 0.5:
                out.append((cur, lerp(cur, start, 1 / 3), lerp(cur, start, 2 / 3), start, 'L'))
            closed = True
    return out, closed


def bounce(f, name):
    """How far a face lifts or drops a whole letter ('bounce'), the same for the letter wherever it stands."""
    b = f.get('bounce', 0)
    return b * (hashlib.md5(name.encode()).digest()[0] / 127.5 - 1) if b else 0


def level(y, x, f, name):
    """Where a face puts a height of the skeleton (a band: the baseline, the x-height), at x in the face."""
    xh = f.get('xh', 0)
    if xh:
        y += xh * min(1, max(0, (y - 200) / (XH - 200))) if y <= XH + 40 else xh
    y -= f.get('droop', 0) * (x - 300)
    y += f.get('rise', 0) * max(0, y)
    return y + bounce(f, name)


def carried(p, f, name):
    """Where a face takes a place on a letter: x-height, width, lean, droop, rise and lift, all but the tremble."""
    x, y = p
    xh = f.get('xh', 0)
    if xh:
        y += xh * min(1, max(0, (y - 200) / (XH - 200))) if y <= XH + 40 else xh
    x = 300 + (x - 300) * f.get('width', 1)
    x += f.get('slant', 0) * (y - 260)
    y -= f.get('droop', 0) * (x - 300)
    y += f.get('rise', 0) * max(0, y)
    return (x, y + bounce(f, name))


def worn(face, part, middle):
    """Where a tone puts the two parts of a letter that wears a mark: ((x, y) for the letter, (x, y) for the mark), each
    from where the part is drawn.  part: the letter's entry in PARTS (src/glyphs_ext.py); middle: of the mark, at home."""
    letter, aside, mark, (dx, dy) = part
    f = goes = FACES[face]
    if mark == 'mk.tick':                      # a caron beside a tall letter keeps its distance: the tones thicken both
        goes = dict(f, width=max(1.12, f.get('width', 1)))
    x, y = sub(carried((300 + aside, 250), f, letter), carried((300, 250), f, letter))
    a, b = sub(carried(add(middle, (dx, dy)), goes, letter), carried(middle, f, mark))
    return (x, y), (a, b)


def reshape(pc, f, name, k):
    """The skeleton in a face's proportions: x-height, width, lean, fullness of curves, droop, lift, bounce,
    tremble."""
    def mp(p, i):
        return carried(p, f, name)

    been = []

    def shake(p, i):                          # tremble: each point on the line moves, its handle with it, so a curve
        j = f.get('tremble', 0)               # shakes as a whole and keeps its shape
        if not j:
            return (0, 0)
        for q, by in been:                    # where the line comes back to a place it has been (a ring closes, the
            if math.dist(p, q) < 0.2 * S:     # bowl of an e passes its bar) both move as one, or the shape is torn
                return by
        h = hashlib.md5(('%s/%d/%d/%.0f/%.0f' % (name, k, i, p[0], p[1])).encode()).digest()
        been.append((p, (j * (h[0] / 127.5 - 1), j * (h[1] / 127.5 - 1))))
        return been[-1][1]
    out, open_ = [], math.dist(pc[0][0], pc[-1][3]) > 0.2 * S
    for i, (p0, c1, c2, p3, kind) in enumerate(pc):
        full = f.get('full', 1) if kind == 'B' else 1
        c1, c2 = add(p0, mul(sub(c1, p0), full)), add(p3, mul(sub(c2, p3), full))
        s0, s3 = shake(p0, 2 * i), shake(p3, 2 * i + 2)
        if open_ and kind == 'B' and len(pc) > 1:      # the last bit of an open curve is short: it moves as a whole, with
            if i == 0:                                 # the rest of its line, or it folds into a hook
                s0 = s3
            elif i == len(pc) - 1:
                s3 = s0
        a, d = add(mp(p0, 2 * i), s0), add(mp(p3, 2 * i + 2), s3)
        if kind == 'L':
            out.append((a, lerp(a, d, 1 / 3), lerp(a, d, 2 / 3), d, 'L'))
        else:
            out.append((a, add(mp(c1, 2 * i + 1), s0), add(mp(c2, 2 * i + 1), s3), d, 'B'))
    for i in range(1, len(out)):              # a shared end is one point, wherever the tremble took it
        p0, c1, c2, p3, kind = out[i]
        q = out[i - 1][3]
        out[i] = (q, c1 if kind == 'B' else lerp(q, p3, 1 / 3), c2 if kind == 'B' else lerp(q, p3, 2 / 3), p3, kind)
    return out


def width(pen, d, s):
    """How thick the pen draws, travelling along d (a unit vector), at s (0 to 1) along the stroke."""
    if pen.get('nib'):
        a = math.radians(pen['angle'])
        w = pen['nib'] * abs(d[0] * math.sin(a) - d[1] * math.cos(a)) + pen.get('hair', 20)
    else:                                      # an oval pen; 'tilt' turns it, so one diagonal is thick, the other thin;
        a = math.radians(pen.get('tilt', 0))   # 'p' under 2 squares it, so a diagonal stays nearly as thick as a stem
        dx, dy = d[0] * math.cos(a) + d[1] * math.sin(a), d[1] * math.cos(a) - d[0] * math.sin(a)
        p = pen.get('p', 2)
        w = math.hypot(pen['v'] * dy, pen['h'] * dx) if p == 2 else min(max(pen['v'], pen['h']), (
            abs(pen['v'] * dy) ** p + abs(pen['h'] * dx) ** p) ** (1 / p))
    if pen.get('taper'):
        e = min(s, 1 - s) * 2
        w *= 1 - pen['taper'] * max(0, 1 - e * 3)
    return w


def bez(pc, i, u):
    p0, c1, c2, p3, _ = pc[i]
    a, b, c = lerp(p0, c1, u), lerp(c1, c2, u), lerp(c2, p3, u)
    return lerp(lerp(a, b, u), lerp(b, c, u), u)


def meeting(elements, where=False, inside=False):
    """For each element, whether its start and its end run into another stroke alongside it: an arch or a bowl
    leaving a stem, the return of a u.  Those ends are drawn thinner (see thinner), so the crotch stays open, as a
    drawn sans does it.  A stroke that meets another square on (the foot of an i, the arms of E, the bar of T)
    keeps its weight.  Decided on the skeleton, so it is the same in every face.
    where=True: instead, for each end that sits on another stroke, (that stroke, its piece, where along it), so a
    face that moves points about (fear trembles) keeps the end on it; an end shared with another stroke's end
    follows the earlier stroke.
    inside=True: instead, whether each end sits on another stroke, away from that one's own ends."""
    lines = []
    for el in elements:
        pts = []
        if isinstance(el, Stroke):
            for p0, c1, c2, p3, kind in pieces(el.path)[0]:
                for t in range(25):
                    u = t / 24
                    a, b, c = lerp(p0, c1, u), lerp(c1, c2, u), lerp(c2, p3, u)
                    pts.append(lerp(lerp(a, b, u), lerp(b, c, u), u))
        lines.append(pts)
    out = []
    for i, el in enumerate(elements):
        if not isinstance(el, Stroke) or not lines[i]:
            out.append((None, None) if where else (False, False))
            continue
        pc, closed = pieces(el.path)
        flags, anchors, mids = [], [], []
        for E, t in ((pc[0][0], norm(sub(pc[0][1] if pc[0][1] != pc[0][0] else pc[0][3], pc[0][0]))),
                     (pc[-1][3], norm(sub(pc[-1][2] if pc[-1][2] != pc[-1][3] else pc[-1][0], pc[-1][3])))):
            hit, anchor, mid = False, None, False
            for j, other in enumerate(lines):
                if j == i or len(other) < 2 or closed:
                    continue
                m = min(range(len(other)), key=lambda q: math.dist(E, other[q]))
                if math.dist(E, other[m]) > 0.55 * S:
                    continue                    # not on it
                if min(math.dist(E, other[0]), math.dist(E, other[-1])) < 0.55 * S:
                    if j < i and anchor is None:     # where it ends, so the two run on as one (y, k)
                        anchor = (j, m // 25, (m % 25) / 24)
                    continue
                anchor = anchor or (j, m // 25, (m % 25) / 24)
                a, b = other[max(0, m - 1)], other[min(len(other) - 1, m + 1)]
                along = norm(sub(b, a))
                hit = hit or abs(t[0] * along[0] + t[1] * along[1]) > 0.64
                mid = True
            flags.append(hit)
            anchors.append(anchor)
            mids.append(mid)
        out.append(tuple(anchors) if where else tuple(mids) if inside else tuple(flags))
    return out


JOINT = 0.38                            # how much thinner a stroke is where it leaves a stem alongside it


def thinner(n, at, amount):
    """The factor on the pen for leg j of piece i of n, for a stroke whose start and/or end run into a stem."""
    def smooth(u):
        u = min(1.0, max(0.0, u))
        return u * u * (3 - 2 * u)

    def f(i, j):
        k = 1.0
        if at[0] and i == 0:
            k *= 1 - amount * (1 - smooth((j + 0.5) / 3 / 0.8))
        if at[1] and i == n - 1:
            k *= 1 - amount * (1 - smooth((3 - (j + 0.5)) / 3 / 0.8))
        return k
    return f


def offset(pc, pen, side, thin=None):
    """Each piece offset to one side (Tiller-Hanson, on its control polygon)."""
    n, out = len(pc), []
    for i, (p0, c1, c2, p3, kind) in enumerate(pc):
        pts, legs = [p0, c1, c2, p3], []
        for j in range(3):
            d = norm(sub(pts[j + 1], pts[j]))
            if d == (0.0, 0.0):
                d = norm(sub(p3, p0))
                if d == (0.0, 0.0):
                    d = (1.0, 0.0)
            w = width(pen, d, (i + (j + 0.5) / 3) / n) / 2 * side * (thin(i, j) if thin else 1)
            nn = left(d)
            legs.append((add(pts[j], mul(nn, w)), d, add(pts[j + 1], mul(nn, w))))
        q0, q3 = legs[0][0], legs[2][2]
        if thin and (thin(i, 0) != 1 or thin(i, 2) != 1):
            # a piece that thins toward a joint: each handle offset along its own leg, which keeps the ends'
            # directions; meeting the legs (below) goes wild when they are offset by different amounts
            out.append([q0, legs[0][2], legs[2][0], q3])
            continue
        q1 = isect(legs[0][0], legs[0][1], legs[1][0], legs[1][1]) or lerp(legs[0][2], legs[1][0], 0.5)
        q2 = isect(legs[1][2], legs[1][1], legs[2][2], legs[2][1]) or lerp(legs[1][2], legs[2][0], 0.5)
        # (legs that run almost side by side cross far away: a spike.  Then the curve keeps its own handles)
        far = 1.25 * math.dist(q0, q3) + 40
        if kind == 'L' or math.dist(q1, q0) > far or math.dist(q2, q3) > far:
            q1, q2 = (lerp(q0, q3, 1 / 3), lerp(q0, q3, 2 / 3)) if kind == 'L' else (add(q0, sub(c1, p0)), add(q3, sub(c2, p3)))
        out.append([q0, q1, q2, q3])
    return out


def sooner(c, u):
    """A curve without its last part, u (0 to 1) of it."""
    v = 1 - u
    a, b, d = lerp(c[0], c[1], v), lerp(c[1], c[2], v), lerp(c[2], c[3], v)
    e, f = lerp(a, b, v), lerp(b, d, v)
    return [c[0], a, e, lerp(e, f, v)]


def crossing(c, p, q):
    """Where the second half of a curve crosses the line from p to q, as (how far along the curve, the point)."""
    d = norm(sub(q, p))
    side = lambda u: (lambda e: (e[0] - p[0]) * d[1] - (e[1] - p[1]) * d[0])(bez([tuple(c) + (0,)], 0, u))
    a, b = 0.5, 0.999
    if side(a) * side(b) >= 0:
        return None
    for _ in range(30):
        m = (a + b) / 2
        a, b = (m, b) if side(a) * side(m) > 0 else (a, m)
    e = bez([tuple(c) + (0,)], 0, a)
    t = (e[0] - p[0]) * d[0] + (e[1] - p[1]) * d[1]
    return (a, e) if 0 < t < math.dist(p, q) else None


def corners(chain, pc, closed, bands=None):
    """Where two pieces meet at a corner, one of them straight, their edges end at the point where they cross.  Left long, the two ends run
    past it and back, and rounded to whole units that leaves cracks in the letter as fine as a hair.  bands: the
    heights (as functions of x) a letter is cut at; a corner past one is cut along it, edge by edge."""
    n = len(chain)
    for i in range(n if closed else n - 1):
        A, B = chain[i], chain[(i + 1) % n]
        ka, kb = pc[i][4], pc[(i + 1) % n][4]
        if ka != kb:                           # a curve into a straight piece, or out of one: cut where the two cross, if
            curve, line = (A, [B[0], B[3]]) if ka == 'B' else (B[::-1], [A[3], A[0]])      # they do (the inner edges)
            hit = crossing(curve, *line)
            if hit:
                u, m = hit
                if ka == 'B':
                    A[:], B[0] = sooner(A, 1 - u)[:3] + [m], m
                    B[1], B[2] = lerp(m, B[3], 1 / 3), lerp(m, B[3], 2 / 3)
                else:
                    B[:], A[3] = [m] + sooner(B[::-1], 1 - u)[::-1][1:], m
                    A[1], A[2] = lerp(A[0], m, 1 / 3), lerp(A[0], m, 2 / 3)
            continue
        if ka == 'B':
            continue
        da, db = norm(sub(A[3], A[0])), norm(sub(B[3], B[0]))
        m = isect(A[3], da, B[0], db)
        if m is None or math.dist(m, A[3]) > 3 * math.dist(A[3], B[0]) + 40:
            continue
        if (m[0] - A[0][0]) * da[0] + (m[1] - A[0][1]) * da[1] <= 0 or (B[3][0] - m[0]) * db[0] + (B[3][1] - m[1]) * db[1] <= 0:
            continue                           # a piece shorter than the corner
        a = b = m
        for lv, sign in bands or ():
            if sign * (m[1] - lv(m[0])) > 0:
                cut = []
                for d in (da, db):
                    q = m
                    for _ in range(3) if abs(d[1]) > 0.05 else ():
                        y = lv(q[0])
                        q = (m[0] + d[0] * (y - m[1]) / d[1], y)
                    cut.append(q)
                a, b = cut
        A[3], B[0] = a, b
        A[1], A[2] = lerp(A[0], a, 1 / 3), lerp(A[0], a, 2 / 3)
        B[1], B[2] = lerp(b, B[3], 1 / 3), lerp(b, B[3], 2 / 3)


def joins(chain, closed):
    """The offset pieces in a row, and at each joint two points: where the two edges meet (or halfway), and the
    next piece's start.  Every face has them, so every face has the same points."""
    segs, n = [], len(chain)
    for i, cub in enumerate(chain):
        segs.append(('C', cub[1], cub[2], cub[3]))
        if i < n - 1 or closed:
            nxt = chain[(i + 1) % n]
            a, b = cub[3], nxt[0]
            m = isect(a, norm(sub(cub[3], cub[2])), b, norm(sub(nxt[1], nxt[0])))
            if m is None or math.dist(m, a) > 3 * math.dist(a, b) + 40:
                m = lerp(a, b, 0.5)
            segs.append(('L', m))
            segs.append(('L', b))
    return segs


def cap(L, R, E, t, w, style):
    """From the left edge's end round the stroke's end E (going on along t) to the right edge's end."""
    r, sp = style.get('round', 0), style.get('spike', 0)
    M = add(E, mul(t, w / 2 * r + w * sp))
    nL, nR, k = norm(sub(L, E)), norm(sub(R, E)), KAPPA * r
    return [('C', add(L, mul(t, w / 2 * k)), add(M, mul(nL, w / 2 * k)), M),
            ('C', add(M, mul(nR, w / 2 * k)), add(R, mul(t, w / 2 * k)), R)]


def pen_for(f, el, base):
    pen, scale = dict(f['pen']), (el.w or S) / S * base
    heavy = pen.get('v', pen.get('nib')) > S
    for key in ('v', 'h', 'nib'):
        if key in pen:
            pen[key] = min(pen[key] * scale, HEAVIEST * (el.w or S) / S, *([el.most * base ** 0.25] if el.most and heavy else []))
    if el.bar and pen.get('h', S) < 0.5 * pen.get('v', 0):
        pen['h'] *= el.bar
    return pen


def stroke(el, f, name, k, base, at=(False, False), shaped=None, on=(False, False), corner=(False, False)):
    pc, closed = pieces(el.path)
    if not pc:
        return []
    pc = shaped or reshape(pc, f, name, k)
    pen = pen_for(f, el, base)
    thin = thinner(len(pc), at, f.get('joint', JOINT)) if any(at) else None
    L, R = offset(pc, pen, +1, thin), offset(pc, pen, -1, thin)
    bands = None
    if el.clip:
        bands = [(lambda x, y=el.clip[1]: level(y, x, f, name), -1), (lambda x, y=el.clip[3]: level(y, x, f, name), 1)]
    corners(L, pc, closed, bands)
    corners(R, pc, closed, bands)
    if closed:
        a, b = [L[0][0]] + joins(L, True), [R[0][0]] + joins(R, True)
        outer, inner = (a, b) if abs(area(a)) >= abs(area(b)) else (b, a)
        return [(outer, False), (inner, True)]
    E1, t1 = pc[-1][3], norm(sub(pc[-1][3], pc[-1][2]))
    E0, t0 = pc[0][0], norm(sub(pc[0][0], pc[0][1]))
    w1, w0 = math.dist(L[-1][3], R[-1][3]), math.dist(L[0][0], R[0][0])
    st1 = st0 = f.get('cap', {})
    st0, st1 = ({} if at[0] or on[0] else st0), ({} if at[1] or on[1] else st1)     # an end inside a stroke is not to be seen: cut flat
    clip = el.clip
    if clip:                                   # a stroke cut by a band (the baseline, the x-height): cut flat there,
        lv = lambda y, x: level(y, x, f, name)  # where this face puts that band (joy's x-height is higher)

        def cutline(p, d, y):               # only a stroke that crosses the band steeply is cut along it; a bar that
            if abs(d[1]) < 0.3:             # lies along the band (z, 2, 7) stays, and the clamp below holds it in
                return p
            yb = lv(y, p[0])
            q = (p[0] + d[0] * (yb - p[1]) / d[1], yb)
            return q if math.dist(p, q) < 200 else p
        for at_end in (True, False):
            E = E1 if at_end else E0
            yb = next((y for y in (clip[1], clip[3]) if abs(E[1] - lv(y, E[0])) < 60), None)
            if yb is None:
                continue
            if at_end:
                L[-1][3] = cutline(L[-1][3], norm(sub(L[-1][3], L[-1][2])), yb)
                R[-1][3] = cutline(R[-1][3], norm(sub(R[-1][3], R[-1][2])), yb)
                if pc[-1][4] == 'L':
                    L[-1][2], R[-1][2] = lerp(L[-1][0], L[-1][3], 2 / 3), lerp(R[-1][0], R[-1][3], 2 / 3)
                E1, st1 = lerp(L[-1][3], R[-1][3], 0.5), {}
            else:
                L[0][0] = cutline(L[0][0], norm(sub(L[0][0], L[0][1])), yb)
                R[0][0] = cutline(R[0][0], norm(sub(R[0][0], R[0][1])), yb)
                if pc[0][4] == 'L':
                    L[0][1], R[0][1] = lerp(L[0][0], L[0][3], 1 / 3), lerp(R[0][0], R[0][3], 1 / 3)
                E0, st0 = lerp(L[0][0], R[0][0], 0.5), {}
    # A round or spiked end reaches past the end of the skeleton; the stroke is drawn that much shorter, so the
    # end lands where the text face's flat end does (on the baseline, not below it) and the letter keeps its size.
    for at_end, st in ((True, st1), (False, st0)):
        w, t = (w1, t1) if at_end else (w0, t0)
        E = E1 if at_end else E0
        if corner[1 if at_end else 0] and abs(t[1]) < 0.5:
            continue                           # a bar that starts at the end of a stem (B, D, P, R) starts on it, or there is a notch
        if not any(abs(E[1] - level(b, E[0], f, name)) < 70 for b in (0, XH, CAP, ASC, DESC)):
            continue                           # an end in the open (the arm of an r) keeps its length
        ext = w / 2 * st.get('round', 0) + w * st.get('spike', 0)
        piece = pc[-1] if at_end else pc[0]
        ext = min(ext, 0.4 * math.dist(piece[0], piece[3]))
        if ext <= 0:
            continue
        back = mul(t, -ext)
        balls = pen.get('h', S) < 0.5 * pen.get('v', 0)
        if piece[4] == 'B' and not balls:      # a curve is cut that much sooner: with its end pushed back along itself a
            u = ext / max(math.dist(piece[0], piece[3]), 1)       # short one folded into a hook
            for C in (L[-1], R[-1]) if at_end else (L[0], R[0]):
                C[:] = sooner(C, u) if at_end else sooner(C[::-1], u)[::-1]
            if at_end:
                w1 = math.dist(L[-1][3], R[-1][3])
                E1, t1 = lerp(L[-1][3], R[-1][3], 0.5), norm(add(norm(sub(L[-1][3], L[-1][2])), norm(sub(R[-1][3], R[-1][2]))))
            else:
                w0 = math.dist(L[0][0], R[0][0])
                E0, t0 = lerp(L[0][0], R[0][0], 0.5), norm(add(norm(sub(L[0][0], L[0][1])), norm(sub(R[0][0], R[0][1]))))
            continue
        if at_end:
            for C in (L[-1], R[-1]):
                C[3] = add(C[3], back)
                if piece[4] == 'L':
                    C[1], C[2] = lerp(C[0], C[3], 1 / 3), lerp(C[0], C[3], 2 / 3)
                else:                          # (a pen of thick and thin ends in a ball, as wide as the pen is there)
                    C[2] = add(C[2], back)
            E1 = add(E1, back)
        else:
            for C in (L[0], R[0]):
                C[0] = add(C[0], back)
                if piece[4] == 'L':
                    C[1], C[2] = lerp(C[0], C[3], 1 / 3), lerp(C[0], C[3], 2 / 3)
                else:
                    C[1] = add(C[1], back)
            E0 = add(E0, back)
    # A flat end of a curve (c, e, s, a, f, t, j, g) is cut at an angle ('angle' degrees), its outer side the
    # longer, the way a drawn sans finishes a terminal.  Stems and bars keep a square end.
    for at_end, st in ((True, st1), (False, st0)):
        ang = st.get('angle', 0)
        piece = pc[-1] if at_end else pc[0]
        if not ang or piece[4] != 'B' or st.get('round') or st.get('spike'):
            continue
        E, t = (E1, t1) if at_end else (E0, t0)
        toward = 1 if E[0] < 300 else -1          # turn the cut's face toward the middle of the cell
        a = math.radians(ang) * toward * (1 if t[1] <= 0 else -1)
        n2 = (t[0] * math.cos(a) - t[1] * math.sin(a), t[0] * math.sin(a) + t[1] * math.cos(a))
        den = t[0] * n2[0] + t[1] * n2[1]
        for C, k in ((L[-1], 3), (R[-1], 3)) if at_end else ((L[0], 0), (R[0], 0)):
            P = C[k]
            lam = -((P[0] - E[0]) * n2[0] + (P[1] - E[1]) * n2[1]) / den
            C[k] = add(P, mul(t, lam))
            j = 2 if at_end else 1
            C[j] = add(C[j], mul(t, lam))
    Rrev = [[c[3], c[2], c[1], c[0]] for c in reversed(R)]
    segs = ([L[0][0]] + joins(L, False) + cap(L[-1][3], Rrev[0][0], E1, t1, w1, st1)
            + joins(Rrev, False) + cap(Rrev[-1][3], L[0][0], E0, t0, w0, st0))
    if clip:                                   # and nothing of it passes the band (a sharp tip is cut flat)
        y0, y1 = clip[1], clip[3]
        cl = lambda p: (p[0], min(lv(y1, p[0]), max(lv(y0, p[0]), p[1])))
        segs = [cl(segs[0])] + [(sg[0],) + tuple(cl(q) for q in sg[1:]) for sg in segs[1:]]
    return [(segs, False)]


def fill(el, f, name, k, base=1.0):
    pc, _ = pieces(el.path)
    pc = reshape(pc, dict(f, tremble=f.get('tremble', 0) * 0.45), name, k)       # (a dot is small: it shakes less)
    cx = sum(c[0][0] for c in pc) / len(pc)
    cy = sum(c[0][1] for c in pc) / len(pc)
    # dots grow with the weight, a little less than the strokes, and no further than the stem over them leaves room (! ?)
    s = min(f.get('dot', 1) * base ** 0.6, 1.46 / base ** 0.25)
    sc = lambda p: (cx + (p[0] - cx) * s, cy + (p[1] - cy) * s)
    return [([sc(pc[0][0])] + [('C', sc(c[1]), sc(c[2]), sc(c[3])) for c in pc], False)]


def draw(name, elements, f, base=1.0):
    """A letter's contours in one face: [([start, seg, ...], is it a hole?), ...]."""
    out, at, on = [], meeting(elements), meeting(elements, inside=True)
    raw = {k: pieces(el.path)[0] for k, el in enumerate(elements) if isinstance(el, Stroke)}
    shaped = {k: reshape(pc, f, name, k) for k, pc in raw.items() if pc}
    held = meeting(elements, where=True)
    if f.get('tremble'):                       # an end that sits on another stroke stays on it, wherever it shook to
        for k, ends in enumerate(held):
            for e, anchor in enumerate(ends or ()):
                if not anchor or k not in shaped or anchor[0] not in shaped:
                    continue
                j, pi, u = anchor
                E = raw[k][0][0] if e == 0 else raw[k][-1][3]
                goal = add(bez(shaped[j], pi, u), sub(E, bez(raw[j], pi, u)))
                pc = list(shaped[k])
                p0, c1, c2, p3, kind = pc[0] if e == 0 else pc[-1]
                d = sub(goal, p0 if e == 0 else p3)
                if e == 0:
                    p0, c1 = add(p0, d), add(c1, d)
                else:
                    p3, c2 = add(p3, d), add(c2, d)
                if kind == 'L':
                    c1, c2 = lerp(p0, p3, 1 / 3), lerp(p0, p3, 2 / 3)
                pc[0 if e == 0 else -1] = (p0, c1, c2, p3, kind)
                shaped[k] = pc
    for k, el in enumerate(elements):
        ends = tuple(bool(h) and not o for h, o in zip(held[k], on[k]))
        out += (stroke(el, f, name, k, base, at[k], shaped.get(k), on[k], ends) if isinstance(el, Stroke)
                else fill(el, f, name, k, base))
    return out


def single(elements, weight=1.0, soft=False, xform=None, base=1.0, name='x'):
    """One drawing in the text face's pen, with no tones: every other glyph drawn at text weight (accented letters,
    symbols, the word-list mood sets and the volume ramps), so they all match the letters the tones move.
    weight: heavier or lighter than the text face; soft: round ends; xform: an affine (a, b, c, d, e, f) as
    fontTools' TransformPen takes it, applied to the outline."""
    if not elements:
        return Glyph()
    f = dict(FACES['default'])
    if soft:
        f['cap'] = {'round': 1}
    made = draw(name, elements, f, base * weight)
    if not made:
        return Glyph()
    cs = [reverse(c) if (area(c) > 0) != hole else c for c, hole in made]
    if xform:
        a, b, c_, d, e, f_ = xform
        tf = lambda p: (a * p[0] + c_ * p[1] + e, b * p[0] + d * p[1] + f_)
        cs = [[tf(c[0])] + [(sg[0],) + tuple(tf(q) for q in sg[1:]) for sg in c[1:]] for c in cs]
    return compile_faces({'default': cs})[0]


def faces(name, elements, base=1.0, mark=False):
    """The letter in every face.  Contours run as TrueType wants them (outlines clockwise, holes the other way),
    decided on the default face and kept for every face, so the points stay in the same order."""
    made = {}
    for face, f in FACES.items():
        own = MARK_FACES.get(face) if mark else None
        # (a mark that is heavy already takes only a part of the bold)
        made[face] = draw(name, elements, dict(f, **own), 1 + 0.35 * (base - 1)) if own else draw(name, elements, f, base)
    kinds = lambda cs: [[sg[0] if isinstance(sg[0], str) else 'P' for sg in c] for c, _ in cs]
    for face, cs in made.items():
        assert kinds(cs) == kinds(made['default']), '%s: the %s face has other points than the default' % (name, face)
    # which way each contour runs: an outline clockwise, the inside of a ring the other way (decided on the default
    # face, the same for every face, so the points keep their order)
    flip = [(area(c) > 0) != hole for c, hole in made['default']]
    return {face: [reverse(c) if fl else c for (c, _), fl in zip(cs, flip)] for face, cs in made.items()}


def compile_faces(drawn, max_err=1.0):
    """Every face's contours -> (default TrueType glyph, {face: [(x, y), ...] point for point}).  Lines stay lines
    where they are straight in every face; curves become quadratics together, so they keep the same points."""
    order = list(drawn)
    pts = {face: [] for face in order}
    on, ends = [], []
    for ci in range(len(drawn['default'])):
        cs = [drawn[face][ci] for face in order]
        n = len(cs[0])
        starts = [c[0] for c in cs]
        for face, s0 in zip(order, starts):
            pts[face].append(s0)
        on.append(True)
        prev = starts
        for si in range(1, n):
            segs = [c[si] for c in cs]
            ends_ = [sg[-1] for sg in segs]
            last = si == n - 1 and all(math.dist(e, s) < 0.01 for e, s in zip(ends_, starts))
            straight = all(sg[0] == 'L' or _straight(p, sg) for p, sg in zip(prev, segs))
            if not straight:
                curves = [(p, sg[1], sg[2], sg[3]) if sg[0] == 'C' else (p, lerp(p, sg[1], 1 / 3), lerp(p, sg[1], 2 / 3), sg[1])
                          for p, sg in zip(prev, segs)]
                quads = curves_to_quadratic(curves, [max_err] * len(curves))
                for face, q in zip(order, quads):
                    pts[face].extend(q[1:-1])
                on.extend([False] * (len(quads[0]) - 2))
            if not last:                     # the closing point is the start again: TrueType closes by itself
                for face, e in zip(order, ends_):
                    pts[face].append(e)
                on.append(True)
            prev = ends_
        ends.append(len(on) - 1)
    rounded = {face: [(round(x), round(y)) for x, y in p] for face, p in pts.items()}
    g = Glyph()
    g.numberOfContours = len(ends)
    g.coordinates = GlyphCoordinates(rounded['default'])
    g.endPtsOfContours = ends
    g.flags = bytearray(flagOnCurve if o else 0 for o in on)
    if g.flags:
        g.flags[0] |= flagOverlapSimple        # the strokes overlap: drawn as one, as variable fonts are
    g.program = ttProgram.Program()
    g.program.fromBytecode(b'')
    return g, {face: p for face, p in rounded.items() if face != 'default'}


def _straight(p, sg):
    if sg[0] == 'L':
        return True
    a, b, c, d = p, sg[1], sg[2], sg[3]
    L = math.dist(a, d)
    if L < 1e-6:
        return math.dist(a, b) < 0.5 and math.dist(a, c) < 0.5
    u = norm(sub(d, a))
    off = lambda q: abs((q[0] - a[0]) * u[1] - (q[1] - a[1]) * u[0])
    along = lambda q: (q[0] - a[0]) * u[0] + (q[1] - a[1]) * u[1]
    return off(b) < 0.5 and off(c) < 0.5 and -0.5 <= along(b) <= L + 0.5 and -0.5 <= along(c) <= L + 0.5


def in_tones(name, elements, base=1.0, mark=False, spare=False):
    """A character as the font carries it: (default glyph, {face: its points}).  spare: its curves may stray 2 units from
    the drawing and not 1, which nobody sees and which leaves out one point in seven.  That is for all that is not ASCII:
    it is most of the characters and little of the text, and the web font has to stay under 1.7 MB."""
    return compile_faces(faces(name, elements, base, mark), 2.0 if spare else 1.0)
