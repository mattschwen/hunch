"""Quick glyph proof: build an outlines-only font and render a PNG.

usage: python tools/proof.py OUT.png [regular|ghost] [size] [text...]
"""
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from fontTools.fontBuilder import FontBuilder
from PIL import Image, ImageDraw, ImageFont

from draw import W, UPM
from glyphs import GLYPHS
import glyphs_ext  # noqa: F401,E402
from outlines import tt_glyph, notdef_glyph

DEFAULT = [
    'abcdefghijklm', 'nopqrstuvwxyz', 'ABCDEFGHIJKLM', 'NOPQRSTUVWXYZ',
    '0123456789', '.,:;!?\'"`-_+=/\\|', '()[]{}<>*#$%&@~^',
    'hamburgefonstiv', 'The quick brown fox', 'jumps over lazy dog',
]


def build(style, path):
    order = ['.notdef'] + list(GLYPHS)
    glyphs = {'.notdef': notdef_glyph()}
    cmap = {}
    for name, (codes, els) in GLYPHS.items():
        glyphs[name] = tt_glyph(els, style)
        for c in codes:
            cmap[c] = name
    fb = FontBuilder(UPM, isTTF=True)
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(glyphs)
    fb.setupHorizontalMetrics({n: (W, 0) for n in order})
    fb.setupHorizontalHeader(ascent=950, descent=-250)
    fb.setupNameTable({'familyName': 'HunchProof', 'styleName': 'Regular'})
    fb.setupOS2()
    fb.setupPost()
    fb.save(path)


def main():
    out = sys.argv[1]
    style = sys.argv[2] if len(sys.argv) > 2 else 'regular'
    size = int(sys.argv[3]) if len(sys.argv) > 3 else 90
    lines = sys.argv[4:] or DEFAULT
    tmp = os.path.join(tempfile.mkdtemp(), 'proof.ttf')
    build(style, tmp)
    font = ImageFont.truetype(tmp, size)
    lh = int(size * 1.32)
    width = int(max(len(l) for l in lines) * size * 0.6 + size)
    img = Image.new('L', (width, lh * len(lines) + size // 2), 255)
    d = ImageDraw.Draw(img)
    for i, line in enumerate(lines):
        d.text((size // 2, size // 4 + i * lh), line, font=font, fill=0)
    img.save(out)
    print(out, img.size)


if __name__ == '__main__':
    main()
