"""Build Hunch-Regular: outlines + everything the font knows, compiled to OpenType.

    python src/build.py            -> dist/Hunch-Regular.ttf, dist/Hunch-Regular.woff2

How it lives in the font (all in GSUB, no code runs at type time):

  MARK   word-initial letters become ".init" twins, so later rules can tell
         where a word starts.
  P1/Ln  the letters of the word being typed collapse, one level per lookup,
         into a single "node" glyph: a state in a prefix tree of the
         vocabulary.  The node still draws the letters it swallowed.
  TYPO   a node that spells a known misspelling, at the end of its word,
         becomes a twin with a wavy underline.
  QA     the mark that ends a question it knows ("?" after those word nodes)
         becomes a state glyph.
  SUMS   the "=" that ends a small sum (digits, operator, digits) becomes a state.
  TRI/BI at the very end of the text, the last glyph becomes a state if the two
         or three word-nodes that end there are an n-gram it knows.
  PRED   whatever state glyph ends the text is replaced by itself plus
         zero-width hairline glyphs that draw the stored reply.
  UNPACK a state has spoken: it turns back into the glyph it stood for.

A state stands in for one glyph only.  The words before it are read as context
and left alone, so every word stays a cluster of its own and a line can be
broken at any of its spaces.
"""
import itertools
import json
import math
import os
import sys
import time
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from fontTools.colorLib.builder import buildCOLR, buildCPAL
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables import ttProgram
from fontTools.ttLib.tables._g_v_a_r import TupleVariation
from fontTools.varLib import builder as vb
from fontTools.ttLib.tables import otTables as ot
from fontTools.ttLib.tables.O_S_2f_2 import Panose

from answers import all_answers, all_sums
MASTERS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'design', 'masters')


def masters(glyf, names):
    """A type designer's drawings of letters in a tone: design/masters/<tone>.ufo, one file per tone
    (joy, calm, anger, sad, fear, urgent, sarcasm), each holding any of the letters drawn at that
    tone's extreme.  A drawing is taken only if it has the same contours and points, in the same
    order, as the default letter (design/masters/default.ufo, written by tools/masters.py): that is
    what lets the font blend between the two.  -> ({glyph: {tone: points}}, {tone: (taken, refused)})"""
    from fontTools.ufoLib import UFOReader
    from fontTools.pens.recordingPen import RecordingPointPen
    drawn, report = {}, {}
    for _, tone in net.TONES:
        path = os.path.join(MASTERS, tone + '.ufo')
        if not os.path.isdir(path):
            continue
        glyphs = UFOReader(path).getGlyphSet()
        taken, refused = 0, []
        for name in names:
            if name not in glyphs or glyf[name].isComposite() or not glyf[name].numberOfContours:
                continue
            pen = RecordingPointPen()
            glyphs.readGlyph(name, None, pen)
            contours = []
            for op, args, _ in pen.value:
                if op == 'beginPath':
                    contours.append([])
                elif op == 'addPoint':
                    contours[-1].append(args[0])
            ends = list(glyf[name].endPtsOfContours)
            sizes = [e - s + 1 for s, e in zip([0] + [e + 1 for e in ends[:-1]], ends)]
            if [len(c) for c in contours] != sizes:
                refused.append(name)
                continue
            drawn.setdefault(name, {})[tone] = [p for c in contours for p in c]
            taken += 1
        report[tone] = (taken, refused)
    return drawn, report
from draw import W, UPM, S, CONTRAST, P, st, blob, ring, Fill
from glyphs import GLYPHS, XH, CAP, squiggle
from glyphs_ext import PARTS, MARK_GLYPHS, LIGHT   # (and adds accented letters and symbols to GLYPHS)
from model import Model, MAXG, VALID
import net
from outlines import tt_glyph, notdef_glyph, shear, rotate

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
LOWER = 'abcdefghijklmnopqrstuvwxyz'
UPPER = LOWER.upper()
DIGITS = ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine']
CH = {c: c for c in LOWER + UPPER}
CH["'"] = 'quotesingle'
CH['’'] = 'quoteright'
VERSION = '5.73'

# characters the hairline voice can draw, and the glyph each is traced from
GH = {c: c for c in LOWER}
GH.update({str(i): DIGITS[i] for i in range(10)})
GH.update({"'": 'quotesingle', '.': 'period', ',': 'comma', '!': 'exclam', '?': 'question',
           '-': 'hyphen', ':': 'colon', '=': 'equal', '→': 'arrowright',
           'I': 'I'})                  # the one capital it can say: the fix for a lone "i"
MAXA = 44                      # longest reply, in characters

# moods, as corners of a valence/arousal square plus fear; each letter is redrawn
# at 1/3, 2/3 and 3/3 of the way from neutral to the mood
STYLES = ['joy', 'calm', 'anger', 'sad', 'fear']
CYCLE = {'joy': 'abcd', 'fear': 'ab'}   # these step through phases letter by letter (wave, tremble)
PARITY = set(CYCLE)
FLIP = {'joy': 'sad', 'sad': 'joy', 'calm': 'fear', 'fear': 'calm', 'anger': 'calm'}   # "not happy"
NEGATORS = ['not', 'never', 'no', "don't", "doesn't", "didn't", "isn't", "wasn't", "aren't", "can't",
            "won't", 'without']
# a word right before a mood word can turn it down ("a bit sad") or up ("so sad")
# a sentence that ends on a mood word gets a short reply in kind
EMPATHY = {'joy': ' glad to hear it.', 'calm': ' mm. nice.', 'anger': " breathe. i'm listening.",
           'sad': " i'm sorry. i'm here.", 'fear': " it's ok. i'm right here."}
# words that hurry.  They lean forward and lunge, and a page can lean the whole line after them
URGENT = ['urgent', 'urgently', 'asap', 'immediately', 'hurry', 'hurrying', 'deadline', 'emergency', 'rush',
          'rushing', 'overdue', 'critical', 'pronto']
# a typed face at the very end of the text gets a word back
FACE_SAYS = {'smile': ' nice.', 'wink': ' i saw that.', 'heart': ' likewise.', 'frown': ' oh no.',
             'angry': ' breathe.', 'cry': " i'm here.", 'broken': " i'm sorry."}
SOFTEN = ['bit', 'slightly', 'somewhat', 'little', 'kinda', 'mildly', 'tad']
STRONG = ['very', 'so', 'really', 'extremely', 'totally', 'absolutely', 'incredibly', 'super', 'utterly',
          'completely', 'deeply', 'truly', 'insanely']
RISE = [140, 92, 61, 40, 26, 17, 11, 7]     # lift of the n-th letter back from a question mark
# switches for an outside judge (a script, a fast model): set the mood of a whole run.
# ss11-ss15 at two thirds strength, ss16-ss20 at one third.
# colour (feature ss02): a mood word is its own ink mixed with the mood's hue, more at full strength
TINT = {'joy': (0.96, 0.64, 0.00), 'calm': (0.12, 0.64, 0.48), 'anger': (0.90, 0.20, 0.23),
        'sad': (0.23, 0.44, 0.88), 'fear': (0.55, 0.31, 0.88)}
TINT_ALPHA = (0.28, 0.48, 0.68)
WAVE_RED = (0.90, 0.20, 0.23)
AMBIENT = [('ss%d' % (11 + i + 5 * j), style, 2 - j) for j in (0, 1) for i, style in enumerate(STYLES)]


# ---- motion ---------------------------------------------------------------
# A font has no clock.  A variable font has axes, and whoever shows the text can
# move along them.  All motion below is stored as deltas on hidden axes; a page
# animates the axes and the letters move.  At the default position nothing moves
# and the font is exactly its still self.
#   TIMC, TIMS  a slow clock as two numbers in quadrature: (1 - cos wt) / 2 and sin wt.
#               Any glyph can then follow amp * cos(wt - phase) with three deltas.
#   JITR        a fast clock, -1..1, for shaking and trembling.
#   KICK        1 at a keystroke, falling back to 0: the reply slides in.
#   slnt        lean of the whole face, 0 to -14 degrees: tied to typing speed.
C_UP, S_UP, S_DN = {'TIMC': (0, 1, 1)}, {'TIMS': (0, 1, 1)}, {'TIMS': (-1, -1, 0)}
J_UP, J_DN = {'JITR': (0, 1, 1)}, {'JITR': (-1, -1, 0)}
K_UP, SLANT = {'KICK': (0, 1, 1)}, {'slnt': (-1, -1, 0)}
#   CLOK        0 = nobody is telling the font the time, 1 = somebody is.
#   HRTN HRON MNTN MNON   the four digits of the time.   WDAY  the day of the week, 0 = monday.
#               With these a page can answer "what time is it?" through the font.
AXES = [('TIMC', 0, 0, 1, 'Clock, cosine'), ('TIMS', -1, 0, 1, 'Clock, sine'), ('JITR', -1, 0, 1, 'Jitter'),
        ('KICK', 0, 0, 1, 'Keystroke'), ('slnt', -14, 0, 0, 'Slant'),
        ('CLOK', 0, 0, 1, 'Time is known'), ('HRTN', 0, 0, 2, 'Hour, tens'), ('HRON', 0, 0, 9, 'Hour, ones'),
        ('MNTN', 0, 0, 5, 'Minute, tens'), ('MNON', 0, 0, 9, 'Minute, ones'), ('WDAY', 0, 0, 6, 'Weekday'),
        ('PROB', 0, 0, 64, 'Probe: read the reply back'), ('INKS', 0, 0, 1, 'Ink: the hairline thickens'),
        ('MNTH', 0, 0, 11, 'Month'), ('DAYT', 0, 0, 3, 'Day of the month, tens'), ('DAYO', 0, 0, 9, 'Day of the month, ones'),
        ('YRTN', 0, 0, 9, 'Year, tens'), ('YRON', 0, 0, 9, 'Year, ones')]
#   MNTH DAYT DAYO   the month (0 = january) and the two digits of the day: "what is the date?"
#   INKS        0 = the reply is hairline, 1 = it is as heavy as typed text.  A page runs this up in the
#               moment a reply is taken, so the hairline turns to ink before it becomes real letters.
INK_UP = {'INKS': (0, 1, 1)}
#   PROB        a page cannot see which glyphs a font chose, but it can measure a line.  At PROB = k + 1
#               the hairline glyph in reply position k, and only that one, gains a width that spells its
#               letter: PROBE_STEP units times the letter's place in the hairline alphabet.  Measure the
#               line once per position and the reply comes back as text: to accept it with a key, or to
#               hand it to a screen reader.  At 0, the default, every reply glyph has no width at all.
PROBE_STEP = 10
PROBE_TOP = 64                 # a power of two, so every whole position is an exact axis coordinate
#               Seven more positions report feeling instead of a reply.  There, a letter drawn in a mood
#               gains PROBE_STEP units times its strength (1 to 3; 1 to 4 for loud and trailing).  The
#               extra width of a line is then the sum over its letters: how much of it is in that mood.
FEEL_AT = {'joy': 51, 'calm': 52, 'anger': 53, 'sad': 54, 'fear': 55, 'loud': 56, 'trail': 57, 'urgent': 58}
FEEL_SETS = {'loud': ['w1', 'w2', 'w3', 'w4'], 'trail': ['t1', 't2', 't3', 't4'], 'urgent': ['rush']}
#               Position 60 says which told reply is drawn (1 the clock, 2 the weekday, 3 the date,
#               4 the month).  The page told the font the time, so it can write that reply out itself.
TOLD_AT = 60
TOLD_BY = ['lv.h2', 'lv.day0', 'lv.d2', 'lv.mth0', 'lv.y4']     # one glyph that only that reply contains (5: the year)
TOLD = {'CLOK': (0, 1, 1)}
NO_TIME = " i can't tell. i'm a font."          # what it says when nobody tells it
SEGMENTS = {'a': (150, 665, 450, 695), 'b': (435, 350, 465, 680), 'c': (435, 20, 465, 350), 'd': (150, 5, 450, 35),
            'e': (135, 20, 165, 350), 'f': (135, 350, 165, 680), 'g': (150, 335, 450, 365)}
DIGIT_SEGS = ['abcdef', 'bc', 'abged', 'abgcd', 'fgbc', 'afgcd', 'afgedc', 'abc', 'abcdefg', 'abcdfg']
DAYS = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday']
MONTHS = ['january', 'february', 'march', 'april', 'may', 'june', 'july', 'august', 'september', 'october',
          'november', 'december']


def tent(axis, value, top):
    """Region that is 1 at an integer value of an axis running 0..top and 0 at its neighbours."""
    lo, hi = max(value - 1, 0) / top, min(value + 1, top) / top
    return {axis: (lo, value / top, hi)}


def wide_glyphs():
    """Symbols drawn across two or three cells, for typed pairs such as -> and != (feature dlig)
    and for runs of hyphens (feature ss03).  name -> (typed glyphs, feature, elements)."""
    def head(x, d=1):          # an arrow head with its tip at x, pointing right (d=1) or left (d=-1)
        return st(P().M(x - d * 225, 505).L(x, 335).L(x - d * 225, 165),
                  clip=(x - 240, 100, x + 3, 570) if d > 0 else (x - 3, 100, x + 240, 570))
    def bars(x0, x1, *ys):
        return [st(P().M(x0, y).L(x1, y)) for y in ys]
    return {
        'lig.arrowright': (['hyphen', 'greater'], 'dlig', bars(85, 1100, 335) + [head(1118)]),
        'lig.arrowleft': (['less', 'hyphen'], 'dlig', bars(100, 1115, 335) + [head(82, -1)]),
        'lig.arrowboth': (['less', 'hyphen', 'greater'], 'dlig', bars(100, 1700, 335) + [head(82, -1), head(1718)]),
        'lig.arrowdbl': (['equal', 'greater'], 'dlig', bars(85, 990, 235, 435) + [head(1118)]),
        'lig.notequal': (['exclam', 'equal'], 'dlig', bars(105, 1095, 235, 435) + [st(P().M(735, 35).L(465, 635))]),
        'lig.equal2': (['equal', 'equal'], 'dlig', bars(100, 1100, 235, 435)),
        'lig.equal3': (['equal', 'equal', 'equal'], 'dlig', bars(100, 1700, 175, 335, 495)),
        'lig.dash2': (['hyphen', 'hyphen'], 'ss03', bars(140, 1060, 275)),
        'lig.dash3': (['hyphen', 'hyphen', 'hyphen'], 'ss03', bars(50, 1750, 275)),
    }


def faces():
    """Typed faces, drawn two cells wide.  name -> (mood, elements, typed sequences)."""
    def face(mouth, left_eye=None):
        return [st(ring(600, 335, 252, 264)), left_eye or blob(505, 425, 36), blob(695, 425, 36), st(mouth)]
    smile = P().M(468, 290).B(520, 185, 680, 185, 732, 290)
    frown = P().M(468, 210).B(520, 315, 680, 315, 732, 210)
    heart = (P().M(600, 110).B(335, 290, 262, 410, 305, 520).B(350, 622, 525, 628, 600, 500)
             .B(675, 628, 850, 622, 895, 520).B(938, 410, 865, 290, 600, 110).Z())
    brows = [st(P().M(452, 522).L(560, 468)), st(P().M(748, 522).L(640, 468))]     # drawn together: cross
    tear = blob(470, 318, 30)                                                      # under the left eye
    crack = st(P().M(600, 492).L(552, 400).L(646, 338).L(590, 236))                # down the middle of a heart

    def grown(els, k=1.28):        # drawn at letter size above, then enlarged to fill the two cells
        return [Fill(e.path.scale(k, k, 600, 335)) if isinstance(e, Fill)
                else st(e.path.scale(k, k, 600, 335), e.w, e.clip, e.join) for e in els]
    return {
        'smile': ('joy', grown(face(smile)), [['colon', 'parenright'], ['colon', 'hyphen', 'parenright'],
                                              ['equal', 'parenright']]),
        'wink': ('joy', grown(face(smile, st(P().M(462, 425).L(548, 425)))),
                 [['semicolon', 'parenright'], ['semicolon', 'hyphen', 'parenright']]),
        'heart': ('joy', grown([st(heart, join='round')], 1.2), [['less', 'three']]),
        'frown': ('sad', grown(face(frown)), [['colon', 'parenleft'], ['colon', 'hyphen', 'parenleft']]),
        'angry': ('anger', grown(face(frown) + brows), [['greater', 'colon', 'parenleft'],
                                                        ['greater', 'colon', 'hyphen', 'parenleft']]),
        'cry': ('sad', grown(face(frown) + [tear]), [['colon', 'quotesingle', 'parenleft']]),
        'broken': ('sad', grown([st(heart, join='round'), crack], 1.2), [['less', 'slash', 'three']]),
    }


def wave(amp, phase):
    """Moves that make a glyph ride amp * cos(wt - phase), measured from where it rests."""
    c, sn = amp * math.cos(phase), amp * math.sin(phase)
    return [(C_UP, (0, round(-2 * c))), (S_UP, (0, round(sn))), (S_DN, (0, round(-sn)))]


def tg(style, level, parity='a'):
    return '%s%d%s' % (style, level, parity if style in PARITY else '')
FADE = {1: 0.68, 2: 0.46}      # opacity of the 2nd and 3rd guessed word (colour-font renderers)


def composite(parts, glyph_set):
    pen = TTGlyphPen(glyph_set)
    for name, x, *y in parts:
        pen.addComponent(name, (1, 0, 0, 1, x, y[0] if y else 0))
    return pen.glyph()


def spellings(s):
    """A word as typed with a straight or a typographic apostrophe."""
    return [s] + ([s.replace("'", '’')] if "'" in s else [])


def ghost_seq(text, level=None):
    """Glyphs that draw `text` in hairline, starting at the pen position.

    level None: plain.  level 0/1: a guess; each further word is one step fainter.
    """
    out = []
    for k, ch in enumerate(text):
        if ch == ' ':
            if level is not None:
                level = min(level + 1, 2)
            continue
        name = 'gh.%s.%d' % (GH[ch], k)
        if level:
            name += '.f%d' % level
        out.append(name)
    return out


# Emoticons, as the font reads a line (READ_EMO, feature ss07): each kind is one glyph with a learned weight of its
# own.  Glyph names in order; a sequence that ends in a letter or a digit is read only where no letter or digit
# touches it ("xD" yes, "boxD" no; ":3" is left out, "12:30" is a time), and ":/" not before another slash (a link).
READ_FACES = {
    'smile': [['colon', 'parenright'], ['colon', 'hyphen', 'parenright'], ['colon', 'bracketright'], ['equal', 'parenright'],
              ['asciicircum', 'asciicircum'], ['asciicircum', 'underscore', 'asciicircum']],
    'laugh': [['colon', 'D'], ['colon', 'hyphen', 'D'], ['x', 'D'], ['X', 'D'], ['equal', 'D']],
    'sad': [['colon', 'parenleft'], ['colon', 'hyphen', 'parenleft'], ['colon', 'bracketleft'], ['equal', 'parenleft']],
    'cry': [['colon', 'quotesingle', 'parenleft'], ['colon', 'quoteright', 'parenleft'], ['T', 'underscore', 'T']],
    'wink': [['semicolon', 'parenright'], ['semicolon', 'hyphen', 'parenright'], ['semicolon', 'D']],
    'tongue': [['colon', 'P'], ['colon', 'p'], ['colon', 'hyphen', 'P'], ['colon', 'hyphen', 'p'], ['semicolon', 'P']],
    'unsure': [['colon', 'slash'], ['colon', 'hyphen', 'slash'], ['colon', 'backslash']],
    'love': [['less', 'three']],
    'broken': [['less', 'slash', 'three']],
    'shock': [['colon', 'O'], ['colon', 'o'], ['colon', 'hyphen', 'O']],
    'angry': [['greater', 'colon', 'parenleft'], ['greater', 'colon', 'bracketleft']],
    'flat': [['hyphen', 'underscore', 'hyphen']],
}


def build(data_dir=None, out_dir=None, verbose=True, style='Regular'):
    """style 'Regular' or 'Bold'.  Bold is the same skeletons under a heavier pen."""
    import draw
    import outlines
    face = style                               # "style" is reused below for moods; keep the face name apart
    bold = face == 'Bold'
    outlines.BASE = 1.38 if bold else 1.0
    draw.GHOST_W = 50 if bold else 38          # the reply voice: a hairline that holds together at text size
    t0 = time.time()
    data_dir = data_dir or os.path.join(ROOT, 'data')
    out_dir = out_dir or os.path.join(ROOT, 'dist')
    os.makedirs(out_dir, exist_ok=True)

    NET = net.load(data_dir)                   # the trained tone network, if there is one (see net.py)
    axes_all = AXES + net.axes(NET)

    order, glyphs, adv, cmap = ['.notdef'], {'.notdef': notdef_glyph()}, {'.notdef': W}, {}

    def add(name, glyph, a):
        order.append(name)
        glyphs[name] = glyph
        adv[name] = a

    # ---- the drawn face ------------------------------------------------
    # The letters the tones move are drawn by src/pens.py: the default face and one face for each tone from the
    # same skeleton, point for point (see there).  An accented letter is its letter and a mark, put together (see
    # PARTS in src/glyphs_ext.py): each brings its own faces, and the tones only have to move the mark along.
    import pens
    pen_faces = {}
    for name, els in MARK_GLYPHS.items():
        glyph_, pen_faces[name] = pens.in_tones(name, els, outlines.BASE, mark=True, spare=True)
        add(name, glyph_, W)
    for name, (codes, els) in GLYPHS.items():
        if name in PARTS:
            letter, aside, mark, (x, y) = PARTS[name]
            add(name, composite([(letter, aside), (mark, x, y)], glyphs), W)
        elif els:
            glyph_, pen_faces[name] = pens.in_tones(name, els, outlines.BASE, mark=name in LIGHT, spare=codes[0] >= 128)
            add(name, glyph_, W)
        else:
            add(name, tt_glyph(els), W)
        for c in codes:
            cmap[c] = name
    for c in LOWER + UPPER:
        add(c + '.init', composite([(c, 0)], glyphs), W)
    # the first capital of a word in capitals, as the font reads a line (see CAPS): drawn as the capital, and
    # carrying one learned weight for shouting
    for c in UPPER:
        add(c + '.up', composite([(c, 0)], glyphs), W)
        add(c + '.up.init', composite([(c, 0)], glyphs), W)
    # emoticons as the font reads a line (see READ_EMO): one glyph for each, never drawn
    for key in READ_FACES:
        add('rd.' + key, composite([], glyphs), 2 * W)
    add('sq', tt_glyph(squiggle()), 0)
    for code, name in net.PROBES.items():      # empty private-use glyphs: a page reads the network through them
        add(name, composite([], glyphs), 0)
        cmap[code] = name
    # The end of a line.  A browser shapes each line without its line break, but an app such as
    # TextEdit shapes a paragraph with the break at its end, and with no glyph for it the break came
    # through as .notdef: something after the last letter, so no line but the last got its reply.
    # The breaks are an empty glyph of their own now, left out of @any, so a rule that wants the end
    # of the text also takes the end of a line.
    add('eol', composite([], glyphs), 0)
    for code in (0x0A, 0x0D, 0x85, 0x2028, 0x2029):
        cmap[code] = 'eol'

    motion = defaultdict(list)     # glyph -> [(axis region, (dx, dy) | per-point deltas)]
    slanted = [nm for nm, (codes, els) in GLYPHS.items() if els and nm not in PARTS] + list(MARK_GLYPHS)

    # ---- the hairline voice: zero width, pre-shifted to each position ----
    ghost_src = list(dict.fromkeys(GH.values()))
    fade_src = [GH[c] for c in LOWER + "'" + '.!?']     # the marks: a guess may close its sentence (since 5.56)
    for src in ghost_src:
        add('gh.' + src, tt_glyph(GLYPHS[src][1], 'ghost'), 0)
        slanted.append('gh.' + src)
    for src in ghost_src:           # the same hairline letters at full width (feature ss04)
        add('hl.' + src, composite([('gh.' + src, 0)], glyphs), W)
    for k in range(MAXA):
        for src in ghost_src:
            name = 'gh.%s.%d' % (src, k)
            add(name, composite([('gh.' + src, k * W)], glyphs), 0)
            motion[name].append((K_UP, (200, 0)))
    color = {}                     # faded twin -> (outline glyph, opacity)
    for lvl, alpha in FADE.items():
        for k in range(MAXG):
            for src in fade_src:
                name = 'gh.%s.%d.f%d' % (src, k, lvl)
                add(name, composite([('gh.' + src, k * W)], glyphs), 0)
                color[name] = (name, alpha)
                # the less sure the guess, the more it wavers
                motion[name] += wave(20 * lvl, 0.8 * k) + [(K_UP, (200, 0))]

    # ---- the feeling faces: every letter redrawn along five moods and two volume ramps ----
    LET = list(LOWER + UPPER)
    APOS = ['quotesingle', 'quoteright']
    sets = {}                      # tag -> glyph names, in LET (+ APOS) order

    n_drawn = 0

    def outline_set(tag, **kw):
        """Draw all 52 letters once in a given manner; returns their names + the apostrophes."""
        nonlocal n_drawn
        names = []
        for c in LET:
            add('%s.o%s' % (c, tag), tt_glyph(GLYPHS[c][1], **kw), W)
            names.append('%s.o%s' % (c, tag))
        slanted.extend(names)
        n_drawn += len(names)
        return names + APOS

    def letter_set(tag, source, dy=0, apos=True, moves=()):
        """A set the rules can switch to.  Each glyph is one drawing placed at a height,
        so a movement costs one number per axis instead of one per outline point."""
        names = []
        for c, src in zip(LET + (APOS if apos else []), source):
            name = '%s.%s' % (c, tag)
            add(name, composite([(src, 0, dy)], glyphs), W)
            motion[name] += list(moves)
            names.append(name)
        sets[tag] = names

    for lvl in (1, 2, 3):
        t = lvl / 3
        # joy: a wave runs through the word, a quarter turn later on each letter
        src = outline_set('joy%d' % lvl, weight=1 + 0.10 * t, xform=shear(0.07 * t))
        for i, ph in enumerate(CYCLE['joy']):
            phase, amp = i * math.pi / 2, 34 * t
            letter_set('joy%d%s' % (lvl, ph), src, dy=round(10 * t + amp * math.cos(phase)), moves=wave(80 * t, phase))
        # calm: soft, and it breathes
        src = outline_set('calm%d' % lvl, weight=1 - 0.27 * t, soft=True)
        letter_set('calm%d' % lvl, src, moves=[(C_UP, (0, -round(30 * t)))])
        # anger: heavy, leaning in, and it shakes
        src = outline_set('anger%d' % lvl, weight=1 + 0.40 * t, xform=shear(0.19 * t))
        letter_set('anger%d' % lvl, src, moves=[(J_UP, (round(30 * t), 0)), (J_DN, (-round(30 * t), 0))])
        # sadness: thin, leaning back, sinking and coming up again
        src = outline_set('sad%d' % lvl, weight=1 - 0.30 * t, xform=shear(-0.12 * t))
        letter_set('sad%d' % lvl, src, moves=[(C_UP, (0, -round(40 * t)))])
        # fear: letters tilted alternately; each one twitches over to the other tilt.
        # A turn is not a shift, so this one is stored point by point.
        for ph, sign in (('a', 1), ('b', -1)):
            names = []
            for c in LET:
                name = '%s.fear%d%s' % (c, lvl, ph)
                here = tt_glyph(GLYPHS[c][1], weight=1 - 0.14 * t, xform=rotate(sign * 7.5 * t, dy=sign * 22 * t))
                there = tt_glyph(GLYPHS[c][1], weight=1 - 0.14 * t, xform=rotate(-sign * 7.5 * t, dy=-sign * 22 * t))
                assert len(here.coordinates) == len(there.coordinates)
                add(name, here, W)
                motion[name].append((J_UP if sign > 0 else J_DN,
                                     [(bx - ax, by - ay) for (ax, ay), (bx, by) in zip(here.coordinates, there.coordinates)]))
                names.append(name)
            slanted.extend(names)
            n_drawn += len(names)
            for ap in APOS:
                add('%s.fear%d%s' % (ap, lvl, ph), composite([(ap, 0)], glyphs), W)
                names.append('%s.fear%d%s' % (ap, lvl, ph))
            sets['fear%d%s' % (lvl, ph)] = names
    for i, wgt in enumerate((1.10, 1.21, 1.33, 1.45), 1):          # louder toward "!", and jumping
        d = 4 - i
        letter_set('w%d' % i, outline_set('w%d' % i, weight=wgt), apos=False,
                   moves=wave((60, 44, 30, 18)[d], 0.9 * d))
    for i, (wgt, dy) in enumerate(((0.84, 0), (0.68, -8), (0.52, -18), (0.40, -30)), 1):   # trailing off, drifting
        d = 4 - i
        letter_set('t%d' % i, outline_set('t%d' % i, weight=wgt), dy=dy, apos=False,
                   moves=[(C_UP, ((40, 28, 16, 8)[d], -(36, 24, 14, 8)[d]))])

    # an aside, in brackets: said under the breath, so drawn lighter
    letter_set('hush', outline_set('hush', weight=0.72))
    # hurry: leaning forward, and lunging on the clock
    letter_set('rush', outline_set('rush', xform=shear(0.2)), moves=[(C_UP, (34, 0))])

    # a drawn-out word ("sooo", "nooo"): its repeated letters ride the wave in the plain face
    for i, ph in enumerate('abcd'):
        phase = i * math.pi / 2
        names = []
        for c in LOWER:
            add('%s.wv%s' % (c, ph), composite([(c, 0, round(22 * math.cos(phase)))], glyphs), W)
            motion['%s.wv%s' % (c, ph)] += wave(50, phase)
            names.append('%s.wv%s' % (c, ph))
        sets['wv' + ph] = names

    # typed faces: :) ;) <3 :(  They are drawn, they carry a mood, and they move with it
    emo, emo_ligs = defaultdict(list), []          # mood -> face glyphs; (typed sequence, glyph)
    for nm, (style, els, seqs) in faces().items():
        add('emo.o' + nm, tt_glyph(els), 2 * W)
        slanted.append('emo.o' + nm)
        for cells in sorted({len(q) for q in seqs}):
            tag = '%s3' % style                                    # a face is a mood at full strength
            name = 'emo.%s%d' % (nm, cells)
            add(name, composite([('emo.o' + nm, (cells - 2) * W // 2)], glyphs), cells * W)
            motion[name] += (wave(60, 0) if style == 'joy' else
                             [(J_UP, (30, 0)), (J_DN, (-30, 0))] if style == 'anger' else [(C_UP, (0, -40))])
            emo[style].append(name)
            sets.setdefault('emo_' + style, []).append(name)
            emo_ligs += [(q, name) for q in seqs if len(q) == cells]

    # colour twins: same drawing, same motion, painted as ink plus a share of the mood's hue
    tint_of, paints = {}, {}
    for tag, names in list(sets.items()):
        style = next((st_ for st_ in STYLES if tag.startswith(st_)), None)
        if style:
            for nm in names:
                add(nm + '.c', composite([(nm, 0)], glyphs), W)
                tint_of[nm] = nm + '.c'
                paints[nm + '.c'] = [(nm + '.c', 0xFFFF, 1.0),
                                     (nm + '.c', STYLES.index(style), TINT_ALPHA[int(tag[len(style)]) - 1])]
    for style, names in emo.items():
        for nm in names:
            add(nm + '.c', composite([(nm, 0)], glyphs), adv[nm])
            tint_of[nm] = nm + '.c'
            paints[nm + '.c'] = [(nm + '.c', 0xFFFF, 1.0), (nm + '.c', STYLES.index(style), TINT_ALPHA[2])]
    for style in emo:                      # faces are not letters: keep them out of the letter sets
        del sets['emo_' + style]

    # ---- told the time: replies made of glyphs that fold away or unfold along the CLOK axis ----
    live = {}                      # reply marker -> glyph names

    def centre(glyph):
        xs, ys = [x for x, y in glyph.coordinates], [y for x, y in glyph.coordinates]
        return round((min(xs) + max(xs)) / 2), round((min(ys) + max(ys)) / 2)

    def folding(name, text, start=0):
        """Hairline text that is drawn at rest and folds to nothing when the time is known."""
        out = []
        for k, ch in enumerate(text):
            if ch != ' ':
                gl = tt_glyph(GLYPHS[GH[ch]][1], 'ghost', xform=(1, 0, 0, 1, (start + k) * W, 0))
                cx, cy = centre(gl)
                add('%s.%d' % (name, k), gl, 0)
                motion['%s.%d' % (name, k)].append((TOLD, [(cx - x, cy - y) for x, y in gl.coordinates]))
                out.append('%s.%d' % (name, k))
        return out

    def unfolding(name, elements_or_glyph, shows):
        """A glyph folded to a point at rest.  `shows` lists (region, on) pairs: where it opens or shuts."""
        gl = elements_or_glyph
        cx, cy = centre(gl)
        full = list(gl.coordinates)
        for i in range(len(full)):
            gl.coordinates[i] = (cx, cy)
        add(name, gl, 0)
        for region, sign in shows:
            motion[name].append((region, [(sign * (x - cx), sign * (y - cy)) for x, y in full]))
        return name

    def hair_text(text, start):
        """One simple glyph holding a whole hairline word, starting at character cell `start`."""
        pen = TTGlyphPen(None)
        for k, ch in enumerate(text):
            if ch != ' ':
                tt_glyph(GLYPHS[GH[ch]][1], 'ghost', xform=(1, 0, 0, 1, (start + k) * W, 0)).draw(pen, None)
        return pen.glyph()

    def digit_glyph(name, cell, axis, top, zero=True, fixed=None):
        """A seven-segment digit.  Each bar is folded to its own middle unless CLOK is up and the
        axis sits on a number that uses it.  zero=False leaves the place empty at 0 (a leading digit).
        fixed=n is a digit that never changes: it only opens when the time is known."""
        pen = TTGlyphPen(None)
        for seg, (x0, y0, x1, y1) in SEGMENTS.items():           # draw every bar open first
            x0, x1 = x0 + cell * W, x1 + cell * W
            pen.moveTo((x0, y0)); pen.lineTo((x0, y1)); pen.lineTo((x1, y1)); pen.lineTo((x1, y0)); pen.closePath()
        gl = pen.glyph()
        assert len(gl.coordinates) == 4 * len(SEGMENTS)
        spans = []
        for i, seg in enumerate(SEGMENTS):                         # then fold each one to its middle
            pts = [gl.coordinates[4 * i + j] for j in range(4)]
            mx = round(sum(x for x, y in pts) / 4)
            my = round(sum(y for x, y in pts) / 4)
            spans.append((seg, [(x - mx, y - my) for x, y in pts]))
            for j in range(4):
                gl.coordinates[4 * i + j] = (mx, my)
        add(name, gl, 0)

        def deltas(on_now, on_base):
            out = []
            for seg, corners in spans:
                k = (seg in on_now) - (seg in on_base)
                out += [(k * dx, k * dy) for dx, dy in corners]
            return out
        if fixed is not None:
            motion[name].append((TOLD, deltas(DIGIT_SEGS[fixed], '')))
            return name
        rest = DIGIT_SEGS[0] if zero else ''
        if rest:
            motion[name].append((TOLD, deltas(rest, '')))
        for v in range(1, top + 1):
            region = dict(TOLD)
            region.update(tent(axis, v, top))
            motion[name].append((region, deltas(DIGIT_SEGS[v], rest)))
        return name

    untold = folding('lv.no', NO_TIME)
    it_is = unfolding('lv.itis', hair_text(' it is', 0), [(TOLD, 1)])
    colon = unfolding('lv.colon', tt_glyph(GLYPHS['colon'][1], 'ghost', xform=(1, 0, 0, 1, 9 * W, 0)), [(TOLD, 1)])
    live['{clock}'] = untold + [it_is, digit_glyph('lv.h1', 7, 'HRTN', 2), digit_glyph('lv.h2', 8, 'HRON', 9), colon,
                               digit_glyph('lv.m1', 10, 'MNTN', 5), digit_glyph('lv.m2', 11, 'MNON', 9)]
    day_glyphs = []
    for d, day in enumerate(DAYS):
        shows = [(TOLD, 1)] if d == 0 else []                 # monday is the axis's resting value
        for v in range(1, 7):
            region = dict(TOLD)
            region.update(tent('WDAY', v, 6))
            if v == d and d != 0:
                shows.append((region, 1))
            elif d == 0:
                shows.append((region, -1))
        day_glyphs.append(unfolding('lv.day%d' % d, hair_text(day, 7), shows))
    live['{day}'] = untold + [it_is] + day_glyphs

    def turning(prefix, words, axis, cell):
        """One folded glyph per word; only the one the axis points at is open.  The first word is
        the axis's resting value, so it opens as soon as the time is known and shuts for the others."""
        out, top = [], len(words) - 1
        for d, word in enumerate(words):
            shows = [(TOLD, 1)] if d == 0 else []
            for v in range(1, top + 1):
                region = dict(TOLD)
                region.update(tent(axis, v, top))
                if d == 0:
                    shows.append((region, -1))
                elif v == d:
                    shows.append((region, 1))
            out.append(unfolding('%s%d' % (prefix, d), hair_text(word, cell), shows))
        return out
    live['{date}'] = untold + [it_is, digit_glyph('lv.d1', 7, 'DAYT', 3, zero=False),
                              digit_glyph('lv.d2', 8, 'DAYO', 9)] + turning('lv.mon', MONTHS, 'MNTH', 10)
    live['{month}'] = untold + [it_is] + turning('lv.mth', MONTHS, 'MNTH', 7)
    live['{year}'] = untold + [it_is, digit_glyph('lv.y1', 7, None, 0, fixed=2), digit_glyph('lv.y2', 8, None, 0, fixed=0),
                              digit_glyph('lv.y3', 9, 'YRTN', 9), digit_glyph('lv.y4', 10, 'YRON', 9)]   # good until 2099

    # the newest character: it drops into place when the KICK axis is struck
    landable = LET + [c + '.init' for c in LET] + DIGITS + [
        'period', 'comma', 'exclam', 'question', 'colon', 'semicolon', 'hyphen', 'equal', 'parenright',
        'quotesingle', 'quotedbl', 'quoteright', 'quotedblright']
    for nm in landable:
        add(nm + '.land', composite([(nm, 0)], glyphs), W)
        motion[nm + '.land'].append((K_UP, (0, 170)))

    # wide symbols for typed pairs
    wide = wide_glyphs()
    for nm, (seq, feat, els) in wide.items():
        add(nm, tt_glyph(els), W * len(seq))
        slanted.append(nm)
    for nm, seq, src in (('lig.lessequal', ['less', 'equal'], 'lessequal'),
                         ('lig.greaterequal', ['greater', 'equal'], 'greaterequal')):
        add(nm, composite([(src, W // 2)], glyphs), 2 * W)
        wide[nm] = (seq, 'dlig', None)

    # ---- what it knows ---------------------------------------------------
    mood = {}
    for line in open(os.path.join(data_dir, 'moods.txt')):
        if line.strip():
            style, *ws = line.split()
            for w in ws:
                mood[w] = style
    answers = all_answers()
    questions = []
    for q, a in answers:
        toks = [(w.lower(), w[0].isupper()) for w in q[:-1].split(' ')]
        for w, _ in toks:
            if not VALID.match(w) and not w.isdigit():
                raise SystemExit('bad word %r in question %r' % (w, q))
        if not a.startswith('{') and len(a) + 1 > MAXA:
            raise SystemExit('reply too long: %r' % a)
        questions.append((toks, {'?': 'question', '!': 'exclam'}[q[-1]], a))

    # swearing and insults, chat slang: read by the network, never suggested (see data/swearing.txt, data/slang.txt)
    swearing = []
    for name in ('swearing.txt', 'slang.txt'):
        if os.path.exists(os.path.join(data_dir, name)):
            swearing += [w for row in open(os.path.join(data_dir, name), encoding='utf-8')
                         if not row.startswith('#') for w in row.split()]
    m = Model(data_dir, extra_words=[w for toks, _, _ in questions for w, _ in toks if not w.isdigit() and len(w) > 1]
              + list(mood) + NEGATORS + SOFTEN + STRONG + ['kind', 'sort', 'of'] + URGENT, silent_words=swearing)
    uni = m.unigram_table()
    bi, tri = m.bigram_table(), m.trigram_table()
    quad, e3 = m.quad_table(), m.eager_quad()          # backwriting: three words back (since 5.55)
    e1, e2, e2_weak = m.eager_tables()

    typos = []
    for line in open(os.path.join(data_dir, 'typos.txt')):
        if line.strip():
            t, fix = line.strip().split(' ', 1)
            # skip anything that is, or could still become, a word we know
            if len(t) >= 3 and t.isalpha() and t not in m.best:
                typos.append((t, fix))

    strings = {sp for p in uni if len(p) >= 2 for sp in spellings(p)}
    strings |= {t[:i] for t, _ in typos for i in range(2, len(t) + 1)}
    strings = sorted(strings, key=lambda s: (len(s), s))
    node = {}
    for i, s in enumerate(strings):
        node[s] = 'u%d' % i
        add(node[s], composite([(CH[ch], k * W) for k, ch in enumerate(s[1:])], glyphs), (len(s) - 1) * W)

    pred = {}                      # glyph -> (reply text, fade level or None)
    known = set(m.words)
    finished = set()               # states whose last word is already a whole word (see PRED_AHEAD)
    for s in strings:
        g = uni.get(s.replace('’', "'"))
        if g:
            pred[node[s]] = (g, 0)
            if s.replace('’', "'") in known:
                finished.add(node[s])
    for c in LOWER:
        if uni.get(c):
            pred[c + '.init'] = pred[c.upper() + '.init'] = (uni[c], 0)
            if c in known:
                finished.update((c + '.init', c.upper() + '.init'))

    # misspellings: the word node gets a twin with a wave under the whole word
    typo_nodes, typo_marks, typo_tints = [], [], []
    for i, (t, fix) in enumerate(typos):
        name, run = 'm%d' % i, 'sqrun%d' % len(t)
        if run not in glyphs:
            add(run, composite([('sq', (k - 1) * W) for k in range(len(t))], glyphs), 0)
        add(name, composite([(node[t], 0), (run, 0)], glyphs), (len(t) - 1) * W)
        add(name + '.c', composite([(name, 0)], glyphs), (len(t) - 1) * W)     # ink letters, red wave
        paints[name + '.c'] = [(node[t], 0xFFFF, 1.0), (run, len(STYLES), 0.95)]
        typo_nodes.append(node[t])
        typo_marks.append(name)
        typo_tints.append(name + '.c')
        pred[name] = (' \u2192 ' + fix, None)

    # grammar slips: a word that is only wrong because of its neighbour ("could of", "its a",
    # "a apple", "the the").  Same wave, same fix arrow; the rule looks one word either side.
    slip_marks, slip_tints, slip_rules, slip_base = [], [], [], {}

    def wave_under(base, cells, fix, own_cell=False, tag='\u2192'):
        """Twin of `base` with the wave under `cells` cells.  A word node starts one cell late
        (its first letter is its own glyph), an article glyph starts on its own cell."""
        run = 'sqrun%d%s' % (cells, 'a' if own_cell else '')
        if run not in glyphs:
            add(run, composite([('sq', (k - (0 if own_cell else 1)) * W) for k in range(cells)], glyphs), 0)
        name = 'm%d' % (1000 + len(slip_marks))
        add(name, composite([(base, 0), (run, 0)], glyphs), adv[base])
        add(name + '.c', composite([(name, 0)], glyphs), adv[base])
        paints[name + '.c'] = [(base, 0xFFFF, 1.0), (run, len(STYLES), 0.95)]
        pred[name] = (' %s %s' % (tag, fix), None)
        slip_base[name] = base
        slip_marks.append(name)
        slip_tints.append(name + '.c')
        return name

    def word_mark(w, fix, tag='\u2192'):
        return wave_under(node[w], len(w), fix, tag=tag)

    def after(prev_words, w, fix):          # w is wrong after any of prev_words
        prev = [node[p] for p in prev_words if p in node]
        if prev and w in node:
            slip_rules.append("sub [%s] space %s.init %s' by %s;" % (' '.join(prev), w[0], node[w], word_mark(w, fix)))

    def before(w, next_words, fix):         # w is wrong before any of next_words
        if w not in node:
            return
        # wrong because of the word after it: this mark never ends the text, so its fix is never
        # drawn.  It is stored anyway, tagged "=", for a page that proofreads (feature ss05).
        mark = word_mark(w, fix, '=')
        for nx in next_words:
            if len(nx) == 1:
                slip_rules.append("sub %s' space %s.init space by %s;" % (node[w], nx, mark))
            elif nx in node:
                slip_rules.append("sub %s' space %s.init %s by %s;" % (node[w], nx[0], node[nx], mark))

    after(['could', 'should', 'would', 'must', 'might'], 'of', 'have')
    after(['more', 'less', 'better', 'worse', 'rather', 'bigger', 'smaller', 'greater', 'higher', 'lower', 'older',
           'younger', 'easier', 'harder', 'faster', 'longer'], 'then', 'than')
    before('your', ['welcome'], "you're")
    before('its', ['a', 'an', 'the', 'not', 'been', 'going', 'so', 'very', 'really'], "it's")
    before('their', ['is', 'are', 'was', 'were'], 'there')
    before('to', ['much'], 'too')            # not "to many": "it appeals to many people" is right
    before('suppose', ['to'], 'supposed')
    for w in ['the', 'and', 'of', 'to', 'in', 'is', 'it', 'for', 'on', 'with', 'as', 'at', 'be', 'this', 'are', 'was',
              'you', 'we', 'he', 'they', 'my', 'your', 'not', 'or', 'but', 'if', 'so', 'do', 'have', 'has', 'will',
              'can', 'would', 'from', 'by', 'an']:
        if w in node:                       # the same small word twice in a row
            slip_rules.append("sub %s space [%s.init %s.init] %s' by %s;"
                              % (node[w], w[0], w[0].upper(), node[w], word_mark(w, 'once')))
    # "a" before a vowel sound, "an" before a consonant (h, o and u are left alone: an hour, a user, a one)
    eu = [node[st_] for st_ in strings if st_.startswith('eu')]
    for art in ('a.init', 'A.init'):
        if eu:
            slip_rules.insert(0, "ignore sub %s' space e.init [%s];" % (art, ' '.join(eu)))
        slip_rules.append("sub %s' space [a.init e.init i.init] @N by %s;" % (art, wave_under(art, 1, 'an', True, '=')))
    consonants = ' '.join(c + '.init' for c in 'bcdfgjklmnpqrstvwxyz')
    slip_rules.insert(0, "ignore sub %s' space [%s] @N @cont;" % (node['an'], consonants))
    slip_rules.append("sub %s' space [%s] @N by %s;" % (node['an'], consonants, word_mark('an', 'a', '=')))

    ligs = defaultdict(list)       # lookup name -> [(glyph sequence, glyph)]: typed faces
    ctx = defaultdict(list)        # lookup name -> [(the glyphs before, the last glyph, its state)]
    unpack = {}                    # state glyph -> the glyphs it stands for
    states, stood = {}, defaultdict(list)      # (glyph, reply, ...) -> state;  glyph -> its states
    n_said = [0]                   # contexts that carry a reply (several may lead to one state)
    counter = itertools.count()

    def first_variants(w):
        if len(w) == 1:
            return [[w + '.init'], [w.upper() + '.init']]
        return [[node[sp]] for sp in spellings(w)]

    def later_variants(w, mid=False):
        if len(w) == 1:
            return [[w + '.init']] + ([['I.init']] if mid and w == 'i' else [])
        return [[w[0] + '.init', node[sp]] for sp in spellings(w)]

    def state(last, value, whole=False):
        """The glyph that stands in for `last` while it carries the reply `value`.  value None: it
        says nothing, and by standing there keeps a weaker guess from being made.
        whole: the last word typed is a whole word, not the start of one.

        One state per glyph and reply: every context that ends in this glyph and leads to this
        reply shares it.  A state replaces one glyph and is turned back into it once it has
        spoken (UNPACK).  The words before it are context: read, never touched.  So each word
        keeps its own cluster, and a line can be broken between any two of them.  (Up to 5.51 a
        state swallowed its whole context, spaces and all, as one ligature: one cluster, and no
        browser can break a line inside a cluster.)"""
        text, level = value if value else (None, None)
        key = (last, tuple(text) if isinstance(text, list) else text, level, bool(value) and whole)
        if key not in states:
            # a state only lives between two rule passes, so it needs a width but no drawing
            name = 'c%d' % next(counter)
            add(name, composite([], glyphs), adv[last])
            states[key] = name
            stood[last].append(name)
            unpack[name] = [last]
            if value:
                pred[name] = value
                if whole:
                    finished.add(name)
        return states[key]

    def add_seq(tokens, tail, value, lookup, whole=False):
        """One rule per way of typing these words (+ tail glyphs): after the rest, the last glyph
        becomes the state that carries `value`."""
        for combo in itertools.product(*tokens):
            seq = []
            for ti, gl in enumerate(combo):
                if ti:
                    seq.append('space')
                seq += gl
            seq += tail
            ctx[lookup].append((seq[:-1], seq[-1], state(seq[-1], value, whole)))
            n_said[0] += bool(value)

    # a full stop or exclamation mark right after a mood word, at the very end of the text, becomes
    # a twin that carries a reply in kind.  Like every state glyph it is unpacked again afterwards.
    kind = {}
    for style in STYLES:
        for end in ('period', 'exclam'):
            name = '%s.e%s' % (end, style)
            add(name, composite([(end, 0)], glyphs), W)
            pred[name] = (EMPATHY[style], None)
            unpack[name] = [end]
            kind[style, end] = name

    # a lone lowercase "i": not marked while you type (it would nag), but under the proofreading
    # feature it carries its fix like any other mark
    add('i.cap', composite([('i', 0)], glyphs), W)
    pred['i.cap'] = (' \u2192 I', None)
    unpack['i.cap'] = ['i.init']

    for (w1, w2, w3, p), g in quad.items():
        add_seq([first_variants(w1), later_variants(w2, True), later_variants(w3, True), later_variants(p)], [],
                (g, 0) if g else None, 'QUAD', whole=p in known)
    for (w1, w2, p), g in tri.items():
        add_seq([first_variants(w1), later_variants(w2, True), later_variants(p)], [], (g, 0) if g else None,
                'TRI', whole=p in known)
    for (w1, p), g in bi.items():
        add_seq([first_variants(w1), later_variants(p)], [], (g, 0) if g else None, 'BI', whole=p in known)
    for (w1, w2, w3), g in e3.items():
        add_seq([first_variants(w1), later_variants(w2, True), later_variants(w3, True)], ['space'], (g, 1), 'EAGER4')
    for (w1, w2), g in e2.items():
        add_seq([first_variants(w1), later_variants(w2, True)], ['space'], (g, 1), 'EAGER3')
    for (w1, w2), g in e2_weak.items():        # no clear leader: the faintest hairline, one word only
        add_seq([first_variants(w1), later_variants(w2, True)], ['space'], (g, 2), 'EAGER3')
    for w1, g in e1.items():
        add_seq([first_variants(w1)], ['space'], (g, 1), 'EAGER2')
    n_ctx = sum(len(ctx[k]) for k in ('QUAD', 'TRI', 'BI', 'EAGER4', 'EAGER3', 'EAGER2'))

    # questions and greetings
    for toks, tail, reply in questions:
        value = (live[reply] if reply in live else ' ' + reply, None)
        typings = [True, False] if any(proper and len(w) > 1 for w, proper in toks[1:]) else [False]
        for capitals in typings:               # as written, and all in lower case: not every mix
            tokens = [first_variants(toks[0][0])]
            for w, proper in toks[1:]:
                if w.isdigit():                # a number is typed as is
                    tokens.append([[DIGITS[int(c)] for c in w]])
                elif capitals and proper and len(w) > 1:
                    tokens.append([[w[0].upper() + '.init', node[sp]] for sp in spellings(w)])
                else:
                    tokens.append(later_variants(w, True))
            add_seq(tokens, [tail], value, 'QA')

    # sums
    n_sums = 0
    for a, sym, b, res in all_sums():
        da, db = [DIGITS[int(c)] for c in str(a)], [DIGITS[int(c)] for c in str(b)]
        op = {'+': 'plus', '-': 'hyphen', 'x': 'x', '*': 'asterisk', '/': 'slash'}[sym]
        n_sums += sym != '*'
        for spaced in (False, True):               # the "=" becomes the state that carries the result
            if spaced:
                seq = da + ['space', 'x.init' if sym == 'x' else op, 'space'] + db + ['space']
            else:
                seq = da + [op] + db
            ctx['SUM%d' % len(da)].append((seq, 'equal', state('equal', ((' ' if spaced else '') + res, None))))
            n_said[0] += 1

    # typed faces that end the text: the keys collapse into a state that carries the reply, and are
    # unpacked again so that the face can still be drawn afterwards
    face_ends = []
    for seq, face_glyph in emo_ligs:
        name = 'c%d' % next(counter)
        add(name, composite([], glyphs), len(seq) * W)
        ligs['FACE_END'].append((seq, name))
        unpack[name] = seq
        pred[name] = (FACE_SAYS[face_glyph[4:].rstrip('0123456789')], None)
        face_ends.append(seq)

    # ss06: when the network reads the tone, the word lists stand down.  The state of a mood word or
    # of a word that hurries, and a drawn face, are swapped for twins that the feeling rules do not know.
    quiet = {}
    for w in list(mood) + [u for u in URGENT if u in node]:
        if len(w) >= 2 and node[w] not in quiet:
            quiet[node[w]] = 'q%d' % len(quiet)
            add(quiet[node[w]], composite([(node[w], 0)], glyphs), adv[node[w]])
    for names in emo.values():
        for nm in names:
            quiet[nm] = nm + '.q'
            add(nm + '.q', composite([(nm, 0)], glyphs), adv[nm])

    if len(order) > 65535:
        raise SystemExit('too many glyphs: %d' % len(order))
    fills = {'glyphs': format(len(order), ','), 'words': format(len(m.words), ',')}

    # ---- feature code --------------------------------------------------
    fea = []
    A = fea.append

    def cls(name, members):
        A('@%s = [%s];' % (name, ' '.join(members)))

    def big_lookup(name, rules, chunk, key=None):
        """A lookup too large for one 64 KB subtable: cut it into subtables ourselves, so the font
        library never has to.  `key` keeps rules that start with the same glyph together."""
        A('lookup %s {' % name)
        count, last = 0, None
        for rule in rules:
            k = key(rule) if key else None
            if count >= chunk and (key is None or k != last):
                A('  subtable;')
                count = 0
            A('  ' + rule)
            count += 1
            last = k
        A('} %s;' % name)

    A('languagesystem DFLT dflt;')
    A('languagesystem latn dflt;')
    inits = [c + '.init' for c in LOWER + UPPER]
    cls('L', list(LOWER + UPPER))
    cls('Linit', inits)
    cls('Fl', [c + '.init' for c in LOWER])
    # backtrack sees glyphs this same lookup already changed, so .init twins count as letters too
    # accented letters are letters too: a word does not start after one, or end before one
    other_letters = [nm for nm, (codes, els) in GLYPHS.items()
                     if codes and chr(codes[0]).isalpha() and nm not in CH]
    # (and the twins of capitals that CAPS makes, as letters: the letter after one does not start a word)
    cls('alnum', list(LOWER + UPPER) + DIGITS + inits + other_letters + [c + sfx for c in UPPER for sfx in ('.up', '.up.init')])
    cls('apos', ['quotesingle', 'quoteright'])
    cls('cont', list(LOWER + UPPER) + DIGITS + ['quotesingle', 'quoteright'] + other_letters)
    cls('D', DIGITS)
    cls('N', [node[s] for s in strings])
    cls('T', typo_nodes)
    cls('Tm', typo_marks)
    cls('LET', LET)
    cls('PLAIN', LET + APOS)
    for tag, names in sets.items():
        cls('S_' + tag, names)
        cls('B_' + tag, names[:52])
    cls('AL', LET + APOS + inits + [g for names in sets.values() for g in names] + list(tint_of.values())
        + [g + '.land' for g in LET + inits])
    cls('Landable', landable)
    cls('Landed', [g + '.land' for g in landable])
    cls('Typed', [g for g in order if not g.startswith(('gh.', 'lv.'))])
    for lvl in (1, 2, 3):                      # position rules see the colour twins too
        cls('G_sad%d' % lvl, sets['sad%d' % lvl] + [tint_of[g] for g in sets['sad%d' % lvl]])
    cls('SAD', [g for lvl in (1, 2, 3) for g in sets['sad%d' % lvl]]
        + [tint_of[g] for lvl in (1, 2, 3) for g in sets['sad%d' % lvl]])
    for style in STYLES:
        if emo.get(style):
            cls('EMO_' + style, emo[style])
    cls('MoodPlain', list(tint_of))
    cls('MoodTint', list(tint_of.values()))
    cls('Tmc', typo_tints)
    cls('Sm', slip_marks)
    cls('Smc', slip_tints)
    cls('UP', list(UPPER))
    cls('UPinit', [c + '.init' for c in UPPER])
    cls('UPloud', sets['w3'][26:52])
    mood_nodes = defaultdict(list)
    for w, style in mood.items():
        if len(w) >= 2:
            mood_nodes[style].append(node[w])
    for style in STYLES:
        cls('MN_' + style, mood_nodes[style])
    cls('MN', [g for style in STYLES for g in mood_nodes[style]])
    cls('NEG', [node[sp] for w in NEGATORS for sp in spellings(w)])
    cls('SOFT', [node[w] for w in SOFTEN if w not in mood])
    cls('UN', [node[w] for w in URGENT if w not in mood])
    cls('STRONG', [node[w] for w in STRONG if w not in mood])
    cls('any', [g for g in order if g != 'eol'])         # (eol: see the end of a line, above)

    # READ_EMO (feature ss07, as CAPS below): an emoticon is read as one glyph of its kind, which the network weighs.
    # Where the font draws, its faces are drawn as before (FACES).  Before, a bracket was no feature at all and a colon
    # one like any other, so ":)" and ":(" read the same.
    A('lookup EMO_LIG {')
    for key, seqs in READ_FACES.items():
        for seq in sorted(seqs, key=len, reverse=True):
            A('  sub %s by rd.%s;' % (' '.join(seq), key))
    A('} EMO_LIG;')
    A('lookup READ_EMO {')
    for key, seqs in READ_FACES.items():
        for seq in sorted(seqs, key=len, reverse=True):
            marked = ' '.join(g + "'" for g in seq)
            if seq[-1] in LOWER + UPPER or seq[-1].isdigit() or seq[-1] == 'three':
                A("  ignore sub %s @alnum;" % marked)
            if seq[0] in LOWER + UPPER:
                A("  ignore sub @alnum %s;" % marked)
            if seq[-1] == 'slash':
                A("  ignore sub %s slash;" % marked)
            if seq[0] == 'colon':
                A("  ignore sub @D %s;" % marked)
            A("  sub %s' lookup EMO_LIG %s;" % (seq[0], ' '.join(g + "'" for g in seq[1:])))
    A('} READ_EMO;')
    # CAPS (feature ss07, on only where the font reads a line, never where it is drawn): a word in capitals is read
    # as the word.  Inside a word a capital after a letter reads as its small letter, so "HAPPY" builds the word
    # happy (P1, L3...) and is weighed as happy; the first capital of a run of capitals becomes a twin that carries
    # one weight for shouting, once a word.  Before, every capital was a letter of its own and the word was lost:
    # "I AM SO HAPPY" read as nothing, "THANK YOU SO MUCH" as fear.
    ups = [c + '.up' for c in UPPER]
    cls('UC', list(UPPER))
    cls('UPS', ups)
    cls('UPSinit', [c + '.up.init' for c in UPPER])
    cls('Lread', list(LOWER + UPPER) + ups + other_letters + ['quotesingle', 'quoteright'])
    A('lookup CAPS_LC { sub @UC by [%s]; } CAPS_LC;' % ' '.join(LOWER))
    A('lookup CAPS_UP { sub @UC by @UPS; } CAPS_UP;')
    A('lookup CAPS {')
    A("  sub @Lread @UC' lookup CAPS_LC;")        # (the backtrack sees the letters this lookup has already read small)
    A("  sub @UC' lookup CAPS_UP @UC;")
    A('} CAPS;')
    # READ_STRETCH (feature ss07): a letter typed three or more times in a row is read once ("noooo" is no, "yessss"
    # is yes, "AAAAH" is ah); a double letter is left as it is ("good").  Ligatures, in two passes for long runs.
    for name in ('READ_STRETCH', 'READ_STRETCH2'):
        A('lookup %s {' % name)
        for c in LOWER:
            for n in range(16, 2, -1):
                A('  sub %s by %s;' % (' '.join([c] * n), c))
        A('} %s;' % name)
    A('lookup MARK {')
    A("  ignore sub @alnum @L';")
    A("  ignore sub @alnum @apos @L';")
    A("  sub @L' by @Linit;")
    A("  ignore sub @alnum @UPS';")
    A("  sub @UPS' by @UPSinit;")
    A('} MARK;')

    by_first = defaultdict(dict)
    by_len = defaultdict(list)
    for s in strings:
        if len(s) == 2:
            by_first[s[0]][CH[s[1]]] = node[s]
        else:
            by_len[len(s)].append(s)
    for x, mp in by_first.items():
        A('lookup SS_%s {' % x)
        for c2, nd in mp.items():
            A('  sub %s by %s;' % (c2, nd))
        A('} SS_%s;' % x)
    A('lookup P1 {')
    for x, mp in by_first.items():
        A("  sub [%s.init %s.init %s.up.init] [%s]' lookup SS_%s;" % (x, x.upper(), x.upper(), ' '.join(mp), x))
    A('} P1;')
    levels = sorted(by_len)
    first = lambda rule: rule.split()[1]
    for ln in levels:
        big_lookup('L%d' % ln, ['sub %s %s by %s;' % (node[s[:-1]], CH[s[-1]], node[s]) for s in by_len[ln]],
                   2500, first)

    # UNKNOWN: a word the font does not know is not read as the known word it starts with.  The rest of
    # a word lives in one glyph, built letter by letter (P1, L3, ...); where no known word goes on, that
    # glyph stays at the longest known start, so the network read "Nazareth" as "na" (dismissive: anger
    # and sarcasm), "Madison" as "mad" and "Sadie" as "sad".  So a known word of three letters or fewer,
    # when more letters follow, and a longer one, when four or more follow, goes back to one glyph per
    # letter: no weight, no word order, nothing after it reads it as a word.  A short ending still reads
    # as its start ("happyish" is "happy"); an apostrophe or a digit is no letter here ("dad's" is still
    # "dad").  tools/train.py reads lines through these same glyphs, so training and the font agree on it
    # without a second copy of the rule.  (Every word glyph: a whole word, or a known start of one, as "na" is,
    # which the network weighs too.  At first it was the words the network had given a weight; then each
    # training changed the font the next one read through, and two trainings of the same sentences gave
    # two different networks.  The vocabulary alone missed the starts.)
    cut = list(strings)
    cls('Lx', list(LOWER + UPPER) + other_letters)
    cls('Wk2', [node[s] for s in cut if len(s) == 2])
    cls('Wk3', [node[s] for s in cut if len(s) == 3])
    cls('Wkl', [node[s] for s in cut if len(s) >= 4])
    A('lookup DROP1 {')
    for s in cut:
        if len(s) == 2:
            A('  sub %s by %s;' % (node[s], CH[s[1]]))
    A('} DROP1;')
    big_lookup('DROPN', ['sub %s by %s;' % (node[s], ' '.join(CH[ch] for ch in s[1:])) for s in cut if len(s) >= 3], 1500)
    A('lookup UNKNOWN {')
    A("  sub @Wk2' lookup DROP1 @Lx;")
    A("  sub @Wk3' lookup DROPN @Lx;")
    A("  sub @Wkl' lookup DROPN @Lx @Lx @Lx @Lx;")
    A('} UNKNOWN;')

    A('lookup TYPO {')
    A("  ignore sub @T' @cont;")           # the word goes on: not a misspelling yet
    A("  sub @T' by @Tm;")
    A('} TYPO;')
    A('lookup SLIPS {')
    for rule in slip_rules:
        A('  ' + rule)
    A('} SLIPS;')

    for lname, entries in ligs.items():
        big_lookup(lname, ['sub %s by %s;' % (' '.join(seq), out) for seq, out in sorted(entries, key=lambda e: e[0][0])],
                   700, first)

    # ---- states ---------------------------------------------------------------
    # ST_j swaps a glyph for one of the states that can stand in for it.  A lookup of this kind
    # gives a glyph one twin only, so a glyph with many states ("?" has one per answer) is spread
    # over as many lookups; the rules below name the lookup that holds the state they lead to.
    rank = {g: i for i, g in enumerate(order)}
    swaps, st_of = [], {}
    for last in sorted(stood, key=rank.get):
        for j, name in enumerate(stood[last]):
            while len(swaps) <= j:
                swaps.append([])
            swaps[j].append('sub %s by %s;' % (last, name))
            st_of[name] = j
    for j, rules in enumerate(swaps):
        big_lookup('ST_%d' % j, rules, 8000)

    def state_rules(entries, take, ends=False, room=40000):
        """Rules "after these glyphs, the last glyph becomes that state", written as plain glyph
        sequences, which the font library stores compactly (ChainContextSubst format 1).

        take(sequence): how many glyphs at its end are the rule's own; the rest only stand before.
        The shaper finds a rule by the first of its own glyphs and tells rules apart by the second,
        so a rule owns enough glyphs to start at one that is particular to it: the word before.
        (A rule that owned its last glyph alone would also be merged with its neighbours by the
        font library, into a form that takes a subtable per rule.)
        ends: only at the very end of the text.  The rule itself cannot say "nothing follows", so
        before the rules of each length comes one that matches their first glyph with more than
        that after it, and does nothing.  It owns the first glyph only: a rule skips the glyphs it
        owns, and one of those may be where the real rule starts.  Longer rules go first, so that
        the shorter ones' "do nothing" cannot hide them.
        room: bytes of rules per subtable, well under the 64 KB its offsets can reach."""
        def rules(group, k):
            size, seen = 0, set()
            for before, last, st_name in group:
                seq = before + [last]
                assert len(seq) >= k >= 2 and tuple(seq) not in seen, seq
                seen.add(tuple(seq))
                cost = 16 + 2 * len(seq)
                if size + cost > room:
                    A('  subtable;')
                    size = 0
                A("  sub %s lookup ST_%d;" % (' '.join(seq[:-k] + [g + "'" for g in seq[-k:]]), st_of[st_name]))
                size += cost

        by_take = defaultdict(list)
        for entry in entries:
            by_take[take(entry[0] + [entry[1]])].append(entry)
        for k in sorted(by_take, reverse=True):
            if ends:
                firsts = {(before + [last])[-k] for before, last, _ in by_take[k]}
                A("  ignore sub [%s]' %s;" % (' '.join(sorted(firsts, key=rank.get)), ' '.join(['@any'] * k)))
                A('  subtable;')
            rules(by_take[k], k)
            A('  subtable;')

    # QA: a question may stand anywhere in the text.  Its rule starts at the glyph before the
    # mark.  Where one question is the end of another, the longer one is tried first.
    # First, one rule that does nothing for a glyph with anything but such a mark after it: most
    # glyphs, and the shaper is then done with them at once instead of going through their rules.
    A('lookup QA {')
    cls('NotMark', [g for g in order if g not in ('question', 'exclam')])
    A("  ignore sub [%s]' @NotMark;" % ' '.join(sorted({before[-1] for before, _, _ in ctx['QA']}, key=rank.get)))
    A('  subtable;')
    state_rules(sorted(ctx['QA'], key=lambda e: -len(e[0])), lambda seq: 2)
    A('} QA;')

    # a sum only counts when it is the whole calculation: nothing numeric before it.  Its rule
    # starts at the last digit before the "=".  Sums that open with two digits are tried first;
    # one digit with another digit before it is then not a sum.
    # First, as for questions: a digit with no "=" after it, or after its space, is left alone at once.
    A('lookup SUMS {')
    cls('NotEqual', [g for g in order if g != 'equal'])
    cls('NotEqualSpace', [g for g in order if g not in ('equal', 'space')])
    A("  ignore sub @D' @NotEqualSpace;")
    A("  ignore sub @D' space @NotEqual;")
    A('  subtable;')
    tight, loose = '[plus hyphen asterisk x slash]', '[plus hyphen asterisk x.init slash]'
    for la in (2, 1):
        for lb in (2, 1):
            for spaced in (False, True):
                shape = ['@D'] * la + (['space', loose, 'space'] if spaced else [tight]) + ['@D'] * (lb - 1)
                own = "@D' space equal" if spaced else "@D' equal"
                A("  ignore sub [@D period comma plus hyphen asterisk x slash] %s %s;" % (' '.join(shape), own))
                A("  ignore sub %s space %s %s;" % (loose, ' '.join(shape), own))
        A('  subtable;')
        state_rules(ctx['SUM%d' % la], lambda seq: 3 if seq[-2] == 'space' else 2)
    A('} SUMS;')

    # QUAD, TRI, BI: the last four, three or two words, at the very end of the text.  A rule starts at
    # the last glyph of the word before the last.  The longer rules are tried first; a glyph they
    # have turned into a state is no longer there for the shorter ones.
    for lname in ('QUAD', 'TRI', 'BI'):
        A('lookup %s {' % lname)
        state_rules(ctx[lname], lambda seq: 3 if seq[-1].endswith('.init') else 4, ends=True)
        A('} %s;' % lname)
    # EAGER (feature ss01): the same after a finished word and its space.  The space carries
    # the state; the rule starts at the glyph before it.
    for lname in ('EAGER4', 'EAGER3', 'EAGER2'):
        A('lookup %s {' % lname)
        state_rules(ctx[lname], lambda seq: 2, ends=True)
        A('} %s;' % lname)

    replies = []
    for gname, (text, level) in pred.items():
        if isinstance(text, list):                 # a reply already spelled out in glyphs
            replies.append('sub %s by %s;' % (gname, ' '.join([gname] + text)))
            continue
        text = text.format(**fills)
        if len(text) > MAXA:
            raise SystemExit('reply too long: %r' % text)
        replies.append('sub %s by %s;' % (gname, ' '.join([gname] + ghost_seq(text, level))))
    big_lookup('MULT', replies, 1000)
    # Wherever text wraps, the shaper hands the font one row at a time, without the row's trailing
    # space: every row then ends in a finished word.  Any guess made after a finished word (the next
    # word, or a longer word such as "thanks" after "thank") would hang off the end of each row.  So
    # those belong to the eager feature (ss01), which a page turns off for text that wraps.  By
    # default the font only finishes a word that is not yet a word.
    ahead = [g for g, (text, level) in pred.items()
             if level == 0 and isinstance(text, str) and (text.startswith(' ') or g in finished)]
    cls('P', [g for g in pred if g not in set(ahead)])
    cls('Pahead', ahead)
    A('lookup FACES_SAY {')
    for seq in sorted(face_ends, key=len, reverse=True):
        A("  ignore sub %s' %s @any;" % (seq[0], ' '.join(seq[1:])))            # only at the very end
        A("  sub %s' lookup FACE_END %s;" % (seq[0], ' '.join(g + "'" for g in seq[1:])))
    A('} FACES_SAY;')
    A('lookup EMPATHY {')
    A("  ignore sub @MN [period exclam]' @any;")                       # only at the very end of the text
    A("  ignore sub @NEG space @Linit @STRONG space @Linit @MN [period exclam]';")   # "not very happy." is unclear
    for style in ('joy', 'sad'):                                         # "not happy." is sad, "not sad." is glad
        for end in ('period', 'exclam'):
            A("  sub @NEG space @Linit @MN_%s %s' by %s;" % (style, end, kind[FLIP[style], end]))
    A("  ignore sub @NEG space @Linit @MN [period exclam]';")           # any other mood under "not": say nothing
    for style in STYLES:
        for end in ('period', 'exclam'):
            A("  sub @MN_%s %s' by %s;" % (style, end, kind[style, end]))
    A('} EMPATHY;')
    # SPELL (feature ss05): every mark says its fix, wherever it is, not only at the end of the text.
    # Not for reading: the fix lands on top of the words that follow.  It is for a page that
    # proofreads by measuring (see PROB).  "\u2192 fix" replaces the marked word, "= fix" the word
    # before the last one, "\u2192 once" drops a repeated word.
    # It runs before PRED, so a mark at the very end is not given its fix twice.
    A('lookup SPELL_I {')
    A("  sub i.init' [space comma question exclam colon semicolon] by i.cap;")
    A('} SPELL_I;')
    A('lookup SPELL {')
    A("  sub [@Tm @Sm i.cap]' lookup MULT;")
    A('} SPELL;')
    A('lookup PRED {')
    A("  ignore sub @P' @any;")
    A("  sub @P' lookup MULT;")
    A('} PRED;')
    A('lookup PRED_AHEAD {')
    A("  ignore sub @Pahead' @any;")
    A("  sub @Pahead' lookup MULT;")
    A('} PRED_AHEAD;')
    # PLAIN_REPLIES (feature cv01): the later words of a reply in the plain hairline, not the fading
    # colour glyphs.  Safari draws every colour glyph of this font as a filled block (its own
    # colour-font support does not take these), so a page turns this on there, with colour (ss02) off.
    fades = sorted(color, key=order.index)
    assert all('.f' in nm and nm.rsplit('.f', 1)[0] in adv for nm in fades), 'a colour glyph that is not a fade'
    A('lookup PLAIN_REPLIES {')
    A('  sub [%s] by [%s];' % (' '.join(fades), ' '.join(nm.rsplit('.f', 1)[0] for nm in fades)))
    A('} PLAIN_REPLIES;')

    # typed pairs drawn as one wide symbol (dlig), runs of hyphens as dashes (ss03)
    for feat in ('dlig', 'ss03'):
        A('lookup WIDE_%s {' % feat)
        for nm, (seq, f, els) in wide.items():
            if f == feat:
                A('  sub %s by %s;' % (' '.join(seq), nm))
        A('} WIDE_%s;' % feat)

    # a state has said its piece: turn it back into the glyph it stood for (a typed face: the keys)
    big_lookup('UNPACK1', ['sub %s by %s;' % (name, seq[0]) for name, seq in unpack.items() if len(seq) == 1], 8000)
    big_lookup('UNPACK', ['sub %s by %s;' % (name, ' '.join(seq)) for name, seq in unpack.items() if len(seq) > 1], 1200)

    # typed faces become drawn faces
    A('lookup FACES {')
    for seq, name in emo_ligs:
        A('  sub %s by %s;' % (' '.join(seq), name))
    A('} FACES;')

    A('lookup NOMOOD {')
    A('  sub [%s] by [%s];' % (' '.join(quiet), ' '.join(quiet.values())))
    A('} NOMOOD;')
    # ---- feeling: mood words set a tone, neighbours are interpolated ----------
    # AMBIENT: when one of these features is on, every word starts in that mood.
    # It runs before the font's own reading, so the outside judge wins.
    for feat, style, lvl in AMBIENT:
        A('lookup AMB_%s { sub @Linit by @B_%s; } AMB_%s;' % (feat, tg(style, lvl), feat))
    # PEAK: a mood word at full strength.  Its first letter carries the state.
    A('lookup PEAK {')
    A("  ignore sub @Linit' @MN @cont;")
    for style in STYLES:                        # "not very happy" is a quieter turn than "not happy"
        A("  sub @Linit @NEG space @Linit @STRONG space @Linit' @MN_%s by @B_%s;" % (style, tg(FLIP[style], 2)))
    for style in STYLES:
        A("  sub @Linit @NEG space @Linit' @MN_%s by @B_%s;" % (style, tg(FLIP[style], 3)))
    for style in STYLES:                        # "a bit sad", "kind of sad": the mood, at a third
        A("  sub @Linit @SOFT space @Linit' @MN_%s by @B_%s;" % (style, tg(style, 1)))
        A("  sub @Linit [%s %s] space o.init %s space @Linit' @MN_%s by @B_%s;"
          % (node['kind'], node['sort'], node['of'], style, tg(style, 1)))
    for style in STYLES:
        A("  sub @Linit' @MN_%s by @B_%s;" % (style, tg(style, 3)))
    # under an outside mood, a word the font itself knows in that same mood still peaks
    for style in STYLES:
        for lvl in (1, 2):
            A("  ignore sub @B_%s' @MN_%s @cont;" % (tg(style, lvl), style))
            A("  sub @B_%s' @MN_%s by @B_%s;" % (tg(style, lvl), style, tg(style, 3)))
    A('} PEAK;')
    # ANTIC: the two words before a peak lean toward it (2/3, then 1/3)
    A('lookup ANTIC {')
    def peak_of(style):                    # a mood word at full strength, or a face of that mood
        return '[@B_%s%s]' % (tg(style, 3), ' @EMO_' + style if emo.get(style) else '')
    for style in STYLES:                        # "so sad": the intensifier is at full strength too
        pk = peak_of(style)
        A("  sub @Linit' @STRONG space %s by @B_%s;" % (pk, tg(style, 3)))
        for word in ('@N space', 'space'):
            A("  sub @Linit' %s @Linit @STRONG space %s by @B_%s;" % (word, pk, tg(style, 2)))
    for style in STYLES:
        pk = peak_of(style)
        for word in ('@N space', 'space'):
            A("  sub @Linit' %s %s by @B_%s;" % (word, pk, tg(style, 2)))
    for style in STYLES:
        pk = peak_of(style)
        for w1 in ('@N space', 'space'):
            for w2 in ('@Linit @N space', '@Linit space'):
                A("  sub @Linit' %s %s %s by @B_%s;" % (w1, w2, pk, tg(style, 1)))
    A('} ANTIC;')
    # RUSH: a word that hurries leans forward, unless a mood has already claimed it
    A('lookup RUSH {')
    A("  ignore sub @Linit' @UN @cont;")
    A("  sub @Linit' @UN by @B_rush;")
    A('} RUSH;')
    # EXPLODE: word states have done their work; go back to one glyph per letter
    A('lookup EXPLODE1 {')
    for s in strings:
        if len(s) == 2:
            A('  sub %s by %s;' % (node[s], CH[s[1]]))
            if node[s] in quiet:
                A('  sub %s by %s;' % (quiet[node[s]], CH[s[1]]))
    A('} EXPLODE1;')
    big_lookup('EXPLODE', ['sub %s by %s;' % (g, ' '.join(CH[ch] for ch in s[1:]))
                           for s in strings if len(s) > 2
                           for g in [node[s]] + ([quiet[node[s]]] if node[s] in quiet else [])], 1500)
    # curly quotes (ss03): a quote before a letter and not after one opens; any other closes
    A('lookup QUOTE_OPEN {')
    A("  ignore sub [@AL @D] [quotedbl quotesingle]';")
    A("  sub quotedbl' [@AL @D] by quotedblleft;")
    A("  sub quotesingle' [@AL @D] by quoteleft;")
    A('} QUOTE_OPEN;')
    A('lookup QUOTE_CLOSE {')
    A('  sub quotedbl by quotedblright;')
    A('  sub quotesingle by quoteright;')
    A('} QUOTE_CLOSE;')
    # FLOW: a state runs along its word letter by letter, and on into the next
    # word one step weaker (3/3 -> 2/3 -> 1/3 -> neutral)
    A('lookup FLOW {')
    A("  ignore sub @Linit' [@Tm @Sm];")
    A("  sub @S_rush @PLAIN' by @S_rush;")
    for style in STYLES:
        for lvl in (1, 2, 3):
            if style in PARITY:
                cyc = CYCLE[style]
                for i, ph in enumerate(cyc):
                    A("  sub @S_%s @PLAIN' by @S_%s;" % (tg(style, lvl, ph), tg(style, lvl, cyc[(i + 1) % len(cyc)])))
            else:
                A("  sub @S_%s @PLAIN' by @S_%s;" % (tg(style, lvl), tg(style, lvl)))
    for style in STYLES:
        for lvl in (3, 2):
            prev = ' '.join('@S_' + tg(style, lvl, ph) for ph in CYCLE[style]) if style in PARITY \
                else '@S_' + tg(style, lvl)
            prev = '[%s%s]' % (prev, ' @EMO_' + style if lvl == 3 and emo.get(style) else '')
            A("  sub %s space @Linit' by @B_%s;" % (prev, tg(style, lvl - 1)))
            A("  sub %s comma space @Linit' by @B_%s;" % (prev, tg(style, lvl - 1)))
            if lvl == 3:       # between two peaks a word takes the stronger pull, not the weaker
                A("  sub %s space @B_%s' by @B_%s;" % (prev, tg(style, 1), tg(style, 2)))
    A('} FLOW;')
    # STRESS: *a word between asterisks* is said with weight, the way people mark it in plain text.
    # ASIDE: (words in brackets) are said under the breath.
    # Both are states that run letter to letter and word to word until the closing mark.
    A('lookup STRESS {')
    A("  sub asterisk @Linit' by @B_w3;")
    A("  sub @S_w3 @LET' by @S_w3;")
    A("  sub @S_w3 @apos @LET' by @S_w3;")
    A("  sub @S_w3 space @Linit' by @B_w3;")
    A("  sub @S_w3 comma space @Linit' by @B_w3;")
    A('} STRESS;')
    A('lookup ASIDE {')
    A("  sub parenleft @Linit' by @B_hush;")
    A("  sub @S_hush @PLAIN' by @S_hush;")
    A("  sub @S_hush space @Linit' by @B_hush;")
    A("  sub @S_hush comma space @Linit' by @B_hush;")
    A('} ASIDE;')
    # LOUD / TRAIL: the last letters before "!" thicken, before "..." they thin out
    # STRETCH: three or more of the same letter in a row ride a wave
    A('lookup STRETCH {')
    for c in LOWER:
        A("  sub %s' %s %s by %s.wva;" % (c, c, c, c))
        for i, ph in enumerate('abcd'):
            A("  sub %s.wv%s %s' by %s.wv%s;" % (c, ph, c, c, 'abcd'[(i + 1) % 4]))
    A('} STRETCH;')
    # SHOUT: a word in capitals is loud all the way through
    A('lookup SHOUT {')
    A("  sub @UPinit' @UP by @UPloud;")
    A("  sub @UPloud @UP' by @UPloud;")
    A('} SHOUT;')
    A('lookup LOUD {')
    for d, tag in enumerate(('w4', 'w4', 'w3', 'w3', 'w2', 'w1')):      # "!!" carries further back
        for src in ('@LET', '@Linit'):
            A("  sub %s' %sexclam exclam by @B_%s;" % (src, '@AL ' * d, tag))
    for d, tag in enumerate(('w4', 'w3', 'w2', 'w1')):
        for src in ('@LET', '@Linit'):
            A("  sub %s' %sexclam by @B_%s;" % (src, '@AL ' * d, tag))
    A('} LOUD;')
    A('lookup TRAIL {')
    for d, tag in enumerate(('t4', 't3', 't2', 't1')):
        for src in ('@LET', '@Linit'):
            A("  sub %s' %sellipsis by @B_%s;" % (src, '@AL ' * d, tag))
            A("  sub %s' %speriod period by @B_%s;" % (src, '@AL ' * d, tag))
    A('} TRAIL;')

    # HAIR (feature ss04): set any text in the hairline voice.  Capitals fold to lowercase,
    # because the voice is lowercase.  Meant for text set with the other features off.
    A('lookup HAIR {')
    lower_src = [g for g in ghost_src if g not in UPPER]         # capitals are folded by the next rule
    A('  sub [%s] by [%s];' % (' '.join(lower_src), ' '.join('hl.' + g for g in lower_src)))
    A('  sub [%s] by [%s];' % (' '.join(UPPER), ' '.join('hl.' + c for c in LOWER)))
    A('} HAIR;')
    # LAND: the last thing typed in a run is swapped for a twin that answers the KICK axis
    A('lookup LAND {')
    A("  ignore sub @Landable' @Typed;")
    A("  sub @Landable' by @Landed;")
    A('} LAND;')
    # COLOUR (feature ss02): swap mood letters and proofreading marks for their painted twins
    A('lookup COLOUR {')
    A('  sub @MoodPlain by @MoodTint;')
    A('  sub @Tm by @Tmc;')
    A('  sub @Sm by @Smc;')
    A('} COLOUR;')

    # inflection in the baseline (GPOS): letters climb toward a question mark,
    # sad words sink toward their last letter
    for d, dy in enumerate(RISE):
        A('lookup R%d { pos @AL <0 %d 0 0>; } R%d;' % (d, dy, d))
    cls('Q', ['question', 'question.land'])      # the mark may be the landing twin by now
    A('lookup RQ { pos @Q <0 96 0 0>; } RQ;')
    A('lookup RISE {')
    for d in range(len(RISE)):
        A("  pos @AL' lookup R%d %s@Q;" % (d, '@AL ' * d))
    A("  pos @AL @Q' lookup RQ;")
    A('} RISE;')
    for lvl in (1, 2, 3):
        for k in range(5):
            A('lookup DR%d_%d { pos @G_sad%d <0 %d 0 0>; } DR%d_%d;'
              % (lvl, k, lvl, -round(30 * lvl * math.exp(-k / 1.6)), lvl, k))
    A('lookup DROOP {')
    A("  ignore pos @SAD' @SAD @SAD @SAD @SAD @SAD;")
    for k in (4, 3, 2, 1, 0):
        for lvl in (1, 2, 3):
            A("  pos @G_sad%d' lookup DR%d_%d %s;" % (lvl, lvl, k, '@SAD ' * k))
    A('} DROOP;')

    A('feature ss07 {')
    A('  featureNames { name "Reading: a line as the network reads it (words in capitals as words)"; };')
    A('  lookup READ_EMO;')
    A('  lookup CAPS;')
    A('  lookup READ_STRETCH;')
    A('  lookup READ_STRETCH2;')
    A('} ss07;')
    A('feature calt {')
    for name in ['MARK', 'P1'] + ['L%d' % ln for ln in levels] + ['UNKNOWN', 'TYPO', 'SLIPS', 'QA', 'SUMS', 'QUAD', 'TRI', 'BI', 'FACES_SAY', 'EMPATHY', 'PRED',
                                                               'UNPACK1', 'UNPACK']:
        A('  lookup %s;' % name)
    A('} calt;')
    A('feature liga {')
    for name in ['FACES', 'PEAK', 'ANTIC', 'RUSH', 'EXPLODE1', 'EXPLODE', 'FLOW', 'STRESS', 'ASIDE', 'STRETCH', 'SHOUT', 'LOUD', 'TRAIL', 'LAND']:
        A('  lookup %s;' % name)
    A('} liga;')
    for feat, style, lvl in AMBIENT:
        A('feature %s {' % feat)
        A('  featureNames { name "Mood set from outside: %s, %s"; };' % (style, ('one third', 'two thirds')[lvl - 1]))
        A('  lookup AMB_%s;' % feat)
        A('} %s;' % feat)
    A('feature kern {')
    A('  lookup RISE;')
    A('  lookup DROOP;')
    A('} kern;')
    A('feature ss06 {')
    A('  featureNames { name "Network: the word list stands down, a learned network sets the tone"; };')
    A('  lookup NOMOOD;')
    A('} ss06;')
    A('feature ss05 {')
    A('  featureNames { name "Proofreading probe: every mark carries its fix"; };')
    A('  lookup SPELL_I;')
    A('  lookup SPELL;')
    A('} ss05;')
    A('feature ss04 {')
    A('  featureNames { name "Hairline: the reply voice, for your own text"; };')
    A('  lookup HAIR;')
    A('} ss04;')
    A('feature dlig {')
    A('  lookup WIDE_dlig;')
    A('} dlig;')
    A('feature ss03 {')
    A('  featureNames { name "Typographer: curly quotes and long dashes"; };')
    A('  lookup WIDE_ss03;')
    A('  lookup QUOTE_OPEN;')
    A('  lookup QUOTE_CLOSE;')
    A('} ss03;')
    A('feature cv01 {')
    A('  lookup PLAIN_REPLIES;')
    A('} cv01;')
    A('feature ss02 {')
    A('  featureNames { name "Colour: tint mood words, red proofreading wave"; };')
    A('  lookup COLOUR;')
    A('} ss02;')
    A('feature ss01 {')
    A('  featureNames { name "Eager: also guess the next word, after a finished word or a space"; };')
    A('  lookup EAGER4;')
    A('  lookup EAGER3;')
    A('  lookup EAGER2;')
    A('  lookup PRED_AHEAD;')
    A('} ss01;')
    fea_text = '\n'.join(fea) + '\n'
    if os.environ.get('HUNCH_DUMP'):               # for looking at the rules without building the font
        with open(os.environ['HUNCH_DUMP'], 'w') as fh:
            json.dump({'order': order, 'fea': fea_text}, fh)
        raise SystemExit('dumped')

    # ---- tables ----------------------------------------------------------
    fb = FontBuilder(UPM, isTTF=True)
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(glyphs)
    glyf = fb.font['glyf']
    fb.setupHorizontalMetrics({nm: (adv[nm], getattr(glyf[nm], 'xMin', 0)) for nm in order})
    fb.setupHorizontalHeader(ascent=940, descent=-260)
    fb.setupNameTable({
        'copyright': 'Copyright 2026 The Hunch Project Authors',
        'familyName': 'Hunch',
        'styleName': face,
        'uniqueFontIdentifier': 'Hunch-%s;%s' % (face, VERSION),
        'fullName': 'Hunch %s' % face,
        'version': 'Version %s' % VERSION,
        'psName': 'Hunch-%s' % face,
        'description': 'A monospaced face that reads what you type. It replies in hairline (finishes '
                       'words, answers questions, adds small numbers, marks misspellings) and redraws its own '
                       'letters to match the mood and inflection of the text. '
                       'Everything it knows is compiled into its OpenType tables.',
        'licenseDescription': 'This Font Software is licensed under the SIL Open Font License, Version 1.1. '
                              'This license is available with a FAQ at: https://openfontlicense.org',
        'licenseInfoURL': 'https://openfontlicense.org',
    }, mac=False)
    panose = Panose()
    for k in ('bFamilyType', 'bSerifStyle', 'bWeight', 'bProportion', 'bContrast', 'bStrokeVariation',
              'bArmStyle', 'bLetterForm', 'bMidline', 'bXHeight'):
        setattr(panose, k, 0)
    panose.bFamilyType, panose.bSerifStyle, panose.bWeight, panose.bProportion = 2, 11, 5, 9
    fb.setupOS2(version=4, sTypoAscender=940, sTypoDescender=-260, sTypoLineGap=0,
                usWinAscent=940, usWinDescent=260, sxHeight=XH, sCapHeight=CAP,
                achVendID='HNCH', fsSelection=(0x20 if bold else 0x40) | 0x80,
                usWeightClass=700 if bold else 400, usWidthClass=5,
                ulCodePageRange1=0x93,       # Latin 1, Latin 2, Turkish, Baltic
                xAvgCharWidth=W, panose=panose,
                yStrikeoutPosition=275, yStrikeoutSize=int(S * CONTRAST))
    fb.setupPost(isFixedPitch=1, underlinePosition=-58, underlineThickness=int(S * CONTRAST),
                 keepGlyphNames=False)
    fb.font['head'].fontRevision = float(VERSION)
    fb.font['head'].macStyle = 1 if bold else 0
    fb.font['OS/2'].recalcUnicodeRanges(fb.font)

    # ---- motion: axes, and what each glyph does along them ---------------
    zeros = [(0, 0)] * 4                       # the four phantom points: widths never change
    variations = {}
    for name, moves in motion.items():
        tuples = []
        for region, delta in moves:
            if isinstance(delta, tuple):       # a one-component glyph: move the component
                if delta != (0, 0):
                    tuples.append(TupleVariation(region, [delta] + zeros))
            else:
                assert len(delta) == len(glyf[name].coordinates), 'motion for %s does not fit its outline' % name
                tuples.append(TupleVariation(region, list(delta) + zeros))
        variations[name] = tuples
    lean = math.tan(math.radians(14))
    for name in slanted:                       # every drawing leans about the middle of the x-height
        pts = glyf[name].coordinates
        variations.setdefault(name, []).append(
            TupleVariation(SLANT, [(round(lean * (y - 250)), 0) for x, y in pts] + zeros))
    for name, (letter, aside, mark, (x, y)) in PARTS.items():      # (its two parts lean by themselves, each at home)
        if y:
            variations.setdefault(name, []).append(TupleVariation(SLANT, [(0, 0), (round(lean * y), 0)] + zeros))
    # The tone axes of the network move every typed outline into the tone's own face (src/pens.py); or, where a
    # designer has drawn a letter in a tone (design/masters), into that drawing.
    # Composites (word-initial twins, landing twins, the sets used for stress and asides) follow.
    toned = [nm for nm, (codes, els) in GLYPHS.items() if els and nm not in PARTS] + list(MARK_GLYPHS)
    toned += ['%s.o%s' % (c, tag) for tag in ('w1', 'w2', 'w3', 'w4', 't1', 't2', 't3', 't4', 'rush', 'hush') for c in LET]
    drawn, drawn_report = masters(glyf, toned)
    for tone, (taken, refused) in drawn_report.items():
        print('design/masters/%s.ufo: %d letters drawn by hand%s' % (tone, taken, (
            '; left out, their points do not match the default letter: ' + ' '.join(refused)) if refused else ''))
    for name, by_face in pen_faces.items():      # the pens' faces, where no designer has drawn the letter
        for tone, pts in by_face.items():
            drawn.setdefault(name, {}).setdefault(tone, pts)
    clocks = (C_UP, S_UP, S_DN, J_UP, J_DN)
    for name in toned:
        place = LOWER.index(name[0].lower()) if name[0].lower() in LOWER and (len(name) == 1 or name[1] == '.') else len(name)
        variations.setdefault(name, []).extend(
            net.tone_tuples(glyf[name], None if name in MARK_GLYPHS else place, S * outlines.BASE, clocks, drawn.get(name)))
    for name, (letter, aside, mark, to) in PARTS.items():
        xs, ys = zip(*glyf[mark].coordinates)
        middle = ((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2)
        takes = {}
        for _, tone in net.TONES:              # how much further than its place each part goes
            (x, y), (x1, y1) = pens.worn(tone, PARTS[name], middle)
            takes[tone] = ((x - aside, y), (x1 - to[0], y1 - to[1]))
        place = LOWER.index((letter if letter != 'dotlessi' else 'i').lower())
        variations.setdefault(name, []).extend(net.worn_tuples(place, takes, clocks))
    # INKS: every point of a hairline outline moves outward, along the outline's normal, by half the
    # difference between the hairline and a typed stem.  Same points, so it interpolates cleanly;
    # letter shapes at full weight are a little blunter than the drawn ones, which a fast move hides.
    grow = (S * outlines.BASE - draw.GHOST_W) / 2
    for src in ghost_src:
        g = glyf['gh.' + src]
        pts, deltas, start, area = list(g.coordinates), [], 0, 0
        for end in g.endPtsOfContours:
            ring_ = pts[start:end + 1]
            area += sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(ring_, ring_[1:] + ring_[:1]))
            start = end + 1
        side, start = (1 if area > 0 else -1), 0       # which side of the direction of travel is outside
        for end in g.endPtsOfContours:
            ring_ = pts[start:end + 1]
            for j in range(len(ring_)):
                (x0, y0), (x1, y1) = ring_[j - 1], ring_[(j + 1) % len(ring_)]
                length = math.hypot(x1 - x0, y1 - y0) or 1
                deltas.append((round(side * (y1 - y0) / length * grow), round(-side * (x1 - x0) / length * grow)))
            start = end + 1
        variations.setdefault('gh.' + src, []).append(TupleVariation(INK_UP, deltas + zeros))
    # The proofreading wave runs along the word.  A flip (y -> -y) would pass through a flat line
    # with no area, and the mark would blink out; a travelling wave never does.  With the clock in
    # quadrature:  A sin(kx - wt) - A sin(kx)  =  -2A sin(kx) * TIMC  -  A cos(kx) * TIMS.
    pts = glyf['sq'].coordinates
    k, amp = 2 * math.pi / 300, 34.5           # two waves per cell; height of the drawn curve
    variations['sq'] = [
        TupleVariation(C_UP, [(0, round(-2 * amp * math.sin(k * x))) for x, y in pts] + zeros),
        TupleVariation(S_UP, [(0, round(-amp * math.cos(k * x))) for x, y in pts] + zeros),
        TupleVariation(S_DN, [(0, round(amp * math.cos(k * x))) for x, y in pts] + zeros)]
    fb.setupFvar(axes_all, [])
    fb.font['avar'] = net.avar2(NET, [a[0] for a in axes_all])
    for axis in fb.font['fvar'].axes:
        if axis.axisTag != 'slnt':
            axis.flags = 1                     # hidden: these are for motion, not for a font menu
    fb.setupGvar(variations)
    fb.setupStat([dict(tag=tag, name=nm) for tag, lo, df, hi, nm in axes_all if tag != 'slnt']
                 + [dict(tag='slnt', name='Slant', values=[dict(value=0, name='Upright', flags=2)])])
    # HVAR: no advance ever varies, except a reply glyph's along PROB (see PROB above).
    # One block of deltas per reply position, one row per hairline letter.
    hvar = newTable('HVAR')
    hvar.table = ot.HVAR()
    hvar.table.Version = 0x00010000
    blocks = [vb.buildVarData([], [[]], optimize=False)]
    for k in range(MAXA):
        blocks.append(vb.buildVarData([k], [[PROBE_STEP * (i + 1)] for i in range(len(ghost_src))], optimize=False))
    width_of = dict.fromkeys(order, 0)
    for i, src in enumerate(ghost_src):
        for k in range(MAXA):
            for fade in ('', '.f1', '.f2'):
                if 'gh.%s.%d%s' % (src, k, fade) in width_of:
                    width_of['gh.%s.%d%s' % (src, k, fade)] = ((k + 1) << 16) | i
    supports = [tent('PROB', k + 1, PROBE_TOP) for k in range(MAXA)]
    for channel, at in FEEL_AT.items():
        supports.append(tent('PROB', at, PROBE_TOP))
        blocks.append(vb.buildVarData([len(supports) - 1], [[PROBE_STEP * lvl] for lvl in (1, 2, 3, 4)], optimize=False))
        block = len(blocks) - 1
        for tag, names in sets.items():
            if channel in STYLES:
                lvl = int(tag[len(channel)]) if tag.startswith(channel) else 0
            else:
                lvl = FEEL_SETS[channel].index(tag) + 1 if tag in FEEL_SETS[channel] else 0
            for nm in names if lvl else ():
                for twin in (nm, tint_of.get(nm)):
                    if twin and len(nm.split('.')[0]) == 1:      # letters only: an apostrophe has no mood of its own
                        width_of[twin] = (block << 16) | (lvl - 1)
        for nm in emo.get(channel, ()):                  # a typed face is its mood at full strength
            for twin in (nm, tint_of.get(nm)):
                width_of[twin] = (block << 16) | 2
    supports.append(tent('PROB', TOLD_AT, PROBE_TOP))
    blocks.append(vb.buildVarData([len(supports) - 1], [[PROBE_STEP * (k + 1)] for k in range(len(TOLD_BY))],
                                  optimize=False))
    for k, name in enumerate(TOLD_BY):
        width_of[name] = ((len(blocks) - 1) << 16) | k
    for k, ch in enumerate(NO_TIME):                 # what it says when nobody tells it reads back like any reply
        if ch != ' ':
            width_of['lv.no.%d' % k] = ((k + 1) << 16) | ghost_src.index(GH[ch])
    # the network's first layer: a learned weight per hidden unit on every word state, capital, digit
    # and mark.  A marked word weighs what its correct spelling weighs.
    key_of = {node[s]: s.replace('\u2019', "'") for s in strings}
    for i, (t, fix) in enumerate(typos):
        if fix in node:
            key_of['m%d' % i] = fix
    for mark, base in slip_base.items():
        if base in key_of:
            key_of[mark] = key_of[base]
    plain = [nm for nm, (codes, els) in GLYPHS.items()
             if codes and (codes[0] < 128 or nm == 'ellipsis') and nm != 'space' and not chr(codes[0]).islower()]
    key_of.update({nm: nm for nm in plain})
    key_of.update({nm: 'quotesingle' for nm in ('quoteright', 'quoteleft')})      # don’t is read as don't
    key_of.update({c + suffix: 'shout' for c in UPPER for suffix in ('.up', '.up.init')})     # (see CAPS)
    key_of.update({'rd.' + key: 'emo:' + key for key in READ_FACES})                       # (see READ_EMO)
    weighted, net_rows = net.widths(NET, key_of, supports, blocks, width_of)
    hvar.table.VarStore = vb.buildVarStore(vb.buildVarRegionList(supports, [a[0] for a in axes_all]), blocks)
    hvar.table.AdvWidthMap = vb.buildVarIdxMap([width_of[nm] for nm in order], order)
    hvar.table.LsbMap = hvar.table.RsbMap = None
    fb.font['HVAR'] = hvar

    # A hinting program, though nothing in the font is hinted.  A TrueType font with no programs at
    # all (no fpgm, no prep, maxSizeOfInstructions 0) is taken by FreeType, and by Skrifa after it,
    # for one to be auto-hinted; and their auto-hinter, to learn which glyphs belong to which
    # script, walks every substitution GSUB can make.  In a font with a language model in GSUB
    # that is 2 ms, and a browser pays it again for every instance of the font it makes: for every
    # step of a line that moves, every frame of a glide, every step of a letter landing.  With a
    # program present the font counts as hinted by hand, and none of that is set up: a new
    # instance took Chromium 2.7 ms, and takes 0.6.  The program is the usual one of an unhinted
    # font: dropout control on at every size, nothing else (PUSHW 511, SCANCTRL, PUSHB 4, SCANTYPE).
    prep = newTable('prep')
    prep.program = ttProgram.Program()
    prep.program.fromBytecode(bytes([0xB8, 0x01, 0xFF, 0x85, 0xB0, 0x04, 0x8D]))
    fb.font['prep'] = prep
    fb.font['maxp'].maxStackElements = max(getattr(fb.font['maxp'], 'maxStackElements', 0), 2)

    t1 = time.time()
    addOpenTypeFeaturesFromString(fb.font, fea_text)
    t2 = time.time()
    # word order for the network: learned corrections to a word's weights, by what stands before it
    net_order = net.positioning(fb.font, NET, key_of, [a[0] for a in axes_all])
    # and three probes (features ss08, ss09, ss10) that tell a page whether anything in a line moves
    # with the clock, on which clock, and how fast
    moved = net.motion_probe(fb.font, variations, glyf)
    moving = moved['moving']

    # colour layer: later words of a guess are the same hairline, more transparent.
    # Renderers without colour-font support just draw the plain outline.
    if os.environ.get('HUNCH_NO_COLOR') != '1':
        def solid(glyph, index, alpha):
            return {'Format': ot.PaintFormat.PaintGlyph, 'Glyph': glyph,
                    'Paint': {'Format': ot.PaintFormat.PaintSolid, 'PaletteIndex': index, 'Alpha': alpha}}
        # Two kinds of colour glyph, in the two forms of the table.  Safari (CoreText) draws every glyph
        # of the newer form (COLR version 1) as a filled block, and the older form (version 0) as it
        # should; Chromium and Firefox draw both.  So whatever the older form can say is said in it:
        # a letter in a mood (the ink, and over it the mood's hue at some strength) and a misspelling
        # (the ink, and a red wave).  The strength of a hue is in its palette entry.  Only the fading
        # later words of a reply need the newer form, which can fade the text's own colour; Safari
        # draws those plain (feature cv01, which dist/hunch.js turns on there).
        colr = {name: solid(src, 0xFFFF, alpha) for name, (src, alpha) in color.items()}
        palette = [TINT[st_] + (1.0,) for st_ in STYLES] + [WAVE_RED + (1.0,)]
        entry = {}
        def tinted(index, alpha):                  # a palette entry for this colour at this strength
            if index == 0xFFFF:
                assert alpha == 1.0, 'the older form cannot fade the text colour'
                return index
            if (index, alpha) not in entry:
                entry[index, alpha] = len(palette)
                palette.append(palette[index][:3] + (alpha,))
            return entry[index, alpha]
        for name, layers in paints.items():
            colr[name] = [(glyph, tinted(index, alpha)) for glyph, index, alpha in layers]
        # (version None: the font library sorts the glyphs into the two forms itself, and writes version 1)
        fb.font['COLR'] = buildCOLR(colr, glyphMap=fb.font.getReverseGlyphMap())
        fb.font['CPAL'] = buildCPAL([palette])

    ttf = os.path.join(out_dir, 'Hunch-%s.ttf' % face)
    fb.save(ttf)
    f2 = TTFont(ttf)
    f2.flavor = 'woff2'
    woff2 = os.path.join(out_dir, 'Hunch-%s.woff2' % face)
    f2.save(woff2)

    stats = {
        'glyphs': len(order), 'drawn': len(GLYPHS), 'words': len(m.words),
        'prefix_states': len(strings), 'context_states': n_ctx,
        'predictions': len(pred) - sum(1 for nm in st_of if nm in pred) + n_said[0], 'state_glyphs': len(st_of), 'bigram_contexts': len(bi), 'trigram_contexts': len(tri), 'quad_contexts': len(quad), 'eager4_contexts': len(e3),
        'eager_contexts': len(e1) + len(e2) + len(e2_weak), 'answers': len(answers), 'sums': n_sums,
        'typos': len(typos), 'slips': len(slip_rules), 'moods': len(mood), 'moving': sum(1 for v in variations.values() if v), 'redrawn': n_drawn, 'lookups': len(fb.font['GSUB'].table.LookupList.Lookup) + len(fb.font['GPOS'].table.LookupList.Lookup),
        'ttf_bytes': os.path.getsize(ttf), 'woff2_bytes': os.path.getsize(woff2),
        'axes': len(axes_all), 'net_weighted': weighted, 'net_rows': net_rows, 'net_hidden': net.K, 'net_order': net_order, 'clocked': moving,
        'net_tones': len(net.TONES), 'net_reads': len(net.READS), 'drawn_by_hand': {t: n for t, (n, _) in drawn_report.items()},
    }
    build_dir = os.path.join(ROOT, 'build')
    os.makedirs(build_dir, exist_ok=True)
    if not bold:                               # the tools read the Regular's glyph order
        meta_ = {'order': order, 'stats': stats, 'probe': ''.join(GH), 'probe_step': PROBE_STEP,
                 'max_reply': MAXA, 'feel_at': dict(FEEL_AT, told=TOLD_AT),
                 'net': {'keys': key_of, 'hidden': net.HIDDEN, 'tones': [t for t, _ in net.OUTS],       # (every output: the tones, then the readings)
                         'reads': [t for t, _ in net.READS],
                         'trained': bool(NET), 'quiet': net.QUIET, 'moves': net.MOVES,
                         'probe': net.PROBE, 'moved': moved}}
        # build/ for this machine, and dist/ beside the font it describes: a clone can make the pages,
        # run the tests and draw the README's pictures from the fonts it came with, without building them
        for where in (os.path.join(build_dir, 'meta.json'), os.path.join(out_dir, 'hunch-meta.json')):
            with open(where, 'w') as fh:
                json.dump(meta_, fh)
        with open(os.path.join(build_dir, 'hunch.fea'), 'w') as fh:
            fh.write(fea_text)
    if verbose:
        print(json.dumps(stats, indent=1))
        print('outlines+model %.1fs, features %.1fs, total %.1fs' % (t1 - t0, t2 - t1, time.time() - t0))
    return ttf, stats


if __name__ == '__main__':
    build(style='Bold' if 'bold' in [a.lower() for a in sys.argv[1:]] else 'Regular')
