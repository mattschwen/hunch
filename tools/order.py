"""Choose which cases of word order the network may learn.

    python tools/order.py

Reads the training sentences the way the font does, counts every case of order in them
(see contexts() in src/net.py) and keeps the common ones:

    a word after a given word     the 12,000 commonest pairs seen in at least three sentences
    a word under a negation       every one seen in at least three sentences
    a word after but (or though)  every one seen in at least three sentences (src/net.py: BUTS)
    a word that opens the line    every one seen in at least three sentences

-> data/net/order.json.  tools/train.py then learns a correction for each, and src/build.py
compiles the corrections into the font.  Only the training split is counted.
"""
import collections
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'src'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import net                      # noqa: E402
import train                    # noqa: E402

PAIRS, SEEN = 12000, 3
# The rounds of lessons the cases are counted in.  Rounds ten and eleven are many lessons in two or three narrow things,
# and are left out.  It hardly matters: counting one to eight, one to nine or all eleven, six trainings of each read 82.6,
# 82.9 and 82.5 in a hundred lines of the tuning set as meant, with 0.2 to 0.5 between trainings.
COUNTED = tuple(range(1, 10))


def main():
    counts = collections.Counter()
    for text, _, _ in train.read() + train.lessons(rounds=COUNTED):
        if train.part(text) == 'train':
            counts.update(set(net.contexts(train.glyph_names(text), train.KEYS)))
    kinds = {'first': [], 'scope': [], 'turn': [], 'pair': []}
    for key, seen in counts.most_common():
        if seen >= SEEN:
            kinds['first' if key[0] == '^' else 'scope' if key[0] == '~' else 'turn' if key[0] == '>' else 'pair'].append(key)
    kinds['pair'] = kinds['pair'][:PAIRS]
    keys = sorted(k for group in kinds.values() for k in group)
    with open(os.path.join(ROOT, 'data', 'net', 'order.json'), 'w', encoding='utf-8') as fh:
        json.dump({'keys': keys, 'info': {k: len(v) for k, v in kinds.items()}}, fh, ensure_ascii=False, separators=(',', ':'))
    print('order keys: %d after a given word, %d under a negation, %d after a turning word, %d opening the line' %
          (len(kinds['pair']), len(kinds['scope']), len(kinds['turn']), len(kinds['first'])))
    print('commonest pairs:', ', '.join(kinds['pair'][:14]))


if __name__ == '__main__':
    main()
