"""Hunch extended character set: accented Latin, extra letters and symbols.

Import this after `glyphs`; it adds its glyphs to the same GLYPHS table.
Accented letters are the base letter's skeleton plus a mark skeleton, so they
follow any change to the base letter.
"""
from glyphs import *                                                     # noqa: F401,F403
from glyphs import (g, GLYPHS, bowl_o, arch_n, s_path, comma_at, DOT, XBAND, CBAND, SL, SR, BL, BR,
                    yb, yB, yx, yX, yc, yC, ya, yD, HH, HV, XH, CAP, ASC, DESC, bowl_b)
from draw import P, st, blob, ring, W, S, CONTRAST, Stroke, Fill

MW = 70            # stroke of an accent mark
CAP_LIFT = 163     # how far a mark moves up to sit on a capital
CAP_FLAT = 0.82    # and how much flatter it gets there


# ---------------------------------------------------------------- element helpers
def _xf(els, fn, w=None):
    out = []
    for el in els:
        if isinstance(el, Fill):
            out.append(Fill(el.path.map(fn)))
            continue
        clip = None
        if el.clip:
            (x0, y0), (x1, y1) = fn((el.clip[0], el.clip[1])), fn((el.clip[2], el.clip[3]))
            clip = (min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1))
        out.append(Stroke(el.path.map(fn), el.w if w is None else w, clip, el.join, el.most, el.bar))
    return out


def move(els, dx=0, dy=0):
    return _xf(els, lambda p: (p[0] + dx, p[1] + dy))


def scaled(els, sx, sy, ox=0, oy=0, w=None):
    return _xf(els, lambda p: (ox + (p[0] - ox) * sx, oy + (p[1] - oy) * sy), w)


def flipped(els, cx, cy):
    return _xf(els, lambda p: (2 * cx - p[0], 2 * cy - p[1]))


def mirrored(els, axis=W / 2):
    return _xf(els, lambda p: (2 * axis - p[0], p[1]))


def base(name):
    return list(GLYPHS[name][1])


def reg(name, code, els):
    codes = code if isinstance(code, (list, tuple)) else [code]
    g(name, *codes)(lambda: els)


# The letters that are another letter and a mark, as the font puts them together: name -> (letter, how far it moves
# to the side, mark, how far the mark moves).  A mark is drawn once in every tone (src/pens.py), and the letters that
# wear it place it, so an accented letter takes every tone its letter takes, and a designer's drawing of the letter
# with it.  The same letters stand in GLYPHS as whole skeletons, for whoever wants the drawing in one piece.
PARTS, MARK_GLYPHS = {}, {}
# Drawn in the marks' lighter pens too, for they are as small or as close: at a letter's weight their parts run together.
LIGHT = ('approxequal', 'plusminus', 'section', 'trademark', 'onesuperior', 'twosuperior', 'threesuperior',
         'onequarter', 'onehalf', 'threequarters', 'perthousand', 'dieresis', 'macron', 'acute', 'cedilla', 'circumflex',
         'caron', 'breve', 'dotaccent', 'ring', 'ogonek', 'tilde', 'hungarumlaut')


def wear(name, code, letter, mark, els, dx=0, dy=0, aside=0):
    """A letter wearing a mark.  els: the mark's skeleton at home; dx, dy: from there to its place on this letter."""
    MARK_GLYPHS.setdefault(mark, els)
    PARTS[name] = (letter, aside, mark, (dx, dy))
    reg(name, code, (move(base(letter), aside) if aside else base(letter)) + move(MARK_GLYPHS[mark], dx, dy))


# ---------------------------------------------------------------- marks (drawn for lowercase, centred on x = 300)
def m_grave():
    return [st(P().M(214, 760).L(322, 630), MW)]


def m_acute():
    return [st(P().M(386, 760).L(278, 630), MW)]


def m_circumflex():
    return [st(P().M(184, 624).L(300, 750).L(416, 624), MW, clip=(-50, 590, 650, 770))]


def m_caron():
    return [st(P().M(184, 760).L(300, 634).L(416, 760), MW, clip=(-50, 614, 650, 800))]


def m_tilde():
    return [st(P().M(170, 652).B(214, 748, 266, 742, 300, 697).B(334, 652, 386, 646, 430, 742), 64)]


def m_dieresis():
    return [blob(210, 697, 50), blob(390, 697, 50)]


def m_ring():
    return [st(ring(300, 706, 60, 60), 52)]


def m_macron():
    return [st(P().M(182, 694).L(418, 694), MW)]


def m_breve():
    return [st(P().M(190, 768).C(190, 642, 300, 642).C(410, 642, 410, 768), 64)]


def m_dot():
    return [blob(300, 700, 56)]


def m_hungarumlaut():
    return [st(P().M(318, 760).L(226, 630), 64), st(P().M(456, 760).L(364, 630), 64)]


def m_commaabove():
    return [st(P().M(282, 762).L(318, 628), 62)]


MARKS = {'grave': m_grave, 'acute': m_acute, 'circumflex': m_circumflex, 'caron': m_caron, 'tilde': m_tilde,
         'dieresis': m_dieresis, 'ring': m_ring, 'macron': m_macron, 'breve': m_breve, 'dotaccent': m_dot,
         'hungarumlaut': m_hungarumlaut, 'commaabove': m_commaabove}


def above(mark, cx=300, cap=False):
    els = MARKS[mark]()
    if cap:
        els = move(scaled(els, 1, CAP_FLAT, 300, 625), 0, CAP_LIFT)
    return move(els, cx - 300)


def cedilla(cx=300):
    return move([st(P().M(300, 24).L(300, -50).C(364, -50, 364, -108).C(364, -166, 300, -166).L(240, -166), 58)],
                cx - 300)


def ogonek(x):
    return [st(P().M(x + 14, 28).B(x - 60, -28, x - 86, -150, x + 34, -150), 58)]


def commabelow(cx=300):
    return [st(P().M(cx + 18, -64).L(cx - 22, -184), 62)]


def tick(x, top):
    """The apostrophe form a caron takes beside a tall letter."""
    return [st(P().M(x + 12, top).L(x - 12, top - 145), 60)]


# ---------------------------------------------------------------- new base letters
reg('dotlessi', 0x131, [st(P().M(160, yx).L(302, yx).L(302, yb)), st(P().M(130, yb).L(474, yb))])


def _ae():
    w = S * 0.84
    return [st(P.arc0((74, 330), (74, yX), (186, yX), 0.42).C(300, yX, 300, 380).L(300, 135)
               .C(300, yB, 416, yB).Ct(534, yB, 534, 215, 0.60), w),
            st(P().M(300, 290).L(190, 290).C(68, 290, 68, 160).C(68, yB, 186, yB).C(300, yB, 300, 165), w),
            st(P().M(300, 272).L(532, 272).C(532, yX, 416, yX).C(300, yX, 300, 380), w)]


reg('ae', 0xE6, _ae())


def _AE():
    w = S * 0.9
    return [st(P().M(40, -20).L(296, 722), w, clip=CBAND, most=92),
            st(P().M(545, yc).L(304, yc).L(304, yb).L(545, yb), w, most=92),
            st(P().M(304, 362).L(508, 362), w, most=92),
            st(P().M(140, 205).L(304, 205), w, most=92)]


reg('AE', 0xC6, _AE())


def _oe():
    w = S * 0.88
    return [st(bowl_o(62, 306, yB, yX), w),
            st(P().M(306, 268).L(536, 268).C(536, yX, 421, yX).C(306, yX, 306, 260)
               .C(306, yB, 421, yB).Ct(538, yB, 538, 215, 0.60), w)]


reg('oe', 0x153, _oe())


def _OE():
    w = S * 0.9
    return [st(P().M(548, yc).L(236, yc).C(52, yc, 52, 350).C(52, yb, 236, yb).L(548, yb), w),
            st(P().M(306, yc).L(306, yb), w),
            st(P().M(306, 362).L(510, 362), w)]


reg('OE', 0x152, _OE())
reg('oslash', 0xF8, base('o') + [st(P().M(118, -42).L(482, 562), 60)])
reg('Oslash', 0xD8, base('O') + [st(P().M(98, -52).L(502, 752), 62)])


def _germandbls():
    return [st(P().M(112, 0).L(112, 560).C(112, ya, 268, ya).C(424, ya, 424, 578).C(424, 448, 292, 420)),
            st(P().M(262, 416).L(322, 416).C(506, 416, 506, 222).C(506, yB, 326, yB).L(232, yB))]


reg('germandbls', 0xDF, _germandbls())
reg('eth', 0xF0, [st(bowl_o(96, 504, yB, 448)),
                  st(P().M(176, 722).B(336, 690, 504, 566, 504, 235)),
                  st(P().M(222, 602).L(396, 704), 60)])
reg('Eth', 0xD0, base('D') + [st(P().M(22, 362).L(292, 362), 74)])
reg('Dcroat', 0x110, base('D') + [st(P().M(22, 362).L(292, 362), 74)])
reg('dcroat', 0x111, base('d') + [st(P().M(330, 628).L(578, 628), 66)])
reg('thorn', 0xFE, [st(P().M(SL, ASC).L(SL, DESC)), st(bowl_b())])
reg('Thorn', 0xDE, [st(P().M(SL, CAP).L(SL, 0)),
                    st(P().M(SL, 548).L(285, 548).C(504, 548, 504, 374).C(504, 200, 285, 200).L(SL, 200))])
reg('lslash', 0x142, base('l') + [st(P().M(160, 318).L(410, 468), 64)])
reg('Lslash', 0x141, base('L') + [st(P().M(20, 286).L(270, 436), 70)])

# ---------------------------------------------------------------- accented letters
# (name, codepoint, base, mark, centre of the mark)
ABOVE = [
    ('agrave', 0xE0, 'a', 'grave'), ('aacute', 0xE1, 'a', 'acute'), ('acircumflex', 0xE2, 'a', 'circumflex'),
    ('atilde', 0xE3, 'a', 'tilde'), ('adieresis', 0xE4, 'a', 'dieresis'), ('aring', 0xE5, 'a', 'ring'),
    ('amacron', 0x101, 'a', 'macron'), ('abreve', 0x103, 'a', 'breve'),
    ('cacute', 0x107, 'c', 'acute'), ('ccaron', 0x10D, 'c', 'caron'),
    ('egrave', 0xE8, 'e', 'grave'), ('eacute', 0xE9, 'e', 'acute'), ('ecircumflex', 0xEA, 'e', 'circumflex'),
    ('edieresis', 0xEB, 'e', 'dieresis'), ('emacron', 0x113, 'e', 'macron'), ('edotaccent', 0x117, 'e', 'dotaccent'),
    ('ecaron', 0x11B, 'e', 'caron'),
    ('gbreve', 0x11F, 'g', 'breve'), ('gcommaaccent', 0x123, 'g', 'commaabove'),
    ('igrave', 0xEC, 'dotlessi', 'grave'), ('iacute', 0xED, 'dotlessi', 'acute'),
    ('icircumflex', 0xEE, 'dotlessi', 'circumflex'), ('idieresis', 0xEF, 'dotlessi', 'dieresis'),
    ('imacron', 0x12B, 'dotlessi', 'macron'),
    ('ntilde', 0xF1, 'n', 'tilde'), ('nacute', 0x144, 'n', 'acute'), ('ncaron', 0x148, 'n', 'caron'),
    ('ograve', 0xF2, 'o', 'grave'), ('oacute', 0xF3, 'o', 'acute'), ('ocircumflex', 0xF4, 'o', 'circumflex'),
    ('otilde', 0xF5, 'o', 'tilde'), ('odieresis', 0xF6, 'o', 'dieresis'), ('omacron', 0x14D, 'o', 'macron'),
    ('ohungarumlaut', 0x151, 'o', 'hungarumlaut'),
    ('racute', 0x155, 'r', 'acute', 335), ('rcaron', 0x159, 'r', 'caron', 335),
    ('sacute', 0x15B, 's', 'acute'), ('scaron', 0x161, 's', 'caron'),
    ('ugrave', 0xF9, 'u', 'grave'), ('uacute', 0xFA, 'u', 'acute'), ('ucircumflex', 0xFB, 'u', 'circumflex'),
    ('udieresis', 0xFC, 'u', 'dieresis'), ('umacron', 0x16B, 'u', 'macron'), ('uring', 0x16F, 'u', 'ring'),
    ('uhungarumlaut', 0x171, 'u', 'hungarumlaut'),
    ('yacute', 0xFD, 'y', 'acute'), ('ydieresis', 0xFF, 'y', 'dieresis'),
    ('zacute', 0x17A, 'z', 'acute'), ('zdotaccent', 0x17C, 'z', 'dotaccent'), ('zcaron', 0x17E, 'z', 'caron'),
    # capitals
    ('Agrave', 0xC0, 'A', 'grave'), ('Aacute', 0xC1, 'A', 'acute'), ('Acircumflex', 0xC2, 'A', 'circumflex'),
    ('Atilde', 0xC3, 'A', 'tilde'), ('Adieresis', 0xC4, 'A', 'dieresis'), ('Aring', 0xC5, 'A', 'ring'),
    ('Amacron', 0x100, 'A', 'macron'), ('Abreve', 0x102, 'A', 'breve'),
    ('Cacute', 0x106, 'C', 'acute', 308), ('Ccaron', 0x10C, 'C', 'caron', 308), ('Dcaron', 0x10E, 'D', 'caron', 290),
    ('Egrave', 0xC8, 'E', 'grave', 312), ('Eacute', 0xC9, 'E', 'acute', 312),
    ('Ecircumflex', 0xCA, 'E', 'circumflex', 312), ('Edieresis', 0xCB, 'E', 'dieresis', 312),
    ('Emacron', 0x112, 'E', 'macron', 312), ('Edotaccent', 0x116, 'E', 'dotaccent', 312),
    ('Ecaron', 0x11A, 'E', 'caron', 312),
    ('Gbreve', 0x11E, 'G', 'breve', 308),
    ('Igrave', 0xCC, 'I', 'grave'), ('Iacute', 0xCD, 'I', 'acute'), ('Icircumflex', 0xCE, 'I', 'circumflex'),
    ('Idieresis', 0xCF, 'I', 'dieresis'), ('Imacron', 0x12A, 'I', 'macron'), ('Idotaccent', 0x130, 'I', 'dotaccent'),
    ('Lacute', 0x139, 'L', 'acute', 150),
    ('Ntilde', 0xD1, 'N', 'tilde'), ('Nacute', 0x143, 'N', 'acute'), ('Ncaron', 0x147, 'N', 'caron'),
    ('Ograve', 0xD2, 'O', 'grave'), ('Oacute', 0xD3, 'O', 'acute'), ('Ocircumflex', 0xD4, 'O', 'circumflex'),
    ('Otilde', 0xD5, 'O', 'tilde'), ('Odieresis', 0xD6, 'O', 'dieresis'), ('Omacron', 0x14C, 'O', 'macron'),
    ('Ohungarumlaut', 0x150, 'O', 'hungarumlaut'),
    ('Racute', 0x154, 'R', 'acute', 290), ('Rcaron', 0x158, 'R', 'caron', 290),
    ('Sacute', 0x15A, 'S', 'acute'), ('Scaron', 0x160, 'S', 'caron'), ('Tcaron', 0x164, 'T', 'caron'),
    ('Ugrave', 0xD9, 'U', 'grave'), ('Uacute', 0xDA, 'U', 'acute'), ('Ucircumflex', 0xDB, 'U', 'circumflex'),
    ('Udieresis', 0xDC, 'U', 'dieresis'), ('Umacron', 0x16A, 'U', 'macron'), ('Uring', 0x16E, 'U', 'ring'),
    ('Uhungarumlaut', 0x170, 'U', 'hungarumlaut'),
    ('Yacute', 0xDD, 'Y', 'acute'), ('Ydieresis', 0x178, 'Y', 'dieresis'),
    ('Zacute', 0x179, 'Z', 'acute'), ('Zdotaccent', 0x17B, 'Z', 'dotaccent'), ('Zcaron', 0x17D, 'Z', 'caron'),
]
for name, code, b, mark, *cx in ABOVE:
    wear(name, code, b, 'mk.' + mark + ('.cap' if b.isupper() else ''), above(mark, cap=b.isupper()), (cx[0] if cx else 300) - 300)

# an acute on the tall l sits where a capital's would
wear('lacute', 0x13A, 'l', 'mk.acute.cap', above('acute', cap=True), -44, 18)
# carons beside tall letters
wear('dcaron', 0x10F, 'd', 'mk.tick', tick(420, 752), 140, aside=-50)
wear('tcaron', 0x165, 't', 'mk.tick', tick(420, 752), 0, 10)
wear('lcaron', 0x13E, 'l', 'mk.tick', tick(420, 752))
wear('Lcaron', 0x13D, 'L', 'mk.tick', tick(420, 752), -120, -47)

# marks below
BELOW = [
    ('ccedilla', 0xE7, 'c', cedilla, 306), ('Ccedilla', 0xC7, 'C', cedilla, 310),
    ('scedilla', 0x15F, 's', cedilla, 300), ('Scedilla', 0x15E, 'S', cedilla, 302),
    ('tcommaaccent', 0x163, 't', commabelow, 375), ('Tcommaaccent', 0x162, 'T', commabelow, 300),
    ('uni021B', 0x21B, 't', commabelow, 375), ('uni021A', 0x21A, 'T', commabelow, 300),
    ('scommaaccent', 0x219, 's', commabelow, 300), ('Scommaaccent', 0x218, 'S', commabelow, 302),
    ('kcommaaccent', 0x137, 'k', commabelow, 300), ('Kcommaaccent', 0x136, 'K', commabelow, 300),
    ('lcommaaccent', 0x13C, 'l', commabelow, 385), ('Lcommaaccent', 0x13B, 'L', commabelow, 320),
    ('ncommaaccent', 0x146, 'n', commabelow, 300), ('Ncommaaccent', 0x145, 'N', commabelow, 300),
    ('rcommaaccent', 0x157, 'r', commabelow, 185), ('Rcommaaccent', 0x156, 'R', commabelow, 300),
    ('Gcommaaccent', 0x122, 'G', commabelow, 305),
    ('aogonek', 0x105, 'a', ogonek, 484), ('Aogonek', 0x104, 'A', ogonek, 520),
    ('eogonek', 0x119, 'e', ogonek, 405), ('Eogonek', 0x118, 'E', ogonek, 470),
    ('iogonek', 0x12F, 'i', ogonek, 335), ('Iogonek', 0x12E, 'I', ogonek, 335),
    ('uogonek', 0x173, 'u', ogonek, 490), ('Uogonek', 0x172, 'U', ogonek, 345),
]
for name, code, b, mark, x in BELOW:
    wear(name, code, b, 'mk.' + mark.__name__, mark(300), x - 300)

# the marks on their own
reg('dieresis', 0xA8, above('dieresis'))
reg('macron', 0xAF, above('macron'))
reg('acute', 0xB4, above('acute'))
reg('cedilla', 0xB8, cedilla())
reg('circumflex', 0x2C6, above('circumflex'))
reg('caron', 0x2C7, above('caron'))
reg('breve', 0x2D8, above('breve'))
reg('dotaccent', 0x2D9, above('dotaccent'))
reg('ring', 0x2DA, above('ring'))
reg('ogonek', 0x2DB, ogonek(300))
reg('tilde', 0x2DC, above('tilde'))
reg('hungarumlaut', 0x2DD, above('hungarumlaut'))

# ---------------------------------------------------------------- symbols
reg('exclamdown', 0xA1, [blob(300, 460, DOT), st(P().M(300, 292).L(300, -180))])
reg('questiondown', 0xBF, flipped(base('question'), 300, 262))
reg('cent', 0xA2, base('c') + [st(P().M(300, -95).L(300, 615), 60)])
reg('sterling', 0xA3, [st(P.arc0((488, 520), (488, yC), (352, yC), 0.35).C(216, yC, 216, 520).L(216, yb)),
                       st(P().M(92, yb).L(512, yb)),
                       st(P().M(92, 356).L(418, 356), 72)])
reg('yen', 0xA5, base('Y') + [st(P().M(135, 300).L(465, 300), 64), st(P().M(135, 168).L(465, 168), 64)])
reg('Euro', 0x20AC, [st(P.arc0((522, 420), (522, yC), (335, yC), 0.40).C(136, yC, 136, 350)
                        .C(136, yB, 335, yB).Ct(522, yB, 522, 300, 0.60)),
                     st(P().M(36, 425).L(408, 425), 64), st(P().M(36, 280).L(385, 280), 64)])
reg('brokenbar', 0xA6, [st(P().M(300, 800).L(300, 400)), st(P().M(300, 250).L(300, -150))])
reg('section', 0xA7, [st(s_path(150, 452, 262, 706, -30), 66), st(s_path(150, 452, -38, 406, -30), 66)])
reg('copyright', 0xA9, [st(ring(300, 350, 252, 268), 50),
                        st(P.arc0((402, 400), (402, 488), (308, 488), 0.40).C(204, 488, 204, 350)
                           .C(204, 212, 308, 212).Ct(402, 212, 402, 300, 0.60), 50)])
reg('registered', 0xAE, [st(ring(300, 350, 252, 268), 50),
                         st(P().M(228, 218).L(228, 482), 50),
                         st(P().M(228, 482).L(312, 482).C(390, 482, 390, 414).C(390, 346, 312, 346).L(228, 346), 50),
                         st(P().M(312, 346).L(396, 218), 50)])
reg('trademark', 0x2122, [st(P().M(30, 668).L(258, 668), 54), st(P().M(144, 668).L(144, 380), 54),
                          st(P().M(332, 380).L(332, 695).L(449, 470).L(566, 695).L(566, 380), 52,
                             clip=(-50, 380, 650, 695))])
reg('ordfeminine', 0xAA, move(scaled(base('a'), 0.58, 0.58, 300, 0, w=60), 0, 395))
reg('ordmasculine', 0xBA, move(scaled(base('o'), 0.58, 0.58, 300, 0, w=60), 0, 395))
reg('guillemotleft', 0xAB, [st(P().M(292, 478).L(128, 292).L(292, 106), 70),
                            st(P().M(486, 478).L(322, 292).L(486, 106), 70)])
reg('guillemotright', 0xBB, mirrored(base('guillemotleft')))
reg('guilsinglleft', 0x2039, [st(P().M(392, 478).L(224, 292).L(392, 106), 74)])
reg('guilsinglright', 0x203A, mirrored(base('guilsinglleft')))
reg('logicalnot', 0xAC, [st(P().M(100, 400).L(500, 400).L(500, 205))])
reg('degree', 0xB0, [st(ring(300, 572, 94, 108), 62)])
reg('plusminus', 0xB1, [st(P().M(100, 405).L(500, 405)), st(P().M(300, 222).L(300, 588)),
                        st(P().M(100, 92).L(500, 92))])
reg('multiply', 0xD7, [st(P().M(138, 173).L(462, 497)), st(P().M(138, 497).L(462, 173))])
reg('divide', 0xF7, [st(P().M(100, 335).L(500, 335)), blob(300, 540, 56), blob(300, 130, 56)])
reg('minus', 0x2212, [st(P().M(100, 335).L(500, 335))])
reg('mu', 0xB5, base('u') + [st(P().M(SL, 200).L(SL, DESC))])
reg('paragraph', 0xB6, [Fill(P().M(336, 700).L(252, 700).C(58, 700, 58, 512).C(58, 324, 252, 324).L(336, 324).Z()),
                        st(P().M(336, yc).L(520, yc), 74),
                        st(P().M(336, 700).L(336, -110), 70), st(P().M(474, 700).L(474, -110), 70)])


def small(digit, k, ox, w):
    """A digit made small.  Its strokes are cut at the baseline as the large one's are; the top is left open, or the
    start of a 2, which is close to it at this size, is cut along it into a hair."""
    els = scaled(base(digit), k, k, ox, 0, w=w)
    for el in els:
        if el.clip and digit == 'two':
            el.clip = el.clip[:3] + (el.clip[3] + 200,)
    return els


def superior(digit):
    return move(small(digit, 0.56, 300, 58), 0, 312)


reg('onesuperior', 0xB9, superior('one'))
reg('twosuperior', 0xB2, superior('two'))
reg('threesuperior', 0xB3, superior('three'))


def fraction(top, bottom):
    num = move(small(top, 0.45, 0, 50), 14, 388)
    den = move(small(bottom, 0.45, 0, 50), 318, 0)
    return num + den + [st(P().M(118, -20).L(482, 720), 52, clip=CBAND)]


reg('onequarter', 0xBC, fraction('one', 'four'))
reg('onehalf', 0xBD, fraction('one', 'two'))
reg('threequarters', 0xBE, fraction('three', 'four'))
reg('quotesinglbase', 0x201A, comma_at(300, DOT - 4))
reg('quotedblbase', 0x201E, comma_at(205, DOT - 4) + comma_at(405, DOT - 4))
reg('dagger', 0x2020, [st(P().M(300, 745).L(300, -125), 76), st(P().M(138, 505).L(462, 505), 76)])
reg('daggerdbl', 0x2021, [st(P().M(300, 745).L(300, -125), 76), st(P().M(138, 505).L(462, 505), 76),
                          st(P().M(138, 148).L(462, 148), 76)])
reg('perthousand', 0x2030, [st(ring(128, 558, 76, 112), 52), st(ring(338, 142, 64, 112), 50),
                            st(ring(502, 142, 64, 112), 50),
                            st(P().M(56, -20).L(408, 720), 56, clip=CBAND)])
reg('minute', 0x2032, [st(P().M(332, 752).L(270, 522), 70)])
reg('second', 0x2033, [st(P().M(252, 752).L(190, 522), 68), st(P().M(410, 752).L(348, 522), 68)])

# arrows and comparisons
reg('arrowleft', 0x2190, mirrored(base('arrowright')))
reg('arrowup', 0x2191, [st(P().M(300, 20).L(300, 648)),
                        st(P().M(136, 474).L(300, 652).L(464, 474), clip=(-50, 100, 650, 656))])
reg('arrowdown', 0x2193, [st(P().M(300, 650).L(300, 22)),
                          st(P().M(136, 196).L(300, 18).L(464, 196), clip=(-50, 14, 650, 600))])
reg('arrowboth', 0x2194, [st(P().M(92, 335).L(508, 335), 76),
                          st(P().M(208, 462).L(86, 335).L(208, 208), 76, clip=(84, 100, 650, 570)),
                          st(P().M(392, 462).L(514, 335).L(392, 208), 76, clip=(-50, 100, 516, 570))])
reg('lessequal', 0x2264, [st(P().M(484, 616).L(122, 402).L(484, 188)), st(P().M(118, 56).L(488, 56))])
reg('greaterequal', 0x2265, mirrored(base('lessequal')))
reg('notequal', 0x2260, base('equal') + [st(P().M(186, 58).L(414, 612), 70)])
reg('approxequal', 0x2248, move(base('asciitilde'), 0, 105) + move(base('asciitilde'), 0, -105))
# one line from the middle round both loops and back, left open: closed, it has the inside of one loop on the outside of
# the other, and both come out filled (they were, until 5.72)
reg('infinity', 0x221E, [st(P().M(300, 335).B(346, 400, 393, 466, 442, 466).B(502, 466, 546, 402, 546, 335)
                            .B(546, 268, 502, 204, 442, 204).B(393, 204, 346, 270, 300, 335)
                            .B(254, 400, 207, 466, 158, 466).B(98, 466, 54, 402, 54, 335)
                            .B(54, 268, 98, 204, 158, 204).B(207, 204, 254, 270, 300, 335), 70)])
