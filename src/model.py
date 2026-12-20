"""The language model that gets compiled into the font.

A small back-off n-gram model:
  * unigram  - ranked word list, completes the word being typed
  * bigram   - previous word narrows the completion and may add the next word
  * trigram  - two previous words do the same, with more confidence

Everything it can ever say is enumerated ahead of time (context -> ghost
text), because a font cannot compute at run time: it can only look things up.
"""
import glob
import os
import re
from collections import defaultdict

VALID = re.compile(r"^[a-z][a-z']*$")
MAXG = 18          # longest ghost text, in characters
END = ''           # marks "a phrase stops here"
# data/runs.txt ends a run with one of these where the sentence ended there (since 5.56): the mark the
# writer typed, or '$' where the text ended with none
MARKS = ('.', '!', '?', '$')
SEEN = '#'         # "count words #": how often those words were seen at all, wherever a sentence ends after them
SURE_MARK = 0.75   # a guess closes with a mark only where writers used that one mark this often or more
STOP_SHARE = 0.4   # the guesses stop where sentences end this share of the times the words are seen, or more
TRUE_LEVELS = (1, 2)  # where a guess after a space needs its share of every time its words were seen (since 5.56):
                      # one and two words back.  (Three words back too made Tab write less sense.)
ONE_SHARE = 0.25   # the share one word back needs (0.2 to 0.3 measure alike; 0.4 guesses too seldom)
TWO_SHARE = 0.15   # and two words back (0.25 guesses too seldom, 0.1 too loosely)
WEAK_SHARE = 0.0   # the faint guess where no word leads two words back (any floor made Tab write less sense)
CLOSE_SHARE = 0.7  # and close with the mark from this share up (right 76% of the time on held-out sentences)


def _add(lst, x):
    if x not in lst:
        lst.append(x)


class Model:
    def __init__(self, data_dir, extra_words=(), silent_words=()):
        words, seen = [], set()

        def addw(w):
            if w in seen:
                return
            if not VALID.match(w) or (len(w) == 1 and w not in ('a', 'i')):
                raise ValueError('bad word in model data: %r' % w)
            seen.add(w)
            words.append(w)

        for fn in sorted(glob.glob(os.path.join(data_dir, 'words_*.txt'))):
            for tok in open(fn).read().split():
                addw(tok)

        def lines(stem):
            """next.txt, next_2.txt, ...: the plain name first, then the numbered ones in order."""
            files = [os.path.join(data_dir, stem + '.txt')] + sorted(glob.glob(os.path.join(data_dir, stem + '_*.txt')))
            return [l.split() for fn in files if os.path.exists(fn) for l in open(fn) if l.strip()]

        nexts, phrases = lines('next'), lines('phrases')
        # runs.txt: how often two or three words follow each other in the training sentences
        # (tools/guess.py corpus), most common first, as "count word word [word]"
        counted = []
        path = os.path.join(data_dir, 'runs.txt')
        if os.path.exists(path):
            counted = [(int(l.split()[0]), l.split()[1:]) for l in open(path) if l.strip()]
        self.seen = {tuple(run[:-1]): n for n, run in counted if run[-1] == SEEN}
        counted = [(n, run) for n, run in counted if run[-1] != SEEN]
        for line in nexts + phrases + [run for _, run in counted]:
            for tok in line:
                if tok not in MARKS:
                    addw(tok)
        for tok in extra_words:          # words the font needs to recognise, ranked last
            addw(tok)
        # words the font recognises but never suggests (data/swearing.txt): last of all, and a word already
        # known for another reason keeps its suggestions
        self.silent = set()
        for tok in silent_words:
            if tok not in seen:
                addw(tok)
                self.silent.add(tok)
        self.words = words

        # unigram: best word for every prefix (words are in rank order)
        self.best = {}
        for w in words:
            for i in range(1, len(w) + 1):
                self.best.setdefault(w[:i], w)

        self.bi = defaultdict(list)      # w1       -> candidate next words, best first
        self.tri = defaultdict(list)     # (w1, w2) -> candidate next words, best first
        self.conf1 = {}                  # w1       -> best guess at the next word
        self.conf2 = {}                  # (w1, w2) -> best guess at the next word
        self.strong = {}                 # (w1, w2) -> next word, when next.txt gives only one

        inner = []                       # low-priority bigrams, added last
        for line in nexts:
            if len(line) == 2:
                self.conf1.setdefault(line[0], line[1])
                _add(self.bi[line[0]], line[1])
            elif len(line) == 3:
                ctx = (line[0], line[1])
                self.conf2.setdefault(ctx, line[2])
                _add(self.tri[ctx], line[2])
                _add(self.bi[line[0]], line[1])
                inner.append((line[1], line[2]))
            else:
                raise ValueError('next.txt lines need 2 or 3 words: %r' % line)

        # bigram candidates: pairs that open a phrase rank above pairs inside one
        for ph in phrases:
            _add(self.bi[ph[0]], ph[1])
        for ph in phrases:
            for i in range(1, len(ph) - 1):
                _add(self.bi[ph[i]], ph[i + 1])
        for a, b in inner:
            _add(self.bi[a], b)
        seen = defaultdict(lambda: defaultdict(int))     # (w1, w2) -> how often each word came next
        seen1 = defaultdict(lambda: defaultdict(int))    # w1 -> the same, after one word
        for ph in phrases:
            for i in range(len(ph) - 1):
                seen1[ph[i]][ph[i + 1]] += 1
            for i in range(len(ph) - 2):
                _add(self.tri[(ph[i], ph[i + 1])], ph[i + 2])
                seen[(ph[i], ph[i + 1])][ph[i + 2]] += 1
            if len(ph) >= 2:
                _add(self.tri[(ph[-2], ph[-1])], END)

        listed = defaultdict(set)
        for line in nexts:
            if len(line) == 3:
                listed[(line[0], line[1])].add(line[2])
        self.strong = {ctx: next(iter(v)) for ctx, v in listed.items() if len(v) == 1}

        def leader(counts, least, share, total=0):
            """The most common continuation, if it is seen `least` times and makes `share` of all.  total:
            how often the context was seen at all ("#" in runs.txt), when known; the counts kept in
            runs.txt are only the common followers, and their sum alone overstates the leader's share."""
            top, n = max(sorted(counts.items()), key=lambda kv: kv[1])
            return top if n >= least and n >= share * max(total, sum(counts.values())) else None

        def confident(conf2, conf1, counted=False):
            # a two-word context seen with exactly one continuation is a fair guess
            for ctx, cands in self.tri.items():
                if ctx not in conf2 and len(cands) == 1 and cands[0] != END and \
                        not (counted and 2 in TRUE_LEVELS and ctx in self.seen):
                    conf2[ctx] = cands[0]
            # so is one whose most common continuation clearly leads.  (Where a phrase list stops is
            # not counted as an ending: many of its lines are openings of longer sentences.)
            for ctx, counts in seen.items():
                if counted and 2 in TRUE_LEVELS and ctx in self.seen:
                    total = self.seen[ctx]
                    top = leader(counts, 3, TWO_SHARE, total) or leader(counts, 2, 0.66, total)
                else:
                    top = leader(counts, 3, 0.4) or leader(counts, 2, 0.66)
                if ctx not in conf2 and top:
                    conf2[ctx] = top
            for w1, counts in seen1.items():
                top = leader(counts, 4, ONE_SHARE, self.seen[(w1,)]) if counted and 1 in TRUE_LEVELS and (w1,) in self.seen \
                    else leader(counts, 4, 0.4)
                if w1 not in conf1 and top:
                    conf1[w1] = top
            return conf2, conf1

        # The word a guess runs on with, after the word it completes, comes from the lists written by
        # hand alone, as it did before the counted runs: a second word shown by default must be a sure
        # one.  The counted runs pick the word that is completed and the guess after a space (ss01).
        self.run2, self.run1 = confident(dict(self.conf2), dict(self.conf1))
        # the counted runs come after every list written by hand, and count as often as they were seen.
        # Four-word runs are the three words before a word (backwriting, since 5.55): kept apart.
        self.quad = defaultdict(list)    # (w1, w2, w3) -> candidate next words, most common first
        seen3 = defaultdict(lambda: defaultdict(int))
        # where sentences end (since 5.56): one, two or three words, then a mark.  How often the sentence
        # ends there, and with which mark, is kept apart from the words that follow, by context.
        self.marks = defaultdict(lambda: defaultdict(int))     # (w1, [w2, [w3]]) -> mark -> how often
        for n, run in counted:
            if run[-1] in MARKS:
                self.marks[tuple(run[:-1])][run[-1]] += n
                continue
            if len(run) == 4:
                _add(self.quad[tuple(run[:3])], run[3])
                seen3[tuple(run[:3])][run[3]] += n
                continue
            _add(self.bi[run[0]], run[1])
            if len(run) == 2:
                seen1[run[0]][run[1]] += n
            else:
                _add(self.tri[(run[0], run[1])], run[2])
                seen[(run[0], run[1])][run[2]] += n
        # (since 5.56 a leader's share is of every time its words were seen, where runs.txt says so)
        confident(self.conf2, self.conf1, counted=True)
        self.conf3 = {}                  # (w1, w2, w3) -> the next word, where one clearly leads
        for ctx, counts in seen3.items():
            total = self.seen.get(ctx, 0) if 3 in TRUE_LEVELS else 0
            top = leader(counts, 3, 0.4, total) or leader(counts, 2, 0.66, total)
            if top:
                self.conf3[ctx] = top
        # a context with several continuations and no clear leader still has a most common one:
        # a weak guess, shown fainter than the others
        self.weak2 = {}
        for ctx, counts in seen.items():
            top = leader(counts, 2, WEAK_SHARE, self.seen.get(ctx, 0))
            if ctx not in self.conf2 and top:
                self.weak2[ctx] = top
        # Where sentences end (since 5.56).  Of all the times these words were seen, the share after
        # which the sentence ended: from STOP_SHARE up the guess stops there (END), from CLOSE_SHARE up
        # it closes with the mark.  The words that follow are judged as before, ends left out, and a
        # context the lists written by hand speak for keeps their word.
        self.ended = {}                  # (w1, [w2, [w3]]) -> share of sightings that ended a sentence
        for ctx, marks in self.marks.items():
            total = self.seen.get(ctx)
            ends = sum(marks.values())
            if total and ends >= (4 if len(ctx) == 1 else 3):
                self.ended[ctx] = ends / max(total, ends)
        for ctx, share in self.ended.items():
            if share < STOP_SHARE:
                continue
            if len(ctx) == 3:
                self.conf3[ctx] = END
            elif len(ctx) == 2 and ctx not in self.run2:
                self.conf2[ctx] = END
                self.weak2.pop(ctx, None)
            elif len(ctx) == 1 and ctx[0] not in self.run1:
                self.conf1[ctx[0]] = END

    # ------------------------------------------------------------------
    def complete(self, prev2, prev1, p, prev3=None):
        """Most likely word starting with p, given up to three previous words."""
        for cands in ((self.quad.get((prev3, prev2, prev1)) if prev3 and prev2 and prev1 else None),
                      (self.tri.get((prev2, prev1)) if prev2 and prev1 else None),
                      (self.bi.get(prev1) if prev1 else None)):
            if not cands:
                continue
            for w in cands:
                if w and w.startswith(p):
                    return w
        w = self.best.get(p)
        return None if w in self.silent else w

    def next_word(self, prev2, prev1, strict=False, runon=False, prev3=None):
        if strict:
            return self.strong.get((prev2, prev1))
        if prev3 and not runon and (prev3, prev2, prev1) in self.conf3:
            return self.conf3[(prev3, prev2, prev1)]
        conf2, conf1 = (self.run2, self.run1) if runon else (self.conf2, self.conf1)
        if prev2 and prev1 and (prev2, prev1) in conf2:
            return conf2[(prev2, prev1)]
        return conf1.get(prev1)

    def mark(self, ctxs):
        """The mark that closes a sentence after these contexts (longest first): '' when writers end it
        with different ones, or none counted."""
        for ctx in ctxs:
            typed = {k: v for k, v in self.marks.get(ctx, {}).items() if k != '$'}
            total = sum(typed.values())
            if total >= 3:
                top = max(sorted(typed), key=lambda k: typed[k])
                return top if typed[top] >= SURE_MARK * total else ''
        return ''

    def ends(self, prev2, prev1, w):
        """After w (prev1 and prev2 before it): None if the sentence goes on, else the mark that closes
        it ('' to stop without one).  The same contexts, in the same order, as next_word."""
        if not self.marks:
            return None
        ctxs = [c for c in ((prev2, prev1, w), (prev1, w), (w,)) if all(c)]
        for i, c in enumerate(ctxs):
            conf = {3: self.conf3, 2: self.conf2, 1: self.conf1}[len(c)]
            key = c if len(c) > 1 else c[0]
            if key in conf:                  # the context that decides, as in next_word
                if conf[key] != END:
                    return None
                return self.mark(ctxs[i:]) if self.ended.get(c, 0) >= CLOSE_SHARE else ''
        return None

    def predict(self, prev2, prev1, p, prev3=None):
        """Ghost text to show after prefix p ('' = just typed a space).  prev3: the word before prev2."""
        if p:
            w = self.complete(prev2, prev1, p, prev3)
            if w is None:
                return ''
            ghost, a0, a, b, loose = w[len(p):], prev2, prev1, w, True
        else:
            n = self.next_word(prev2, prev1, prev3=prev3)
            if not n:                        # nothing sure, or the sentence ends here
                return ''
            ghost, a0, a, b, loose = n, prev2, prev1, n, False
        # then run on: one extra word on a best guess, a second only when
        # the model data leaves no alternative.  Where the sentence ends, the guess stops there,
        # closed with its mark when writers agree on one (since 5.56).
        for k in range(3):
            end = self.ends(a0, a, b)
            if end is not None:
                if len(ghost) + len(end) <= MAXG:
                    ghost += end
                break
            n = self.next_word(a, b, strict=not loose, runon=True) if k < 2 else None
            if not n or len(ghost) + 1 + len(n) > MAXG:
                break
            ghost += ' ' + n
            a0, a, b, loose = a, b, n, False
        return ghost[:MAXG]

    # ------------------------------------------------------------------
    def unigram_table(self):
        return {p: self.predict(None, None, p) for p in self.best}

    def bigram_table(self):
        """(w1, prefix) -> ghost, only where it beats the unigram answer."""
        out = {}
        firsts = set(self.bi) | set(self.conf1) | {a for a, _ in self.tri} | {a for a, _ in self.conf2}
        follow = defaultdict(set)
        for a, b in list(self.tri) + list(self.conf2):
            follow[a].add(b)
        for w1 in sorted(firsts):
            cands = set(self.bi.get(w1, ())) | follow[w1]
            for c in sorted(cands):
                for i in range(1, len(c) + 1):
                    p = c[:i]
                    if (w1, p) in out:
                        continue
                    g = self.predict(None, w1, p)
                    if g != self.predict(None, None, p):
                        out[(w1, p)] = g
        return out

    def trigram_table(self):
        """(w1, w2, prefix) -> ghost, only where it beats the bigram answer."""
        out = {}
        for (w1, w2), cands in sorted(self.tri.items()):
            for c in cands:
                for i in range(1, len(c) + 1):
                    p = c[:i]
                    if (w1, w2, p) in out:
                        continue
                    g = self.predict(w1, w2, p)
                    if g != self.predict(None, w2, p):
                        out[(w1, w2, p)] = g
        return out

    def quad_table(self):
        """(w1, w2, w3, prefix) -> ghost, only where three words back change the guess (backwriting)."""
        out = {}
        for (w1, w2, w3), cands in sorted(self.quad.items()):
            for c in cands:
                for i in range(1, len(c) + 1):
                    p = c[:i]
                    if (w1, w2, w3, p) in out:
                        continue
                    g = self.predict(w2, w3, p, w1)
                    if g != self.predict(w2, w3, p):
                        out[(w1, w2, w3, p)] = g
        return out

    def eager_quad(self):
        """Ghost text right after a space, where three words back change it: (w1, w2, w3) -> ghost."""
        out = {}
        for ctx in sorted(self.conf3):
            g = self.predict(ctx[1], ctx[2], '', ctx[0])
            if g != self.predict(ctx[1], ctx[2], ''):
                out[ctx] = g             # '': the sentence ends here, and the shorter context's guess is kept off
        return out

    def eager_tables(self):
        """Ghost text right after a space: (w1,) and (w1, w2) contexts."""
        e1 = {}
        for w1 in sorted(self.conf1):
            g = self.predict(None, w1, '')
            if g:
                e1[w1] = g
        e2 = {}
        for (w1, w2) in sorted(self.conf2):
            g = self.predict(w1, w2, '')
            if g != self.predict(None, w2, ''):
                e2[(w1, w2)] = g         # '': ends here (see eager_quad)
        weak = {ctx: w for ctx, w in sorted(self.weak2.items()) if w != self.predict(None, ctx[1], '')}
        return e1, e2, weak


if __name__ == '__main__':
    import sys
    m = Model(sys.argv[1] if len(sys.argv) > 1 else 'data')
    print(len(m.words), 'words;', len(m.best), 'prefixes')
    print(len(m.bigram_table()), 'bigram ctx;', len(m.trigram_table()), 'trigram ctx')
    e1, e2, weak = m.eager_tables()
    print(len(e1), len(e2), len(weak), 'eager ctx')
    tests = [(None, None, 'th'), (None, None, 'than'), (None, 'thank', 'y'), (None, 'thank', 'you'),
             (None, None, 'looki'), (None, 'looking', 'f'), ('looking', 'forward', 't'),
             (None, 'a', 'l'), ('a', 'lot', ''), (None, 'as', 's'), (None, 'i', "do"),
             ('i', "don't", 'k'), (None, None, 'hel'), ('let', 'me', 'k'), ('how', 'are', 'y'),
             (None, 'of', 'c'), (None, None, 'tomo'), ('have', 'a', 'g'), ('a', 'great', 'd')]
    for t in tests:
        print(t, '->', repr(m.predict(*t)))
