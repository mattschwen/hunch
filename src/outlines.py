"""Skeletons -> TrueType glyph objects."""
import math

from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.cu2quPen import Cu2QuPen

from draw import outline


def shear(k, pivot_y=250, dy=0):
    """Affine: lean by k (tan of the angle) about a line at pivot_y, then lift by dy."""
    return (1, 0, k, 1, -k * pivot_y, dy)


def rotate(deg, cx=300, cy=260, dy=0):
    """Affine: turn by deg about (cx, cy), then lift by dy."""
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return (c, s, -s, c, cx - (c * cx - s * cy), cy - (s * cx + c * cy) + dy)


BASE = 1.0        # weight of the whole face: 1.0 = Regular.  build.py raises it for Bold.
HEAVIEST = 1.66   # a 600-unit cell clogs beyond this


def tt_glyph(elements, style='regular', weight=1.0, soft=False, xform=None):
    if elements and style == 'regular':        # the text face's pen (src/pens.py), so every glyph matches the letters
        import pens
        return pens.single(elements, weight, soft, xform, BASE)
    pen = TTGlyphPen(None)
    if elements:
        if style == 'regular' and BASE != 1.0:
            weight = min(weight * BASE, HEAVIEST)
        sk = outline(elements, style, weight, soft)
        target = TransformPen(pen, xform) if xform else pen
        sk.draw(Cu2QuPen(target, max_err=0.6, reverse_direction=False))
    return pen.glyph()


def notdef_glyph():
    pen = TTGlyphPen(None)
    for (x0, y0, x1, y1), cw in (((90, 0, 510, 700), True), ((160, 66, 440, 634), False)):
        pts = [(x0, y0), (x0, y1), (x1, y1), (x1, y0)]
        if not cw:
            pts.reverse()
        pen.moveTo(pts[0])
        for p in pts[1:]:
            pen.lineTo(p)
        pen.closePath()
    return pen.glyph()
