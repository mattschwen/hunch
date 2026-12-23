"""The shell every page of the site stands in: its head (the same seven pages from anywhere, and one panel
with the colours of the page and its motion), its style (src/shell.css, after src/follow.css) and its script
(src/shell.js, after src/follow.js).

tools/specimen.py and tools/prove.py write the pages; both take the shell from here, so that a page added
to the site is added to the head of all of them in one place.
"""
import os

import colours

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGES = (('home', 'index.html', 'Home'), ('guide', 'guide.html', 'Guide'), ('words', 'words.html', 'Words'),
         ('notes', 'notes.html', 'Notes'), ('specimen', 'specimen.html', 'Specimen'), ('examples', 'examples/', 'Examples'), ('check', 'net-check.html', 'Check'))
# what a page can turn on and off in its panel, where it has it: id, what it is
FLIPS = {'tone': 'The page follows the writing: <b id="tone-name">plain</b>', 'still-all': 'Letters move'}


def turning():
    """From one tone to another by way of the hues between (src/follow.css): how far a thing is pulled towards
    the colour to pass by, from its count of turns; and what it glides to do so."""
    return {'PULL': 'calc(sin(var(--turn) * 180deg) * sin(var(--turn) * 180deg) * %g%%)' % (100 * colours.PULL),
            'TURNING': '--of var(--ink-t) var(--flow) var(--wd), --by calc(var(--ink-t) * 0.55) var(--flow) var(--wd), '
                       '--turn var(--ink-t) var(--flow) var(--wd)'}


def follow_css():
    """src/follow.css with its measures in it (tools/colours.py)."""
    text = open(os.path.join(ROOT, 'src', 'follow.css'), encoding='utf-8').read()
    fill = dict(turning(), TURN0PC='%g%%' % (100 * colours.TURN[0]), TURNSPANPC='%g%%' % (100 * (colours.TURN[1] - colours.TURN[0])),
                DEEPENPC='%g%%' % (100 * colours.DEEPEN), WASHMAX='%g' % colours.WASH, GLOWMAX='%g' % colours.GLOW)
    for k, v in fill.items():
        text = text.replace('%%' + k + '%%', v)
    return text


def css():
    """What every page's style sheet starts with, after its font and its colours."""
    text = open(os.path.join(ROOT, 'src', 'shell.css'), encoding='utf-8').read()
    for k, v in turning().items():
        text = text.replace('%%' + k + '%%', v)
    return text


def js():
    return open(os.path.join(ROOT, 'src', 'shell.js'), encoding='utf-8').read()


def nav(here, up='', label='The pages of the site', attrs=''):
    links = []
    for key, to, name in PAGES:
        links.append('<a href="%s%s"%s>%s</a>' % (up, to, ' aria-current="page"' if key == here else '', name))
    return '<nav aria-label="%s"%s>%s</nav>' % (label, attrs, ''.join(links))


def head(here, flips=('tone', 'still-all'), up='', title='', tools=''):
    """The head of a page.  here: its key in PAGES (or ''); flips: the switches it has; up: '../' for a page a
    folder down; title: the page's own name, where it stands in the head (Hunch Notes); tools: what this page alone
    puts before the button of the panel."""
    switches = ''.join('<button type="button" class="flip" id="%s" aria-pressed="true"><span>%s</span></button>' % (f, FLIPS[f]) for f in flips)
    home = '#top' if here == 'home' else up + 'index.html'
    return ('<header class="top" id="top"><a class="name" href="%s" aria-label="Hunch, home">hunch</a>%s%s%s'
            '<button type="button" class="menu" id="menu" aria-expanded="false" aria-controls="site">Pages</button>'
            '<button type="button" class="tool" id="look-btn" aria-expanded="false" aria-controls="look"><i aria-hidden="true"></i>Look</button>'
            '<div class="look" id="look" role="group" aria-label="How the page looks and moves"><p>Colours, on every page of the site</p>'
            '<div class="colours" id="colours" role="group" aria-label="Colours of the page">%s</div>%s</div></header>'
            % (home, title, nav(here, up, attrs=' id="site"'), tools, colours.swatches(), '<div class="flips">%s</div>' % switches if switches else ''))


def toc(chapters, network=True):
    """The strip at the head of a long page: its chapters, [(id, name)], the one in sight marked (src/shell.js,
    chapters).  network: with the button that opens the network panel."""
    chapters = list(chapters)
    items = ''.join('<li><a href="#%s" data-n="%d" data-of="%d">%s</a></li>' % (i, k + 1, len(chapters), name) for k, (i, name) in enumerate(chapters))
    return ('<nav class="toc" id="toc" aria-label="Chapters"><button type="button" class="plain back" aria-label="The chapter before">&uarr;</button><ol>%s</ol>%s'
            '<button type="button" class="plain on" aria-label="The next chapter">&darr;</button></nav>'
            % (items, '<button type="button" class="plain" id="net-btn">Network</button>' if network else ''))


def head_css():
    """The head alone, for a page with a style of its own (the examples on the website): the rules of
    src/shell.css between the marks for the head and for the parts of a page, and the few numbers they use."""
    text = css()
    part = text[text.index('/* ---- the head ----'):text.index('/* ---- the parts of a page ---- */')]
    return ('/* The head of the website, over the examples: from src/shell.css, written by tools/specimen.py. */\n'
            ':root { --s-1: 0.8125rem; --flow: cubic-bezier(0.16, 1, 0.3, 1); --drop: cubic-bezier(0.3, 1.3, 0.5, 1); --shape-t: 0.9s; --wd: 0s; --accent-text: var(--mark);\n'
            '  --edge-l: var(--edge); --edge-r: var(--edge); }\n'
            '.top button { font-weight: 400; }\n' + part)
