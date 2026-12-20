"""What a writer gets who only presses Tab: the sentences the guesses write on their own, judged by a larger model.

    python tools/chains.py [data dir ...]      default: data/

Each held-out sentence (tools/guess.py) gives its first two words.  From there the writer takes every
guess shown after a space (feature ss01, the way Tab works on a single line) until the font shows none,
closes the sentence with a mark, or 30 words are written.  A larger model reads each result and says how
likely it is to be a complete, sensible sentence (until 5.70 Jev did, so those figures do not compare with
these).  Several data folders are judged on the same openings, so their figures can be compared: the
sentence ends (since 5.56) were measured this way against 5.55 and 5.54.

The gateway key comes from .env.local, as for tools/teach.py; nothing is written but the report.
"""
import os
import re
import sys
import zlib
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, 'tools'), os.path.join(ROOT, 'src')]
import guess                                     # noqa: E402
from model import Model                          # noqa: E402

COUNT, LONGEST = 400, 30
PER = 10                                         # results judged in one request
JUDGE = (
    'Below are {n} texts, each by a different writer. Judge each one on its own: how likely is it to be a complete English '
    'sentence (or two) that makes sense, says one thing and stops at a natural end, as a person might write it? Text that '
    'stops mid-phrase, wanders from one phrase to another, repeats itself or does not make sense is not. Ignore capital '
    'letters, and whether it has a full stop. Reply with one row for each text and nothing else: its number, a colon, '
    'and one score from 0 (surely not) to 9 (surely).\n\n{lines}')
ROW = re.compile(r'^(\d+)\s*[.:)]\s*(\d)\b')


def openings():
    """Two-word openings of held-out sentences whose first run is three words or more, in a fixed order."""
    out = []
    for text in sorted(guess.sentences('test'), key=lambda t: zlib.crc32(t.encode('utf-8'))):
        rr = guess.runs(text)
        if rr and len(rr[0]) >= 3 and rr[0][:2] not in out:
            out.append(rr[0][:2])
        if len(out) == COUNT:
            break
    return out


class Eager:
    """The guess after a space exactly as the font looks it up (src/build.py, feature ss01): three words
    back first (EAGER4), then two (EAGER3, the faint weak guesses with them), then one (EAGER2)."""
    def __init__(self, m):
        self.e3 = m.eager_quad()
        self.e1, self.e2, self.weak = m.eager_tables()

    def __call__(self, p3, p2, p1):
        for table, key in ((self.e3, (p3, p2, p1)), (self.e2, (p2, p1)), (self.weak, (p2, p1)), (self.e1, p1)):
            if key in table:
                return table[key]
        return ''


def chain(eager, words):
    """Take every guess after a space until there is none, a mark closes the sentence, or LONGEST words."""
    words = list(words)
    while len(words) < LONGEST:
        p3, p2, p1 = ([None, None, None] + words)[-3:]
        ghost = eager(p3, p2, p1)
        if not ghost:
            return ' '.join(words), 'stopped'
        words += ghost.split(' ')
        if words[-1][-1:] in '.!?':
            return ' '.join(words), 'closed'
    return ' '.join(words[:LONGEST]), 'too long'


def judge(texts):
    """How likely each of a few texts is to be a sentence, 0-1, or None."""
    from teach import ask                         # the key is read only when something is judged
    got = {}
    for attempt in range(4):
        try:
            reply = ask(JUDGE.format(n=len(texts), lines='\n'.join('%d. %s' % (i + 1, t) for i, t in enumerate(texts))), 20 * PER, 0.0)
        except Exception:
            continue
        got.update({int(m.group(1)): int(m.group(2)) / 9 for m in map(ROW.match, reply) if m})
        if all(i + 1 in got for i in range(len(texts))):
            break
    return [got.get(i + 1) for i in range(len(texts))]


def report(path, opens):
    eager = Eager(Model(path))
    made = [chain(eager, o) for o in opens]
    with ThreadPoolExecutor(24) as pool:
        p = [x for xs in pool.map(judge, [[t for t, _ in made[i:i + PER]] for i in range(0, len(made), PER)]) for x in xs]
    ok = [x for x in p if x is not None]
    added = [len(t.split()) - 2 for t, _ in made]
    how = {k: sum(1 for _, h in made if h == k) for k in ('stopped', 'closed', 'too long')}
    print('%s: %d chains judged' % (os.path.relpath(path, ROOT) if path.startswith(ROOT) else path, len(ok)))
    print('  a sentence             %.1f%% on average;  %.1f%% judged likely (over one half)'
          % (100 * sum(ok) / len(ok), 100 * sum(x > 0.5 for x in ok) / len(ok)))
    print('  words added            %.1f on average;  none %d' % (sum(added) / len(added), sum(a == 0 for a in added)))
    print('  ends                   closed with a mark %d, stopped %d, ran to %d words %d'
          % (how['closed'], how['stopped'], LONGEST, how['too long']))
    return made, p


if __name__ == '__main__':
    opens = openings()
    for path in sys.argv[1:] or [os.path.join(ROOT, 'data')]:
        made, p = report(os.path.abspath(path), opens)
        if os.environ.get('CHAINS_SHOW'):
            for (t, h), x in list(zip(made, p))[:int(os.environ['CHAINS_SHOW'])]:
                print('    %.2f  %-9s %s' % (x or 0, h, t))
