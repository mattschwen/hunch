"""The picture a link to the site shows when it is shared: dist/preview.png, 1200 by 630.

Drawn from the font itself, without a browser, by the renderer of tools/film.py: so the hairline
reply, the wave under the slip and the tinted mood letters in it are the font's own, as built.
In the colours the site starts in (DEFAULT in tools/colours.py).

    python tools/preview.py
"""
import os

from PIL import Image, ImageDraw

import colours
import film

W, H, EDGE = 1200, 630, 76


def line(img, text, size, baseline, plain=False, x=EDGE):
    film.SIZE = size                 # the renderer draws at one size at a time
    film.draw_line(img, text, baseline, {}, (), x=x, plain=plain)


def main():
    ss = film.SS
    start = colours.start()
    rgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
    film.PAPER, film.INK, rule = rgb(start[2]), rgb(start[4]), rgb(start[6])
    film.TINT = dict((mood, rgb(c)) for mood, c in colours.moods(start).items())
    img = Image.new('RGB', (W * ss, H * ss), film.PAPER)
    draw = ImageDraw.Draw(img)
    line(img, 'A TYPEFACE WITH A NEURAL NETWORK IN IT', 19, 92, plain=True)
    line(img, 'The font that reads', 76, 188, plain=True)
    line(img, 'what you type.', 76, 272, plain=True)
    draw.rectangle([EDGE * ss, 312 * ss, (W - EDGE) * ss, 315 * ss], fill=film.INK)
    # three things it does, as it draws them: an answer in hairline, a slip marked and mended, a mood
    line(img, 'who are you?', 46, 388)
    line(img, 'I will definately', 34, 452)
    line(img, 'I am so happy to see you', 34, 508)
    draw.rectangle([EDGE * ss, 546 * ss, (W - EDGE) * ss, 547 * ss], fill=rule)
    line(img, 'hunch', 26, 590, plain=True)
    note = 'only the solid letters were typed'
    line(img, note, 19, 588, plain=True, x=W - EDGE - len(note) * 0.6 * 19)
    out = os.path.join(film.ROOT, 'dist', 'preview.png')
    img.resize((W, H), Image.LANCZOS).save(out, optimize=True)
    print('dist/preview.png', os.path.getsize(out) // 1000, 'KB')


if __name__ == '__main__':
    main()
