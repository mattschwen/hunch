"""Train the tone network that is compiled into the font, and measure it.

    python tools/train.py            train, write data/net/weights.json, print the measurements
    python tools/train.py rounds     the same, and what each round of lessons added (an hour or so)
    python tools/train.py measure    measure the weights already on disk (after a rebuild, through the font)
    ... sealed                       with either: the sealed probes too (once, at the end of a round of work)

Needs: the sentences from tools/teach.py, a built font (the features of a line are the glyphs the
font itself turns it into), and a C compiler for the inner loop (tools/net_core.c).

A line's features are its final glyphs with replies on and feeling off: one glyph per known word
(or per known beginning of an unknown word), plus capitals, digits and marks.  That is exactly
what the engine will sum at run time, so training and running cannot disagree about what a word is.
"""
import array
import ctypes
import functools
import json
import os
import random
import re
import subprocess
import sys
import zlib

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.join(ROOT, 'src'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))

import uharfbuzz as hb          # noqa: E402
import net                      # noqa: E402
import shape                    # noqa: E402

NET = os.path.join(ROOT, 'data', 'net')
K, J, T = net.K, len(net.OUTS), len(net.TONES)        # J outputs: T tones, then the readings (worry, contrast)
NAMES = [name for _, name in net.OUTS]                  # joy calm anger sad fear urgent sarcasm worry contrast
HEARD = 0.3                                             # a mood scored 3 of 9 or more is there; under it a line is plain
PRESENT = 1.35                                          # the reader says how strong worry and contrast are, and a clear case
                                                        # gets 5 to 7 of 9; the readings say how likely they are: 4 is over
                                                        # one half, 7 is sure
WMAX = 3.0                                              # largest weight; sets the scale of the font units
KEYS = shape._meta['net']['keys']
try:                                # the cases of word order chosen by tools/order.py
    ORDER = set(json.load(open(os.path.join(NET, 'order.json'), encoding='utf-8'))['keys'])
except OSError:
    ORDER = set()
# Hunch's own marks for *stress* and (asides): they change how a word is drawn, not what a line feels,
# and the few sentences that have them would teach the network something accidental
MARKUP = {'asterisk', 'parenleft', 'parenright'}
NEGATED = re.compile(r"\b(not|never|no longer|no more|nothing|nobody|cannot|without)\b|n't\b|n\u2019t\b", re.I)


def glyph_names(text):
    """The glyphs of a line as the measuring bench sees them: replies on, feeling off, read as the network reads (ss07)."""
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(shape.FONT, buf, {'calt': True, 'liga': False, 'kern': False, 'ss07': True})     # (ss07: as the bench reads)
    return [shape.ORDER[i.codepoint] for i in buf.glyph_infos]


@functools.lru_cache(maxsize=None)
def features(text):
    """The feature keys of a line: what its glyphs stand for, and the cases of word order among them."""
    names = glyph_names(text)
    keys = [k for k in (KEYS[g] for g in names if g in KEYS) if k not in MARKUP]
    if ORDER:
        keys += [k for k in net.contexts(names, KEYS) if k in ORDER]
    return tuple(keys)


def part(text):
    """Which split a sentence belongs to: decided by its text, so it never moves."""
    h = zlib.crc32(text.encode('utf-8')) % 100
    return 'train' if h < 90 else ('val' if h < 95 else 'test')


SARC_BY_KIND = {'s': 1.0, 'p': 0.0, 'g': 0.0, 'k': 0.0,     # what a lesson's writer meant: sarcastic, or not
                'tx': 1.0, 'tw': 0.0, 'nn': 0.0, 'aq': 0.0} # (the tenth round: mock praise after a complaint is; warmth after a question,
                                                            # a feeling only named and a plain question are not)
SARC_BY_KIND.update({'pp': 0.0, 'px': 1.0})                 # (the eleventh: praise that is meant, and its mock twin)
# The readings (worry, contrast) have two teachers too: what the writer of a line meant it to be, by its kind in its
# file (None: the writer was not asked), and the reader's score.  Where there are both, what the writer meant counts for
# two thirds (INTENT): a twin was written to be plain or to be worried, and the reader hears some worry in half of the
# plain ones.  Where there is one, that one alone.  Where there is neither, a line the writer scored fear 0 or 1 holds no
# worry and a line with no turning word no contrast; of any other line nobody said, and nothing is learnt (-1).
MEANT = {'lessons-train8.tsv': {'aq': (0.0, 0.0), 'pp': (0.0, 0.0)},
         'lessons-train7.tsv': {'nn': (0.0, 0.0), 'aq': (0.0, 0.0), 'tw': (0.0, 0.0)},     # (named, asked or glad: no worry, nothing mixed)
         'lessons-train6.tsv': {'wq': (1.0, 0.0), 'pq': (0.0, 0.0), 'ws': (1.0, 0.0), 'ps': (0.0, 0.0), 'xb': (None, 1.0), 'ob': (None, 0.0)},
         'lessons-train5.tsv': {'b': (None, 1.0)},            # (and q: a worried question, or its plain twin scored all 0)
         'probe8.tsv': {'w': (1.0, 0.0), 'y': (1.0, 0.0), 'n': (0.0, 0.0), 'b': (None, 1.0), 'o': (None, 0.0)},
         'probe6.tsv': {'w': (1.0, 0.0), 'b': (None, 1.0)}}
TURNER = re.compile(r"\b(but|though|although|however|yet)\b", re.I)
INTENT = 2 / 3
ASIDE = {}                                                  # sentence -> [worry, contrast], each 0-1 or -1 (nobody said)
# What a line is measured against.  Where a person wrote the line to be something, or it was asked for as sarcasm, that:
# 'sarcasm' (heard as sarcastic, and not drawn glad), 'glad' (joy or calm, and not sarcastic), 'anger', 'none' (no mood, not sarcastic).  Of
# any other line, the mood its writer and the reader both name (and not sarcastic, where it was written to be sincere:
# then the mood's number stands in a tuple); where the two name different ones the line measures nothing.
BY_HAND = {'probe.tsv': {'s': 'sarcasm', 'p': 'glad'}, 'probe2.tsv': {'s': 'sarcasm', 'p': 'glad'}, 'probe3.tsv': {'s': 'sarcasm', 'p': 'glad'},
           'probe4.tsv': {'a': 'anger'},
           'probe9.tsv': {'n': 'none', 'q': 'none', 't': 'glad', 'c': 'anger', 'x': 'sarcasm'},
           'probe10.tsv': {'p': 'glad', 'l': 'glad', 's': 'sarcasm', 'a': 'none', 'g': 'anger'},
           'sarcasm.tsv': {None: 'sarcasm'}}
TRUTH = {}                                                  # sentence -> one of those four, or a mood's number (-1: none)


def aside(name, text, scores, kind, said):
    """What the two readings of a line are taught to be.  scores: the writer's six, 0-9.  said: the reader's two, or None."""
    meant = MEANT.get(name, {}).get(kind, (None, None))
    if name == 'lessons-train5.tsv' and kind == 'q':
        meant = (1.0 if any(scores) else 0.0, 0.0)
    out = []
    for j, default in ((0, 0.0 if scores[4] <= 1 else -1.0), (1, 0.0 if not TURNER.search(text) else -1.0)):
        a, b = meant[j], said[j] if said else None
        out.append(INTENT * a + (1 - INTENT) * b if a is not None and b is not None else a if a is not None else b if b is not None else default)
    return out


def truth(name, kind, writer, reader):
    """What a line is measured against (see BY_HAND), or None."""
    if name in BY_HAND and kind in BY_HAND[name]:
        return BY_HAND[name][kind]
    if SARC_BY_KIND.get(kind) == 1.0:
        return 'sarcasm'
    if reader is None or mood_of(writer, HEARD) != mood_of(reader, HEARD):
        return None
    mood = mood_of(writer, HEARD)
    return (mood,) if SARC_BY_KIND.get(kind) == 0.0 else mood


def read(name='sentences.tsv', kind=None):
    """Sentences with both teachers' scores.  -> [(text, writer, reader)]
    writer: what the larger model meant when it wrote the line (or, for a line written by hand, how it scored it): the
    six tones, 0 to 1, and whether it is sarcastic where its kind says so (-1: the writer was not asked).
    reader: the nine scores, 0 to 1, of somebody who saw only the line (data/net/blind-<name>, tools/teach.py blind), or None.
    kind: only the rows marked so in a third column (s: sarcastic, p: its sincere twin).  A missing file reads as empty."""
    blind, out = {}, []
    path = os.path.join(NET, 'blind-' + name)
    if os.path.exists(path):
        for row in open(path, encoding='utf-8'):
            cells = row.rstrip('\n').split('\t')
            blind[cells[0]] = [float(v) / 9 for v in cells[1].split()]
    if not os.path.exists(os.path.join(NET, name)):
        return out
    for row in open(os.path.join(NET, name), encoding='utf-8'):
        cells = row.rstrip('\n').split('\t')
        if kind is None or cells[2:3] == [kind]:
            text, scores, its = cells[0], [int(d) for d in cells[1].split()], cells[2] if len(cells) > 2 else None
            reader = blind.get(text)
            writer = [d / 9 for d in scores] + [SARC_BY_KIND.get(its, -1.0)]
            ASIDE[text] = aside(name, text, scores, its, [min(1.0, PRESENT * v) for v in reader[T:]] if reader else None)
            TRUTH[text] = truth(name, its, writer, reader)
            out.append((text, writer, reader))
    return out


def disputed(writer, reader):
    """Whether the two take a line for opposite things: one hears it glad and the other hurt or angry, or one sarcastic
    and the other sincere.  (tools/teach.py settle has a third reader settle these; what is still disputed is not taught.)"""
    if reader is None:
        return False
    a, b = mood_of(writer, HEARD), mood_of(reader, HEARD)
    if (a in (0, 1) and b in (2, 3, 4)) or (b in (0, 1) and a in (2, 3, 4)):
        return True
    return writer[6] >= 0 and abs(writer[6] - reader[6]) > 0.55


def lessons(kind=None, rounds=(1, 2)):
    """The lessons: sarcastic sentences, each with a sincere twin that opens the same way, and the rounds after them
    (tools/teach.py).  A sentence its writer meant one way and the reader takes the opposite way is left out: a line
    that two readers take two ways teaches nothing, and measures nothing."""
    return [d for i, names in LESSONS.items() if i in rounds for name in names for d in read(name, kind) if not disputed(d[1], d[2])]


LESSONS = {1: ['sarcasm-train.tsv'],
           2: ['sarcasm-train2.tsv'],
           3: ['lessons-train3.tsv'],     # every mood: twins that differ by a deciding word (m), warm messages (g), new sarcasm (s, p)
           4: ['swearing-train.tsv'],     # swearing and insults in every mood (w), since the font learned swear words (data/swearing.txt)
           5: ['slang-train.tsv'],        # chat slang and interjections in every mood (c), since the font learned them (data/slang.txt)
           6: ['caps-train.tsv'],         # lines typed in capitals (u), since the font reads a word in capitals as the word (CAPS in src/build.py)
           7: ['sarcasm-train4.tsv'],     # the fourth round of sarcasm (s, p), in the registers of rounds 4 to 6: chat style, capitals, swearing
           8: ['lessons-train5.tsv'],     # worried questions with plain twins (q), feelings turned by but (b), emoticons (e)
           9: ['lessons-train6.tsv'],     # for the readings: worried questions (wq) and lines (ws) with plain twins (pq, ps); two opposed
                                          # feelings (xb), and a "but" that turns nothing (ob)
           10: ['lessons-train7.tsv'],    # a feeling felt (nf) and the same word only named (nn); a complaint put as a question (cq) and a
                                          # plain one that opens the same (aq); warmth after a question (tw) and mock praise after a complaint (tx)
           11: ['lessons-train8.tsv']}    # praise that is meant and opens as mock praise does, most of it with no twin (pp; px: mock); a
                                          # question that names the feeling a page shows (aq), and an angry one (cq)


def split(rounds):
    """-> (lines to train on, lines to tune on).  A lesson is taught only where its writer and its reader name the same mood:
    the average of two different ones is neither.  Everyday sentences are all taught.  (Six trainings each: the tuning
    set 83.3 in a hundred read as meant, 82.9 with those lessons in, and 83.3 with such everyday sentences out as well,
    but then the twins that turn on one word fall from 74.6 to 70.6.)"""
    everyday, taught = read(), lessons(rounds=rounds)
    same = [d for d in taught if d[2] is None or mood_of(d[1], HEARD) == mood_of(d[2], HEARD)]
    return ([d for d in everyday + same if part(d[0]) == 'train'], [d for d in everyday + taught if part(d[0]) == 'val'])


def target(writer, reader):
    """What the network is asked to say of the tones: the two teachers averaged, or the one that spoke."""
    if not reader:
        return [max(0.0, v) for v in writer]
    return [b if a < 0 else (a + b) / 2 for a, b in zip(writer, reader)]


def wanted(text, writer, reader):
    """Every output's target for a line: the tones, then the readings.  A target that is already as long (a student's,
    from soften) is kept."""
    return writer if len(writer) == J else target(writer, reader) + ASIDE.get(text, [-1.0] * (J - T))


def mood_of(tones, floor):
    """The mood a tone vector stands for: the strongest of the five, or neutral below the floor."""
    top = max(range(5), key=lambda i: tones[i])
    return top if tones[top] >= floor - 1e-9 else -1


# ---- the C core ------------------------------------------------------------------------------
def core():
    lib = os.path.join(ROOT, 'build', 'net_core.dylib')
    src = os.path.join(ROOT, 'tools', 'net_core.c')
    if not os.path.exists(lib) or os.path.getmtime(lib) < os.path.getmtime(src):
        os.makedirs(os.path.dirname(lib), exist_ok=True)
        subprocess.check_call(['cc', '-O2', '-shared', '-fPIC', '-o', lib, src])
    dll = ctypes.CDLL(lib)
    dll.epoch.restype = ctypes.c_double
    return dll


def ptr(arr, ctype):
    return (ctype * len(arr)).from_buffer(arr)


def pack(rows, index):
    """Rows of feature keys -> compressed rows of feature numbers."""
    indptr, indices = array.array('i', [0]), array.array('i')
    for keys in rows:
        indices.extend(index[k] for k in keys if k in index)
        indptr.append(len(indices))
    return indptr, indices


def train(data, seed=1, epochs=40, lr=0.08, l2=2e-4, drop=0.1, seen=2, quiet=False):
    rng = random.Random(seed)
    rows = [(features(t), wanted(t, writer, reader)) for t, writer, reader in data]
    counts = {}
    for keys, _ in rows:
        for k in keys:
            counts[k] = counts.get(k, 0) + 1
    index = {k: i for i, k in enumerate(sorted(k for k, c in counts.items() if c >= seen))}   # seen: least sentences a word must be in
    F = len(index)
    indptr, indices = pack([keys for keys, _ in rows], index)
    targets = array.array('f', [v for _, t in rows for v in t])
    W = array.array('d', [rng.uniform(-0.1, 0.1) for _ in range(F * K)])
    a, b = array.array('d', [0.0] * K), array.array('d', [0.0] * K)
    vp = array.array('d', [rng.uniform(-0.3, 0.3) for _ in range(J * K)])
    vn = array.array('d', [rng.uniform(-0.3, 0.3) for _ in range(J * K)])
    c = array.array('d', [0.0] * J)
    GW, G = array.array('d', [0.0] * (F * K)), array.array('d', [0.0] * (2 * K + 2 * J * K + J))
    dll, order = core(), list(range(len(rows)))
    D, I, Fl = ctypes.c_double, ctypes.c_int, ctypes.c_float
    for ep in range(epochs):
        rng.shuffle(order)
        o = array.array('i', order)
        loss = dll.epoch(len(rows), ptr(o, I), ptr(indptr, I), ptr(indices, I), ptr(targets, Fl), K, J,
                         ptr(W, D), ptr(GW, D), ptr(a, D), ptr(b, D), ptr(vp, D), ptr(vn, D), ptr(c, D), ptr(G, D),
                         D(lr), D(l2), D(drop), D(WMAX), ctypes.c_uint(seed * 1000 + ep))
        if not quiet and (ep % 10 == 9 or ep == epochs - 1):
            print('epoch %d  training error %.4f' % (ep + 1, loss), flush=True)
    return index, W, a, b, vp, vn, c


def to_tables(index, W, a, b, vp, vn, c):
    """Float weights -> the whole numbers the font stores.  One font unit of width is 1/scale."""
    scale = 127 / max(abs(w) for w in W)                     # the largest weight becomes 127 units
    feats, order = {}, {}
    for key, i in index.items():
        row = [round(W[i * K + k] * scale) for k in range(K)]
        if any(row):                                         # an order key: "a word", "~word", ">word" or "^word"
            (order if key[0] in '~^>' or ' ' in key else feats)[key] = row
    return {
        'K': K, 'tones': NAMES, 'scale': round(scale, 4), 'features': feats, 'order': order,
        # each ramp: where it starts and where it is full, in units of measured width
        'up': [[round(a[k] * scale, 2), round((a[k] + 1) * scale, 2)] for k in range(K)],
        'down': [[round(b[k] * scale, 2), round((b[k] + 1) * scale, 2)] for k in range(K)],
        'vp': [[round(vp[j * K + k], 5) for k in range(K)] for j in range(J)],
        'vn': [[round(vn[j * K + k], 5) for k in range(K)] for j in range(J)],
        'c': [round(v, 5) for v in c],
    }


def run(tables, text):
    """Tones for a line by plain arithmetic on the stored numbers (no font involved)."""
    return net.forward(tables, net.sums(tables, features(text)))


# ---- measuring -------------------------------------------------------------------------------
@functools.lru_cache(maxsize=None)
def lexicon(text):
    """Today's word lists: the font's own reading with the network off, through the feeling probe."""
    f = shape.feel_back(text)
    masses = [f['joy'], f['calm'], f['anger'], f['sad'], f['fear']]
    top = max(range(5), key=lambda i: masses[i])
    return (top if masses[top] >= 4 else -1), f['urgent'] > 0


NAMED = ['joy', 'calm', 'anger', 'sadness', 'fear', 'neutral']


def right(want, mood, sarcastic):
    """Whether a reading of a line is what the line was: see BY_HAND."""
    if isinstance(want, tuple):
        return mood == want[0] and not sarcastic
    return (sarcastic and mood not in (0, 1) if want == 'sarcasm' else mood in (0, 1) and not sarcastic if want == 'glad' else
            mood == 2 if want == 'anger' else mood == -1 and not sarcastic if want == 'none' else mood == want)


def measure(tables, data, floor, label):
    """How often the network reads a line as it was meant, on lines it never saw.  Beside it, the same of the word lists
    (they know no sarcasm) and of the reader who saw only the line."""
    told = [(t, w, r, TRUTH[t]) for t, w, r in data if TRUTH.get(t) is not None]
    n = max(1, len(told))
    hit = {'net': 0, 'lists': 0, 'reader': 0}
    urgent = {'net': [0, 0, 0], 'lists': [0, 0, 0]}                      # true positive, false positive, false negative
    err, confusion, wrong = 0.0, {}, []
    turned = {'n': 0, 'net': 0, 'lists': 0}                              # sentences where a "not" may turn the feeling over
    sarc, hurry = [0, 0, 0, 0], 0                                        # true positive, false positive, false negative, said
    for text, writer, reader, want in told:
        tones = run(tables, text)
        got, said = mood_of(tones, floor), tones[6] >= 0.5
        lex_mood, lex_urgent = lexicon(text)
        ok, lex_ok = right(want, got, said), right(want, lex_mood, False)
        hit['net'] += ok
        hit['lists'] += lex_ok
        hit['reader'] += bool(reader) and right(want, mood_of(reader, HEARD), reader[6] >= 0.5)
        row = want if isinstance(want, str) else NAMED[want[0] if isinstance(want, tuple) else want]
        confusion.setdefault(row, {})
        confusion[row][NAMED[got]] = confusion[row].get(NAMED[got], 0) + 1
        if NEGATED.search(text):
            turned['n'] += 1
            turned['net'] += ok
            turned['lists'] += lex_ok
        if not ok:                           # how sure the network was of its wrong answer, or how strong the mood it missed
            wrong.append((max(tones[:5]) if got >= 0 else max(writer[:5]), text, row, 'sarcasm' if said and (want in ('glad', 'none') or isinstance(want, tuple)) else NAMED[got]))
        if reader and (writer[5] >= 0.5) == (reader[5] >= 0.5):          # (urgency: where the two teachers agree on it)
            hurry += 1
            for name, says in (('net', tones[5] >= 0.5), ('lists', lex_urgent)):
                urgent[name][0] += says and reader[5] >= 0.5
                urgent[name][1] += says and reader[5] < 0.5
                urgent[name][2] += (not says) and reader[5] >= 0.5
        meant = want == 'sarcasm' if isinstance(want, str) else bool(reader) and reader[6] >= 0.5
        sarc[0] += said and meant
        sarc[1] += said and not meant
        sarc[2] += meant and not said
        sarc[3] += said
        err += sum(abs(x - y) for x, y in zip(tones, target(writer, reader))) / T

    def f1(v):
        tp, fp, fn = v
        return 2 * tp / (2 * tp + fp + fn) if tp else 0.0
    out = {'set': label, 'sentences': len(told), 'right_net': round(hit['net'] / n, 4),
           'right_word_lists': round(hit['lists'] / n, 4), 'right_reader': round(hit['reader'] / n, 4),
           'urgency_f1_net': round(f1(urgent['net']), 4), 'urgency_f1_word_lists': round(f1(urgent['lists']), 4),
           'sarcasm_f1_net': round(f1(sarc[:3]), 4), 'sarcasm_said': round(sarc[3] / n, 4),
           'mean_abs_error': round(err / n, 4)}
    out['negated'] = {'sentences': turned['n'], 'net': round(turned['net'] / max(1, turned['n']), 4),
                      'word_lists': round(turned['lists'] / max(1, turned['n']), 4)}
    out['misses'] = [{'text': t, 'meant': w, 'net': g} for _, t, w, g in sorted(wrong, key=lambda r: (-r[0], r[1]))[:8]]
    out['confusion'] = confusion
    # the readings, over every line of the set somebody said them of
    out['reads'] = {}
    for j, name in enumerate(NAMES[T:]):
        tp = fp = fn = n = 0
        for text, _, _ in data:
            want = ASIDE.get(text, [-1.0] * (J - T))[j]
            got = run(tables, text)
            if want < 0 or len(got) <= T + j:                # (weights trained before the readings say nothing)
                continue
            said, n = got[T + j] >= 0.5, n + 1
            tp, fp, fn = tp + (said and want >= 0.5), fp + (said and want < 0.5), fn + (want >= 0.5 and not said)
        if n:
            out['reads'][name] = {'sentences': n, 'meant': tp + fn, 'right': round((n - fp - fn) / n, 4), 'f1': round(f1((tp, fp, fn)), 4)}
    return out


SETS = [   # what is measured: (short name, label, how to read it).  None of these sentences is ever trained on.
    ('everyday', 'held-out everyday sentences', lambda: [d for d in read() if part(d[0]) == 'test']),
    ('sarcastic', 'sarcastic sentences (never trained on)', lambda: read('sarcasm.tsv')),
    ('lessons_s', 'sarcastic lessons, held out', lambda: [d for d in lessons('s') if part(d[0]) == 'test']),
    ('lessons_p', 'their sincere twins, held out', lambda: [d for d in lessons('p') if part(d[0]) == 'test']),
    ('turns', 'twins that differ by a deciding word, held out', lambda: [d for d in lessons('m', (3,)) if part(d[0]) == 'test']),
    ('warm', 'warm, sincere messages, held out', lambda: [d for d in lessons('g', (3,)) if part(d[0]) == 'test']),
    ('kind', 'warm messages with no sarcastic twin, held out', lambda: [d for d in lessons('k', (3,)) if part(d[0]) == 'test']),
    ('swearing', 'swearing and insults, held out', lambda: [d for d in lessons('w', (4,)) if part(d[0]) == 'test']),
    ('slang', 'chat slang, held out', lambda: [d for d in lessons('c', (5,)) if part(d[0]) == 'test']),
    ('caps', 'lines in capitals, held out', lambda: [d for d in lessons('u', (6,)) if part(d[0]) == 'test']),
    ('lessons4_s', 'sarcasm in chat registers, held out', lambda: [d for d in lessons('s', (7,)) if part(d[0]) == 'test']),
    ('lessons4_p', 'their sincere twins, held out (chat registers)', lambda: [d for d in lessons('p', (7,)) if part(d[0]) == 'test']),
    ('worry', 'worried and plain questions, held out', lambda: [d for d in lessons('q', (8,)) if part(d[0]) == 'test']),
    ('turnbut', 'feelings turned by but, held out', lambda: [d for d in lessons('b', (8,)) if part(d[0]) == 'test']),
    ('emoticons', 'messages with emoticons, held out', lambda: [d for d in lessons('e', (8,)) if part(d[0]) == 'test']),
    ('worry9', 'worried questions and their plain twins, round nine, held out',
     lambda: [d for k in ('wq', 'pq') for d in lessons(k, (9,)) if part(d[0]) == 'test']),
    ('worry9s', 'worry said plainly and its plain twins, round nine, held out',
     lambda: [d for k in ('ws', 'ps') for d in lessons(k, (9,)) if part(d[0]) == 'test']),
    ('mixed9', 'two opposed feelings and their twins with one, round nine, held out',
     lambda: [d for k in ('xb', 'ob') for d in lessons(k, (9,)) if part(d[0]) == 'test']),
    ('named10', 'a feeling felt, and the same word only named, round ten, held out',
     lambda: [d for k in ('nf', 'nn') for d in lessons(k, (10,)) if part(d[0]) == 'test']),
    ('plainq10', 'complaints put as questions and plain questions that open the same, round ten, held out',
     lambda: [d for k in ('cq', 'aq') for d in lessons(k, (10,)) if part(d[0]) == 'test']),
    ('warm10', 'warmth after a question, and mock praise after a complaint, round ten, held out',
     lambda: [d for k in ('tw', 'tx') for d in lessons(k, (10,)) if part(d[0]) == 'test']),
    ('praise11', 'praise that is meant and mock praise that opens the same, round eleven, held out',
     lambda: [d for k in ('pp', 'px') for d in lessons(k, (11,)) if part(d[0]) == 'test']),
    ('nameq11', 'a question that names the feeling a page shows, and an angry one, round eleven, held out',
     lambda: [d for k in ('aq', 'cq') for d in lessons(k, (11,)) if part(d[0]) == 'test']),
    ('probe_s', 'sarcasm written by hand',lambda: read('probe.tsv', 's')),
    ('probe_p', 'sincere lines written by hand', lambda: read('probe.tsv', 'p')),
    # written before the second round of lessons and not looked at until that round was trained
    ('probe2_s', 'sarcasm written by hand, second set', lambda: read('probe2.tsv', 's')),
    ('probe2_p', 'sincere lines written by hand, second set', lambda: read('probe2.tsv', 'p')),
    # written on 29 November before the third round of lessons, and not looked at line by line until it was trained
    ('probe3_s', 'sarcasm written by hand, third set', lambda: read('probe3.tsv', 's')),
    ('probe3_p', 'warm and sincere lines written by hand, third set', lambda: read('probe3.tsv', 'p')),
    ('probe3_e', 'hard everyday lines written by hand, third set', lambda: read('probe3.tsv', 'e')),
    # the three sets of sarcasm written by hand, and of sincere lines, pooled: one set of 57 lines is too small to show
    # a change of a few points (its margin of error is about six), 148 lines together are steadier
    ('hand_s', 'sarcasm written by hand, the three sets together', lambda: read('probe.tsv', 's')
     + read('probe2.tsv', 's') + read('probe3.tsv', 's')),
    ('hand_p', 'sincere lines written by hand, the three sets together', lambda: read('probe.tsv', 'p')
     + read('probe2.tsv', 'p') + read('probe3.tsv', 'p')),
    ('probe4_a', 'hostile swearing written by hand', lambda: read('probe4.tsv', 'a')),
    ('probe4_f', 'friendly or glad swearing written by hand', lambda: read('probe4.tsv', 'f')),
    ('probe4_o', 'swearing in other moods, written by hand', lambda: read('probe4.tsv', 'o')),
    ('probe5', 'everyday chat writing, by hand (not sealed)', lambda: read('probe5.tsv')),
    ('probe6_e', 'emoticons, by hand (sealed)', lambda: read('probe6.tsv', 'e')),
    ('probe6_b', 'feelings turned by but, by hand (sealed)', lambda: read('probe6.tsv', 'b')),
    ('probe6_w', 'worried questions, by hand (sealed)', lambda: read('probe6.tsv', 'w')),
    ('probe6_l', 'stretched letters, by hand (sealed)', lambda: read('probe6.tsv', 'l')),
    ('probe6', 'the four, by hand (sealed)', lambda: read('probe6.tsv')),
    ('probe7', 'everyday chat writing, by hand (sealed, 5.57)', lambda: read('probe7.tsv')),
    # written on 4 December before the network had an output for worry or contrast, and before the ninth round of lessons
    ('probe8_w', 'worried questions and worry said plainly, by hand (sealed)', lambda: read('probe8.tsv', 'w')
     + read('probe8.tsv', 'y')),
    ('probe8_n', 'plain questions and lines, by hand (sealed)', lambda: read('probe8.tsv', 'n')),
    ('probe8_b', 'two opposed feelings, by hand (sealed)', lambda: read('probe8.tsv', 'b')),
    ('probe8_o', 'one feeling or none, some with a but that turns nothing, by hand (sealed)', lambda: read('probe8.tsv', 'o')),
    ('probe8', 'worry and contrast, by hand (sealed)', lambda: read('probe8.tsv')),
    # written on 7 December before the tenth round of lessons; not sealed: it is that round's measure, before and after
    ('probe9_n', 'a feeling named and not felt, by hand', lambda: read('probe9.tsv', 'n')),
    ('probe9_q', 'plain questions that open as a complaint might, by hand', lambda: read('probe9.tsv', 'q')),
    ('probe9_t', 'a question or a plain remark, then warmth, by hand', lambda: read('probe9.tsv', 't')),
    ('probe9_c', 'the controls: a feeling felt, complaints, mock praise, by hand', lambda: read('probe9.tsv', 'f')
     + read('probe9.tsv', 'c') + read('probe9.tsv', 'x')),
    ('probe9', 'named feelings, plain questions and warmth after a question, with their controls, by hand', lambda: read('probe9.tsv')),
    # written on 15 December before the eleventh round of lessons; not sealed: that round's measure, before and after
    ('probe10_p', 'praise and pleasant remarks that are meant, opening as mock praise does, by hand',
     lambda: read('probe10.tsv', 'p') + read('probe10.tsv', 'l')),
    ('probe10_s', 'mock praise (control), by hand', lambda: read('probe10.tsv', 's')),
    ('probe10_a', 'questions that name the feeling a page shows, by hand', lambda: read('probe10.tsv', 'a')),
    ('probe10_g', 'angry questions (control), by hand', lambda: read('probe10.tsv', 'g')),
    ('probe10', 'praise that is meant, named feelings in questions, and their controls, by hand', lambda: read('probe10.tsv')),
]


@functools.lru_cache(maxsize=None)
def held(name):
    return next(load for short, _, load in SETS if short == name)()


# Written by hand and not looked at line by line: read once, at the end of a round of work, and never to choose anything by.
# So they are measured only when asked for (the word "sealed").
SEALED = ('probe6', 'probe7', 'probe8')


def report(tables, floor):
    """Every measured set that has lines whose meaning is known.  -> [measure(...)], each with its short name."""
    out = []
    for short, label, _ in SETS:
        if short.startswith(SEALED) and 'sealed' not in sys.argv:
            continue
        if any(TRUTH.get(d[0]) is not None for d in held(short)):
            result = measure(tables, held(short), floor, label)
            result['name'] = short
            out.append(result)
    return out


def show(results):
    for r in results:
        print('\n%s: %d lines whose meaning is known' % (r['set'], r['sentences']))
        p, n = r['right_net'], max(1, r['sentences'])
        print('  read as meant          network %.1f%% (give or take %.1f)   word lists %.1f%%   a model that saw only the line %.1f%%'
              % (100 * p, 196 * (p * (1 - p) / n) ** 0.5, 100 * r['right_word_lists'], 100 * r['right_reader']))
        print('  urgency (F1)           network %.2f    word lists %.2f' % (r['urgency_f1_net'], r['urgency_f1_word_lists']))
        print('  sarcasm: called sarcastic %.0f%% of lines; F1 %.2f' % (100 * r['sarcasm_said'], r['sarcasm_f1_net']))
        print('  mean error per tone against the teachers: %.3f' % r['mean_abs_error'])
        for name, v in (r.get('reads') or {}).items():
            print('  %s: right on %.1f%% of %d lines (%d meant so); F1 %.2f' % (name, 100 * v['right'], v['sentences'], v['meant'], v['f1']))
        print('  with a negation (%d sentences): network %.1f%%   word lists %.1f%%'
              % (r['negated']['sentences'], 100 * r['negated']['net'], 100 * r['negated']['word_lists']))
        print('  surest misses:')
        for miss in r['misses']:
            print('    %-62s meant %s, network %s' % (miss['text'][:62], miss['meant'], miss['net']))
        print('  meant -> network says:')
        for want, row in r['confusion'].items():
            print('    %-8s %s' % (want, '  '.join('%s %d' % (g[:4], v) for g, v in row.items() if v)))


STARTS = 6
ROUNDS = (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11)   # the rounds of lessons trained on


def starts(fit, val):
    """Train from STARTS random starts.  -> [(how much of the tuning set is read as meant, mood floor, start, tables)]"""
    out = []
    for seed in range(1, STARTS + 1):
        tables = to_tables(*train(fit, seed=seed, quiet=True))
        # the floor under which a line counts as neutral: the value that reads most of the tuning set as meant
        agree, floor = max((measure(tables, val, f / 100, 'tune')['right_net'], f / 100) for f in range(10, 50, 2))
        out.append((agree, floor, seed, tables))
    return out


# Distilling: the networks of the STARTS starts teach a new set of starts.  A student's target is the six's average
# reading of each training sentence (DISTIL of it; the rest is the two teachers').  Six readings averaged are steadier
# than any one, and two readers who disagree average into a smoother target than either; the student, the same size,
# learns that and keeps it.  Chosen on the tuning set (29 November): mix 0.7 85.65%, 0.85 85.91%, 1.0 85.97%, a second
# generation at 0.7 85.89%, no distilling 84.73%; each the mean of six starts.
DISTIL = 1.0


def soften(fit, teachers, mix=DISTIL):
    """The training sentences with the teachers' average reading as their target."""
    out = []
    for text, writer, reader in fit:
        said = [run(r[3], text) for r in teachers]
        mean = [sum(s[j] for s in said) / len(said) for j in range(J)]
        out.append((text, [a if b < 0 else mix * a + (1 - mix) * b for a, b in zip(mean, wanted(text, writer, reader))], None))
    return out


def averages(reports):
    """Mean and spread of the main figures over several trainings.  reports: what report() gave for each."""
    def stats(name, values):
        mean = sum(values) / len(values)
        return {name: round(mean, 4), name + '_sd': round((sum((v - mean) ** 2 for v in values) / len(values)) ** 0.5, 4)}
    by = [{r['name']: r for r in rep} for rep in reports]
    out = {}
    out.update(stats('negated', [r['everyday']['negated']['net'] for r in by]))
    out.update(stats('urgency_f1', [r['everyday']['urgency_f1_net'] for r in by]))
    for short, _, _ in SETS:
        if all(short in r for r in by):
            out.update(stats(short, [r[short]['right_net'] for r in by]))
    for short, _, _ in SETS:                 # the readings: how often right, on each set somebody said them of
        for name in NAMES[T:]:
            if all(short in r and name in (r[short].get('reads') or {}) for r in by):
                out.update(stats('%s_%s' % (short, name), [r[short]['reads'][name]['right'] for r in by]))
    if all('everyday' in r and 'sarcasm_f1_net' in r['everyday'] for r in by):
        out.update(stats('sarcasm_f1', [r['everyday']['sarcasm_f1_net'] for r in by]))
        for short in ('sarcastic', 'lessons_s', 'lessons_p', 'probe3_s', 'probe3_p'):
            if all(short in r for r in by):
                out.update(stats('sarc_said_' + short, [r[short]['sarcasm_said'] for r in by]))
    return out


def main():
    if 'measure' in sys.argv:
        tables = net.load(os.path.join(ROOT, 'data'))         # measure again; the weights stay as they are
        tables['info']['results'] = report(tables, tables['info']['mood_floor'])
        with open(os.path.join(NET, 'weights.json'), 'w') as fh:
            json.dump(tables, fh, separators=(',', ':'))
        show(tables['info']['results'])
        return
    global ORDER
    fit, val = split(ROUNDS)
    taught = len(fit) - len(split(())[0])
    print('%d sentences to train on (%d of them lessons), %d to tune on' % (len(fit), taught, len(val)))
    # Two trainings from different random starts differ by about a point.  So: train STARTS times and
    # keep the one that reads most of the tuning set as meant (never the held-out sentences).
    runs = starts(fit, val)
    print('%d starts, the tuning set read as meant: %s' % (len(runs), ' '.join('%.1f%%' % (100 * r[0]) for r in runs)), flush=True)
    students = starts(soften(fit, runs), val)       # then those six teach six more (see DISTIL)
    agree, floor, seed, tables = max(students, key=lambda r: r[:2])
    print('%d students of theirs, the tuning set read as meant: %s; kept student %d'
          % (len(students), ' '.join('%.1f%%' % (100 * r[0]) for r in students), seed))
    results = report(tables, floor)
    tables['info'] = {'sentences': len(fit), 'lessons': taught, 'features': len(tables['features']), 'order': len(tables['order']),
                      'mood_floor': floor, 'starts': len(runs), 'distil': DISTIL,
                      'rounds': list(ROUNDS), 'teachers': ['anthropic/claude-haiku-5.5', 'anthropic/claude-sonnet-5.5'], 'results': results}
    shipped = averages([report(t, f) for _, f, _, t in runs])     # (what the data adds is measured without distilling)
    tables['info']['distil_gain'] = {'starts': len(runs), 'with': averages([report(t, f) for _, f, _, t in students]),
                                     'without': shipped}
    if ORDER:                                # what word order adds: the same starts with and without it, averaged
        keep, ORDER = ORDER, set()
        features.cache_clear()
        without = averages([report(t, f) for _, f, _, t in starts(fit, val)])
        ORDER = keep
        features.cache_clear()
        tables['info']['order_gain'] = {'starts': len(runs), 'with': shipped, 'without': without}
    if taught:
        # what the lessons add: the same starts without them; and, with the word "rounds", without each round and those after it
        asked = [('lesson_gain', ())]
        if 'rounds' in sys.argv:
            asked += [('round%d_gain' % k, tuple(range(1, k))) for k in ROUNDS if k > 1]
        for key, rounds in asked:
            without = averages([report(t, f) for _, f, _, t in starts(*split(rounds))])
            tables['info'][key] = {'starts': len(runs), 'with': shipped, 'without': without}
    with open(os.path.join(NET, 'weights.json'), 'w') as fh:
        json.dump(tables, fh, separators=(',', ':'))
    print('%d words and marks with weights, %d corrections for word order, mood floor %.2f, scale %.1f units'
          % (len(tables['features']), len(tables['order']), floor, tables['scale']))
    show(results)
    for title, key in (('word order', 'order_gain'), ('lessons in sarcasm', 'lesson_gain'), ('the second round of lessons', 'round2_gain'),
                       ('the third round of lessons', 'round3_gain'), ('the lessons in swearing', 'round4_gain'),
                       ('the lessons in chat slang', 'round5_gain'), ('the lessons in capitals', 'round6_gain'),
                       ('the fourth round of sarcasm', 'round7_gain'), ('worry, but and emoticons', 'round8_gain'),
                       ('the lessons in worry and contrast', 'round9_gain'),
                       ('a tone named, a plain question, warmth after a question', 'round10_gain'),
                       ('praise that is meant, a feeling named in a question', 'round11_gain'),
                       ('distilling', 'distil_gain')):
        gain = tables['info'].get(key)
        if gain:
            print('\n%s, mean of %d starts (without -> with):' % (title, gain['starts']))
            for name in [k for k in gain['with'] if not k.endswith('_sd')]:
                if name in gain['without']:
                    print('  %-11s %.3f -> %.3f   (spread between starts %.3f, %.3f)'
                          % (name, gain['without'][name], gain['with'][name], gain['without'][name + '_sd'], gain['with'][name + '_sd']))
    print('\nwrote data/net/weights.json: rebuild the font to compile it in')


if __name__ == '__main__':
    main()
