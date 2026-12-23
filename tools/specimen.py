"""Fill src/specimen.html with the built font and its numbers.

Writes specimen.html (a stand-alone page, font embedded) and
build/specimen-body.html (the same page without the document wrapper).
"""
import base64
import html
import json
from urllib.parse import quote
import math
import os
import re
import shutil
import zipfile
import sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.join(ROOT, 'src'))

from build import VERSION          # noqa: E402
from glyphs import GLYPHS          # noqa: E402
import glyphs_ext  # noqa: F401,E402


def check_markup(text, name):
    """Sample text is written straight into the page.  A stray "</3" or an unclosed tag silently
    nests the rest of the page inside whatever was open, so count before writing."""
    import re
    markup = text[:text.find('<script>')] if '<script>' in text else text
    stray = re.findall(r'</[^a-zA-Z]', markup)
    if stray:
        raise SystemExit('%s: "%s" is read as a broken end tag: write &lt;/ instead' % (name, stray[0]))
    for tag in ('div', 'section', 'p', 'ul', 'ol', 'li', 'dl', 'pre', 'button', 'label', 'h2', 'h3'):
        opened = len(re.findall(r'<%s[\s>]' % tag, markup))
        closed = len(re.findall(r'</%s>' % tag, markup))
        if opened != closed:
            raise SystemExit('%s: %d <%s> opened, %d closed' % (name, opened, tag, closed))


def file_parts():
    """Hunch-Regular.ttf by what its tables are for, to scale: the strip under the line that types itself on the
    website, and the size of each table in its list of them.  -> the strip's markup, and a size for each table."""
    from fontTools.ttLib import TTFont
    reader = TTFont(os.path.join(ROOT, 'dist', 'Hunch-Regular.ttf'), lazy=True).reader
    size = {tag: reader.tables[tag].length for tag in reader.keys()}
    total = sum(size.values())

    def said(n):
        return '%.1f MB' % (n / 1e6) if n >= 1e6 else '%d KB' % round(n / 1e3) if n >= 1e4 else '%.1f KB' % (n / 1e3)
    # (a part, the tables that are it, its name in the key, and where on the page it is shown)
    parts = (('letters', ('glyf', 'loca', 'hmtx'), 'the letters', '#inside'),
             ('says', ('GSUB',), 'what it says', '#does'),
             ('tones', ('gvar',), 'its seven tones', '#draw'),
             ('reads', ('GPOS', 'HVAR', 'GDEF', 'avar'), 'how it reads', '#feels'))
    weigh = [(key, sum(size[t] for t in tables), name, to) for key, tables, name, to in parts]
    rest = total - sum(n for _, n, _, _ in weigh)
    # the page says the letters are under a quarter of the file, and that nothing else is as large as a hundredth
    assert weigh[0][1] < 0.25 * total and rest < 0.01 * total, (weigh, rest, total)
    bar = ''.join('<i data-part="%s" style="flex-grow:%d"></i>' % (key, n) for key, n, _, _ in weigh + [('rest', rest, '', '')])
    key = ''.join('<li data-part="%s"><a href="%s"><i></i>%s <b>%d%%</b></a></li>' % (k, to, name, round(100 * n / total))
                  for k, n, name, to in weigh)
    figure = ('<figure class="file" id="file" aria-labelledby="file-cap"><div class="bar" aria-hidden="true">%s</div>'
              '<ul class="key">%s</ul><figcaption id="file-cap">The font file, <span class="nw">Hunch-Regular.ttf</span>, to scale: '
              '%s. Lit: the parts the line above just used.</figcaption></figure>' % (bar, key, said(total)))
    sizes = {'SIZE_' + tag.upper(): said(size[tag]) for tag in ('GSUB', 'GPOS', 'HVAR', 'avar', 'gvar')}
    return dict(sizes, FILEBAR=figure)


def readme_numbers():
    """The rows of "By the numbers" in README.md, as rows of a table: the website shows the README's own figures."""
    import re
    text = open(os.path.join(ROOT, 'README.md'), encoding='utf-8').read()
    part = text.split('## By the numbers', 1)[1].split('\n## ', 1)[0]
    rows = re.findall(r'^\| (.+?) \| \*\*(.+?)\*\* \|$', part, re.M)
    if len(rows) < 5:
        raise SystemExit('README.md: "By the numbers" has no table the website can show')
    return ''.join('<tr><th scope="row">%s</th><td class="own">%s</td></tr>' % row for row in rows)


def check_js(text, name):
    """Every inline script of a page must parse.  (A comment once took the closing brace of a line
    with it, and the specimen's whole script stopped, with nothing on the page to say so.)"""
    import re
    import subprocess
    import tempfile
    for i, script in enumerate(re.findall(r'<script>(.*?)</script>', text, re.S)):
        with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8') as fh:
            fh.write(script)
        got = subprocess.run(['node', '--check', fh.name], capture_output=True, text=True)
        os.unlink(fh.name)
        if got.returncode:
            raise SystemExit('%s: script %d does not parse:\n%s' % (name, i, got.stderr.strip()[:800]))
        # and no function is declared twice in it: the later one silently takes the name (a function
        # that measures was once replaced so, and a page read nothing right, with no error to say so)
        names = re.findall(r'\n\s*function (\w+)\s*\(', script)
        twice = sorted({n for n in names if names.count(n) > 1})
        if twice:
            raise SystemExit('%s: script %d declares %s more than once' % (name, i, ', '.join(twice)))


def check_css(text, name):
    """A "}" too many in a style sheet does not show as an error: the browser reads it into the
    selector of the next rule and drops that rule whole.  (One stray line did that to the frame of
    the specimen page for a night.)  So the braces of every style sheet are counted before writing."""
    import re
    for sheet in re.findall(r'<style[^>]*>(.*?)</style>', text, flags=re.S):
        bare = re.sub(r'/\*.*?\*/', '', sheet, flags=re.S)
        bare = re.sub(r'url\([^)]*\)', '', bare)
        bare = re.sub(r'"[^"\n]*"|\'[^\'\n]*\'', '', bare)
        depth = 0
        for at, ch in enumerate(bare):
            depth += (ch == '{') - (ch == '}')
            if depth < 0:
                raise SystemExit('%s: a "}" too many in its style sheet, near: %s' % (name, ' '.join(bare[max(0, at - 90):at + 1].split())))
        if depth:
            raise SystemExit('%s: %d "{" in its style sheet never closed' % (name, depth))


def gained(info):
    """What word order added, and what the lessons in sarcasm added, from trainings made with and without each."""
    out = []
    g = info.get('order_gain')
    if g:
        a, b = g['without'], g['with']
        out.append('Order lifted the everyday sentences read as meant from %.1f%% to %.1f%%, those with a negation '
                   'from %.1f%% to %.1f%%, and sarcastic ones from %.1f%% to %.1f%%.'
                   % (100 * a['everyday'], 100 * b['everyday'], 100 * a['negated'], 100 * b['negated'],
                      100 * a['sarcastic'], 100 * b['sarcastic']))
    g = info.get('lesson_gain')
    if g:
        a, b = g['without'], g['with']
        out.append('The lessons (%s sentences, many of them in pairs that open the same way and mean different things) lifted '
                   'sarcasm written by hand from %.1f%% to %.1f%%, and sincere lines written by hand from %.1f%% to %.1f%%; '
                   'everyday sentences went from %.1f%% to %.1f%%.'
                   % (format(info.get('lessons', 0), ','), 100 * a['hand_s'], 100 * b['hand_s'], 100 * a['hand_p'],
                      100 * b['hand_p'], 100 * a['everyday'], 100 * b['everyday']))
    if out:
        g = info.get('lesson_gain') or info['order_gain']
        out.append('Those are means of %d trainings from different random starts; one training differs from the next by about '
                   'half a point on everyday sentences and by two to four on the small sets.' % g['starts'])
    return ' '.join(out)


def network(meta):
    """What the page needs of the tone network: the axis names, and layer two for engines without avar 2."""
    import net
    tables = net.load(os.path.join(ROOT, 'data'))
    reads = meta['net'].get('reads', [])                  # outputs that are read and not drawn: axes, and no face
    hidden, tones = meta['net']['hidden'], [t for t in meta['net']['tones'] if t not in reads]
    css = ''.join(', "%s" var(--n%d, 0)' % (t, k + 1) for k, t in enumerate(hidden))
    css += ''.join(', "%s" var(--t%d, 0)' % (t, j + 1) for j, t in enumerate(tones)) + ', "NNON" var(--nn, 0)'
    # registered as numbers, so that a line glides from one mood to the next
    props = ['--n%d' % (k + 1) for k in range(len(hidden))] + ['--t%d' % (j + 1) for j in range(len(tones))] + ['--nn']
    registered = ''.join('@property %s { syntax: "<number>"; inherits: true; initial-value: 0; }\n' % name for name in props)
    glide = ''.join(', %s 0.32s cubic-bezier(0.2, 0.7, 0.2, 1)' % name for name in props)
    if not tables:
        return {'NETVARS': css, 'NETPROPS': '', 'NETGLIDE': '', 'NET': 'null', 'NETSENT': '0', 'NETK': str(net.K), 'NETFEATS': '0', 'NETRESULTS': '', 'NETMISSES': '', 'NETORDER': '0', 'NETGAIN': '', 'SITETABLE': ''}
    info = tables['info']
    small = {'hidden': hidden, 'tones': tones, 'reads': reads, 'up': tables['up'], 'down': tables['down'], 'vp': tables['vp'],
             'vn': tables['vn'], 'c': tables['c'], 'floor': info['mood_floor'],
             # below `quiet` a tone moves nothing; `moves`: the font has the probe for motion (feature ss08)
             'quiet': meta['net'].get('quiet', 0), 'moves': meta['net'].get('moves', 0), 'sway': net.SWAY,
             # `probe`: the font also says on which clocks a line moves and how fast (features ss09 and ss10)
             'probe': meta['net'].get('probe')}
    by = {r.get('name') or ('everyday' if 'everyday' in r['set'] else 'sarcastic'): r for r in info['results']}
    every = by['everyday']

    def pct(v):
        return '%.0f%%' % (100 * v)

    def row(label, own, lists, big):
        return ('<tr><th scope="row">%s</th><td class="own">%s</td><td>%s</td><td>%s</td></tr>' % (label, own, lists, big))

    def large(name):               # (its own reading picks which everyday sentences count, so there it would always be right)
        return '&ndash;' if name == 'everyday' else pct(by[name]['right_reader'])

    def whole(name, label):
        r = by.get(name)
        return [row('%s (%s)' % (label, format(r['sentences'], ',')), pct(r['right_net']), pct(r['right_word_lists']),
                    large(name))] if r else []
    rows = (whole('everyday', 'Everyday, held out')
            + [row('Of those, with a negation (%s)' % format(every['negated']['sentences'], ','), pct(every['negated']['net']),
                   pct(every['negated']['word_lists']), ''),
               row('Urgency, same sentences (F1 score)', '%.2f' % every['urgency_f1_net'], '%.2f' % every['urgency_f1_word_lists'], '')]
            + whole('sarcastic', 'Sarcastic, written by the larger model') + whole('hand_s', 'Sarcastic, written by hand')
            + whole('hand_p', 'Sincere, written by hand') + whole('probe10_p', 'Praise that is meant, by hand')
            + whole('probe9_q', 'Plain questions, by hand'))
    table = ('<table class="res"><caption>How often a line is read the way it was meant</caption><thead><tr><th scope="col">Sentences</th>'
             '<th scope="col">Network</th><th scope="col">Word lists</th><th scope="col">Larger model</th>'
             '</tr></thead><tbody>%s</tbody></table>' % ''.join(rows))
    says = {'joy': 'joy', 'calm': 'calm', 'anger': 'anger', 'sadness': 'sadness', 'fear': 'fear', 'neutral': 'nothing much',
            'none': 'nothing much', 'glad': 'glad', 'sarcasm': 'sarcastic'}
    misses = ''.join('<li><q>%s</q> <span class="dim">Meant: %s. The network hears %s.</span></li>'
                     % (html.escape(m['text']), says[m['meant']], {'sarcastic': 'sarcasm'}.get(says[m['net']], says[m['net']]))
                     for name, n in (('everyday', 3), ('sarcastic', 2), ('hand_s', 3), ('hand_p', 2)) if name in by
                     for m in by[name]['misses'][:n])
    short = ''.join(row(label, pct(by[name]['right_net']), pct(by[name]['right_word_lists']), large(name))
                    for name, label in (('everyday', 'Everyday sentences'), ('sarcastic', 'Sarcastic, written by a model'),
                                        ('hand_s', 'Sarcastic, written by hand'), ('hand_p', 'Sincere, written by hand'))
                    if name in by)
    site_table = ('<table><caption>How often a line is read the way it was meant</caption><thead><tr><th scope="col">Sentences</th>'
                  '<th scope="col">This font</th><th scope="col">Its old word lists</th><th scope="col">A large model</th>'
                  '</tr></thead><tbody>%s</tbody></table>' % short)
    return {'NETVARS': css, 'NETPROPS': registered, 'NETGLIDE': glide, 'NET': json.dumps(small, separators=(',', ':')), 'NETSENT': format(info['sentences'], ','),
            'NETK': str(net.K), 'NETFEATS': format(info['features'], ','),
            'NETRESULTS': table, 'NETMISSES': misses, 'NETORDER': format(info.get('order', 0), ','), 'NETGAIN': gained(info),
            'SITETABLE': site_table}


def markdown_page(md):
    """design/BRIEF.md as HTML: headings, paragraphs, lists, one table, code, links and bold.  Enough
    for the brief, which is written plainly; anything more would want a real Markdown library."""
    def inline(t):
        t = html.escape(t, quote=False)
        t = re.sub(r'`([^`]+)`', r'<code>\1</code>', t)
        t = re.sub(r'\*\*([^*]+)\*\*', r'<b>\1</b>', t)
        t = re.sub(r'\[([^\]]+)\]\((https?://[^)\s]+)\)', r'<a href="\2">\1</a>', t)
        t = re.sub(r'(?<![">])(https?://[^\s<]+)', r'<a href="\1">\1</a>', t)
        return t
    out, state = [], {'para': [], 'items': [], 'kind': None, 'table': []}

    def flush():
        if state['para']:
            out.append('<p>%s</p>' % inline(' '.join(state['para'])))
        if state['items']:
            k = state['kind']
            out.append('<%s>%s</%s>' % (k, ''.join('<li>%s</li>' % inline(' '.join(i)) for i in state['items']), k))
        if state['table']:
            rows = [[c.strip() for c in r.strip().strip('|').split('|')] for r in state['table']
                    if not re.match(r'^\|[\s:|-]+\|$', r.strip())]
            out.append('<div class="scroll"><table><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>' % (
                ''.join('<th>%s</th>' % inline(c) for c in rows[0]),
                ''.join('<tr>%s</tr>' % ''.join('<td>%s</td>' % inline(c) for c in r) for r in rows[1:])))
        state.update(para=[], items=[], kind=None, table=[])

    for line in md.split('\n'):
        st = line.strip()
        if not st:
            flush()
            continue
        m = re.match(r'^(#{1,3})\s+(.*)$', st)
        if m:
            flush()
            out.append('<h%d>%s</h%d>' % (len(m.group(1)), inline(m.group(2)), len(m.group(1))))
            continue
        if st.startswith('|'):
            if state['para'] or state['items']:
                flush()
            state['table'].append(st)
            continue
        m = re.match(r'^(\d+\.|-)\s+(.*)$', st)
        if m:
            if state['para']:
                flush()
            state['kind'] = 'ol' if m.group(1)[0].isdigit() else 'ul'
            state['items'].append([m.group(2)])
            continue
        if state['items'] and line.startswith(' '):
            state['items'][-1].append(st)
            continue
        state['para'].append(st)
    flush()
    return '\n'.join(out)


DRAW_PAGE = """<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Hunch: draw a tone</title>
<meta name="description" content="A brief for a type designer: draw how each of Hunch's seven tones shapes the letters.">
<link rel="preload" href="Hunch-Regular.woff2" as="font" type="font/woff2" crossorigin>
<style>
@font-face { font-family: "Hunch"; src: url("Hunch-Regular.woff2") format("woff2"); font-display: swap; }
@@COLOURS@@
@@SHELLCSS@@
.cover { padding: clamp(0.5rem, 1.2vw, 1.25rem) var(--edge-r) clamp(1.75rem, 3vw, 3rem) var(--edge-l); }
.cover h1 { font-size: clamp(2.35rem, min(6.4vw, 11vh), 7rem); line-height: 0.98; letter-spacing: -0.03em; }
.cover > div { display: flex; flex-direction: column; gap: 1rem; font-size: var(--s1); line-height: 1.45; }
.get { display: flex; flex-wrap: wrap; gap: 0.6rem; font-size: var(--s0); }
/* the seven tones, each a field with the letters to draw */
.seps { display: grid; grid-template-columns: repeat(7, minmax(0, 1fr)); container-type: inline-size; }
@media (max-width: 720px) { .seps { grid-template-columns: repeat(2, minmax(0, 1fr)); } .sep:last-child { grid-column: 1 / -1; } }
.sep { display: flex; flex-direction: column; gap: 0.5rem; padding: 1.25rem 0.9rem 0.8rem; background: var(--c); color: var(--mark-ink); }
.sep span { font-size: min(6.4cqi, 7rem); line-height: 1.15; } .sep b { font-weight: 400; font-size: var(--s-1); -webkit-text-stroke: 0.3px currentColor; }
@media (max-width: 720px) { .sep span { font-size: 22cqi; } }
.brief { padding: 0 var(--edge-r) 0 calc(var(--edge-l) + var(--hang)); margin-top: clamp(2.5rem, 5vw, 4.5rem); }
.brief > * + * { margin-top: 0.9rem; }
.brief h2 { font-size: var(--s3); line-height: 1.04; letter-spacing: -0.02em; margin: clamp(3rem, 6vw, 5.5rem) 0 1.5rem calc(-1 * var(--hang)); }
.brief h3 { font-size: var(--s2); line-height: 1.2; margin-top: 2.25rem; }
.brief ul, .brief ol { padding-left: 1.4rem; } .brief li { max-width: 66ch; } .brief li + li { margin-top: 0.4rem; }
code { font: inherit; background: var(--wash); padding: 0 0.25em; border-radius: 3px; }
th, td { text-align: left; padding: 0.55rem 1.25rem 0.55rem 0; border-top: 1px solid var(--line); vertical-align: top; }
thead th { color: var(--dim); border-top: 0; }
</style>
@@HEAD@@
<main>
<div class="cover head"><h1>Draw a tone</h1><div><p>A brief for a type designer: draw how each of Hunch's seven tones shapes the letters.</p>
<p class="get"><a class="btn go" href="hunch-masters.zip" download>Download the letters (UFO)</a><a class="btn" href="index.html#draw">See the seven at work</a></p></div></div>
@@SEPS@@
<div class="brief">
@@BODY@@
</div>
</main>
<footer class="foot">
<p>The letters are under the SIL Open Font License, as the font is.</p>
<nav aria-label="Where to next"><a href="hunch-masters.zip" download>Download the letters</a><a href="index.html#draw">See the seven tones at work</a><a href="specimen.html#between">How a tone fills a line</a><a href="#top">Back to the top</a></nav>
</footer>
<script>@@SHELLJS@@</script>
</html>
"""


def write_draw_page(out_dir):
    """site/draw.html, the brief for a type designer, and site/hunch-masters.zip, the letters to draw."""
    import colours
    import shell
    brief = open(os.path.join(ROOT, 'design', 'BRIEF.md'), encoding='utf-8').read()
    brief = '## ' + brief.split('\n## ', 1)[1]                         # (its title and first line are the head of the page)
    # the site's colours (tools/colours.py), with the reader's pick carried over
    css = colours.css() + '\n</style>\n<script>%s</script>\n<style>' % colours.js()
    tones = [('joy', 'NJOY', 'joy'), ('calm', 'NCLM', 'calm'), ('anger', 'NANG', 'anger'), ('sadness', 'NSAD', 'sad'),
             ('fear', 'NFEA', 'fear'), ('urgency', 'NURG', 'urgent'), ('sarcasm', 'NSAR', 'sarcasm')]
    seps = ('<div class="seps" role="img" aria-label="The letters o, p and v drawn by the font in each of the seven tones">%s</div>'
            % ''.join('<div class="sep" style="--c: var(--m-%s)"><span style="font-variation-settings: \'%s\' 1">opv</span><b>%s</b></div>' % (c, a, n)
                      for n, a, c in tones))
    page = (DRAW_PAGE.replace('@@COLOURS@@', css).replace('@@SHELLCSS@@', shell.follow_css() + shell.css()).replace('@@SHELLJS@@', shell.js())
            .replace('@@HEAD@@', shell.head('draw', flips=())).replace('@@SEPS@@', seps).replace('@@BODY@@', markdown_page(brief)))
    with open(os.path.join(out_dir, 'draw.html'), 'w', encoding='utf-8') as fh:
        fh.write(page)
    ufo = os.path.join(ROOT, 'design', 'masters', 'default.ufo')
    with zipfile.ZipFile(os.path.join(out_dir, 'hunch-masters.zip'), 'w', zipfile.ZIP_DEFLATED) as z:
        for folder, dirs, files in os.walk(ufo):
            dirs.sort()
            for f in sorted(files):
                full = os.path.join(folder, f)
                z.write(full, os.path.join('Hunch-default.ufo', os.path.relpath(full, ufo)))
        z.write(os.path.join(ROOT, 'design', 'BRIEF.md'), 'BRIEF.md')
    print('site/draw.html %d KB, site/hunch-masters.zip %d KB' % (os.path.getsize(os.path.join(out_dir, 'draw.html')) // 1000,
                                                                os.path.getsize(os.path.join(out_dir, 'hunch-masters.zip')) // 1000))


def main():
    os.makedirs(os.path.join(ROOT, 'build'), exist_ok=True)
    metas = [os.path.join(ROOT, 'build', 'meta.json'), os.path.join(ROOT, 'dist', 'hunch-meta.json')]
    meta = json.load(open(next((p for p in metas if os.path.exists(p)), metas[-1])))
    stats = meta['stats']
    font = base64.b64encode(open(os.path.join(ROOT, 'dist', 'Hunch-Regular.woff2'), 'rb').read()).decode()
    bold = base64.b64encode(open(os.path.join(ROOT, 'dist', 'Hunch-Bold.woff2'), 'rb').read()).decode()
    chars = [chr(codes[0]) for name, (codes, els) in GLYPHS.items() if codes and name != 'space']
    groups = [[c for c in chars if c.isupper()], [c for c in chars if c.islower()],
              [c for c in chars if c.isdigit()], [c for c in chars if not c.isalnum()]]
    charset = '<br>'.join(html.escape(''.join(g)) for g in groups)
    fill = {
        'FONT': font, 'FONTBOLD': bold, 'VERSION': VERSION, 'SET': charset, 'AXES': str(stats['axes']),
        'PROBE': meta['probe'].replace("'", "\\'").replace('\u2192', '\\u2192'), 'MAXREPLY': str(meta['max_reply']),
        'SLIPS': str(stats['slips']), 'FEELAT': json.dumps(meta['feel_at']),
        'GLYPHS': format(stats['glyphs'], ','), 'DRAWN': str(stats['drawn']),
        'WORDS': format(stats['words'], ','), 'PREFIX': format(stats['prefix_states'], ','),
        'CONTEXT': format(stats['context_states'], ','), 'PRED': format(stats['predictions'], ','),
        'ANSWERS': format(stats['answers'], ','), 'SUMS': format(stats['sums'], ','), 'TYPOS': str(stats['typos']), 'MOODS': str(stats['moods']), 'MOVING': format(stats['moving'], ','), 'REDRAWN': format(stats['redrawn'], ','),
        'LOOKUPS': f"{stats['lookups']:,}", 'WOFF2': f"{round(stats['woff2_bytes'] / 1000):,}",
        'TTF': '%.1f' % (stats['ttf_bytes'] / 1e6),
    }
    fill.update(network(meta))
    # the colours: one table for every page (tools/colours.py), and no variation that cannot be read
    import colours
    under = colours.check()
    if under:
        raise SystemExit('colours under the contrast the guidelines ask:\n  ' + '\n  '.join(under))
    fill.update(COLOURS=colours.css(), COLOURSJS=colours.js(), SWATCHES=colours.swatches(),
                WASHPC='%g%%' % (100 * colours.WASH), WASHMAX='%g' % colours.WASH, GLOWMAX='%g' % colours.GLOW, DEEPENPC='%g%%' % (100 * colours.DEEPEN), NAMEPC='%g%%' % (100 * colours.NAME_DEEPEN),
                TURN0PC='%g%%' % (100 * colours.TURN[0]), TURNSPANPC='%g%%' % (100 * (colours.TURN[1] - colours.TURN[0])))
    # the shell (tools/shell.py): the head, the panel of colours and motion, the fields; and the page following the
    # writing, the same rules and the same script on every page that does
    import shell
    fill.update(shell.turning(), FOLLOWCSS=shell.follow_css(), FOLLOWJS=open(os.path.join(ROOT, 'src', 'follow.js'), encoding='utf-8').read(),
                SHELLCSS=shell.css(), SHELLJS=shell.js())
    # the clock, in steps (see the comment in src/specimen.html), in four grains: the numbers the
    # page's script gives a line at each step, and the fonts of a turn it keeps (CLOCKSTEPS).  The
    # same numbers as STEPS in dist/hunch.js.
    def num(x):
        t = '%.3f' % x
        return '0' if t in ('0.000', '-0.000') else t.rstrip('0').rstrip('.')
    steps = {}
    for g in (48, 24, 12, 6):
        fast = {48: [0, 60, 120, 180, 240, 300], 24: [0, 120, 240], 12: [0, 240, 120], 6: [0, 120, 240]}[g]      # the fast clock, where each step finds it
        steps[g] = {'c': [num((1 - math.cos(2 * math.pi * k / g)) / 2) for k in range(g)],
                    's': [num(math.sin(2 * math.pi * k / g)) for k in range(g)],
                    'j': [num(math.sin(math.radians(d))) for d in fast]}
    fill['CLOCKSTEPS'] = json.dumps(steps, separators=(',', ':'))
    # the figure of the network, shared by the pages that draw it
    figure = open(os.path.join(ROOT, 'src', 'netfig.js'), encoding='utf-8').read()
    fill['NETFIG'] = figure.replace('</script', '<' + chr(92) + '/script')
    body = open(os.path.join(ROOT, 'src', 'specimen.html')).read()
    check_markup(body, 'src/specimen.html')
    for k, v in dict(fill, HEAD=shell.head('specimen')).items():
        body = body.replace('%%' + k + '%%', v)
    check_css(body, 'specimen.html')
    check_js(body, 'specimen.html')
    with open(os.path.join(ROOT, 'build', 'specimen-body.html'), 'w') as fh:
        fh.write(body)
    # the icon in the tab: a typed h, and beside it the arch of one more letter in hairline
    icon = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" rx="6" fill="#0e1430"/>'
            '<path d="M8 6v20M8 17c2-4 8-4 8 1v8" fill="none" stroke="#f1f3f8" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>'
            '<path d="M21 26V17c1.500-4 5.500-3.500 5.500 1v8" fill="none" stroke="#8a98ff" stroke-width="1.200" stroke-linecap="round" stroke-linejoin="round"/></svg>')
    wrapper = ('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
               '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
               '<link rel="icon" href="data:image/svg+xml,%s">\n</head>\n<body style="margin:0">\n' % quote(icon, safe=''))
    page = wrapper + body + '</body>\n</html>\n'
    with open(os.path.join(ROOT, 'specimen.html'), 'w') as fh:
        fh.write(page)
    print('specimen.html', len(page) // 1000, 'KB')

    # Hunch Notes: a small writing app built only on dist/hunch.js, as one stand-alone file
    notes = open(os.path.join(ROOT, 'src', 'notes.html'), encoding='utf-8').read()
    check_markup(notes, 'src/notes.html')
    script = open(os.path.join(ROOT, 'dist', 'hunch.js'), encoding='utf-8').read()
    a, b = script.index('/* net:begin */'), script.index('/* net:end */')        # the network's axes and second layer
    script = script[:a] + '/* net:begin */\n  var NET = %s;\n  ' % fill['NET'] + script[b:]
    with open(os.path.join(ROOT, 'dist', 'hunch.js'), 'w', encoding='utf-8') as fh:
        fh.write(script)
    script = script.replace('</script', '<' + chr(92) + '/script')      # inline: must not close its own tag
    for k, v in (('FONT', font), ('FONTBOLD', bold), ('HUNCHJS', script), ('NETFIG', fill['NETFIG']),
                 ('COLOURS', fill['COLOURS']), ('COLOURSJS', fill['COLOURSJS']), ('DEEPENPC', fill['DEEPENPC']), ('PULL', fill['PULL']),
                 ('FOLLOWCSS', fill['FOLLOWCSS']), ('FOLLOWJS', fill['FOLLOWJS']), ('SHELLCSS', fill['SHELLCSS']), ('SHELLJS', fill['SHELLJS']),
                 ('TURNING', fill['TURNING']), ('HEAD', shell.head('notes', flips=('tone',), title='<h1 class="follow-letters">notes</h1>'))):
        notes = notes.replace('%%' + k + '%%', v)
    check_css(notes, 'notes.html')
    check_js(notes, 'notes.html')
    with open(os.path.join(ROOT, 'build', 'notes-body.html'), 'w', encoding='utf-8') as fh:
        fh.write(notes)
    with open(os.path.join(ROOT, 'notes.html'), 'w', encoding='utf-8') as fh:
        fh.write(wrapper + notes + '</body>\n</html>\n')
    print('notes.html', len(notes) // 1000, 'KB')

    # The guide: every example a live line in Hunch, to learn the font by typing into it.  Built as
    # Hunch Notes is, from the same script, colours and following of the writing.
    guide = open(os.path.join(ROOT, 'src', 'guide.html'), encoding='utf-8').read()
    check_markup(guide, 'src/guide.html')
    for k, v in (('FONT', font), ('FONTBOLD', bold), ('HUNCHJS', script), ('NETFIG', fill['NETFIG']),
                 ('COLOURS', fill['COLOURS']), ('COLOURSJS', fill['COLOURSJS']), ('DEEPENPC', fill['DEEPENPC']), ('PULL', fill['PULL']),
                 ('FOLLOWCSS', fill['FOLLOWCSS']), ('FOLLOWJS', fill['FOLLOWJS']), ('SHELLCSS', fill['SHELLCSS']), ('SHELLJS', fill['SHELLJS']),
                 ('TURNING', fill['TURNING']), ('HEAD', shell.head('guide'))):
        guide = guide.replace('%%' + k + '%%', v)
    assert '%%' not in guide.replace('%%{', ''), 'a placeholder left in the guide'
    check_css(guide, 'guide.html')
    check_js(guide, 'guide.html')
    with open(os.path.join(ROOT, 'build', 'guide-body.html'), 'w', encoding='utf-8') as fh:
        fh.write(guide)
    with open(os.path.join(ROOT, 'guide.html'), 'w', encoding='utf-8') as fh:
        fh.write(wrapper + guide + '</body>\n</html>\n')
    print('guide.html', len(guide) // 1000, 'KB')

    # The map of the words the network weighs (tools/wordmap.py), built as the guide is.
    import wordmap
    words = open(os.path.join(ROOT, 'src', 'words.html'), encoding='utf-8').read()
    check_markup(words, 'src/words.html')
    axes = dict(joy='NJOY', calm='NCLM', anger='NANG', sadness='NSAD', fear='NFEA', urgency='NURG', sarcasm='NSAR')
    inks = dict(sadness='sad', urgency='urgent')
    furthest = dict(wordmap.corners())
    assert 'marvelous' in furthest['sarcasm'] and 'book' in furthest['urgency'], 'the page names words that are no longer furthest out'
    corners = ''.join('<div style="--n: var(--n-%s); --v: &quot;%s&quot; 0.9"><dt>%s</dt><dd>%s</dd></div>' % (inks.get(name, name), axes[name], name, html.escape(', '.join(some)))
                      for name, some in furthest.items())
    for k, v in dict(fill, HUNCHJS=script, HEAD=shell.head('words'), WORDCORNERS=corners, **wordmap.data()).items():
        words = words.replace('%%' + k + '%%', v)
    assert '%%' not in words.replace('%%{', ''), 'a placeholder left in the map of the words'
    check_css(words, 'words.html')
    check_js(words, 'words.html')
    with open(os.path.join(ROOT, 'build', 'words-body.html'), 'w', encoding='utf-8') as fh:
        fh.write(words)
    with open(os.path.join(ROOT, 'words.html'), 'w', encoding='utf-8') as fh:
        fh.write(wrapper + words + '</body>\n</html>\n')
    print('words.html', len(words) // 1000, 'KB')

    # The website: one page that shows the font off and lets people write with it.  Two copies:
    # build/site-body.html, with the font inside it, to publish as a page on its own; and site/, a
    # folder for any web host, where the font is a file beside the page and the downloads work.
    site = open(os.path.join(ROOT, 'src', 'site.html'), encoding='utf-8').read()
    check_markup(site, 'src/site.html')
    common = dict(fill, HUNCHJS=script, WOFF2MB='%.1f' % (stats['woff2_bytes'] / 1e6), NUMBERS=readme_numbers(), HEAD=shell.head('home'), **file_parts())
    get_folder = ('<p>The files are in the project folder: <code>dist/Hunch-Regular.ttf</code> to install, '
                  '<code>dist/Hunch-Regular.woff2</code> and <code>dist/hunch.js</code> for a web page.</p>'
                  '<p class="small dim">This preview cannot hand out files. The hosted site has download buttons.</p>')
    get_hosted = ('<p>Install the TTF, or load the WOFF2 on a page.</p><div class="cta">'
                  '<a class="btn go" href="Hunch-Regular.ttf" download>Regular, TTF</a>'
                  '<a class="btn" href="Hunch-Bold.ttf" download>Bold, TTF</a>'
                  '<a class="btn" href="Hunch-Regular.woff2" download>Regular, WOFF2</a>'
                  '<a class="btn" href="hunch.js" download>hunch.js</a></div>'
                  '<p class="small dim">%.1f MB as a web font. Free, and open source.</p>' % (stats['woff2_bytes'] / 1e6))
    out_dir = os.path.join(ROOT, 'site')
    os.makedirs(out_dir, exist_ok=True)
    # on a host: ask for the font as soon as the page starts to arrive, not when the first letter needs it
    PRELOAD = '<link rel="preload" href="Hunch-Regular.woff2" as="font" type="font/woff2" crossorigin>\n'
    for name, face, get in (('artifact', 'url(data:font/woff2;base64,%s) format("woff2")' % font, get_folder),
                            ('hosted', 'url("Hunch-Regular.woff2") format("woff2")', get_hosted)):
        page_ = site
        for k, v in dict(common, FONTFACE=face, GETFONT=get).items():
            page_ = page_.replace('%%' + k + '%%', v)
        check_css(page_, 'the website')
        check_js(page_, 'the website')
        if name == 'artifact':
            with open(os.path.join(ROOT, 'build', 'site-body.html'), 'w', encoding='utf-8') as fh:
                fh.write(page_)
        else:
            with open(os.path.join(out_dir, 'index.html'), 'w', encoding='utf-8') as fh:
                # What a link to the site shows when it is shared.  The picture is site/preview.png (made by
                # tools/preview.py, from the font itself); most services want its address in
                # full, so once the site has one, put it in front of "preview.png" here.
                # The site's address, where it has one (HUNCH_SITE_URL=https://...): a link preview's
                # picture must be named by its full address for most services to show it.
                site_url = os.environ.get('HUNCH_SITE_URL', 'https://hunch-ebon.vercel.app').rstrip('/')     # (deployed 29 November)
                image = (site_url + '/' if site_url else '') + 'preview.png'
                says = ('Hunch is a font with a small language model and a neural network built into its font tables. '
                        'As you type, it finishes your words, answers simple questions, does sums, marks misspellings, and changes its letters to fit the mood of the line.')
                head = ('<meta name="description" content="%s">\n'
                        '<meta property="og:type" content="website">\n<meta property="og:title" content="Hunch: the font that reads what you type">\n'
                        '<meta property="og:description" content="%s">\n<meta property="og:image" content="%s">\n'
                        '<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">\n'
                        '<meta name="twitter:card" content="summary_large_image">\n'
                        '<meta name="theme-color" content="%s">\n' % (says, says, image, colours.start()[2])
                        + ('<meta property="og:url" content="%s/">\n<link rel="canonical" href="%s/">\n' % (site_url, site_url) if site_url else '')
                        + PRELOAD + '</head>')
                fh.write(wrapper.replace('</head>', head) + page_ + '</body>\n</html>\n')
    # the examples, on the website too: there the font and the scripts are one folder up, not in dist/
    ex_src, ex_out = os.path.join(ROOT, 'examples'), os.path.join(ROOT, 'site', 'examples')
    if os.path.isdir(ex_src):
        import colours
        os.makedirs(ex_out, exist_ok=True)
        # The examples' colours are the site's (tools/colours.py).  In the repository they take the first
        # variation and the dark one, kept in step here; on the website they take all of them, and the one
        # a reader picked on another page.
        by = dict((p[0], p) for p in colours.PALETTES)
        mark = re.compile(r'(/\* @colours:[^\n]*\*/\n).*?(/\* @end colours \*/)', re.S)
        here = (':root { %s }\n@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) { %s } }\n'
                % (colours.tokens(by['white']), colours.tokens(by['night'])))
        css_path = os.path.join(ex_src, 'examples.css')
        if os.path.exists(css_path):
            old = open(css_path, encoding='utf-8').read()
            new = mark.sub(lambda m: m.group(1) + here + m.group(2), old)
            if new != old:
                with open(css_path, 'w', encoding='utf-8') as fh:
                    fh.write(new)
        # On the website the pages have the site's head, in place of the line of links they have in the repository
        # (src/shell.css and src/shell.js, as files of their own: these pages are for reading the source of).
        picked = ('<link rel="stylesheet" href="head.css">\n<link rel="stylesheet" href="examples.css">\n<script>%s</script>\n<script src="head.js"></script>'
                  % colours.js())
        crumbs = re.compile(r'<main>\s*<header class="ex">\s*<div class="crumbs"><a class="name" href="\.\./">hunch</a>(<span>.*?</span>)</div>', re.S)
        with open(os.path.join(ex_out, 'head.css'), 'w', encoding='utf-8') as fh:
            fh.write(shell.head_css())
        with open(os.path.join(ex_out, 'head.js'), 'w', encoding='utf-8') as fh:
            fh.write(shell.js())
        for name in sorted(os.listdir(ex_src)):
            if name.endswith(('.html', '.css')):
                text = open(os.path.join(ex_src, name), encoding='utf-8').read().replace('../dist/', '../')
                if name.endswith('.html'):
                    text, n = crumbs.subn(lambda m: shell.head('examples', flips=(), up='../') + '\n\n<main>\n  <header class="ex">\n    ' + ('<div class="crumbs">%s</div>' % m.group(1) if '<a' in m.group(1) else ''), text)
                    assert n == 1, name
                text = text.replace('href="../site/guide.html"', 'href="../guide.html"').replace('href="../"', 'href="../index.html"')
                text = text.replace('href="../docs/usage.md"', 'href="../guide.html#build"')     # (the docs are in the repository)
                if name == 'examples.css':
                    text = mark.sub(lambda m: m.group(1) + colours.css() + '\n' + m.group(2), text)
                else:
                    text = text.replace('<link rel="stylesheet" href="examples.css">', picked)
                with open(os.path.join(ex_out, name), 'w', encoding='utf-8') as fh:
                    fh.write(text)
    write_draw_page(out_dir)
    # the drawing of the network, for any page: dist/hunch-netfig.js is src/netfig.js as it is
    shutil.copyfile(os.path.join(ROOT, 'src', 'netfig.js'), os.path.join(ROOT, 'dist', 'hunch-netfig.js'))
    for src in ('dist/Hunch-Regular.woff2', 'dist/Hunch-Regular.ttf', 'dist/Hunch-Bold.ttf', 'dist/Hunch-Bold.woff2', 'dist/hunch.js',
                'dist/hunch-netfig.js', 'dist/preview.png'):
        if os.path.exists(os.path.join(ROOT, src)):
            shutil.copyfile(os.path.join(ROOT, src), os.path.join(out_dir, os.path.basename(src)))
    # The other pages stand alone in the project folder, with the fonts inside them (3.7 MB
    # each).  On a host the font files are beside them: there the pages name the files, so a font
    # is fetched once for the whole site, and the bold one only by a page that sets something bold.
    for name in ('specimen.html', 'notes.html', 'net-check.html', 'guide.html', 'words.html'):
        if not os.path.exists(os.path.join(ROOT, name)):
            continue
        text = open(os.path.join(ROOT, name), encoding='utf-8').read()
        before = len(text)
        text = text.replace('url(data:font/woff2;base64,%s)' % font, 'url("Hunch-Regular.woff2")')
        text = text.replace('url(data:font/woff2;base64,%s)' % bold, 'url("Hunch-Bold.woff2")')
        assert 'url("Hunch-Regular.woff2")' in text and 'base64,d09GMg' not in text, name     # no font left inside
        tab = '' if 'rel="icon"' in text else '<link rel="icon" href="data:image/svg+xml,%s">\n' % quote(icon, safe='')
        text = text.replace('</head>', tab + PRELOAD + '</head>', 1)
        with open(os.path.join(out_dir, name), 'w', encoding='utf-8') as fh:
            fh.write(text)
        print('site/%s %d KB (alone: %d KB)' % (name, len(text) // 1000, before // 1000))
    print('site/index.html', os.path.getsize(os.path.join(out_dir, 'index.html')) // 1000, 'KB, and build/site-body.html',
          os.path.getsize(os.path.join(ROOT, 'build', 'site-body.html')) // 1000, 'KB')


if __name__ == '__main__':
    main()
