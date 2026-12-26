"""A small neural network, stored in the font's own tables and run by the text engine.

It reads the tone of a line: joy, calm, anger, sadness, fear, urgency and (since 5.54) sarcasm,
each 0 to 1.

  layer one   HVAR.   Every word the font knows (and every capital, digit and mark) has a learned
              weight for each of K hidden units.  On the NSUM axis at position k, a glyph grows
              wider by its weight for unit k.  The extra width of a line is then the sum of its
              weights: a dot product, done by the engine that lays the line out.
  the wire    A page measures those K sums and writes them, unchanged, onto K hidden axes
              (NH01, NH02, ...).  A font cannot pass a width to an axis by itself; that is the one
              thing the page does.
  thresholds  fvar and avar.  Each hidden axis runs from -r to +r: the sums at which that unit is
              saturated.  An avar-2 region starts where the unit begins to respond.  So a unit is
              two ramps, one each side of zero: 0 up to a threshold, then rising to 1.
  layer two   avar version 2.  Each tone axis gets, added to it, a weighted sum of those ramps.
              That is a hidden layer with a piecewise-linear activation and a linear read-out.
  the look    gvar.  Each tone axis moves every outline into a typeface of its own (src/pens.py).
              Tones add, so mood is a smooth surface and not three steps.
  word order  GPOS and GDEF (feature ss07, for measuring only).  A word can weigh differently by
              what stands before it: after a given word ("oh great"), within three words of a
              negation ("not at all happy"), or at the start of the line.  Each such case is a
              contextual positioning rule that adds a second, learned set of K widths to the
              word, again on the NSUM axis.  Nothing is substituted: the corrections add up.

Where an engine does not apply avar 2, a script can run layer two itself from the same numbers
(dist/hunch.js does) and set the tone axes directly.  forward() below is that same arithmetic and
is what the tests compare the engines against.
"""
import json
import math
import os
import re

from fontTools.otlLib import builder as otl
from fontTools.ttLib import newTable
from fontTools.ttLib.tables import otTables as ot
from fontTools.ttLib.tables._g_v_a_r import TupleVariation
from fontTools.ttLib.tables.otBase import ValueRecord
from fontTools.varLib import builder as vb
from fontTools.varLib.varStore import OnlineVarStoreBuilder

K = 12                                   # hidden units
SUM_TOP = 16                             # NSUM runs 0..16: whole positions are exact axis coordinates
HIDDEN = ['NH%02d' % (k + 1) for k in range(K)]
TONES = [('NJOY', 'joy'), ('NCLM', 'calm'), ('NANG', 'anger'), ('NSAD', 'sad'), ('NFEA', 'fear'), ('NURG', 'urgent'),
         ('NSAR', 'sarcasm')]
# Readings: outputs of the network that no letter is drawn by.  Each has an axis and a probe like a tone, and no face:
# a page may show what the font read (worry: unease about what may come; contrast: two opposed feelings in one line).
READS = [('NWOR', 'worry'), ('NCON', 'contrast')]
OUTS = TONES + READS                     # every output of the network, in the order of its rows
PROBES = {0xE000: 'net.on'}              # private-use characters that let a page read the network's outputs
PROBES.update({0xE001 + j: 'net.t%d' % (j + 1) for j in range(len(OUTS))})
PROBE_WIDTH = 1000                       # a tone of 1 makes its probe glyph this wide
ONE = 16384                              # 1.0 as a 2.14 number, the unit of avar deltas
QUIET = 0.125                            # below this a tone leaves the letters alone; from here it ramps to full
# How far a tone at full strength moves a letter on each clock, in font units (the numbers in tone_tuples
# below).  Order: joy, calm, anger, sadness, fear, urgency, sarcasm.  A page reads this to leave a line out
# of a clock that would move its letters by less than can be seen.
SWAY = {'c': [140, 30, 0, 40, 0, 34, 0], 's': [70, 0, 0, 0, 0, 0, 0], 'j': [0, 0, 30, 0, 24, 0, 0]}

# ---- word order ----
# the glyph a whole word becomes, after its first letter; or the mark of a misspelling (or of a slip), which reads
# as its fix ("dont" as "don't"), so that word order sees it as that word: a negation, a word after a word
NODE = re.compile(r'^[um]\d+$')
NEGATORS = ["not", "never", "no", "don't", "can't", "won't", "isn't", "wasn't", "doesn't", "didn't", "couldn't",
            "wouldn't", "shouldn't", "cannot", "aren't", "weren't", "haven't", "hasn't", "hadn't", "ain't",
            "nothing", "nobody", "without", "hardly", "barely", "neither", "nor"]
ONE_LETTER = {'I.init': 'i', 'i.init': 'i', 'a.init': 'a', 'A.init': 'a'}       # words that are only a first letter
SCOPE = 3                                # a negation reaches the next three words, and stops at any punctuation
# a word that turns a line round: what follows it usually carries the feeling ("great view but the food was awful"),
# so a word within the next four after one has a learned correction of its own (>word), as a negated word has (~word)
BUTS = ['but', 'though', 'although']
SCOPE_BUT = 4

# what each tone does to an outline at full strength: stroke weight (share of the stem), lean, and rise (how
# far the letter grows upward from the baseline, as a share of its height).  These are stand-ins, worked out
# in code.  A type designer's drawing of a letter in a tone takes the place of the formula for that letter
# (design/masters/<tone>.ufo; see masters() in src/build.py and design/BRIEF.md).  Sarcasm's stand-in rises,
# like a raised eyebrow: a lean would cancel against anger's, which sarcasm usually comes with.
# Since 5.58 the typed letters take their tone faces from src/pens.py (a pen and proportions for each tone);
# SHAPE is left for the outlines the pens do not draw (the twins the word lists' moods use).
SHAPE = {'joy': (0.10, 0.07, 0), 'calm': (-0.27, 0.0, 0), 'anger': (0.40, 0.19, 0), 'sad': (-0.30, -0.12, 0),
         'fear': (-0.14, 0.0, 0), 'urgent': (0.0, 0.20, 0), 'sarcasm': (0.04, 0.0, 0.12)}


def load(data_dir):
    """The trained weights, or None if the network has not been trained yet."""
    try:
        return json.load(open(os.path.join(data_dir, 'net', 'weights.json')))
    except OSError:
        return None


def axes(net):
    """fvar entries for the network.  A hidden axis runs between the two sums that saturate it."""
    out = [('NSUM', 0, 0, SUM_TOP, 'Network: read a hidden sum'), ('NNON', 0, 0, 1, 'Network is on')]
    for k, tag in enumerate(HIDDEN):
        up = net['up'][k][1] if net else 1000
        down = net['down'][k][1] if net else 1000
        out.append((tag, -down, 0, up, 'Network, hidden unit %d' % (k + 1)))
    out += [(tag, 0, 0, 1, 'Tone: %s' % name) for tag, name in TONES]
    out += [(tag, 0, 0, 1, 'Reading: %s' % name) for tag, name in READS]
    out.append(('AVOU', 0, 0, 1, 'Set by avar 2 when the network is on'))
    return out


def ramps(net, sums):
    """The 2K hidden activations for K measured sums: the up ramp and the down ramp of each unit."""
    up, down = [], []
    for k in range(K):
        (a, r), (b, q) = net['up'][k], net['down'][k]
        z = max(-q, min(r, sums[k]))                      # the axis clamps at its ends
        up.append(max(0.0, (z - a) / (r - a)) if z > 0 else 0.0)
        down.append(max(0.0, (-z - b) / (q - b)) if z < 0 else 0.0)
    return up, down


def forward(net, sums):
    """Tones (and readings) for K sums, by the arithmetic the font tables encode (weights rounded to 2.14)."""
    up, down = ramps(net, sums)
    out = []
    for j in range(len(net['vp'])):                       # (seven rows in weights trained before the readings)
        t = round(net['c'][j] * ONE) + sum(round(net['vp'][j][k] * ONE) * up[k] + round(net['vn'][j][k] * ONE) * down[k]
                                           for k in range(K))
        out.append(max(0.0, min(1.0, t / ONE)))
    return out


def sums(net, keys):
    """Layer one in plain arithmetic: add the weights of a line's features (words, marks, order keys)."""
    out = [0] * K
    order = net.get('order') or {}
    for key in keys:
        row = net['features'].get(key) or order.get(key)
        if row:
            out = [a + b for a, b in zip(out, row)]
    return out


def contexts(names, key_of):
    """Every order key a line could carry, read off its glyph names (shaped with replies on, feeling off).
    A line there is: first letter (an .init glyph), then one glyph for the rest of the word, then a space.

        ^word     the word opens the line
        a word    the word follows the word a: after a space, or after a comma and a space
        ~word     a negation stands within SCOPE words before it, with nothing but spaces between
        >word     a turning word (BUTS) stands within SCOPE_BUT words before it, in the same way

    This is the plain-code twin of positioning() below.  The two must agree; tools/prove.py checks."""
    n, out = len(names), []
    node = [key_of.get(x) if NODE.match(x) else None for x in names]
    whole = [x[0] == 'u' for x in names]                 # (a mark is no word in a negation's gap: see positioning())
    init = [x.endswith('.init') for x in names]
    for p in range(1, n):
        w = node[p]
        if w is None or not init[p - 1]:
            continue
        s = p - 1                                         # the word's first letter
        if s == 0:
            out.append('^' + w)
        if s < 2 or names[s - 1] != 'space':
            continue
        e = s - 3 if names[s - 2] == 'comma' else s - 2   # the last glyph of the word before
        if e >= 0:
            a = node[e] if node[e] is not None else ONE_LETTER.get(names[e])
            if a:
                out.append(a + ' ' + w)
        for mark, triggers, depth in (('~', NEGATORS, SCOPE), ('>', BUTS, SCOPE_BUT)):
            e = s - 2
            for _ in range(depth):
                if e < 0:
                    break
                if node[e] in triggers:
                    out.append(mark + w)
                    break
                if node[e] is not None and whole[e] and e >= 1 and init[e - 1]:
                    start = e - 1                         # a whole word between
                elif init[e]:
                    start = e                             # a one-letter word between
                else:
                    break
                if start < 1 or names[start - 1] != 'space':
                    break
                e = start - 2
    return out


def feature(font, tag, lookups):
    """A positioning feature that calls these lookups, for every script and language.
    Tags must be added in alphabetical order (after kern: ss07, ss08, ss09, ss10)."""
    gpos = font['GPOS'].table
    record = ot.FeatureRecord()
    record.FeatureTag = tag
    record.Feature = ot.Feature()
    record.Feature.FeatureParams = None
    record.Feature.LookupListIndex, record.Feature.LookupCount = list(lookups), len(lookups)
    assert all(r.FeatureTag < tag for r in gpos.FeatureList.FeatureRecord), 'feature records must stay sorted'
    gpos.FeatureList.FeatureRecord.append(record)
    gpos.FeatureList.FeatureCount = len(gpos.FeatureList.FeatureRecord)
    index = len(gpos.FeatureList.FeatureRecord) - 1
    for script in gpos.ScriptList.ScriptRecord:
        for lang in [script.Script.DefaultLangSys] + [r.LangSys for r in script.Script.LangSysRecord]:
            if lang is not None:
                lang.FeatureIndex.append(index)
                lang.FeatureCount = len(lang.FeatureIndex)


MOVES = 100                               # under feature ss08, a glyph that moves with the clock is this much wider
# Two more probes say how it moves, so that a page can give the line only the clocks it needs and
# steps only as fine as it needs.  Both add width in whole multiples of `unit`:
#   ss09  which clocks: `c` for the slow clock TIMC, `s` for TIMS, `j` for the fast clock JITR.
#         The extra width of a line, in units, is then three counts in one number, as long as each
#         stays under `most`: glyphs on TIMC, 64 times the glyphs on TIMS, 3072 times those on JITR.
#   ss10  how fast: the fastest any point of the glyph goes, in font units per turn of the clock
#         (pi times how far TIMC takes it, or two pi times how far TIMS does).  Nothing up to
#         speeds[0], `mid` up to speeds[1], `fast` beyond; speeds[2] is the fastest in the font.
PROBE = {'unit': 10, 'c': 1, 's': 64, 'j': 3072, 'mid': 1, 'fast': 64, 'most': 48, 'speeds': [120, 240, 510]}


def motion_probe(font, variations, glyf):
    """Features ss08, ss09 and ss10: what moves with the clock whatever the tone, on which clock,
    and how fast.

    A browser makes a separate instance of the font for every line whose axes differ, on every
    step of the clock.  That is the cost of motion.  A page that can ask "does anything in this
    line move, on which clock, how fast?" can leave every other line out of the clock, and this one
    out of the clocks it does not use, at no change to how it looks.  The tone axes move a letter
    only while a tone is up, so those are not counted here: a page knows the tones.
    -> {'moving': how many glyphs move, 'top': the fastest of them, in units per turn}."""
    clocks, tones = {'TIMC': 'c', 'TIMS': 's', 'JITR': 'j'}, {tag for tag, _ in TONES}
    far = {}                                   # glyph -> how far each clock takes its furthest point, in units
    for name, tuples in variations.items():
        for t in tuples:
            axes = set(t.axes)
            if not axes & set(clocks) or axes & tones:
                continue
            d = max((math.hypot(c[0], c[1]) for c in t.coordinates if c is not None), default=0)
            row = far.setdefault(name, {})
            for tag in axes & set(clocks):
                row[clocks[tag]] = max(row.get(clocks[tag], 0), d)
    grew = True
    while grew:                                # a glyph built from a moving glyph moves too, and as far
        grew = False
        for name in font.getGlyphOrder():
            g = glyf[name]
            if not g.isComposite():
                continue
            for c in g.components:
                for k, d in far.get(c.glyphName, {}).items():
                    if d > far.get(name, {}).get(k, -1):
                        far.setdefault(name, {})[k] = d
                        grew = True
    moving = set(far)
    glyph_map = font.getReverseGlyphMap()
    gpos = font['GPOS'].table

    def probe(tag, widths):                    # one lookup under one feature: these glyphs, this much wider
        records = {}
        for g, w in widths.items():
            if g in glyph_map and w:
                records[g] = ValueRecord()
                records[g].XAdvance = w
        assert records and max(r.XAdvance for r in records.values()) < 32768, tag
        gpos.LookupList.Lookup.append(otl.buildLookup(otl.buildSinglePos(records, glyph_map)))
        gpos.LookupList.LookupCount = len(gpos.LookupList.Lookup)
        feature(font, tag, [len(gpos.LookupList.Lookup) - 1])

    def speed(row):
        return max(math.pi * row.get('c', 0), 2 * math.pi * row.get('s', 0))

    u, slow, mid = PROBE['unit'], PROBE['speeds'][0], PROBE['speeds'][1]
    top = max(speed(row) for row in far.values())
    assert top <= PROBE['speeds'][2], top
    probe('ss08', {g: MOVES for g in moving})
    probe('ss09', {g: u * sum(PROBE[k] for k in row) for g, row in far.items()})
    probe('ss10', {g: u * (0 if speed(row) <= slow else PROBE['mid'] if speed(row) <= mid else PROBE['fast'])
                   for g, row in far.items()})
    return {'moving': len(moving), 'top': top,
            'kinds': {k: sum(1 for row in far.values() if ''.join(sorted(row)) == k) for k in ('c', 'cs', 's', 'j')},
            'speeds': [sum(1 for row in far.values() if speed(row) <= slow),
                       sum(1 for row in far.values() if slow < speed(row) <= mid),
                       sum(1 for row in far.values() if speed(row) > mid)]}


def positioning(font, net, key_of, tags):
    """Word order, into GPOS (feature ss07) and GDEF.  -> how many corrections were stored.

    Each order key with a learned row becomes one value record: no fixed advance, and a variation
    index into GDEF's store, where the row sits as K deltas on the NSUM axis (the same tents as the
    word weights in HVAR).  Contextual rules decide which word gets which record."""
    rows = {k: r for k, r in ((net or {}).get('order') or {}).items() if any(r)}
    if not rows:
        return 0
    glyph_map = font.getReverseGlyphMap()
    word_nodes = {}                                       # a word with an apostrophe has two glyphs: straight and curly
    for g, key in key_of.items():
        if NODE.match(g):
            word_nodes.setdefault(key, []).append(g)
    inits = sorted(g for g in glyph_map if g.endswith('.init'))
    # the words that may stand in a negation's gap: whole words only, not the marks of misspellings.  The marks sit
    # between their coloured twins in the glyph order, so a coverage of them is hundreds of ranges, and the lookup
    # outgrew its offsets.  (contexts() above leaves them out of the gap too.)
    nodes = sorted(g for group in word_nodes.values() for g in group if g[0] == 'u')
    store = OnlineVarStoreBuilder(tags)
    store.setSupports([tent('NSUM', k + 1, SUM_TOP) for k in range(K)])

    def value(row):
        record = ValueRecord()
        record.XAdvance = 0
        record.XAdvDevice = vb.buildVarDevTable(store.storeDeltas(row))
        return record

    def rule(backtrack, inputs, target):                  # backtrack: nearest glyph first.  target None: do nothing
        st = ot.ChainContextPos()
        st.Format = 3
        st.BacktrackCoverage = [otl.buildCoverage(set(g), glyph_map) for g in backtrack]
        st.BacktrackGlyphCount = len(backtrack)
        st.InputCoverage = [otl.buildCoverage(set(inputs), glyph_map)]
        st.InputGlyphCount = 1
        st.LookAheadCoverage, st.LookAheadGlyphCount = [], 0
        st.PosLookupRecord = []
        if target is not None:
            record = ot.PosLookupRecord()
            record.SequenceIndex, record.LookupListIndex = 0, target
            st.PosLookupRecord = [record]
        st.PosCount = len(st.PosLookupRecord)
        return st

    gpos = font['GPOS'].table
    lookups, called = gpos.LookupList.Lookup, []

    def values(records):                                  # one subtable for a whole set of corrections
        # (otl.buildSinglePos makes a subtable for every group of glyphs that share a record, such as a word's two
        # spellings: thousands in all, and with the marks of misspellings added the lookup list outgrew its offsets)
        return [otl.buildSinglePosSubtable(records, glyph_map)]

    def add(subtables):
        lookups.append(otl.buildLookup(subtables))
        return len(lookups) - 1

    first = {g: value(r) for k, r in rows.items() if k[0] == '^' for g in word_nodes.get(k[1:], ())}
    if first:
        target = add(values(first))
        # a word opens the line when nothing at all stands before its first letter
        called.append(add([rule([inits, list(glyph_map)], list(first), None), rule([inits], list(first), target)]))
    between = [[nodes, inits], [inits]]                   # a word in a gap: a whole one, or a single letter
    for mark, words, depth in (('~', NEGATORS, SCOPE), ('>', BUTS, SCOPE_BUT)):
        scoped = {g: value(r) for k, r in rows.items() if k[0] == mark for g in word_nodes.get(k[1:], ())}
        triggers = [g for w in words for g in word_nodes.get(w, ())]
        if not (scoped and triggers):
            continue
        target = add(values(scoped))
        gaps, layer = [[]], [[]]                          # nothing between; one word; two; ... (depth - 1 words)
        for _ in range(depth - 1):
            layer = [g + ([['space']] if g else []) + u for g in layer for u in between]
            gaps += layer
        called.append(add([rule([inits, ['space']] + (gap + [['space']] if gap else []) + [triggers], list(scoped), target)
                           for gap in gaps]))
    after = {}
    for k, r in rows.items():
        if k[0] not in '^~>' and ' ' in k:
            a, b = k.split(' ')
            for g in word_nodes.get(b, ()):
                after.setdefault(a, {})[g] = value(r)
    rules = []
    for a in sorted(after):
        before = [g for g, w in ONE_LETTER.items() if w == a and g in glyph_map] or word_nodes.get(a, [])
        if not before:
            continue
        target = add(values(after[a]))
        rules.append(rule([inits, ['space'], before], list(after[a]), target))
        rules.append(rule([inits, ['space'], ['comma'], before], list(after[a]), target))
    for i in range(0, len(rules), 200):                   # in several lookups, so that none outgrows its offsets
        called.append(add(rules[i:i + 200]))
    gpos.LookupList.LookupCount = len(lookups)

    feature(font, 'ss07', called)

    if 'GDEF' not in font:
        font['GDEF'] = newTable('GDEF')
        font['GDEF'].table = ot.GDEF()
        for name in ('GlyphClassDef', 'AttachList', 'LigCaretList', 'MarkAttachClassDef', 'MarkGlyphSetsDef'):
            setattr(font['GDEF'].table, name, None)
    font['GDEF'].table.Version = 0x00010003
    font['GDEF'].table.VarStore = store.finish()
    return len(rows)


def tent(axis, value, top):
    lo, hi = max(value - 1, 0) / top, min(value + 1, top) / top
    return {axis: (lo, value / top, hi)}


def widths(net, key_of, supports, blocks, width_of):
    """Layer one, into HVAR.  key_of: glyph name -> feature key.  Appends regions and blocks."""
    first = len(supports)
    supports += [tent('NSUM', k + 1, SUM_TOP) for k in range(K)]
    rows, index = [[0] * K], {(0,) * K: 0}
    placed = 0
    for glyph, key in key_of.items():
        row = tuple(net['features'].get(key, ())) if net else ()
        if not row or not any(row):
            continue
        if row not in index:
            index[row] = len(rows)
            rows.append(list(row))
        if width_of.get(glyph):
            raise SystemExit('%s already varies in width; it cannot carry a network weight too' % glyph)
        width_of[glyph] = (len(blocks) << 16) | index[row]
        placed += 1
    blocks.append(vb.buildVarData(list(range(first, first + K)), rows, optimize=False))
    # the probe glyphs: each tone axis, and the avar-2 flag, widens one private-use glyph
    first = len(supports)
    tags = [tag for tag, _ in OUTS] + ['AVOU']
    supports += [{tag: (0, 1, 1)} for tag in tags]
    blocks.append(vb.buildVarData(list(range(first, first + len(tags))),
                                  [[PROBE_WIDTH if i == j else 0 for i in range(len(tags))] for j in range(len(tags))],
                                  optimize=False))
    for j in range(len(OUTS)):
        width_of['net.t%d' % (j + 1)] = ((len(blocks) - 1) << 16) | j
    width_of['net.on'] = ((len(blocks) - 1) << 16) | len(OUTS)
    return placed, len(rows)


def avar2(net, tags):
    """Layer two, as an avar table of version 2.  Without weights it only raises the AVOU flag."""
    avar = newTable('avar')
    avar.segments = {t: {-1.0: -1.0, 0.0: 0.0, 1.0: 1.0} for t in tags}
    avar.majorVersion, avar.minorVersion = 2, 0
    avar.table = ot.avar()
    regions, cols = [], []
    for k, tag in enumerate(HIDDEN):
        (a, r), (b, q) = (net['up'][k], net['down'][k]) if net else ((0, 1000), (0, 1000))
        regions += [{tag: (a / r, 1, 1)}, {tag: (-1, -1, -b / q)}]
        cols += [('vp', k), ('vn', k)]
    regions.append({'NNON': (0, 1, 1)})
    rows = []
    for j in range(len(OUTS)):
        taught = net and j < len(net['vp'])                    # (weights trained before the readings have seven rows)
        row = [round(net[part][j][k] * ONE) for part, k in cols] if taught else [0] * len(cols)
        rows.append(row + [round(net['c'][j] * ONE) if taught else 0])
    rows.append([0] * len(cols) + [ONE])                       # AVOU = NNON: "avar 2 is being applied"
    avar.table.VarStore = vb.buildVarStore(vb.buildVarRegionList(regions, tags),
                                           [vb.buildVarData(list(range(len(regions))), rows, optimize=False)])
    row_of = {tag: j for j, (tag, _) in enumerate(OUTS)}
    row_of['AVOU'] = len(OUTS)
    avar.table.VarIdxMap = vb.buildDeltaSetIndexMap([row_of.get(t, 0xFFFFFFFF) for t in tags])
    return avar


def normals(glyph):
    """Outward unit normal at every point of a simple glyph."""
    pts, out, start, area = list(glyph.coordinates), [], 0, 0
    ends = list(glyph.endPtsOfContours)
    for end in ends:
        ring = pts[start:end + 1]
        area += sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(ring, ring[1:] + ring[:1]))
        start = end + 1
    side, start = (1 if area > 0 else -1), 0
    for end in ends:
        ring = pts[start:end + 1]
        for j in range(len(ring)):
            (x0, y0), (x1, y1) = ring[j - 1], ring[(j + 1) % len(ring)]
            length = math.hypot(x1 - x0, y1 - y0) or 1
            out.append((side * (y1 - y0) / length, -side * (x1 - x0) / length))
        start = end + 1
    return out


def shift(region, dx, dy, glyph):
    """Move a whole glyph: the delta is stored on one point of each contour, and the rest follow."""
    coords = [None] * (len(glyph.coordinates) + 4)
    start = 0
    for end in glyph.endPtsOfContours:
        coords[start] = (round(dx), round(dy))
        start = end + 1
    return TupleVariation(region, coords)


def tone_tuples(glyph, place, stem, clocks, drawn=None):
    """What the tone axes do to one outline.  place: the letter's place in the alphabet, which
    sets where it rides on the wave, or None for a mark, which moves with the letter that wears it.
    clocks: the regions of the motion axes (see build.py).
    drawn: {tone: [(x, y), ...]} a designer's drawing of this letter at that tone's extreme, point
    for point like the default outline: the difference is the tone's delta, in place of SHAPE's."""
    if not len(glyph.coordinates):
        return []
    pts, nrm, out = list(glyph.coordinates), normals(glyph), []
    for tag, tone in TONES:
        if drawn and drawn.get(tone):
            deltas = [(round(x1 - x0), round(y1 - y0)) for (x0, y0), (x1, y1) in zip(pts, drawn[tone])]
        else:
            weight, lean, rise = SHAPE[tone]
            grow = weight * stem / 2
            deltas = [(round(nx * grow + lean * (y - 250)), round(ny * grow + rise * max(0, y))) for (x, y), (nx, ny) in zip(pts, nrm)]
        if any(d != (0, 0) for d in deltas):
            out.append(TupleVariation({tag: (QUIET, 1, 1)}, deltas + [(0, 0)] * 4))
    if place is None:
        return out
    return out + [shift(region, dx, dy, glyph) for region, dx, dy in stirring(place, clocks)]


def stirring(place, clocks):
    """How each tone moves a letter that stands `place` letters into the alphabet: [(region, dx, dy)]."""
    C_UP, S_UP, S_DN, J_UP, J_DN = clocks

    def both(tag, clock):                                   # a tone times a clock: a region over two axes
        region = {tag: (QUIET, 1, 1)}
        region.update(clock)
        return region
    phase, amp = place * math.pi / 2, 70
    c, s = amp * math.cos(phase), amp * math.sin(phase)
    flip = 1 if place % 2 == 0 else -1
    return [({'NJOY': (QUIET, 1, 1)}, 0, 0.35 * c),                              # joy: letters sit on a wave, and ride it
            (both('NJOY', C_UP), 0, -2 * c), (both('NJOY', S_UP), 0, s), (both('NJOY', S_DN), 0, -s),
            (both('NCLM', C_UP), 0, -30),                                    # calm breathes
            (both('NANG', J_UP), 30, 0), (both('NANG', J_DN), -30, 0),       # anger shakes
            (both('NSAD', C_UP), 0, -40),                                    # sadness sinks and comes back
            (both('NFEA', J_UP), 12 * flip, 20 * flip),                      # fear: neighbours twitch apart
            (both('NFEA', J_DN), -12 * flip, -20 * flip),
            (both('NURG', C_UP), 34, 0)]                                     # urgency lunges forward


def worn_tuples(place, takes, clocks):
    """What the tones do to a letter put together from a letter and a mark.  Both bring their own shapes, and the
    letter its motion; here the mark goes where the letter goes.
    takes: {tone: ((dx, dy) for the letter, (dx, dy) for the mark)}, how far each is moved from its place."""
    out = []
    for tag, tone in TONES:
        deltas = [(round(x), round(y)) for x, y in takes[tone]]
        if any(d != (0, 0) for d in deltas):
            out.append(TupleVariation({tag: (QUIET, 1, 1)}, deltas + [(0, 0)] * 4))
    for region, dx, dy in stirring(place, clocks):
        if round(dx) or round(dy):
            out.append(TupleVariation(region, [(0, 0), (round(dx), round(dy))] + [(0, 0)] * 4))
    return out
