"""Check the Markdown files: every relative link points at a file that exists, and every #anchor at a
heading that exists.

    python tools/check_docs.py          exit 1 and a list if anything is broken

Web addresses are not fetched.  Anchors follow GitHub's rule: the heading in lower case, punctuation
dropped, spaces turned into hyphens, and -1, -2 ... added to repeats.
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP = {'build', 'node_modules', '.venv', 'venv', '.git', '.claude', '.playwright-mcp', '.impeccable', 'site'}
LINK = re.compile(r'(?<!!)\[[^\]]*\]\(([^)\s]+)\)|<a href="([^"]+)"|<img [^>]*src="([^"]+)"|!\[[^\]]*\]\(([^)\s]+)\)')


def markdown_files():
    for root, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in SKIP]
        for f in files:
            if f.endswith('.md') and not (root == ROOT and f == 'LAUNCH.md'):
                yield os.path.join(root, f)


def anchors(path):
    """GitHub's anchors for the headings of a Markdown file."""
    out, seen = set(), {}
    fenced = False
    for line in open(path, encoding='utf-8'):
        if line.startswith('```'):
            fenced = not fenced
            continue
        m = None if fenced else re.match(r'^(#{1,6})\s+(.*?)\s*#*\s*$', line)
        if not m:
            continue
        text = re.sub(r'<[^>]+>', '', m.group(2))
        text = re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', text)
        slug = re.sub(r'[^\w\- ]', '', text.lower().replace('`', '')).replace(' ', '-')
        n = seen.get(slug, 0)
        seen[slug] = n + 1
        out.add(slug if n == 0 else '%s-%d' % (slug, n))
    for m in re.finditer(r'<a (?:name|id)="([^"]+)"', open(path, encoding='utf-8').read()):
        out.add(m.group(1))
    return out


def main():
    broken = []
    cache = {}
    for path in markdown_files():
        text = open(path, encoding='utf-8').read()
        text = re.sub(r'(?ms)^```.*?^```', '', text)                  # links inside code blocks are examples
        for m in LINK.finditer(text):
            target = next(g for g in m.groups() if g)
            if re.match(r'^[a-z]+:', target) or target.startswith('//'):
                continue                                             # a web address, or mailto:
            file_part, _, anchor = target.partition('#')
            dest = os.path.normpath(os.path.join(os.path.dirname(path), file_part)) if file_part else path
            where = os.path.relpath(path, ROOT)
            if not os.path.exists(dest):
                broken.append('%s: %s (no such file)' % (where, target))
                continue
            if anchor and dest.endswith('.md'):
                if dest not in cache:
                    cache[dest] = anchors(dest)
                if anchor not in cache[dest]:
                    broken.append('%s: %s (no such heading)' % (where, target))
    for b in broken:
        print(b)
    print('%d broken link%s' % (len(broken), '' if len(broken) == 1 else 's'))
    return 1 if broken else 0


if __name__ == '__main__':
    sys.exit(main())
