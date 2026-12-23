"""Hunch letterforms, drawn as centre-line skeletons.

Coordinates are stroke centre lines in font units (1000/em, 600 advance).
A flat stroke that should sit on the baseline has its centre at HH, one that
should touch the x-height at XH - HH, and so on.
"""
from draw import P, st, blob, ring, W, S, CONTRAST

XH, CAP, ASC, DESC, OS = 520, 700, 750, -190, 10
HV = S / 2                 # half a vertical stem
HH = S * CONTRAST / 2      # half a horizontal stroke

yb, yB = HH, HH - OS                   # baseline: flat, round
yx, yX = XH - HH, XH + OS - HH         # x-height: flat, round
yc, yC = CAP - HH, CAP + OS - HH       # cap height: flat, round
ya = ASC - HH                          # ascender flat
yD = DESC - OS + HH                    # descender round

GLYPHS = {}      # name -> (unicode list, elements)


def g(name, *codes):
    def deco(fn):
        GLYPHS[name] = (list(codes), fn())
        return fn
    return deco


XBAND = (-50, 0, 650, XH)      # clip band for x-height diagonals
CBAND = (-50, 0, 650, CAP)     # clip band for cap-height diagonals

# ---------------------------------------------------------------- lowercase
SL, SR = 112, 488          # n-type stems
BL, BR = 96, 504           # round-letter extremes


def bowl_o(xl=BL, xr=BR, b=yB, t=yX, k=None):
    xm, ym = (xl + xr) / 2, (b + t) / 2
    return (P().M(xm, b).C(xl, b, xl, ym, k).C(xl, t, xm, t, k)
            .C(xr, t, xr, ym, k).C(xr, b, xm, b, k).Z())


def bowl_b():      # bowl hanging off a left stem
    return (P().M(SL, 345).C(SL, yX, 306, yX).C(BR, yX, BR, 260)
            .C(BR, yB, 306, yB).C(SL, yB, SL, 175))


def arch_n(x0=SL, x1=SR, branch=335):
    xm = (x0 + x1) / 2 + 6
    return P().M(x0, branch).C(x0, yX, xm, yX).C(x1, yX, x1, 335).L(x1, 0)


@g('a', 0x61)
def _():
    top = P.arc0((120, 325), (120, yX), (292, yX), 0.42).C(SR - 4, yX, SR - 4, 340).L(SR - 4, 0)
    bowl = (P().M(SR - 4, 296).L(275, 296).C(104, 296, 104, 162)
            .C(104, yB, 268, yB).C(SR - 4, yB, SR - 4, 175))
    return [st(top), st(bowl)]


@g('b', 0x62)
def _():
    return [st(P().M(SL, ASC).L(SL, 0)), st(bowl_b())]


@g('c', 0x63)
def _():
    p = (P.arc0((498, 300), (498, yX), (302, yX), 0.40).C(BL, yX, BL, 260)
         .C(BL, yB, 302, yB).Ct(498, yB, 498, 220, 0.60))
    return [st(p)]


@g('d', 0x64)
def _():
    return [st(P().M(W - SL, ASC).L(W - SL, 0)), st(bowl_b().mirror())]


@g('e', 0x65)
def _():
    p = (P().M(BL + 6, 264).L(BR, 264).C(BR, yX, 300, yX).C(BL, yX, BL, 260)
         .C(BL, yB, 302, yB).Ct(500, yB, 500, 215, 0.60))
    return [st(p)]


@g('f', 0x66)
def _():
    return [st(P().M(490, ya).L(405, ya).C(268, ya, 268, 585).L(268, 0)),
            st(P().M(105, yx).L(465, yx))]


@g('g', 0x67)
def _():
    hook = P().M(SR, XH).L(SR, -45).C(SR, yD, 298, yD).Ct(112, yD, 112, -40, 0.55)
    return [st(bowl_b().mirror()), st(hook)]


@g('h', 0x68)
def _():
    return [st(P().M(SL, ASC).L(SL, 0)), st(arch_n())]


@g('i', 0x69)
def _():
    return [st(P().M(160, yx).L(302, yx).L(302, yb)), st(P().M(130, yb).L(474, yb)),
            blob(290, 702, 60)]


@g('j', 0x6A)
def _():
    return [st(P().M(190, yx).L(352, yx).L(352, -45).C(352, yD, 222, yD).L(128, yD)),
            blob(340, 702, 60)]


@g('k', 0x6B)
def _():
    return [st(P().M(120, ASC).L(120, 0)),
            st(P().M(505, 550).L(125, 200), clip=XBAND),
            st(P().M(245, 312).L(520, -30), clip=XBAND)]


@g('l', 0x6C)
def _():
    return [st(P().M(140, ya).L(285, ya).L(285, 170).C(285, yb, 420, yb).L(505, yb))]


@g('m', 0x6D)
def _():
    w = S * 0.93
    a, b, c = 76, 300, 524
    return [st(P().M(a, XH).L(a, 0), w),
            st(P().M(a, 370).C(a, yX, (a + b) / 2 + 3, yX).C(b, yX, b, 370).L(b, 0), w),
            st(P().M(b, 370).C(b, yX, (b + c) / 2 + 3, yX).C(c, yX, c, 370).L(c, 0), w)]


@g('n', 0x6E)
def _():
    return [st(P().M(SL, XH).L(SL, 0)), st(arch_n())]


@g('o', 0x6F)
def _():
    return [st(bowl_o())]


@g('p', 0x70)
def _():
    return [st(P().M(SL, XH).L(SL, DESC)), st(bowl_b())]


@g('q', 0x71)
def _():
    return [st(P().M(W - SL, XH).L(W - SL, DESC)), st(bowl_b().mirror())]


@g('r', 0x72)
def _():
    # a foot and a top serif, as i and l have, so the r fills its cell; the arm ends sooner
    return [st(P().M(112, yx).L(215, yx).L(215, yb)), st(P().M(100, yb).L(410, yb)),
            st(P().M(215, 330).C(215, yX, 390, yX).Ct(540, yX, 540, 360, 0.52))]


def s_path(xl, xr, b, t, ang=-28, t0=0.40, t1=0.60):
    """S built from a top bowl, a spine through the centre and a bottom bowl."""
    import math
    h, wd = t - b, xr - xl
    xm, ym = (xl + xr) / 2 + 2, b + h * 0.512    # spine crosses just above centre
    y1, y2 = t - h * 0.265, b + h * 0.285        # where the bowls hand over to the spine
    r = math.radians(ang)
    dx, dy = math.cos(r) * wd * 0.22, math.sin(r) * wd * 0.22
    a = h * 0.105
    return (P.arc0((xr - 8, t - h * 0.30), (xr - 8, t), (xm, t), t0)
            .C(xl + 10, t, xl + 10, y1)
            .B(xl + 10, y1 - a, xm - dx, ym - dy, xm, ym)
            .B(xm + dx, ym + dy, xr, y2 + a, xr, y2)
            .C(xr, b, xm, b)
            .Ct(xl, b, xl, b + h * 0.32, t1))


@g('s', 0x73)
def _():
    return [st(s_path(122, 482, yB, yX, -27))]


@g('t', 0x74)
def _():
    return [st(P().M(258, 690).L(258, 165).C(258, yb, 390, yb).L(495, yb)),
            st(P().M(95, yx).L(475, yx))]


@g('u', 0x75)
def _():
    return [st(P().M(SL, XH).L(SL, 185).C(SL, yB, 294, yB).C(SR, yB, SR, 185)),
            st(P().M(SR, XH).L(SR, 0))]


@g('v', 0x76)
def _():
    return [st(P().M(84, 560).L(300, 26).L(516, 560), clip=XBAND)]


@g('w', 0x77)
def _():
    return [st(P().M(48, 560).L(170, 24).L(300, 410).L(430, 24).L(552, 560), S * 0.93, clip=XBAND)]


@g('x', 0x78)
def _():
    return [st(P().M(88, -25).L(512, 545), clip=XBAND), st(P().M(88, 545).L(512, -25), clip=XBAND)]


@g('y', 0x79)
def _():
    band = (-50, DESC - 120, 650, XH)          # cut at the x-height only: the hook below is not cut
    # right arm runs on into the tail, which turns into a short hook to the left
    return [st(P().M(84, 560).L(300, 26).L(516, 560), clip=band),
            st(P().M(516, 560).L(265, -60).B(245, -110, 222, yD, 160, yD).L(108, yD), clip=band)]


@g('z', 0x7A)
def _():
    return [st(P().M(60, yx).L(497, yx).L(103, yb).L(545, yb), clip=(72, 0, 530, XH), bar=1.35)]


# ---------------------------------------------------------------- uppercase
@g('A', 0x41)
def _():
    return [st(P().M(68, -20).L(300, 694).L(532, -20), clip=CBAND),
            st(P().M(140, 205).L(460, 205))]


@g('B', 0x42)
def _():
    return [st(P().M(SL, CAP).L(SL, 0)),
            st(P().M(SL, yc).L(285, yc).C(470, yc, 470, 518).C(470, 373, 285, 373).L(SL, 373)),
            st(P().M(285, 373).C(504, 373, 504, 205).C(504, yb, 285, yb).L(SL, yb))]


@g('C', 0x43)
def _():
    return [st(P.arc0((512, 400), (512, yC), (308, yC), 0.40).C(86, yC, 86, 350)
               .C(86, yB, 308, yB).Ct(512, yB, 512, 300, 0.60))]


@g('D', 0x44)
def _():
    return [st(P().M(SL, CAP).L(SL, 0)),
            st(P().M(SL, yc).L(245, yc).C(512, yc, 512, 350).C(512, yb, 245, yb).L(SL, yb))]


@g('E', 0x45)
def _():
    return [st(P().M(500, yc).L(128, yc).L(128, yb).L(500, yb)), st(P().M(128, 362).L(455, 362))]


@g('F', 0x46)
def _():
    return [st(P().M(505, yc).L(138, yc).L(138, 0)), st(P().M(138, 350).L(455, 350))]


@g('G', 0x47)
def _():
    return [st(P.arc0((512, 400), (512, yC), (308, yC), 0.40).C(86, yC, 86, 350)
               .C(86, yB, 305, yB).C(512, yB, 512, 215).L(512, 335).L(315, 335))]


@g('H', 0x48)
def _():
    return [st(P().M(102, CAP).L(102, 0)), st(P().M(498, CAP).L(498, 0)), st(P().M(102, 362).L(498, 362))]


@g('I', 0x49)
def _():
    return [st(P().M(300, yc).L(300, yb)), st(P().M(130, yc).L(470, yc)), st(P().M(130, yb).L(470, yb))]


@g('J', 0x4A)
def _():
    return [st(P().M(215, yc).L(430, yc).L(430, 225).C(430, yB, 255, yB).Ct(78, yB, 78, 230, 0.52))]


@g('K', 0x4B)
def _():
    return [st(P().M(SL, CAP).L(SL, 0)),
            st(P().M(522, 735).L(118, 282), clip=CBAND),
            st(P().M(255, 436).L(530, -28), clip=CBAND)]


@g('L', 0x4C)
def _():
    return [st(P().M(132, CAP).L(132, yb).L(510, yb))]


@g('M', 0x4D)
def _():
    return [st(P().M(86, 0).L(86, CAP).L(300, 255).L(514, CAP).L(514, 0), S * 0.95, clip=CBAND)]


@g('N', 0x4E)
def _():
    return [st(P().M(104, 0).L(104, CAP).L(496, 0).L(496, CAP), clip=(62, 0, 538, CAP))]


@g('O', 0x4F)
def _():
    return [st(bowl_o(84, 516, yB, yC, 0.64))]


@g('P', 0x50)
def _():
    return [st(P().M(SL, CAP).L(SL, 0)),
            st(P().M(SL, yc).L(285, yc).C(504, yc, 504, 482).C(504, 301, 285, 301).L(SL, 301))]


@g('Q', 0x51)
def _():
    return [st(bowl_o(84, 516, yB, yC, 0.64)), st(P().M(325, 175).L(520, -75))]


@g('R', 0x52)
def _():
    return [st(P().M(SL, CAP).L(SL, 0)),
            st(P().M(SL, yc).L(285, yc).C(498, yc, 498, 492).C(498, 321, 285, 321).L(SL, 321)),
            st(P().M(300, 321).L(520, -22), clip=CBAND)]


@g('S', 0x53)
def _():
    return [st(s_path(98, 506, yB, yC, -37))]


@g('T', 0x54)
def _():
    return [st(P().M(58, yc).L(542, yc)), st(P().M(300, yc).L(300, 0))]


@g('U', 0x55)
def _():
    return [st(P().M(100, CAP).L(100, 235).C(100, yB, 300, yB).C(500, yB, 500, 235).L(500, CAP))]


@g('V', 0x56)
def _():
    return [st(P().M(62, 725).L(300, 7).L(538, 725), clip=CBAND)]


@g('W', 0x57)
def _():
    return [st(P().M(36, 725).L(162, 10).L(300, 500).L(438, 10).L(564, 725), S * 0.93, clip=CBAND)]


@g('X', 0x58)
def _():
    return [st(P().M(70, -22).L(530, 722), clip=CBAND), st(P().M(70, 722).L(530, -22), clip=CBAND)]


@g('Y', 0x59)
def _():
    return [st(P().M(60, 725).L(300, 325).L(540, 725), clip=CBAND), st(P().M(300, 325).L(300, 0))]


@g('Z', 0x5A)
def _():
    return [st(P().M(60, yc).L(506, yc).L(94, yb).L(545, yb), clip=(66, 0, 536, CAP), bar=1.35)]


# ---------------------------------------------------------------- figures
@g('zero', 0x30)
def _():
    return [st(bowl_o(100, 500, yB, yC, 0.64)), st(P().M(300, 275).L(300, 425), S * 1.08)]


@g('one', 0x31)
def _():
    return [st(P().M(118, 500).L(312, 692).L(312, 0), clip=(-50, 0, 650, CAP)),
            st(P().M(125, yb).L(495, yb))]


@g('two', 0x32)
def _():
    return [st(P.arc0((108, 505), (108, yC), (292, yC), 0.45).C(486, yC, 486, 498)
               .B(486, 345, 165, 250, 104, yb).L(505, yb), clip=(60, 0, 560, 720))]


@g('three', 0x33)
def _():
    return [st(P.arc0((104, 560), (104, yC), (285, yC), 0.50).C(480, yC, 480, 522)
               .C(480, 374, 300, 374).L(235, 374)),
            st(P().M(300, 374).C(504, 374, 504, 200).C(504, yB, 288, yB).Ct(88, yB, 88, 190, 0.55))]


@g('four', 0x34)
def _():
    return [st(P().M(412, 0).L(412, 694).L(70, 215).L(540, 215), clip=(40, 0, 560, CAP))]


@g('five', 0x35)
def _():
    return [st(P().M(485, yc).L(152, yc).L(134, 338)),
            st(P().M(134, 372).B(190, 420, 245, 443, 305, 443).C(504, 443, 504, 235)
               .C(504, yB, 295, yB).Ct(88, yB, 88, 190, 0.55))]


def six_parts():
    bowl = bowl_o(100, 504, yB, 448)
    top = P.arc0((496, 520), (496, yC), (318, yC), 0.45).C(100, yC, 100, 420).L(100, 235)
    return bowl, top


@g('six', 0x36)
def _():
    bowl, top = six_parts()
    return [st(bowl), st(top)]


@g('seven', 0x37)
def _():
    return [st(P().M(70, yc).L(508, yc).L(232, -20), clip=(66, 0, 548, CAP))]


@g('eight', 0x38)
def _():
    return [st(bowl_o(126, 474, 374, yC)), st(bowl_o(96, 504, yB, 374))]


@g('nine', 0x39)
def _():
    bowl, top = six_parts()
    return [st(bowl.rot180(300, 350)), st(top.rot180(300, 350))]


# ---------------------------------------------------------------- punctuation
DOT = 64


def comma_at(x, y):
    return [blob(x, y, DOT), st(P().M(x + 36, y + 10).B(x + 36, y - 90, x - 5, y - 160, x - 70, y - 195), 56)]


@g('period', 0x2E)
def _():
    return [blob(300, DOT - 4, DOT)]


@g('comma', 0x2C)
def _():
    return comma_at(300, DOT - 4)


@g('colon', 0x3A)
def _():
    return [blob(300, DOT - 4, DOT), blob(300, 430, DOT)]


@g('semicolon', 0x3B)
def _():
    return comma_at(300, DOT - 4) + [blob(300, 430, DOT)]


@g('exclam', 0x21)
def _():
    return [st(P().M(300, CAP).L(300, 225)), blob(300, DOT - 4, DOT)]


@g('question', 0x3F)
def _():
    return [st(P.arc0((112, 520), (112, yC), (290, yC), 0.45).C(482, yC, 482, 512)
               .B(482, 395, 300, 400, 300, 285).L(300, 225)), blob(300, DOT - 4, DOT)]


@g('quotesingle', 0x27)
def _():
    return [st(P().M(300, ASC).L(300, 515))]


@g('quotedbl', 0x22)
def _():
    return [st(P().M(212, ASC).L(212, 515)), st(P().M(388, ASC).L(388, 515))]


@g('grave', 0x60)
def _():
    return [st(P().M(215, 775).L(345, 620))]


@g('quoteright', 0x2019)
def _():
    return comma_at(300, 690)


@g('quoteleft', 0x2018)
def _():
    els = comma_at(300, 690)
    return [els[0].__class__(els[0].path.rot180(300, 628)), st(els[1].path.rot180(300, 628), 56)]


@g('quotedblright', 0x201D)
def _():
    a, b = comma_at(205, 690), comma_at(405, 690)
    return a + b


@g('quotedblleft', 0x201C)
def _():
    out = []
    for x in (195, 395):
        els = comma_at(x, 690)
        out += [els[0].__class__(els[0].path.rot180(x, 628)), st(els[1].path.rot180(x, 628), 56)]
    return out


@g('hyphen', 0x2D)
def _():
    return [st(P().M(135, 275).L(465, 275), bar=1.35)]


@g('endash', 0x2013)
def _():
    return [st(P().M(70, 275).L(530, 275))]


@g('emdash', 0x2014)
def _():
    return [st(P().M(0, 275).L(600, 275))]


@g('underscore', 0x5F)
def _():
    return [st(P().M(0, -95).L(600, -95), bar=1.35)]


@g('plus', 0x2B)
def _():
    return [st(P().M(100, 335).L(500, 335), bar=1.35), st(P().M(300, 135).L(300, 535), bar=1.35)]


@g('equal', 0x3D)
def _():
    return [st(P().M(100, 235).L(500, 235), bar=1.35), st(P().M(100, 435).L(500, 435), bar=1.35)]


@g('slash', 0x2F)
def _():
    return [st(P().M(96, -130).L(504, 810), clip=(-50, -105, 650, 785))]


@g('backslash', 0x5C)
def _():
    return [st(P().M(504, -130).L(96, 810), clip=(-50, -105, 650, 785))]


@g('bar', 0x7C)
def _():
    return [st(P().M(300, -150).L(300, 800))]


@g('parenleft', 0x28)
def _():
    return [st(P().M(410, 800).B(215, 610, 215, 60, 410, -130))]


@g('parenright', 0x29)
def _():
    return [st(P().M(410, 800).B(215, 610, 215, 60, 410, -130).mirror())]


@g('bracketleft', 0x5B)
def _():
    return [st(P().M(425, 757).L(232, 757).L(232, -107).L(425, -107))]


@g('bracketright', 0x5D)
def _():
    return [st(P().M(425, 757).L(232, 757).L(232, -107).L(425, -107).mirror())]


def brace():
    return [P().M(445, 757).C(312, 757, 312, 640).L(312, 440).C(312, 325, 175, 325),
            P().M(175, 325).C(312, 325, 312, 210).L(312, 10).C(312, -107, 445, -107)]


@g('braceleft', 0x7B)
def _():
    return [st(p) for p in brace()]


@g('braceright', 0x7D)
def _():
    return [st(p.mirror()) for p in brace()]


@g('less', 0x3C)
def _():
    return [st(P().M(485, 580).L(120, 335).L(485, 90))]


@g('greater', 0x3E)
def _():
    return [st(P().M(485, 580).L(120, 335).L(485, 90).mirror())]


@g('asterisk', 0x2A)
def _():
    import math
    out = []
    for a in (90, 30, 150):
        dx, dy = 150 * math.cos(math.radians(a)), 150 * math.sin(math.radians(a))
        out.append(st(P().M(300 - dx, 400 - dy).L(300 + dx, 400 + dy), 72, most=84))
    return out


@g('numbersign', 0x23)
def _():
    w = 72
    return [st(P().M(196, 30).L(240, 670), w), st(P().M(360, 30).L(404, 670), w),
            st(P().M(70, 235).L(520, 235), w), st(P().M(80, 465).L(530, 465), w)]


@g('dollar', 0x24)
def _():
    return [st(s_path(104, 500, 62, 638, -36)), st(P().M(300, -85).L(300, 785), 66)]


@g('percent', 0x25)
def _():
    w = 68
    return [st(ring(158, 548, 92, 126), w), st(ring(442, 152, 92, 126), w),
            st(P().M(88, -20).L(512, 720), 72, clip=CBAND)]


@g('ampersand', 0x26)
def _():
    leg = P().M(540, -25).L(205, 470).B(150, 552, 178, yC, 292, yC)
    loop = (P().M(205, 470).B(150, 552, 178, yC, 292, yC)
            .C(410, yC, 410, 562)
            .B(410, 470, 318, 425, 232, 372)
            .B(140, 315, 90, 275, 90, 192)
            .C(90, yB, 262, yB)
            .B(395, yB, 478, 150, 515, 345))
    return [st(leg, clip=(-50, 0, 650, 720), join='round'), st(loop, join='round')]


@g('at', 0x40)
def _():
    w = 70
    inner = bowl_o(218, 432, 150, 470)
    outer = (P().M(432, 470).L(432, 215).C(432, 150, 490, 150).C(548, 150, 548, 250).L(548, 400)
             .C(548, 705, 300, 705).C(52, 705, 52, 310).C(52, -85, 300, -85).Ct(470, -85, 470, 40, 0.55))
    return [st(inner, w, most=70), st(outer, w, join='round', most=70)]


@g('asciitilde', 0x7E)
def _():
    return [st(P().M(95, 285).B(160, 420, 245, 405, 300, 338).B(355, 270, 440, 255, 505, 390))]


@g('asciicircum', 0x5E)
def _():
    return [st(P().M(140, 380).L(300, 690).L(460, 380), clip=(-50, 380, 650, 720))]


@g('ellipsis', 0x2026)
def _():
    return [blob(105, 48, 52), blob(300, 48, 52), blob(495, 48, 52)]


@g('bullet', 0x2022)
def _():
    return [blob(300, 335, 92)]


@g('periodcentered', 0xB7)
def _():
    return [blob(300, 335, DOT)]


@g('space', 0x20, 0xA0)
def _():
    return []


@g('arrowright', 0x2192)
def _():
    return [st(P().M(85, 335).L(500, 335)), st(P().M(345, 500).L(512, 335).L(345, 170), clip=(-50, 100, 515, 570))]


def squiggle():
    """One cell of the proofreading mark: a wave that tiles left to right."""
    y, a, p = -118, 46, P().M(0, -118)
    for i in range(4):
        x0, s = i * 150, (1 if i % 2 == 0 else -1)
        p.B(x0 + 55, y + s * a, x0 + 95, y + s * a, x0 + 150, y)
    return [st(p, 34)]
