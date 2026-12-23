"""The colours of the pages: one table, used by every page.

    python tools/colours.py        # prints the contrast of every pair, in every variation and tone

Each variation is seven colours and seven for the tones.  The pages start in DEFAULT ("plum"),
whatever scheme the system asks for, and take any other when a reader picks it on the website (kept
in the browser; the other pages of the site follow).  Where a host asks for a light page
(data-theme="light"), and on a printed sheet, they are LIGHT_DEFAULT ("white"): pale letters on a
page printed without its background could not be read.

A page that follows the writing tints its paper with the tone of the line and turns its accent
towards it (src/site.html, src/notes.html).  So the contrast that matters is not only ink on
paper: it is every text colour on paper tinted as far as it goes, and the tone itself, as text, on
paper tinted with that same tone.  And dist/hunch.js mixes a hue into the ink of a line in a mood
(netInk): the pages give it their own hues for that (--hunch-joy and so on), deepened towards the
ink on light paper, because the script's own bright ones are too light to read on any light
paper at full strength (joy, 3.95 to 1 on white).  check() works all of them out, mixing as a
browser does (in OKLab where a page mixes colours, in sRGB where layers are laid over the paper),
and the build stops if one is under what the guidelines ask (4.5 to 1 for text, 3 for rules).
"""
import math

# The five moods dist/hunch.js colours a line with (netInk), and the seven tones a page follows: the
# five, urgency and sarcasm.
MOODS = ['joy', 'calm', 'anger', 'sad', 'fear']
TONES = MOODS + ['urgent', 'sarcasm']
LIGHT = {'joy': '#9a5b00', 'calm': '#0f7a5a', 'anger': '#c2222c', 'sad': '#2f5fd0', 'fear': '#7a3fd0', 'urgent': '#c2410c', 'sarcasm': '#c2255c'}
DARK = {'joy': '#f0b040', 'calm': '#4fd0a8', 'anger': '#ff7a80', 'sad': '#7fa6ff', 'fear': '#b894ff', 'urgent': '#ff8a4c', 'sarcasm': '#f06595'}
DEFAULT, LIGHT_DEFAULT = 'plum', 'white'
# name, dark?, paper, wash, ink, dim, line, mark, mark-ink, mood colours that differ from the usual set
PALETTES = [
    ('white', False, '#ffffff', '#f2f3f7', '#0e1430', '#4d5674', '#d3d7e3', '#3442e8', '#ffffff', {}),
    ('mist', False, '#f1f3f8', '#e6e9f2', '#0e1430', '#4d5674', '#c9cfe0', '#3442e8', '#ffffff', {}),
    ('cream', False, '#fbf7ef', '#f1eadb', '#211a10', '#655a47', '#ddd1b8', '#a8431a', '#ffffff', {}),
    ('mint', False, '#f1faf5', '#e0f1e8', '#0b2a21', '#3f6457', '#bfdacb', '#0a6f52', '#ffffff', {}),
    ('rose', False, '#fef5f6', '#f7e5e8', '#2b0f18', '#6e4853', '#e7c8cf', '#b81f55', '#ffffff', {}),
    ('sky', False, '#f2f8ff', '#e0edfb', '#0a2140', '#44607f', '#c2d7ee', '#0a5fc2', '#ffffff', {}),
    ('stone', False, '#f4f3f0', '#e8e6e1', '#1b1a17', '#5c5a53', '#d2cfc6', '#1b1a17', '#ffffff', {}),
    ('night', True, '#0b0f1f', '#131935', '#e9ecf8', '#8c95b6', '#2a3152', '#8a98ff', '#0b0f1f', {}),
    ('black', True, '#000000', '#111216', '#f4f5f7', '#9ea4b3', '#2b2d36', '#9fb0ff', '#000000', {}),
    ('plum', True, '#170d1e', '#24162e', '#f4eafa', '#b39cc2', '#3c2a4a', '#d9a0ff', '#170d1e', {}),
    ('forest', True, '#0b1712', '#12241b', '#e8f6ee', '#8fb3a0', '#23402f', '#6fe0a6', '#0b1712', {}),
]
NAMES = [p[0] for p in PALETTES]
WASH = 0.08        # how far a page tints its paper with a tone at its strongest
GLOW = 0.10        # and how much more the glow behind the page adds at its centre
TURN = (0.4, 1.0)  # how far the accent turns towards the tone: at the weakest tone, at the strongest
DEEPEN = 0.35      # the accent as text, on a page in a tone: mixed this far towards the ink, to stay readable
PULL = 0.7         # from one tone to another the accent goes by way of the hues between: half way there it is
                   # pulled this far towards the colour half way round the hue circle (src/follow.css)
HUE_DEEPEN = 0.15  # a mood's hue in the ink of a line, on light paper: mixed this far towards the ink
NAME_DEEPEN = 0.2  # a tone's hue as lettering on the page's paper, whatever tone the paper is tinted with: mixed this far
INK_MIX = 0.7      # how far dist/hunch.js mixes a mood's hue into the ink, at full strength (netInk)


def moods(p):
    return dict(DARK if p[1] else LIGHT, **p[9])


def hunch_hues(p):
    """The hue dist/hunch.js mixes into the ink of a line in each of its five moods, on this paper."""
    return dict((m, c if p[1] else mix(c, p[4], HUE_DEEPEN)) for m, c in moods(p).items() if m in MOODS)


def ink_in(hues, ink):
    """The ink of a line in these moods, each at full strength, mixed as netInk mixes it."""
    for h in hues:
        ink = mix(ink, h, INK_MIX)
    return ink


# ---- colour arithmetic --------------------------------------------------------------------
def rgb(h):
    return [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]


def lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def unlin(c):
    return 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055


def oklab(h):
    r, g, b = [lin(c) for c in rgb(h)]
    l = (0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b) ** (1 / 3)
    m = (0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b) ** (1 / 3)
    s = (0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b) ** (1 / 3)
    return [0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s,
            1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s,
            0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s]


def from_oklab(lab):
    L, a, b = lab
    l = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3
    m = (L - 0.1055613458 * a - 0.0638541728 * b) ** 3
    s = (L - 0.0894841775 * a - 1.2914855480 * b) ** 3
    out = [4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s,
           -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
           -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s]
    return '#' + ''.join('%02x' % round(255 * min(1, max(0, unlin(c)))) for c in out)


def mix(a, b, t):
    """color-mix(in oklab, a, b t)"""
    x, y = oklab(a), oklab(b)
    return from_oklab([x[i] + (y[i] - x[i]) * t for i in range(3)])


def by(a, b):
    """color-mix(in oklch, a, b): half way from a to b round the hue circle, the shorter way"""
    x, y = oklab(a), oklab(b)
    cx, cy = math.hypot(x[1], x[2]), math.hypot(y[1], y[2])
    hx, hy = math.atan2(x[2], x[1]), math.atan2(y[2], y[1])
    h = hx + ((hy - hx + math.pi) % (2 * math.pi) - math.pi) / 2
    if cx < 1e-4 or cy < 1e-4:           # a grey has no hue: the other's
        h = hy if cx < 1e-4 else hx
    c = (cx + cy) / 2
    return from_oklab([(x[0] + y[0]) / 2, c * math.cos(h), c * math.sin(h)])


def over(a, b, t):
    """b laid over a at opacity t, as a browser lays one layer over another (in sRGB)"""
    x, y = rgb(a), rgb(b)
    return '#' + ''.join('%02x' % round(255 * (x[i] + (y[i] - x[i]) * t)) for i in range(3))


def lum(h):
    r, g, b = [lin(c) for c in rgb(h)]
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    x, y = sorted((lum(a), lum(b)), reverse=True)
    return (x + 0.05) / (y + 0.05)


def check(show=False):
    """-> the pairs under 4.5 to 1, as text.  Every variation, at rest and in every tone."""
    bad = []
    for p in PALETTES:
        name, dark, paper, wash, ink, dim, line, mark, mark_ink, _ = p
        pairs = [('ink on paper', ink, paper), ('dim on paper', dim, paper), ('accent on paper', mark, paper),
                 ('ink on wash', ink, wash), ('dim on wash', dim, wash), ('its ink on the accent', mark_ink, mark)]
        hues = hunch_hues(p)
        inks = [(a, ink_in([hues[a]], ink)) for a in MOODS]
        inks += [(a + ' and ' + b, ink_in([hues[a], hues[b]], ink)) for a in MOODS for b in MOODS if b != a]
        inks = [('a line in ' + what, c) for what, c in inks]
        for what, c in inks:
            pairs.append((what + ', on plain paper', c, paper))
        for mood, tone in moods(p).items():
            # the paper under the middle of the glow: the website lays the wash and the glow over it
            # as layers (sRGB), the notes page mixes its paper (OKLab, and less far); the darker of the two
            worst = min(over(paper, tone, WASH + GLOW), mix(paper, tone, WASH + GLOW), key=lum) if not dark else \
                max(over(paper, tone, WASH + GLOW), mix(paper, tone, WASH + GLOW), key=lum)
            pairs += [('ink on paper in %s' % mood, ink, worst), ('dim on paper in %s' % mood, dim, worst),
                      ('%s on plain paper' % mood, tone, paper)]
            pairs += [(what + ', on paper in %s' % mood, c, worst) for what, c in inks]
            for t in TURN:
                accent = mix(mark, tone, t)
                pairs += [('accent as text, turned %d%% to %s, on its paper' % (100 * t, mood), mix(accent, ink, DEEPEN), worst),
                          ('its ink on the accent turned %d%% to %s' % (100 * t, mood), mark_ink, accent),
                          ('accent as a rule, turned %d%% to %s, on its paper' % (100 * t, mood), accent, worst, 3.0)]
        # and on the way from one tone to another (src/follow.css: a straight line, pulled towards the
        # colour half way round the hue circle): a quarter of the way, half way, three quarters, on
        # the paper of the tone it leaves and of the one it goes to
        tones = moods(p)
        papers = dict((m, (max if dark else min)(over(paper, c, WASH + GLOW), mix(paper, c, WASH + GLOW), key=lum)) for m, c in tones.items())
        for a in TONES:
            for b in TONES:
                if a == b:
                    continue
                for t in TURN:
                    ends, via = (mix(mark, tones[a], t), mix(mark, tones[b], t)), mix(mark, by(tones[a], tones[b]), t)
                    for u in (0.25, 0.5, 0.75):
                        pull = PULL * math.sin(math.pi * u) ** 2
                        rule = mix(mix(ends[0], ends[1], u), via, pull)
                        text = mix(mix(mix(ends[0], ink, DEEPEN), mix(ends[1], ink, DEEPEN), u), mix(via, ink, DEEPEN), pull)
                        for m in (a, b):
                            where = '%d%% of the way from %s to %s, turned %d%%, on paper in %s' % (100 * u, a, b, 100 * t, m)
                            pairs += [('accent as text, ' + where, text, papers[m]), ('accent as a rule, ' + where, rule, papers[m], 3.0)]
        for what, a, b, *least in pairs:
            c, need = contrast(a, b), (least[0] if least else 4.5)   # 3 to 1 for what is not text
            if show:
                print('%-7s %-52s %s on %s  %.2f%s' % (name, what, a, b, c, '' if c >= need else '   UNDER'))
            if c < need:
                bad.append('%s: %s is %.2f to 1 (%s on %s)' % (name, what, c, a, b))
    return bad


# ---- for the pages --------------------------------------------------------------------------
def start():
    """The variation the pages start in."""
    return next(p for p in PALETTES if p[0] == DEFAULT)


def tokens(p):
    name, dark, paper, wash, ink, dim, line, mark, mark_ink, _ = p
    out = ('--paper: %s; --wash: %s; --ink: %s; --dim: %s; --line: %s; --mark: %s; --mark-ink: %s; '
           % (paper, wash, ink, dim, line, mark, mark_ink))
    out += ' '.join('--m-%s: %s;' % (m, c) for m, c in moods(p).items())
    out += ' ' + ' '.join('--hunch-%s: %s;' % (m, c) for m, c in hunch_hues(p).items())
    return out + ' color-scheme: %s;' % ('dark' if dark else 'light')


def css():
    """The rules every page takes: the one it starts in, the light one where the host asks for light,
    each by name where a reader chose it (that rule comes after, and wins), and white on a printed
    sheet whatever was chosen (:root said three times, to win over a choice)."""
    by = dict((p[0], p) for p in PALETTES)
    out = [':root { %s }' % tokens(by[DEFAULT]),
           ':root[data-theme="light"] { %s }' % tokens(by[LIGHT_DEFAULT])]
    out += [':root[data-colours="%s"] { %s }' % (p[0], tokens(p)) for p in PALETTES]
    out += ['@media print { :root:root:root { %s } }' % tokens(by[LIGHT_DEFAULT])]
    return '\n'.join(out)


JS = r"""(function () {                             // the colours a reader chose on the website, on every page of it
  var names = %s, pick = '';
  try { pick = window.localStorage.getItem('hunch-colours') || ''; } catch (e) {}
  if (names.indexOf(pick) >= 0) { document.documentElement.setAttribute('data-colours', pick); }
})();"""


def js():
    import json
    return JS % json.dumps(NAMES)


def swatches():
    """The buttons of the website's colour picker: each shows its own paper, ink and accent."""
    out = []
    for name, dark, paper, wash, ink, dim, line, mark, mark_ink, _ in PALETTES:
        out.append('<button type="button" class="sw" data-colours="%s" aria-pressed="false" aria-label="%s%s" title="%s" '
                   'style="--p:%s;--m:%s;--i:%s"></button>'
                   % (name, name.capitalize(), ', dark' if dark else '', name.capitalize(), paper, mark, ink))
    return ''.join(out)


if __name__ == '__main__':
    under = check(show=True)
    print('%d under what is asked' % len(under))
    for line in under:
        print('  ' + line)
