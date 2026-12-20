"""How good the word guesses are, on sentences the guessing model was never built from.

    python tools/guess.py            measure the model in data/ on the held-out everyday sentences
    python tools/guess.py corpus [N] write data/runs.txt: the two- and three-word runs that the training
                                     sentences (never the held-out ones) use N times or more (8), with
                                     how often; src/model.py counts them

The sentences are the tone network's (data/net/sentences.tsv and the lessons), split by the same
hash as the network's training (tools/train.py part()), so a held-out sentence is held out of both.

Three figures, each the model's own arithmetic (src/model.py), which the font is built from:
  * letters saved: a writer takes a guess with one key (Tab) as soon as the guess is their word;
    the share of all letters typed that they need not type
  * completion: after 1, 2 or 3 letters of a word, how often the guess is that word
  * next word: right after a space, how often a guess is shown, and how often it is the word
    (the eager feature, ss01: off by default, on for single lines)
"""
import os
import re
import sys
import zlib
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'src'))
from model import Model, VALID, MARKS   # noqa: E402

NET = os.path.join(ROOT, 'data', 'net')
FILES = ['sentences.tsv', 'sarcasm-train.tsv', 'sarcasm-train2.tsv', 'lessons-train3.tsv']
TOKEN = re.compile(r"[A-Za-z']+|[^\sA-Za-z']")


def part(text):
    h = zlib.crc32(text.encode('utf-8')) % 100
    return 'train' if h < 90 else ('val' if h < 95 else 'test')


def sentences(which):
    out = []
    for name in FILES:
        path = os.path.join(NET, name)
        if os.path.exists(path):
            out += [row.split('\t')[0] for row in open(path, encoding='utf-8') if part(row.split('\t')[0]) == which]
    return list(dict.fromkeys(out))


def runs(text):
    """The runs of words a writer types with nothing between them but spaces: a mark ends a run."""
    out, cur = [], []
    for tok in TOKEN.findall(text):
        w = tok.lower()
        if VALID.match(w) and (len(w) > 1 or w in ('a', 'i')):
            cur.append(w)
        else:
            if cur:
                out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return out


STOPS = {'.', '!', '?'}


def ending_runs(text):
    """runs(), each with how its sentence ends there: the mark that comes next (a full stop, ! or ?),
    '$' where the text ends with none, or None.  A comma, a dash or a word the model does not keep
    cuts a run without ending a sentence."""
    out, cur = [], []
    for tok in TOKEN.findall(text):
        w = tok.lower()
        if VALID.match(w) and (len(w) > 1 or w in ('a', 'i')):
            cur.append(w)
        else:
            if cur:
                out.append((cur, tok if tok in STOPS else None))
            cur = []
    if cur:
        out.append((cur, '$'))
    return out


def first(ghost):
    """The guessed word, and the mark that closes it if the guess ends the sentence there."""
    g = ghost.split(' ')[0]
    return (g[:-1], g[-1]) if g[-1:] in STOPS else (g, None)


def measure(m, texts):
    typed = saved = 0
    comp = {k: [0, 0, 0] for k in (1, 2, 3)}      # positions, a guess shown, the guess right
    nxt = [0, 0, 0]
    # where sentences end (since 5.56): a guess that closes with a mark, and was the sentence ending?
    close = Counter()
    for text in texts:
        for run, end in ending_runs(text):
            for i, w in enumerate(run):
                p3 = run[i - 3] if i >= 3 else None
                p2 = run[i - 2] if i >= 2 else None
                p1 = run[i - 1] if i >= 1 else None
                last = i == len(run) - 1
                typed += len(w) + 1
                took = None
                for k in range(1, len(w)):
                    g, mk = first(m.predict(p2, p1, w[:k], p3))
                    if k in comp:
                        comp[k][0] += 1
                        comp[k][1] += bool(g)
                        comp[k][2] += g == w[k:]
                    if took is None and g == w[k:]:
                        took = k, mk
                if took is not None:
                    saved += len(w) - took[0] - 1        # the rest of the word, less the key that takes it
                    mk = took[1]
                    if mk:                               # the guess taken closed the sentence
                        close['shown'] += 1
                        if not last or not end:
                            close['too_soon'] += 1       # the sentence went on (or a comma came)
                        elif end == '$' or end == mk:
                            close['right'] += 1
                        else:
                            close['other_mark'] += 1
                    if last and end:
                        close['ends'] += 1
                        close['ends_closed'] += bool(mk)
                if i >= 1:
                    g, _ = first(m.predict(p2, p1, '', p3))
                    nxt[0] += 1
                    nxt[1] += bool(g)
                    nxt[2] += g == w
                if last and end:                         # the sentence is over: a guess after its last word rambles
                    close['after_end'] += 1
                    close['rambles'] += bool(m.predict(p1, w, '', p2))
    return {'letters_saved': saved / typed,
            'completion': {k: (v[2] / v[0], v[1] / v[0], v[2] / max(1, v[1])) for k, v in comp.items()},
            'next_shown': nxt[1] / nxt[0], 'next_right': nxt[2] / nxt[0], 'next_right_when_shown': nxt[2] / max(1, nxt[1]),
            'close': dict(close), 'sentences': len(texts)}


def show(r, label):
    print('%s (%d sentences)' % (label, r['sentences']))
    print('  letters saved          %.1f%%' % (100 * r['letters_saved']))
    for k, (right, shown, prec) in r['completion'].items():
        print('  after %d letter%s        right %.1f%%   shown %.1f%%   right when shown %.1f%%'
              % (k, ' ' if k == 1 else 's', 100 * right, 100 * shown, 100 * prec))
    print('  next word              right %.1f%%   shown %.1f%%   right when shown %.1f%%'
          % (100 * r['next_right'], 100 * r['next_shown'], 100 * r['next_right_when_shown']))
    c = r.get('close', {})
    if c.get('after_end'):
        print('  after a sentence ends  a next word still guessed %.1f%%' % (100 * c.get('rambles', 0) / c['after_end']))
    if c.get('ends'):
        print('  sentence ends          the guess taken closes it %.1f%%   closes right when it closes %.1f%%'
              '   (too soon %d, other mark %d)'
              % (100 * c.get('ends_closed', 0) / c['ends'], 100 * c.get('right', 0) / max(1, c.get('shown', 0)),
                 c.get('too_soon', 0), c.get('other_mark', 0)))


# Runs the teaching prompts quoted as examples (tools/teach.py RULES): the larger model wrote them far more
# often than people do, so they are not counted.
QUOTED = [('no', 'longer', 'scared'), ('not', 'happy')]


def quoted(run):
    """A run that shares two words in a row with a quoted phrase (or is a word of one, alone)."""
    pairs = {q[i:i + 2] for q in QUOTED for i in range(len(q) - 1)}
    return any(tuple(run[i:i + 2]) in pairs for i in range(len(run) - 1)) or \
        any(tuple(q[i:i + len(run)]) == tuple(run) for q in QUOTED if len(q) > len(run) for i in range(len(q) - len(run) + 1))


def corpus(least=8):
    """The runs the training sentences use most, with how often (src/model.py reads data/runs.txt)."""
    quad, tri, bi, uni = Counter(), Counter(), Counter(), Counter()
    for text in sentences('train'):
        for run, end in ending_runs(text):
            uni.update(run)
            if end:                                # where sentences end (since 5.56), with the mark
                run = run + [end]
            for i in range(len(run) - 1):
                bi[tuple(run[i:i + 2])] += 1
            for i in range(len(run) - 2):
                tri[tuple(run[i:i + 3])] += 1
            for i in range(len(run) - 3):          # backwriting: three words back (since 5.55)
                quad[tuple(run[i:i + 4])] += 1
    # a three-word history seen `least` times or more keeps every continuation seen twice or more: what
    # makes a history worth keeping is how often it comes, and then its rarer endings still count
    hist = Counter()
    for k, n in quad.items():
        hist[k[:3]] += n
    lines = ['%d %s' % (n, ' '.join(k)) for k, n in quad.most_common() if hist[k[:3]] >= least and n >= 2 and not quoted(k)]
    # a sentence end is kept where the words before it end a sentence `least` times or more, whatever
    # the mark; each mark seen twice or more is kept with it, so the model can tell which one closes it
    ended = Counter()
    for k, n in list(tri.items()) + list(bi.items()):
        if k[-1] in MARKS:
            ended[k[:-1]] += n
    lines += ['%d %s' % (n, ' '.join(k)) for k, n in tri.most_common() + bi.most_common()
              if (n >= least or (k[-1] in MARKS and ended[k[:-1]] >= least and n >= 2)) and not quoted(k)]
    # and how often the words before each kept run were seen at all, "count words #": the runs above
    # keep only common followers, so their sum overstates how sure a guess is, or how often a sentence ends
    ctxs = {tuple(l.split()[1:-1]) for l in lines}
    lines += ['%d %s #' % ({1: uni, 2: bi, 3: tri}[len(c)][c[0] if len(c) == 1 else c], ' '.join(c)) for c in sorted(ctxs)]
    return lines, tri, bi


if __name__ == '__main__':
    if sys.argv[1:2] == ['corpus']:
        lines, _, _ = corpus(int(sys.argv[2]) if len(sys.argv) > 2 else 8)
        with open(os.path.join(ROOT, 'data', 'runs.txt'), 'w') as fh:
            fh.write('\n'.join(lines) + '\n')
        print('wrote %d runs to data/runs.txt' % len(lines))
    else:
        show(measure(Model(os.path.join(ROOT, 'data')), sentences('test')), 'held-out sentences')
