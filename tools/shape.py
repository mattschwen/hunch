"""Shape text with HarfBuzz (the shaper Chrome, Firefox and Android use) and
show what the font would draw: typed text, then the ghost prediction.

    python tools/shape.py "thank y" "looking f"      # ad-hoc
    python tools/shape.py --test                       # regression checks
"""
import json
import os
import sys

import uharfbuzz as hb

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
W = 600
NAMES = {'quotesingle': "'", 'quoteright': '\u2019', 'space': ' ', 'period': '.', 'comma': ',',
         'exclam': '!', 'question': '?', 'hyphen': '-', 'colon': ':', 'equal': '=', 'arrowright': '\u2192',
         'zero': '0', 'one': '1', 'two': '2', 'three': '3', 'four': '4', 'five': '5', 'six': '6',
         'seven': '7', 'eight': '8', 'nine': '9'}

# the glyph names and probes of the built font: build/meta.json after a build here, else the copy that
# ships beside the fonts in dist/ (so a fresh clone can test and make pages without building)
_META = [os.path.join(ROOT, 'build', 'meta.json'), os.path.join(ROOT, 'dist', 'hunch-meta.json')]
_meta = json.load(open(next((p for p in _META if os.path.exists(p)), _META[-1])))
ORDER = _meta['order']
_blob = hb.Blob.from_file_path(os.path.join(ROOT, 'dist', 'Hunch-Regular.ttf'))
FONT = hb.Font(hb.Face(_blob))


def shape(text, eager=False, calt=True, feel=True, detail=False, extra=()):
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    features = {'calt': calt, 'ss01': eager, 'liga': feel, 'kern': feel}
    features.update({tag: True for tag in extra})
    hb.shape(FONT, buf, features)
    names = [ORDER[i.codepoint] for i in buf.glyph_infos]
    advance = sum(p.x_advance for p in buf.glyph_positions)
    ghost = {}
    for nm in names:
        if nm.startswith('gh.'):
            parts = nm.split('.')
            ghost[int(parts[2])] = NAMES.get(parts[1], parts[1])
    g = ''.join(ghost.get(k, ' ') for k in range(max(ghost) + 1)) if ghost else ''
    if detail:
        return g, advance, names, [p.y_offset for p in buf.glyph_positions]
    return g, advance, names


_face = hb.Face(_blob)
_probes = {}


def proofread(text):
    """Fix every marked word, the way a page can: read each growing prefix back with feature ss05 on
    (every mark says its fix) and apply what it says, left to right."""
    import re
    word = re.compile(r"[A-Za-z'\u2019]+")
    done = 0
    for _ in range(60):
        for m in re.finditer(r'\S+', text):
            if m.end() <= done:
                continue
            said = read_back(text[:m.end()] + ' ', spell=True)[1].strip()
            if not said:
                done = m.end()
                continue
            fix = said[1:].strip()
            words = list(word.finditer(text[:m.end()]))
            target = words[-2] if said[0] == '=' else words[-1]
            if fix == 'once':
                text = text[:target.start()].rstrip() + text[target.end():]
            else:
                if target.group()[0].isupper():
                    fix = fix[0].upper() + fix[1:]
                text = text[:target.start()] + fix + text[target.end():]
            done = target.start()
            break
        else:
            return text
    return text


def read_back(text, eager=False, spell=False):
    """The reply as a page can learn it: by measuring the line at each position of the PROB axis."""
    def width(p):
        if p not in _probes:
            _probes[p] = hb.Font(_face)
            _probes[p].set_variations({'PROB': p})
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(_probes[p], buf, {'calt': True, 'ss01': eager, 'ss05': spell, 'liga': False, 'kern': False})
        return sum(q.x_advance for q in buf.glyph_positions)
    base, out = width(0), ''
    for k in range(_meta['max_reply']):
        d = round((width(k + 1) - base) / _meta['probe_step'])
        out += _meta['probe'][d - 1] if d else ' '
    return base, out.rstrip()


def feel_back(text, extra=()):
    """How the line feels, as a page can learn it: extra width at the seven feeling positions of PROB.
    Each number is the sum, over the letters drawn in that manner, of their strength."""
    def width(p):
        if p not in _probes:
            _probes[p] = hb.Font(_face)
            _probes[p].set_variations({'PROB': p})
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        features = {'calt': True, 'liga': True, 'kern': False}
        features.update({tag: True for tag in extra})
        hb.shape(_probes[p], buf, features)
        return sum(q.x_advance for q in buf.glyph_positions)
    base = width(0)
    return {name: round((width(at) - base) / _meta['probe_step']) for name, at in _meta['feel_at'].items()}


# ---- the network (src/net.py), as a page meets it: by measuring ---------------------------------
def net_sums(text, order=True):
    """Layer one, done by the shaper: the extra width of the line at each position of the NSUM axis.
    order: with the rules of word order on (feature ss07), as a page measures it."""
    def width(k):
        key = ('NSUM', k)
        if key not in _probes:
            _probes[key] = hb.Font(_face)
            _probes[key].set_variations({'NSUM': k})
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(_probes[key], buf, {'calt': True, 'liga': False, 'kern': False, 'ss07': order})
        return sum(q.x_advance for q in buf.glyph_positions)
    base = width(0)
    return [width(k + 1) - base for k in range(len(_meta['net']['hidden']))]


def net_tones(sums, direct=None):
    """Layer two, done by the font's avar table: write the sums onto the hidden axes, switch the
    network on, and read each tone off the width of its private-use probe glyph.
    direct: skip the network and set the tone axes themselves (what a script does without avar 2)."""
    font = hb.Font(_face)
    if direct is None:
        axes = dict(zip(_meta['net']['hidden'], sums), NNON=1)
    else:
        axes = dict(zip(_meta['net']['tones'], direct))
    font.set_variations(axes)
    out = []
    for j in range(len(_meta['net']['tones'])):
        buf = hb.Buffer()
        buf.add_str(chr(0xE001 + j))
        buf.guess_segment_properties()
        hb.shape(font, buf, {})
        out.append(buf.glyph_positions[0].x_advance / 1000)
    return out


def net_tests():
    """The font must do the network's arithmetic exactly as plain code does (src/net.py)."""
    sys.path.insert(0, os.path.join(ROOT, 'src'))
    import net
    import train
    tables = net.load(os.path.join(ROOT, 'data'))
    if not tables or not _meta['net']['trained']:
        print('ok   the network is not trained yet: nothing to compare')
        return 0
    bad = 0
    lines = ['I am so happy to see you', 'this is terrible and I hate it', 'I am not happy about this',
             'oh great, another meeting', 'send it asap, the deadline is today', 'the meeting is at three',
             'I feel so alone tonight', 'calm down and breathe slowly', 'I was scared of the dark',
             'WHY is this STILL broken?!', 'i recieve teh mesage', 'xqzv blorp', 'thank y', 'who are you?',
             # word order: the word before, a negation up to three words back, the start of the line, a comma between
             'not at all happy', 'happy, not sad', "I don't like it at all", 'no longer scared of a dog',
             'Thanks for nothing, really', 'so glad you could finally join us', 'a bit worried, we need it asap']
    worst = 0.0
    for text in lines:
        want_sums = net.sums(tables, train.features(text))
        got_sums = net_sums(text)
        want = net.forward(tables, want_sums)
        got = net_tones(got_sums)
        gap = max(abs(a - b) for a, b in zip(want, got))
        worst = max(worst, gap)
        ok = got_sums == want_sums and gap <= 0.002
        bad += not ok
        print('%s %-36r sums match: %s; tones by the font %s, largest gap %.4f'
              % ('ok  ' if ok else 'FAIL', text, got_sums == want_sums, ' '.join('%.2f' % v for v in got), gap))
    # A word the font does not know is not read as a short known word it starts with ("Nazareth" is not
    # "na", "Madison" not "mad"), nor as a long one it runs four or more letters past ("watchtower" is not
    # "watch").  A short ending still reads as its known start.
    zero = [0] * len(_meta['net']['hidden'])
    for text, same in [('Nazareth', None), ('I live in Madison', 'I live in'), ('my friend Sadie', 'my friend'),
                       ('watchtower', None), ('happyish', 'happy')]:
        got = net_sums(text)
        want = zero if same is None else net_sums(same)
        ok = got == want
        bad += not ok
        print('%s %-22r is read as %s' % ('ok  ' if ok else 'FAIL', text, repr(same) if same else 'no word at all'))
    # A misspelling reads as its fix, word order and all: "dont" is a negation, as "don't" is.
    for typed, fixed in (("I dont like it at all", "I don't like it at all"), ('im so hapy today', "im so happy today"),
                         ('i cant believe you did this', "i can't believe you did this")):
        ok = net_sums(typed) == net_sums(fixed)
        bad += not ok
        print('%s %-30r reads as %r' % ('ok  ' if ok else 'FAIL', typed, fixed))
    # A word in capitals is read as the word, and once as shouting (CAPS in src/build.py, under ss07); where the
    # font draws, nothing changes.  "I AM SO HAPPY" adds up to "I am so happy" and three shouts.
    shout = [a - b for a, b in zip(net_sums('HE'), net_sums('He'))]
    want = [a + 3 * b for a, b in zip(net_sums('I am so happy'), shout)]
    ok = net_sums('I AM SO HAPPY') == want and any(shout)
    bad += not ok
    print('%s %r is read as %r and three shouts' % ('ok  ' if ok else 'FAIL', 'I AM SO HAPPY', 'I am so happy'))
    drawn = shape('I AM SO HAPPY')[2]
    ok = not any('.up' in g for g in drawn) and any(g.startswith('H') for g in drawn)
    bad += not ok
    print('%s where the font draws, a word in capitals keeps its capitals (no reading twins)' % ('ok  ' if ok else 'FAIL'))
    # Emoticons, stretched letters and "but", as the font reads a line (READ_EMO, READ_STRETCH in src/build.py; BUTS in
    # src/net.py): ":)" and ":(" read apart, a time and a link hold none, a letter typed again and again reads once.
    for ok, said in ((net_sums('great :)') != net_sums('great :('), '":)" and ":(" read apart'),
                     ('emo:smile' in train.features('great job :)'), '":)" is read as a smile'),
                     (not any(k.startswith('emo:') for k in train.features('meet at 12:30, see https://x.com')), 'a time and a link hold no emoticon'),
                     (net_sums('sooooo happy') == net_sums('so happy'), '"sooooo happy" reads as "so happy"'),
                     ('good' in train.features('a good book'), 'a double letter is left as it is ("good")'),
                     (not tables.get('order') or any(k.startswith('>') for k in train.features('great view but the food was awful')),
                      'the words after "but" carry a correction of their own')):
        bad += not ok
        print('%s %s' % ('ok  ' if ok else 'FAIL', said))
    # Swearing (data/swearing.txt): read by the network, never suggested.  No completion leads into a swear word,
    # and a swear word counts in the line ("you bitch" is not "you").
    for text in ('bitc', 'motherf', 'you jacka', 'what a dickh', 'bullsh'):
        said = read_back(text)[1].strip()
        ok = said == ''
        bad += not ok
        print('%s %-14r suggests nothing%s' % ('ok  ' if ok else 'FAIL', text, '' if ok else ': %r' % said))
    ok = net_sums('you bitch') != net_sums('you') and net_sums('holy shit') != net_sums('holy')
    bad += not ok
    print('%s swear words count in the line: "you bitch" is not "you", "holy shit" is not "holy"' % ('ok  ' if ok else 'FAIL'))
    if tables.get('order'):
        there, back = net_sums('not happy'), net_sums('happy not')
        ok = there != back
        bad += not ok
        print('%s word order changes what the font adds up: %r %s, %r %s' % ('ok  ' if ok else 'FAIL', 'not happy', there, 'happy not', back))
        for text in ('not happy', 'oh great, another meeting'):       # with the rules off, the plain sum of the words
            want = net.sums({'features': tables['features']}, [k for k in train.features(text) if k in tables['features']])
            got = net_sums(text, order=False)
            ok = got == want and got != net_sums(text)
            bad += not ok
            print('%s %-28r without ss07 the font adds up the words alone' % ('ok  ' if ok else 'FAIL', text))
    if tables['info'].get('lessons'):                      # lessons in sarcasm: the same opening, read two ways
        for sour, sweet in [('Love how the printer jams every time I need it', 'Love how the garden looks this spring'),
                            ('Thanks for the quick reply, it only took you a month.', 'Thanks for the quick reply, that really helped.'),
                            ('Nice work deleting the file we spent a week building.', 'Nice work on the report, it reads well')]:
            a, b = net_tones(net_sums(sour)), net_tones(net_sums(sweet))
            ok = a[2] > a[0] and b[0] > b[2]
            bad += not ok
            print('%s sarcasm: %r reads as anger (%.2f over joy %.2f), its sincere twin as joy (%.2f over anger %.2f)'
                  % ('ok  ' if ok else 'FAIL', sour[:34], a[2], a[0], b[0], b[2]))
    if 10 in tables['info'].get('rounds', ()):                 # the tenth round (5.69): a feeling named is not a feeling felt, a plain
        floor = tables['info']['mood_floor']               # question is not a complaint, and warmth after a question is meant
        for felt, named, i in [('I am so angry right now', 'I am testing the word angry', 2),
                               ("I'm really sad today", 'the meter says sad for some reason', 3)]:
            a, b = net_tones(net_sums(felt))[i], net_tones(net_sums(named))[i]
            ok = a >= 0.5 and b < floor
            bad += not ok
            print('%s a feeling felt and the same word named: %r reads %s %.2f, %r %.2f (under the floor, %.2f)'
                  % ('ok  ' if ok else 'FAIL', felt, net.TONES[i][1], a, named, b, floor))
        a, b = net_tones(net_sums('why is this still broken?'))[2], net_tones(net_sums('why is this blue?'))[2]
        ok = a >= 0.5 and b < floor
        bad += not ok
        print('%s a complaint put as a question reads as anger (%.2f), a plain question that opens the same does not (%.2f)'
              % ('ok  ' if ok else 'FAIL', a, b))
        a, b = net_tones(net_sums('is this on? I love it')), net_tones(net_sums('why is this broken again? I love it.'))
        ok = a[0] > a[2] and b[2] > b[0]
        bad += not ok
        print('%s warmth after a plain question is meant (joy %.2f over anger %.2f), after a complaint it is mock praise (anger %.2f over joy %.2f)'
              % ('ok  ' if ok else 'FAIL', a[0], a[2], b[2], b[0]))
        a = net_tones(net_sums('This is a test, why is this showing up as anger? I love you!'))     # the line that asked for the round
        ok = a[0] > a[2]
        bad += not ok
        print('%s the line the owner typed, which read as anger 0.73, reads as joy (%.2f over anger %.2f)' % ('ok  ' if ok else 'FAIL', a[0], a[2]))
    if 11 in tables['info'].get('rounds', ()):                 # the eleventh round: praise that is meant may open as mock praise does
        for meant, mock in [('Lovely weather for a picnic, bring a blanket.', 'Lovely weather for a picnic, the rain has soaked the blanket.'),
                            ('Great idea', 'Great idea, now nothing works at all.'),
                            ('Oh wow, this is beautiful', 'Oh wow, you broke it again')]:
            a, b = net_tones(net_sums(meant)), net_tones(net_sums(mock))
            ok = a[0] > a[2] and a[6] < b[6] and b[6] >= 0.5 and (a[6] < 0.5 or 'picnic' in meant)     # (the picnic is still 0.53)
            bad += not ok
            print('%s praise that is meant: %r reads joy %.2f over anger %.2f, sarcasm %.2f; %r sarcasm %.2f'
                  % ('ok  ' if ok else 'FAIL', meant, a[0], a[2], a[6], mock, b[6]))
        a = net_tones(net_sums('why is this showing up as anger?'))[2]      # (5.69 read it as anger, 0.33)
        ok = a < tables['info']['mood_floor']
        bad += not ok
        print('%s a question that names the feeling shown is under the floor (anger %.2f)' % ('ok  ' if ok else 'FAIL', a))
    def clocked(text, extra=()):              # feature ss08: how many glyphs of the line move with the clock
        def width(on):
            buf = hb.Buffer(); buf.add_str(text); buf.guess_segment_properties()
            feats = {'calt': True, 'liga': True, 'kern': True, 'ss08': on}
            feats.update({f: True for f in extra})
            hb.shape(hb.Font(_face), buf, feats)
            return sum(q.x_advance for q in (buf.glyph_positions or []))
        return (width(True) - width(False)) // _meta['net'].get('moves', 100)
    if _meta['net'].get('moves'):
        for text, extra, want in [('the meeting is at three', (), False), ('I am so happy', (), True), ('I am so happy', ('ss06',), False),
                                  ('I will definately', ('ss06',), True), ('see you soon :)', ('ss06',), True), ('', (), False)]:
            got = clocked(text, extra)
            ok = (got > 0) == want
            bad += not ok
            print('%s %-26r %-8s moving glyphs counted by ss08: %d' % ('ok  ' if ok else 'FAIL', text, '+'.join(extra), got))
    # features ss09 and ss10: on which clocks a line moves of itself, and how fast
    P = _meta['net'].get('probe')
    def how(text, extra=()):
        def width(tag):
            buf = hb.Buffer(); buf.add_str(text); buf.guess_segment_properties()
            feats = {'calt': True, 'liga': True, 'kern': True}
            feats.update({f: True for f in extra})
            if tag:
                feats[tag] = True
            hb.shape(hb.Font(_face), buf, feats)
            return sum(q.x_advance for q in (buf.glyph_positions or []))
        base = width(None)
        n = (width('ss08') - base) // _meta['net']['moves']
        a, b = (width('ss09') - base) // P['unit'], (width('ss10') - base) // P['unit']
        j, rest = divmod(a, P['j'])
        w, c = divmod(rest, P['s'])
        fast, mid = divmod(b, P['fast'])
        return {'n': n, 'c': c, 's': w, 'j': j, 'mid': mid, 'fast': fast}
    if P:
        for text, extra, want in [('the meeting is at three', (), ''), ('I am so happy', (), 'cs'), ('I hate this', (), 'j'),
                                  ('I am so happy', ('ss06',), ''), ('I will definately', ('ss06',), None),
                                  ('thank y', ('ss06',), None), ('see you soon :)', ('ss06',), None), ('send it asap!', ('ss06',), None)]:
            got = how(text, extra)
            on = ''.join(k for k in 'csj' if got[k])
            # every glyph that moves is on a clock, none is counted on a clock without moving, and none is both middling and fast
            ok = (want is None or on == want) and max(got['c'], got['s'], got['j']) <= got['n'] <= got['c'] + got['s'] + got['j'] \
                and got['mid'] + got['fast'] <= got['n'] and (got['n'] > 0) == bool(on)
            bad += not ok
            print('%s %-26r %-5s moves on %-3s: %d glyphs (%d on c, %d on s, %d on j; %d middling, %d fast)'
                  % ('ok  ' if ok else 'FAIL', text, '+'.join(extra), on or '-', got['n'], got['c'], got['s'], got['j'], got['mid'], got['fast']))
    direct = ([0.25, 0, 0.5, 0, 0, 1, 0.75] + [0.5, 0.25] * 8)[:len(_meta['net']['tones'])]      # (the tones, then the readings)
    got = net_tones(None, direct=direct)
    ok = got == direct
    bad += not ok
    print('%s setting the tone axes directly (the path without avar 2) reads back the same: %s' % ('ok  ' if ok else 'FAIL', got))
    font = hb.Font(_face)
    font.set_variations({'NNON': 1})
    buf = hb.Buffer(); buf.add_str('\ue000'); buf.guess_segment_properties(); hb.shape(font, buf, {})
    ok = buf.glyph_positions[0].x_advance == 1000
    bad += not ok
    print('%s the avar-2 flag glyph widens when the network is on' % ('ok  ' if ok else 'FAIL'))
    for text in ('I am so happy to see you', 'thank y'):          # the network must not disturb the layout
        f = hb.Font(_face)
        f.set_variations(dict(zip(_meta['net']['hidden'], net_sums(text)), NNON=1, TIMC=0.4, JITR=0.7))
        buf = hb.Buffer(); buf.add_str(text); buf.guess_segment_properties()
        hb.shape(f, buf, {'calt': True, 'liga': True, 'kern': True, 'ss06': True})
        ok = sum(q.x_advance for q in buf.glyph_positions) == len(text) * W
        bad += not ok
        print('%s %-28r keeps its width with the network on' % ('ok  ' if ok else 'FAIL', text))
    return bad


def moods(text, extra=()):
    """Mood tag of each typed word ('' = neutral), ignoring the bounce/tremble alternation."""
    _, _, names = shape(text, extra=extra)
    out, cur = [], set()
    for nm in names + ['space']:
        if nm.startswith('gh.'):
            continue
        if nm == 'space':
            out.append('/'.join(sorted(cur)))
            cur = set()
            continue
        base, _, tag = (nm[:-5] if nm.endswith('.land') else nm).partition('.')
        if len(base) == 1 or base in ('quotesingle', 'quoteright'):
            tag = '' if tag == 'init' else tag
            painted = tag.endswith('.c')
            tag = tag[:-2] if painted else tag
            if tag[:3] in ('joy', 'fea') or tag[:2] == 'wv':
                tag = tag[:-1]                              # drop the wave / tremble phase letter
            cur.add(tag + ('+colour' if painted else ''))
    return out


def lifts(text):
    """Vertical shift of each typed glyph."""
    _, _, names, ys = shape(text, detail=True)
    return [y for nm, y in zip(names, ys) if not nm.startswith('gh.')]


CASES = [
    # text, eager, expected ghost
    ('th', False, 'e'),
    ('Th', False, 'e'),
    ('thank y', False, 'ou for'),
    ('Thank y', False, 'ou for'),
    ('thank you', False, ''),                 # a guess at the next word waits for ss01: it would hang off wrapped rows
    ('thank you', True, ' for'),
    ('looking f', False, 'orward to'),
    ('I am looking f', False, 'or a'),
    ('looking forward t', False, 'o'),
    ('a l', False, 'ot of'),
    ('as s', False, 'oon as'),
    ('i do', False, ''),                         # "do" is a word already: extending it waits for ss01
    ('i do', True, "n't know"),
    ('I do', False, ''),                         # "do" is a word already: extending it waits for ss01
    ('I do', True, "n't know"),
    ("I don't k", False, 'now'),
    ('I don’t k', False, 'now'),
    ('let me k', False, 'now if'),
    ('of c', False, 'ourse'),
    ('tomo', False, 'rrow'),
    ('have a g', False, 'reat'),
    ('Hello, how are y', False, 'ou'),
    ('xqz', False, ''),
    ('THANK', False, ''),
    ('thank you.', False, ''),
    ('thank ', False, ''),
    ('thank ', True, 'you'),
    ('a lot ', True, 'of'),
    ('looking forward ', True, 'to'),
    ('thank y and xq', False, ''),
    ('more', False, ''),                 # a guess at the next word waits for ss01: it would hang off wrapped rows
    ('more', True, ' than'),
    ('"th', False, 'e'),
    ("'th", False, 'e'),
    ('well-kn', False, 'ow'),
    ('na\u00efve', False, ''),                          # no guess starts inside an accented word
    ('caf\u00e9 th', False, 'e'),
    # it answers
    ('what are you?', False, ' a font with a hunch.'),
    ('What are you?', False, ' a font with a hunch.'),
    ('what is the capital of France?', False, ' paris.'),
    ('what is the capital of france?', False, ' paris.'),
    ("what's your name?", False, ' hunch.'),
    ('what\u2019s your name?', False, ' hunch.'),
    ('why?', False, ' because it comes next.'),
    ('Do you love me?', False, " i'm a font. but yes."),
    ('I love you!', False, ' noted, in hairline.'),
    ('what is the opposite of hot?', False, ' cold.'),
    ('what comes after friday?', False, ' saturday.'),
    ('what is 7 times 8?', False, ' 56.'),
    ('what is the capital of Mongolia?', False, ' ulaanbaatar.'),
    ('what is the capital of new zealand?', False, ' wellington.'),
    ("What's the capital of South Africa?", False, ' pretoria, cape town, bloemfontein.'),
    ('what is the capital of New Mexico?', False, ' santa fe.'),
    ('what is the symbol for gold?', False, ' au.'),
    ('who wrote Hamlet?', False, ' shakespeare.'),
    ('who wrote hamlet?', False, ' shakespeare.'),
    ('how many legs does a spider have?', False, ' 8.'),
    ('what does the fox say?', False, ' nobody knows.'),
    ('What is 12 plus 9?', False, ' 21.'),
    ('what is 3 minus 5?', False, ' -2.'),
    ('what is 30 plus 30?', False, ''),
    ('what are you? xq', False, ''),
    ('what are you', False, ''),
    # it adds
    ('7x8=', False, '56'),
    ('7 x 8 =', False, ' 56'),
    ('12+9=', False, '21'),
    ('3-5=', False, '-2'),
    ('12*12=', False, '144'),
    ('total: 20+20=', False, '40'),
    ('112+3=', False, ''),
    ('1.5+2=', False, ''),
    ('2+12+3=', False, ''),
    ('25+30=', False, ''),
    # it proofreads
    ('teh', False, ' \u2192 the'),
    ('Teh', False, ' \u2192 the'),
    ('definately', False, ' \u2192 definitely'),
    ('I will recieve it', False, ''),
    ('alot', False, ' \u2192 a lot'),
    ('I should of', False, ' \u2192 have'),
    ('84/7=', False, '12'),
    ('I missed the train :(', False, ' oh no.'),          # a typed face at the end gets a word back
    ('we won :)', False, ' nice.'),
    ('love you <3', False, ' likewise.'),
    ('stop it >:(', False, ' breathe.'),
    ("I cried :'(", False, " i'm here."),
    ('ok :) then', False, ''),
    ('how many keys are on a piano?', False, ' 88.'),
    ('who painted the Mona Lisa?', False, ' leonardo da vinci.'),
    ('who painted the mona lisa?', False, ' leonardo da vinci.'),
    ('tell me a joke!', False, ' a font walks into a bar. wrong type.'),
    ('what does tab do?', False, ' it takes my reply.'),
    ('I feel so alone.', False, " i'm sorry. i'm here."),        # a sentence ending on a mood word gets a reply in kind
    ('I am so happy!', False, ' glad to hear it.'),
    ('I am not happy.', False, " i'm sorry. i'm here."),
    ('I am not sad.', False, ' glad to hear it.'),
    ('I am not very happy.', False, ''),
    ('this is terrible.', False, " breathe. i'm listening."),
    ('I am so happy. And', False, ''),                    # only at the very end of the text
    ('the weather is fine.', False, ''),
    ('84 / 7 =', False, ' 12'),
    ('7/2=', False, ''),                                 # does not come out whole: it stays quiet
    ('what is 56 divided by 8?', False, ' 7.'),
    ('what is the square root of 144?', False, ' 12.'),
    ('what is 9 squared?', False, ' 81.'),
    ('is 17 prime?', False, ' yes.'),
    ('Is 9 odd?', False, ' yes.'),
    ('what is 14 in roman numerals?', False, ' xiv.'),
    ('how do you spell 12?', False, ' twelve.'),
    ('how many days in february?', False, ' 28. 29 in a leap year.'),
    ('what letter comes after q?', False, ' r.'),
    ('what is half of 90?', False, ' 45.'),
    ('it is more then', False, ' \u2192 than'),
    ('the the', False, ' \u2192 once'),
]

MARKED = [('I will recieve it', True), ('teh cat', True), ('the cat', False), ('recieved', True),
          ('recieves', False), ('teh', True),
          # slips that depend on the neighbouring word
          ('I could of gone', True), ('a piece of cake', False), ('it is more then enough', True),
          ('then we left', False), ('your welcome', True), ('your car', False), ('its a good idea', True),
          ('its tail is long', False), ('their is a problem', True), ('their house', False),
          ('that is to much', True), ('to the shop', False), ('it appeals to many people', False), ('I ate a apple', True), ('a car', False),
          ('a user', False), ('a european city', False), ('an car is here', True), ('an apple', False),
          ('an hour ago', False), ('I saw the the cat', True), ('the cat and the dog', False)]


FEEL = [
    ('I am so happy to see you', ['', 'joy2', 'joy3', 'joy3', 'joy2', 'joy1', '']),   # "so" is as strong as the word
    ('I am happy to see you', ['joy1', 'joy2', 'joy3', 'joy2', 'joy1', '']),
    ('I am a bit sad', ['', '', '', '', 'sad1']),      # turned down
    ('I feel kind of sad today', ['', '', '', '', 'sad1', '']),
    ('I am slightly worried', ['', '', '', 'fear1']),
    ('it was very scary', ['', 'fear2', 'fear3', 'fear3']),
    ('I am not very happy', ['', '', '', '', 'sad2']),
    ("don't worry", ['calm2', 'calm3']),
    ('not happy', ['sad2', 'sad3']),
    ('I hate this stupid thing', ['anger2', 'anger3', 'anger2', 'anger3', 'anger2']),
    ('I am sad, so sad', ['sad1', 'sad2', 'sad3', 'sad3', 'sad3']),
    ('happyx', ['']),
    ('na\u00efve', ['']),                              # accented letters are part of the word
    ('happ', ['']),
    ('happy', ['joy3']),
    ('Happy', ['joy3']),
    ('the weather is fine today', ['', '', '', '', '']),
    ('I love you', ['joy2', 'joy3', 'joy2']),
    ('do you love me?', ['joy1', 'joy2', 'joy3', 'joy2']),
    ('I was scared of teh dark', ['fear1', 'fear2', 'fear3', 'fear2', '', '']),
    ('no way!', ['', 'w2/w3/w4']),
    ('no way!!', ['', 'w3/w4']),                       # two marks: louder, further back
    ('I said NO', ['', '', 'w3']),                     # capitals shout
    ('this is GREAT', ['', '', 'w3']),
    ('Great', ['joy3']),                               # one capital is not shouting
    ('sooo', ['/wv']),                                 # a drawn-out word waves
    ('nooooo way', ['/wv', '']),
    ('soon too', ['', '']),                            # doubled letters are just spelling
    ('haha that is hilarious', ['joy3', 'joy2', 'joy2', 'joy3']),
    ('nice work today :)', ['', 'joy1', 'joy2', '']),         # a typed face is a mood at full strength
    ('I missed the train :(', ['', '', 'sad1', 'sad2', '']),
    ('please stop it >:(', ['', 'anger1', 'anger2', '']),
    ('see you soon <3 my friend', ['', 'joy1', 'joy2', '', 'joy2', 'joy1']),
    ('well...', ['t1/t2/t3/t4']),
    ('this is urgent', ['', '', 'rush']),              # a word that hurries leans forward
    ('this is *really* good', ['', '', 'w3', '']),     # stress, the way plain text marks it
    ('*no way* I said', ['w3', 'w3', '', '']),
    ("*don't* do it", ['/w3', '', '']),                # the apostrophe itself stays plain
    ('7*8 and x', ['', '', '']),
    ('fine (I guess so) then', ['', 'hush', 'hush', 'hush', '']),     # an aside, in brackets
    ('(just a thought)', ['hush', 'hush', 'hush']),
    ('oh no :( really', ['sad1', 'sad2', '', 'sad2']),
    ('urgently', ['rush']),
    ('hurry', ['rush']),
    ('hurrying home', ['rush', '']),
    ('well\u2026', ['t1/t2/t3/t4']),
]
# an outside judge sets the mood of the whole run: feature -> text -> moods
OUTSIDE = [
    ('ss13', 'the weather is fine', ['anger2', 'anger2', 'anger2', 'anger2']),
    ('ss13', 'oh great, another meeting', ['anger2', 'anger2', 'anger2', 'anger2']),   # sarcasm: font alone says joy
    ('ss11', 'I am so happy', ['joy2', 'joy2', 'joy2', 'joy3']),                       # both agree: the word peaks
    ('ss19', 'ok then', ['sad1', 'sad1']),
    ('ss15', 'xqzv blorp', ['fear2', 'fear2']),                                        # works on unknown words too
]
# optional typography: feature -> text -> glyph names expected somewhere in the result
FACE_CASES = [('well done :)', 'emo.smile2'), ('well done :-)', 'emo.smile3'), ('hmm ;)', 'emo.wink2'),
              ('love you <3', 'emo.heart2'), ('oh no :(', 'emo.frown2'), ('stop it >:(', 'emo.angry3'),
              ("I lost it :'(", 'emo.cry3'), ('we broke up </3', 'emo.broken3'), ('see http://x', 'slash')]
TYPO_SETS = [
    ('dlig', 'a -> b', 'lig.arrowright'), ('dlig', 'a <- b', 'lig.arrowleft'), ('dlig', 'a <-> b', 'lig.arrowboth'),
    ('dlig', 'x => y', 'lig.arrowdbl'), ('dlig', 'a != b', 'lig.notequal'), ('dlig', 'a === b', 'lig.equal3'),
    ('dlig', 'a == b', 'lig.equal2'), ('dlig', 'a <= b', 'lig.lessequal'), ('dlig', 'a >= b', 'lig.greaterequal'),
    ('ss03', 'yes -- no', 'lig.dash2'), ('ss03', 'yes --- no', 'lig.dash3'),
    ('ss03', 'she said "hi" to me', 'quotedblleft'), ('ss03', 'she said "hi" to me', 'quotedblright'),
    ('ss03', "it's 'fine' now", 'quoteleft'),
]
COLOURED = [
    ('I am so happy', ['', 'joy2+colour', 'joy3+colour', 'joy3+colour']),
    ('I feel sad', ['sad1+colour', 'sad2+colour', 'sad3+colour']),
    ('plain words here', ['', '', '']),
]
LIFT = [
    ('really?', [17, 26, 40, 61, 92, 140, 96]),
    ('ok. sure?', [0, 0, 0, 0, 40, 61, 92, 140, 96]),
    ('fine.', [0, 0, 0, 0, 0]),
]


def pose(name, **axes):
    """Where a glyph's ink starts (x, top y) at a position on the motion axes."""
    f = hb.Font(hb.Face(_blob))
    f.set_variations(axes)
    e = f.get_glyph_extents(ORDER.index(name))
    return e.x_bearing, e.y_bearing


def moved(name, **axes):
    (x0, y0), (x1, y1) = pose(name), pose(name, **axes)
    return x1 - x0, y1 - y0


def box(name, **axes):
    """Width and height of a glyph's ink at a position on the axes."""
    f = hb.Font(hb.Face(_blob))
    f.set_variations(axes)
    e = f.get_glyph_extents(ORDER.index(name))
    return (abs(e.width), abs(e.height)) if e else (0, 0)       # no ink at all reports as None


FOLDED = (300, 660)


def told_tests():
    """The font is told the time through axes; reply glyphs fold away or open accordingly."""
    names = shape('what time is it?')[2]
    checks = [
        ('time question carries both replies', 'lv.no.1' in names and 'lv.h2' in names and 'lv.itis' in names),
        ('untold: the apology is drawn', box('lv.no.1')[0] > 0),
        ('told: the apology folds away', box('lv.no.1', CLOK=1) == (0, 0)),
        # a folded digit still has a box: its seven bars each shrink to their own middle
        ('untold: "it is" is folded, every digit bar is shut', box('lv.itis') == (0, 0) and box('lv.h2') == FOLDED),
        ('told: "it is" opens', box('lv.itis', CLOK=1)[0] > 600),
        ('digit 1 opens only the two right bars', box('lv.h2', CLOK=1, HRON=1) == (315, 660)),
        ('digit 8 is the full figure', box('lv.h2', CLOK=1, HRON=8) == (330, 690)),
        ('digit 7 opens top and right bars', box('lv.m2', CLOK=1, MNON=7) == (315, 675)),
        ('digits stay shut if the clock is not known', box('lv.h2', HRON=8) == FOLDED),
        ('friday shows on day 4 only', box('lv.day4', CLOK=1, WDAY=4)[0] > 0 and box('lv.day4', CLOK=1, WDAY=3) == (0, 0)
         and box('lv.day4', CLOK=1) == (0, 0)),
        ('monday shows on day 0 only', box('lv.day0', CLOK=1)[0] > 0 and box('lv.day0', CLOK=1, WDAY=4) == (0, 0)
         and box('lv.day0') == (0, 0)),
        ('day question uses the day glyphs', 'lv.day6' in shape('what day is it?')[2]),
        ('date question carries day digits and months', all(g in shape('what is the date?')[2]
                                                            for g in ('lv.d1', 'lv.d2', 'lv.mon0', 'lv.mon11', 'lv.no.1'))),
        ('november shows on month 10 only', box('lv.mon10', CLOK=1, MNTH=10)[0] > 0
         and box('lv.mon10', CLOK=1, MNTH=9) == (0, 0) and box('lv.mon10', CLOK=1) == (0, 0)),
        ('january shows on month 0 only', box('lv.mon0', CLOK=1)[0] > 0 and box('lv.mon0', CLOK=1, MNTH=10) == (0, 0)
         and box('lv.mon0') == (0, 0)),
        ('the leading day digit is empty at 0', box('lv.d1', CLOK=1) == FOLDED and box('lv.d1', CLOK=1, DAYT=2) == (330, 690)),
        ('month question uses its own month glyphs', 'lv.mth5' in shape('what month is it?')[2]),
        ('year question carries four digits', all(g in shape('what year is it?')[2] for g in ('lv.y1', 'lv.y2', 'lv.y3', 'lv.y4'))),
        ('the century opens only when told', box('lv.y1') == FOLDED and box('lv.y1', CLOK=1) == (330, 690)),
        ('year digits follow their axes', box('lv.y3', CLOK=1, YRTN=1) == (315, 660) and box('lv.y4', CLOK=1, YRON=8) == (330, 690)),
    ]
    bad = 0
    for label, ok in checks:
        bad += not ok
        print('%s told the time: %s' % ('ok  ' if ok else 'FAIL', label))
    return bad


# glyph, axis position, expected shift of its ink (dx, dy); None = any non-zero
MOVES = [
    ('a.joy3a', dict(TIMC=1), (0, -160)),          # wave, phase 0: full swing down at half time
    ('a.joy3b', dict(TIMS=1), (0, 80)),           # a quarter turn behind
    ('a.joy3c', dict(TIMC=1), (0, 160)),           # half a turn behind: up when the first is down
    ('a.joy1a', dict(TIMC=1), (0, -53)),          # one third of the mood, one third of the swing
    ('a.calm3', dict(TIMC=1), (0, -30)),
    ('a.sad3', dict(TIMC=1), (0, -40)),
    ('a.anger3', dict(JITR=1), (30, 0)),
    ('a.anger3', dict(JITR=-1), (-30, 0)),
    ('a.anger3', dict(TIMC=1), (0, 0)),           # anger shakes, it does not bob
    ('o.fear3a', dict(JITR=1), None),
    ('o.fear3a', dict(JITR=-1), (0, 0)),          # each letter twitches on its own half
    ('o.fear3b', dict(JITR=-1), None),
    ('a.w4', dict(TIMC=1), (0, -120)),
    ('a.t4', dict(TIMC=1), (40, -36)),
    ('gh.a.3', dict(KICK=1), (200, 0)),
    ('gh.a.3', dict(TIMC=1), (0, 0)),             # a sure guess holds still
    ('gh.a.0.f2', dict(TIMC=1), (0, -80)),        # an unsure one wavers
    ('sq', dict(TIMC=0.5, TIMS=1), None),         # the wave under a misspelling runs along the word
    ('l', dict(slnt=-14), None),
    ('gh.o', dict(INKS=1), None),                 # the hairline thickens into ink
    ('l.land', dict(KICK=1), (0, 170)),           # the newest letter drops in from above
    ('l', dict(TIMC=1, TIMS=1, JITR=1, KICK=1), (0, 0)),   # plain text never moves on the clocks
]


CURLED = ("don't", "I can't do this", "it's fine", "he'll be late", "my memory's hazy", "the customers' orders", "Sun's out",
          "you're a star", "they've gone", "we'd rather not", "I'm so happy", "the boiler's dead again")


def world_tests():
    """What is not in ASCII, as the network reads it and as the tones draw it."""
    sys.path.insert(0, os.path.join(ROOT, 'src'))
    from glyphs import GLYPHS
    from glyphs_ext import PARTS
    bad = 0

    def tell(ok, what):
        print('%s %s' % ('ok  ' if ok else 'FAIL', what))
        return not ok
    apart = [t for t in CURLED if net_sums(t) != net_sums(t.replace("'", '\u2019'))]
    bad += tell(not apart, 'a line with \u2019 reads as the same line with \' (%d lines)%s' % (len(CURLED), ': not ' + ', '.join(apart) if apart else ''))
    tones = _meta['net']['tones'][:7]
    drawn = [(n, chr(codes[0])) for n, (codes, els) in GLYPHS.items() if els and codes and codes[0] >= 128]
    for tone in tones:
        # (a tone may leave a small dot where it is and only change its size, so both are looked at)
        still = [c for n, c in drawn if box(n, **{tone: 1}) == box(n) and pose(n, **{tone: 1}) == pose(n)]
        bad += tell(not still, '%s draws every character past ASCII its own way (%d)%s' % (tone, len(drawn), ': not ' + ' '.join(still) if still else ''))
    off = []
    for n, (letter, aside, mark, to) in PARTS.items():       # a letter rides the wave with its mark, as it rides without
        a, b = moved(letter, NJOY=1, TIMC=1), moved(letter, NJOY=1)
        c, d = moved(n, NJOY=1, TIMC=1), moved(n, NJOY=1)
        if abs((a[1] - b[1]) - (c[1] - d[1])) > 1:
            off.append(chr(GLYPHS[n][0][0]))
    bad += tell(not off, 'joy moves an accented letter and its mark together, as it moves the letter (%d)%s' % (len(PARTS), ': not ' + ' '.join(off) if off else ''))
    return bad


def run_tests():
    bad = told_tests() + net_tests() + world_tests()
    for name, axes, want in MOVES:
        got = moved(name, **axes)
        ok = (got != (0, 0)) if want is None else got == want
        bad += not ok
        print('%s %-12s %-28s moved=%s%s' % ('ok  ' if ok else 'FAIL', name, axes, got,
                                             '' if ok else '  want %s' % (want,)))
    # widths and glyph choice must not depend on the clocks
    f = hb.Font(hb.Face(_blob))
    f.set_variations(dict(TIMC=0.37, TIMS=-0.6, JITR=0.8, KICK=0.5, slnt=-9))
    for text in ('I am so happy to see you', 'thank y', 'what are you?', 'teh', 'really? no way! well...'):
        buf = hb.Buffer(); buf.add_str(text); buf.guess_segment_properties()
        hb.shape(f, buf, {'calt': True, 'liga': True, 'kern': True})
        ok = ([ORDER[i.codepoint] for i in buf.glyph_infos] == shape(text)[2]
              and sum(q.x_advance for q in buf.glyph_positions) == len(text) * W)
        bad += not ok
        print('%s %-28r same glyphs and width while moving' % ('ok  ' if ok else 'FAIL', text))
    for text, want in FEEL:
        got = moods(text)
        _, advance, _ = shape(text)
        ok = got == want and advance == len(text) * W
        bad += not ok
        print('%s %-28r moods=%s%s' % ('ok  ' if ok else 'FAIL', text, got, '' if ok else '  want %s' % want))
    for feat, text, want in OUTSIDE:
        got = moods(text, extra=(feat,))
        _, advance, _ = shape(text, extra=(feat,))
        ok = got == want and advance == len(text) * W
        bad += not ok
        print('%s %s %-28r moods=%s%s' % ('ok  ' if ok else 'FAIL', feat, text, got, '' if ok else '  want %s' % want))
    for text, want in FACE_CASES:
        _, advance, names = shape(text)
        ok = want in names and advance == len(text) * W
        bad += not ok
        print('%s face %-18r -> %s%s' % ('ok  ' if ok else 'FAIL', text, want, '' if ok else '  got %s' % names))
    for feat, text, want in TYPO_SETS:
        _, advance, names = shape(text, extra=(feat,))
        _, _, plain = shape(text)
        ok = want in names and want not in plain and advance == len(text) * W
        bad += not ok
        print('%s %s %-24r has %s%s' % ('ok  ' if ok else 'FAIL', feat, text, want, '' if ok else '  got %s' % names))
    _, advance, names = shape('Paris, 42!', calt=False, feel=False, extra=('ss04',))
    ok = names == ['hl.p', 'hl.a', 'hl.r', 'hl.i', 'hl.s', 'hl.comma', 'space', 'hl.four', 'hl.two', 'hl.exclam'] \
        and advance == 10 * W
    bad += not ok
    print('%s ss04 sets text in the hairline voice at full width' % ('ok  ' if ok else 'FAIL'))
    _, _, names = shape('hello there')
    ok = names[-1] == 'e.land' and sum(nm.endswith('.land') for nm in names) == 1
    bad += not ok
    print('%s only the last typed glyph is the landing twin: %s' % ('ok  ' if ok else 'FAIL', names[-3:]))
    for text, want in COLOURED:
        got = moods(text, extra=('ss02',))
        _, advance, names = shape(text, extra=('ss02',))
        ok = got == want and advance == len(text) * W
        bad += not ok
        print('%s ss02 %-28r moods=%s%s' % ('ok  ' if ok else 'FAIL', text, got, '' if ok else '  want %s' % want))
    _, _, names, ys = shape('so sad', detail=True, extra=('ss02',))
    ok = min(ys) < 0                                    # the sinking still applies to painted letters
    _, _, names = shape('teh cat', extra=('ss02',))
    ok = ok and any(nm.startswith('m') and nm.endswith('.c') for nm in names)
    bad += not ok
    print('%s ss02 painted letters still sink; misspelling gets the painted mark' % ('ok  ' if ok else 'FAIL'))
    for text, want in LIFT:
        got = lifts(text)
        ok = got == want
        bad += not ok
        print('%s %-28r lifts=%s%s' % ('ok  ' if ok else 'FAIL', text, got, '' if ok else '  want %s' % want))
    got, _, names = shape('I love you', feel=False)
    ok = not any('.joy' in nm for nm in names)
    bad += not ok
    print('%s feeling off -> plain letters' % ('ok  ' if ok else 'FAIL'))
    for text, eager, want in CASES:
        got, advance, names = shape(text, eager)
        ok = got == want and advance == len(text) * W
        bad += not ok
        print('%s %-22r eager=%d ghost=%-18r adv=%d (%d chars)%s' % (
            'ok  ' if ok else 'FAIL', text, eager, got, advance, len(text),
            '' if ok else '  want %r  %s' % (want, names)))
    # the reply can be read back by measuring: every position of the PROB axis spells one letter
    for text, eager in [('thank y', False), ('who are you?', False), ('7x8=', False), ('teh', False),
                        ('I should of', False), ('what is the capital of Peru?', False), ('thank ', True),
                        ('the weather is fine today', False), ('12 + 9 =', False), ('looki', False)]:
        want, advance, _ = shape(text, eager)
        base, got = read_back(text, eager)
        ok = got == want and base == advance
        bad += not ok
        print('%s %-30r read back by measuring: %r%s' % ('ok  ' if ok else 'FAIL', text, got,
                                                         '' if ok else '  want %r' % want))
    for text, want in [
            ('I will definately recieve it tomorow', 'I will definitely receive it tomorrow'),
            ('Teh cat could of gone, its a shame.', 'The cat could have gone, it\'s a shame.'),
            ('I ate a apple and an car', 'I ate an apple and a car'),
            ('your welcome, it is more then enough', 'you\'re welcome, it is more than enough'),
            ('I saw the the cat', 'I saw the cat'),
            ('their is to much to do', 'there is too much to do'),
            ('you are suppose to beleive thier arguement', 'you are supposed to believe their argument'),
            ('I dont know wich freind recieved teh mesage', 'I don\'t know which friend received the message'),
            ('the weather is fine today', 'the weather is fine today'),
            ('the docter was awkard about my perscription', 'the doctor was awkward about my prescription'),
            ('i think i am right, and so do i', 'I think I am right, and so do I'),
            ('this is i.e. fine, i guess', 'this is i.e. fine, I guess'),
            ('who are you?', 'who are you?')]:
        got = proofread(text)
        ok = got == want
        bad += not ok
        print('%s %-40r proofread by measuring: %r%s' % ('ok  ' if ok else 'FAIL', text, got,
                                                        '' if ok else '  want %r' % want))
    got, advance, _ = shape('teh', extra=('ss05',))
    ok = got == ' \u2192 the' and advance == 3 * W
    bad += not ok
    print('%s ss05 does not say the fix twice at the end of the text: %r' % ('ok  ' if ok else 'FAIL', got))
    thin, thick = box('gh.o'), box('gh.o', INKS=1)
    ok = 40 <= thick[0] - thin[0] <= 60 and 40 <= thick[1] - thin[1] <= 60
    bad += not ok
    print('%s INKS thickens a hairline letter evenly: %s -> %s' % ('ok  ' if ok else 'FAIL', thin, thick))
    got = moods('I am so happy to see you :)', extra=('ss06',))
    ok = not any(got)
    bad += not ok
    print('%s ss06: the word list stands down (the network sets the tone instead): %s' % ('ok  ' if ok else 'FAIL', got))
    plain, got = moods('we need it asap'), moods('we need it asap', extra=('ss06',))
    ok = any(plain) and not any(got)
    bad += not ok
    print('%s ss06: a word that hurries stands down too: %s -> %s' % ('ok  ' if ok else 'FAIL', plain, got))
    ok = box('a', NANG=1)[0] > box('a')[0] > 0 and box('a', NSAD=1)[1] < box('a')[1] and pose('a', NJOY=1, TIMC=1) != pose('a')
    bad += not ok
    print('%s the tone axes change weight and height and set letters moving' % ('ok  ' if ok else 'FAIL'))
    quiet = dict(joy=0, calm=0, anger=0, sad=0, fear=0, loud=0, trail=0, urgent=0, told=0)
    for text, extra, want in [
            ('the weather is fine today', (), {}),
            ('I am so happy to see you', (), {'joy': 2 * 2 + 2 * 3 + 5 * 3 + 2 * 2 + 3 * 1}),
            ('I hate it', ('ss02',), {'anger': 1 * 2 + 4 * 3 + 2 * 2}),        # painted twins count the same
            ('I am a bit sad', (), {'sad': 3}),
            ('not happy', (), {'sad': 3 * 2 + 5 * 3}),
            ('no way!', (), {'loud': 2 + 3 + 4}),
            ('I *really* mean it', (), {'loud': 6 * 3}),                         # stress counts as loud
            ('we need it asap', (), {'urgent': 4}),
            ('hurry up', (), {'urgent': 5}),
            ('what time is it?', (), {'told': 1}),                            # which told reply is drawn here
            ('what day is it?', (), {'told': 2}),
            ('what is the date?', (), {'told': 3}),
            ('what month is it?', (), {'told': 4}),
            ('what year is it?', (), {'told': 5}),
            ('a scary deadline', (), {'fear': 2 + 5 * 3, 'urgent': 8}),      # a hurried word keeps its own lean
            ('well...', (), {'trail': 1 + 2 + 3 + 4}),
            ('xqzv blorp', ('ss15',), {'fear': 9 * 2}),                         # an outside mood is measured too
            ('nice :)', (), {'joy': 4 * 2 + 3})]:
        got = feel_back(text, extra)
        ok = got == dict(quiet, **want)
        bad += not ok
        print('%s %-30r feeling by measuring: %s%s' % ('ok  ' if ok else 'FAIL', text,
              {k: v for k, v in got.items() if v}, '' if ok else '  want %s' % want))
    base, got = read_back('what time is it?')
    ok = got == " i can't tell. i'm a font."
    bad += not ok
    print('%s what it says when nobody tells it the time reads back too: %r' % ('ok  ' if ok else 'FAIL', got))
    js = open(os.path.join(ROOT, 'dist', 'hunch.js'), encoding='utf-8').read()
    ok = ("PROBE = '%s'" % _meta['probe'].replace("'", "\\'").replace('\u2192', '\\u2192')) in js
    ok = ok and all('%s: %d' % (name, at) in js for name, at in _meta['feel_at'].items())
    bad += not ok
    print('%s hunch.js reads the same hairline alphabet and feeling positions as the font' % ('ok  ' if ok else 'FAIL'))
    # whatever is typed, and whichever features are on, the text keeps its width: replies have none
    import random
    rng = random.Random(7)
    pool = ('i a I not so very bit asap could of its an the the teh recieve happy sad angry scared calm 7x8= 12 + = 84/7= '
            ':) :( <3 </3 >:( * ( ) ... ! !! ? , . NO sooo don\'t who are you? what is date? time thank y').split()
    wrong = 0
    for _ in range(400):
        text = ' '.join(rng.choice(pool) for _ in range(rng.randint(1, 9)))
        extra = rng.choice([(), ('ss01',), ('ss02',), ('ss01', 'ss02', 'ss05'), ('ss13',), ('dlig', 'ss03')])
        wrong += shape(text, extra=extra)[1] != len(text) * W
    bad += wrong > 0
    print('%s 400 random texts keep their exact width under every mix of features (%d did not)'
          % ('ok  ' if not wrong else 'FAIL', wrong))
    # misspellings get the marked twin, wherever they are in the text
    for text, want in MARKED:
        got, advance, names = shape(text)
        has = any(nm.startswith('m') and nm[1:].isdigit() for nm in names)
        ok = has == want and advance == len(text) * W
        bad += not ok
        print('%s %-22r marked=%s' % ('ok  ' if ok else 'FAIL', text, has))
    # with contextual alternates off the font must be plain
    got, advance, names = shape('thank y', calt=False)
    ok = got == '' and names == ['t', 'h', 'a', 'n', 'k', 'space', 'y.land']
    bad += not ok
    print('%s calt off -> %s' % ('ok  ' if ok else 'FAIL', names))
    # The font carries a hinting program, though nothing in it is hinted: without one a font engine
    # sets up its auto-hinter for every instance of the font, 2 ms each (see prep in src/build.py).
    # And the model is where it was: the program must not have cost a lookup or a feature.
    from fontTools.ttLib import TTFont
    for face in ('Regular', 'Bold'):
        tt = TTFont(os.path.join(ROOT, 'dist', 'Hunch-%s.ttf' % face), lazy=True)
        ok = 'prep' in tt and len(tt['prep'].program.getBytecode()) > 0
        bad += not ok
        print('%s the font has a hinting program, so no auto-hinter is set up for each instance (%s)' % ('ok  ' if ok else 'FAIL', face))
    # A reply may hang on many words, but each word stays a cluster of its own: a line can only be
    # broken between clusters, so a cluster with a space in it is a row that cannot be broken there.
    # (Up to 5.51 a question, a sum and the last words of the text were each one cluster.)
    for text, eager in (('what is the capital of Peru?', False), ('who are you?', False), ('what is 12 plus 9?', False),
                        ('12 + 9 =', False), ('7 x 8 =', False), ('thank y', False), ('I want to th', False),
                        ('we went to the sto', False), ('thank you ', True), ('I want to ', True)):
        buf = hb.Buffer(); buf.add_str(text); buf.guess_segment_properties()
        hb.shape(FONT, buf, {'calt': True, 'ss01': eager, 'liga': True, 'kern': True})
        starts = sorted({i.cluster for i in buf.glyph_infos})
        pieces = [text[a:b] for a, b in zip(starts, starts[1:] + [len(text)])]
        joined = [piece for piece in pieces if ' ' in piece and len(piece) > 1]
        said = shape(text, eager)[0].strip()
        ok = not joined and bool(said)
        bad += not ok
        print('%s %-30r replies %r, and no cluster has a space in it%s'
              % ('ok  ' if ok else 'FAIL', text, said, '' if ok else '  joined: %s' % joined))
    # A line that ends in a line break, as an app like TextEdit shapes a paragraph: the same reply as
    # the line alone.  (Up to 5.53 the break came through as .notdef and no reply was drawn.)
    for text in ('who are you?', 'what is the capital of Peru?', '12 + 9 =', 'thank y', 'I will definately'):
        for brk in ('\n', '\r\n', '\u2029'):
            alone = shape(text)[0]
            buf = hb.Buffer(); buf.add_str(text + brk); buf.guess_segment_properties()
            hb.shape(FONT, buf, {'calt': True, 'liga': True, 'kern': True})
            names = [ORDER[i.codepoint] for i in buf.glyph_infos]
            got = shape(text + brk)[0]
            ok = got == alone and bool(alone.strip()) and '.notdef' not in names
            bad += not ok
            print('%s %-30r with %-8r at its end replies %r, as it does alone' % ('ok  ' if ok else 'FAIL', text, brk, got))
    # Backwriting (since 5.55): three words back change the guess, as the model has it.  "so h" alone
    # guesses one word; after "I am so h" the font guesses the word those three words lead to.
    import random
    from model import Model
    m = Model(os.path.join(ROOT, 'data'))
    for text, want in (('I am so h', 'appy to'), ('I am so happy to s', 'ee you')):
        got = shape(text)[0]
        ok = got == want
        bad += not ok
        print('%s backwriting: %-24r guesses %r (the model: %r)' % ('ok  ' if ok else 'FAIL', text, got, want))
    quad, known = m.quad_table(), set(m.words)
    keys = sorted(quad)
    random.Random(5).shuffle(keys)
    same = sum(shape('%s %s %s %s' % k, k[3] in known)[0] == quad[k] for k in keys[:400])
    ok = same >= 396                        # a slip or an answer of the font's own may stand in front of a guess
    bad += not ok
    print('%s backwriting: the font guesses as the model does on %d of 400 three-word-back rules' % ('ok  ' if ok else 'FAIL', same))
    # Sentence ends (since 5.56): where writers mostly end the sentence, a guess closes it with its mark,
    # and the guess after a space stops instead of running on.
    closing = []
    for table, n in ((quad, 4), (m.trigram_table(), 3), (m.bigram_table(), 2)):
        closing += [(' '.join(k), g) for k, g in table.items() if g and g[-1] in '.!?']
    closing.sort()
    random.Random(6).shuffle(closing)
    for text, want in closing[:2]:
        got = shape(text, text.split()[-1] in known)[0]
        ok = got == want
        bad += not ok
        print('%s sentence ends: %-28r guesses %r, closing it (the model: %r)' % ('ok  ' if ok else 'FAIL', text, got, want))
    same = sum(shape(t, t.split()[-1] in known)[0] == g for t, g in closing[:300])
    ok = len(closing) >= 300 and same >= 296
    bad += not ok
    print('%s sentence ends: the font closes as the model does on %d of 300 closing guesses (of %d)'
          % ('ok  ' if ok else 'FAIL', same, len(closing)))
    e1, e2, _ = m.eager_tables()
    stops = sorted(k for k, g in e2.items() if not g and e1.get(k[1]))
    random.Random(7).shuffle(stops)
    same = sum(shape('%s %s ' % k, True)[0] == '' and shape('%s ' % k[1], True)[0] == e1[k[1]] for k in stops[:200])
    ok = len(stops) >= 50 and same >= min(200, len(stops)) - 4
    bad += not ok
    print('%s sentence ends: after a space the font stops where the sentence ends, on %d of %d two-word ends '
          '(one word back alone would guess)' % ('ok  ' if ok else 'FAIL', same, min(200, len(stops))))
    # cv01: the later words of a reply in the plain hairline, not in fading colour glyphs (for Safari,
    # which draws the colour glyphs of this font as blocks).  The same reply, the same width.
    for text, eager in (('looki', False), ('thank y', True), ('I want to th', False)):
        a, wa, na = shape(text, eager)
        b, wb, nb = shape(text, eager, extra=('cv01',))
        fade = lambda n: n.startswith('gh.') and n.endswith(('.f1', '.f2'))      # (gh.f.8 is the letter f)
        ok = a == b and wa == wb and any(fade(n) for n in na) and not any(fade(n) for n in nb)
        bad += not ok
        print('%s cv01 %-16r says %r plain, as wide, with no fading glyph' % ('ok  ' if ok else 'FAIL', text, b))
    print('%d failed' % bad)
    return bad


if __name__ == '__main__':
    if '--test' in sys.argv:
        sys.exit(1 if run_tests() else 0)
    eager = '--eager' in sys.argv
    for t in [a for a in sys.argv[1:] if not a.startswith('--')]:
        g, advance, names = shape(t, eager)
        print('%r -> ghost %r   advance %d   %s' % (t, g, advance, ' '.join(names)))
