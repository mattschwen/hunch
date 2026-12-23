"""The map of the words the network weighs, for src/words.html (written into it by tools/specimen.py).

Every word the network has weights for (data/net/weights.json) is read on its own, as the font reads it,
and put on a disc: the seven tones stand round its edge, a word lies towards the tones it carries, and the
further out the stronger.  The page places a line in the same way, word by word, so that a line is a walk
over the map.  Swear words are weighed too, and left off the map.

    python tools/wordmap.py            a few of the words of each tone, and the size of the map
"""
import bisect
import glob
import json
import math
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# The tones round the edge, so that those that go together over the words stand side by side (of the 720 orders the
# one whose neighbours agree the most), as (its place in the network, where it stands: degrees, 0 at the right, clockwise).
AROUND = [(0, -115.7), (1, -64.3), (6, -12.9), (2, 38.6), (5, 90.0), (4, 141.4), (3, 192.9)]
BEND, EDGE = 0.52, 0.95     # how far out: strength (of EDGE, which stands at the edge) to this power, so that the many quiet words have room in the middle
CODE = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_'

# in the weights and not words: pieces of words, names of glyphs, and swearing in initials
SCRAPS = set('ac anth asth beni cata co colon ct en exclam fml frei gp hes hm hydr hyphen ic importe iv jona kilomet litte lmfao magne marr nami nan nause op phenomen platin quotesingle semicolon thie trun tuni wth'.split())


def net():
    return json.load(open(os.path.join(ROOT, 'data', 'net', 'weights.json'), encoding='utf-8'))


def tones(w, sums):
    """The seven tones of twelve sums: the second layer, as the font does it."""
    def ramp(z, r):
        return max(0.0, min(1.0, (z - r[0]) / (r[1] - r[0])))
    up = [ramp(z, r) for z, r in zip(sums, w['up'])]
    down = [ramp(-z, r) for z, r in zip(sums, w['down'])]
    return [max(0.0, min(1.0, w['c'][j] + sum(p * u for p, u in zip(w['vp'][j], up)) + sum(n * d for n, d in zip(w['vn'][j], down)))) for j in range(7)]


def place(t):
    """Where seven tones stand on the disc: (x, y), and how strong they are together."""
    x = sum(t[j] * math.cos(math.radians(a)) for j, a in AROUND)
    y = sum(t[j] * math.sin(math.radians(a)) for j, a in AROUND)
    size = math.hypot(x, y)
    if size < 1e-9:
        return 0.0, 0.0, 0.0
    out = min(1.0, (size / EDGE) ** BEND)
    return x / size * out, y / size * out, size


def swearing():
    rows = [l for l in open(os.path.join(ROOT, 'data', 'swearing.txt'), encoding='utf-8') if not l.startswith('#')]
    return set(' '.join(rows).split())


def spelled():
    """The words the font spells (data/words_*.txt)."""
    got = set()
    for path in glob.glob(os.path.join(ROOT, 'data', 'words_*.txt')):
        got.update(re.findall(r"[a-z']+", open(path, encoding='utf-8').read().lower()))
    return got


def words():
    """[(word, x, y, the tone it reads strongest or 7, that tone 0 to 1)], strongest first."""
    w, bad, out = net(), swearing(), []
    known, all_ = spelled(), sorted(w['features'])
    for word, sums in w['features'].items():
        if not re.fullmatch(r"[a-z][a-z']*[a-z]|[ai]", word) or word in bad or word in SCRAPS:
            continue
        k = bisect.bisect_right(all_, word)
        if word not in known and len(word) > 3 and k < len(all_) and all_[k].startswith(word):
            continue                                          # (the start of a word, weighed while it is typed: not a word)
        first = w['order'].get('^' + word)                    # (what the network adds to a word that begins the line, as the font does)
        t = tones(w, [a + b for a, b in zip(sums, first)] if first else sums)
        x, y, size = place(t)
        top = max(range(7), key=lambda j: t[j])
        out.append([word, x, y, top if t[top] >= 0.1 else 7, t[top], size])
    # Many words are read much alike and would lie on one spot: they are moved apart a little, each no
    # further than it has to, until every word has a spot of its own.
    apart, step = 0.0125, 0
    for step in range(40):
        cells, moved = {}, 0
        for i, p in enumerate(out):
            cells.setdefault((int(p[1] // apart), int(p[2] // apart)), []).append(i)
        for i, p in enumerate(out):
            cx, cy = int(p[1] // apart), int(p[2] // apart)
            for a in (cx - 1, cx, cx + 1):
                for b in (cy - 1, cy, cy + 1):
                    for k in cells.get((a, b), ()):
                        if k <= i:
                            continue
                        q = out[k]
                        dx, dy = q[1] - p[1], q[2] - p[2]
                        far = math.hypot(dx, dy)
                        if far >= apart:
                            continue
                        if far < 1e-6:                        # on one spot: apart along an angle of their own
                            dx, dy, far = math.cos(i * 2.399963), math.sin(i * 2.399963), 1.0
                        push = (apart - min(far, apart)) / 2 / far if far != 1.0 else apart / 2
                        p[1] -= dx * push
                        p[2] -= dy * push
                        q[1] += dx * push
                        q[2] += dy * push
                        moved += 1
        if not moved:
            break
    for p in out:                                             # (none is pushed over the edge)
        far = math.hypot(p[1], p[2])
        if far > 1:
            p[1], p[2] = p[1] / far, p[2] / far
    out.sort(key=lambda p: -p[5])
    return out


def data():
    """The map as a page takes it: the words in a row, and for each four letters for its place and two for its tone."""
    row = words()
    def two(v):                                               # -1 to 1, in 4,096 steps
        n = max(0, min(4095, int(round((v + 1) / 2 * 4095))))
        return CODE[n >> 6] + CODE[n & 63]
    return {'WORDMAP': ' '.join(p[0] for p in row), 'WORDSPOTS': ''.join(two(p[1]) + two(p[2]) + CODE[p[3]] + CODE[int(round(63 * min(1, p[4])))] for p in row),
            'WORDCOUNT': format(len(row), ','), 'WORDAROUND': json.dumps(AROUND), 'WORDBEND': json.dumps([BEND, EDGE])}


def corners(n=14):
    """The strongest words of each tone, as text: what the map shows, for whoever cannot see it."""
    names = ['joy', 'calm', 'anger', 'sadness', 'fear', 'urgency', 'sarcasm']
    row = sorted(words(), key=lambda p: -p[4])
    return [(names[j], [p[0] for p in row if p[3] == j][:n]) for j, _ in AROUND]


if __name__ == '__main__':
    d = data()
    print(d['WORDCOUNT'], 'words,', (len(d['WORDMAP']) + len(d['WORDSPOTS'])) // 1000, 'KB')
    for name, some in corners():
        print('  %-8s %s' % (name, ' '.join(some)))
