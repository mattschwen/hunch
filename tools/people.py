"""How Hunch reads tone against what people say a line means.

    python tools/people.py lines          choose the hundred lines and write the labelling page
                                          -> data/people/lines.json, build/people/panel.html
    python tools/people.py score PATH     PATH: the page's saved answers, a folder of one JSON file per
                                          person (as the ArtifactData tool's list with out_dir writes them,
                                          under answers/), or a JSON list of {"a": {line: {m, s, u}}}
                                          -> agreement with people, for the network, a larger
                                             model and the word lists, by mood and for sarcasm

Most figures elsewhere in this project come from the larger model that taught the network, or from
lines one person wrote.  This asks people.  The lines come from sets the network was never trained on: held-out
everyday sentences (six moods, eight of each, where the two teachers agree), the hand-written probes (sarcasm,
warm and sincere lines, hard everyday ones) and the held-out twins that turn on one word.  The page
shows only the words: no reading by any model is in it, so nothing leads the people answering.
"""
import json
import os
import random
import sys
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, 'tools'), os.path.join(ROOT, 'src')]
OUT = os.path.join(ROOT, 'data', 'people')
MOODS = ['joy', 'calm', 'anger', 'sadness', 'fear', 'none']


def lines():
    import train
    rng = random.Random(30112026)
    picked, seen = [], set()

    def take(rows, n, source):
        rows = [r for r in rows if r[0] not in seen and len(r[0]) <= 120]
        rng.shuffle(rows)
        for text, _, _ in rows[:n]:
            seen.add(text)
            picked.append({'text': text, 'source': source})

    everyday = [d for d in train.read() if train.part(d[0]) == 'test']
    for j, name in enumerate(['joy', 'calm', 'anger', 'sadness', 'fear']):
        take([r for r in everyday if train.TRUTH[r[0]] == j], 8, 'everyday, ' + name)
    take([r for r in everyday if train.TRUTH[r[0]] == -1], 8, 'everyday, none')
    for kind, n, label in (('s', 12, 'probe 3, sarcastic'), ('p', 8, 'probe 3, warm or sincere'), ('e', 12, 'probe 3, hard everyday')):
        take(train.read('probe3.tsv', kind), n, label)
    for kind, n, label in (('s', 6, 'probe 2, sarcastic'), ('p', 4, 'probe 2, sincere')):
        take(train.read('probe2.tsv', kind), n, label)
    take([d for d in train.lessons('m', (3,)) if train.part(d[0]) == 'test' and train.TRUTH[d[0]] is not None], 10, 'twins that turn on one word')
    rng.shuffle(picked)
    for i, p in enumerate(picked):
        p['id'] = 'L%03d' % (i + 1)
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, 'lines.json'), 'w', encoding='utf-8') as fh:
        json.dump(picked, fh, indent=1, ensure_ascii=False)
    # the page: only ids and words
    page = open(os.path.join(ROOT, 'src', 'panel.html'), encoding='utf-8').read()
    shown = json.dumps([[p['id'], p['text']] for p in picked], ensure_ascii=False).replace('</', '<\\/')
    os.makedirs(os.path.join(ROOT, 'build', 'people'), exist_ok=True)
    with open(os.path.join(ROOT, 'build', 'people', 'panel.html'), 'w', encoding='utf-8') as fh:
        fh.write(page.replace('%%LINES%%', shown))
    print('%d lines -> data/people/lines.json and build/people/panel.html' % len(picked))
    print(Counter(p['source'] for p in picked))


def score(path):
    """Agreement with what people said, line by line, for each reader of tone."""
    import train
    import shape
    import net as netmod
    tables = netmod.load(os.path.join(ROOT, 'data'))
    floor = tables['info']['mood_floor']
    lines_ = {p['id']: p for p in json.load(open(os.path.join(OUT, 'lines.json'), encoding='utf-8'))}
    if os.path.isdir(path):
        raters = []
        for dirpath, _, files in os.walk(path):
            for f in sorted(files):
                if f.endswith('.json'):
                    doc = json.load(open(os.path.join(dirpath, f), encoding='utf-8'))
                    raters.append(doc.get('data', doc) if isinstance(doc, dict) else {})
    else:
        raters = json.load(open(path, encoding='utf-8'))
    votes, sarcasm = defaultdict(Counter), defaultdict(Counter)
    for r in raters:
        for lid, a in (r.get('a') or {}).items():
            if lid in lines_ and a.get('m') in MOODS:
                votes[lid][a['m']] += 1
                sarcasm[lid][bool(a.get('s'))] += 1
    reader = {}
    for name in ('sentences.tsv', 'probe2.tsv', 'probe3.tsv', 'lessons-train3.tsv'):
        reader.update({text: r for text, _, r in train.read(name) if r})
    names = ['joy', 'calm', 'anger', 'sadness', 'fear']

    def as_mood(i):
        return names[i] if i >= 0 else 'none'
    readers = {
        'the network in the font': lambda t: as_mood(train.mood_of(train.run(tables, t), floor)),
        'the larger model, seeing only the line': lambda t: as_mood(train.mood_of(reader[t], train.HEARD)) if t in reader else None,
        'the word lists': lambda t: as_mood(train.lexicon(t)[0]),
    }
    rows, agree, by_mood = [], Counter(), defaultdict(Counter)
    for lid, c in sorted(votes.items()):
        n = sum(c.values())
        top, k = c.most_common(1)[0]
        if n < 2 or k / n <= 0.5:
            continue                                  # only lines where most of the people agree
        text = lines_[lid]['text']
        rows.append(lid)
        for name, read in readers.items():
            got = read(text)
            if got is not None:
                agree[name, 'n'] += 1
                agree[name, 'hit'] += got == top
                by_mood[name, top][got == top] += 1
    print('%d people; %d of %d lines have answers from two or more people, most of them agreeing'
          % (len(raters), len(rows), len(lines_)))
    for name in readers:
        n = agree[name, 'n']
        print('  %-38s agrees with people on %d of %d lines (%.0f%%)' % (name, agree[name, 'hit'], n, 100 * agree[name, 'hit'] / max(1, n)))
        print('    ' + '  '.join('%s %d/%d' % (m, by_mood[name, m][True], sum(by_mood[name, m].values()))
                                 for m in MOODS if sum(by_mood[name, m].values())))
    said = [lid for lid in rows if sarcasm[lid][True] > sarcasm[lid][False]]
    print('  people called %d of these lines sarcastic' % len(said))
    # people with each other: how often two people answering the same line chose the same mood
    pairs = same = 0
    for c in votes.values():
        n = sum(c.values())
        pairs += n * (n - 1) / 2
        same += sum(v * (v - 1) / 2 for v in c.values())
    if pairs:
        print('  two people answering the same line chose the same mood %.0f%% of the time' % (100 * same / pairs))


if __name__ == '__main__':
    if sys.argv[1:2] == ['lines']:
        lines()
    elif sys.argv[1:2] == ['score'] and len(sys.argv) > 2:
        score(sys.argv[2])
    else:
        raise SystemExit(__doc__)
