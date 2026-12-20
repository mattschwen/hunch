"""Play with Hunch on this machine: one command makes what is missing, serves everything, and opens
the start page.

    python3 tools/play.py [--port 8000] [--no-open]          (or: make play)

Serves the project folder at http://127.0.0.1:PORT/ with a start page at / that links the guide, the
pages, the examples and the docs.  The first time, it makes the pages (tools/prove.py, then
tools/specimen.py: about a minute) from the fonts in dist/; nothing needs building before that.

The model bridge of tools/serve.py comes along (POST /tone, POST /answer).  It works only when
AI_GATEWAY_API_KEY is set, in the environment or in .env.local; everything else needs no key, and
nothing you type leaves this machine unless you set one.
"""
import argparse
import html
import os
import re
import socket
import subprocess
import sys
import webbrowser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import serve   # noqa: E402  (the files, and the bridge to the outside models)

PAGES = [
    ('site/guide.html', 'The guide', 'Start here. Every example is a live line set in Hunch: type into it.'),
    ('site/index.html', 'The website', 'A pad to write in; the whole page takes the mood of what you write.'),
    ('site/notes.html', 'Hunch Notes', 'A small writing app: a note in Hunch, a tone on every line, fix spelling, read aloud.'),
    ('site/specimen.html', 'The specimen', 'Every feature and every weight, and the network drawn as it reads.'),
    ('site/net-check.html', 'Network check', "Does this browser run the font's network itself, and do the numbers match?"),
]
DOCS = [
    ('docs/tour.md', 'A tour: things to type'),
    ('docs/getting-started.md', 'Getting started'),
    ('docs/usage.md', 'Using Hunch on your own page'),
    ('docs/how-it-works.md', 'How it works'),
    ('docs/network.md', 'The network'),
    ('docs/README.md', 'All the docs'),
]


def make_pages():
    """The pages are made from the sources and the fonts in dist/: only when one is missing."""
    missing = [p for p, _, _ in PAGES if not os.path.exists(os.path.join(ROOT, p))]
    if not missing:
        return
    venv = os.path.join(ROOT, '.venv', 'bin', 'python')
    python = venv if os.path.exists(venv) else sys.executable
    try:
        import importlib.util
        ready = os.path.exists(venv) or all(importlib.util.find_spec(m) for m in ('fontTools', 'uharfbuzz'))
    except Exception:
        ready = False
    if not ready:
        sys.exit('The pages are not made yet, and making them needs the Python packages.\n'
                 'Run:  make setup   (once, a minute or two), then  make play  again.')
    print('Making the pages (once, about a minute): %s' % ', '.join(os.path.basename(p) for p in missing), flush=True)
    for tool in ('prove.py', 'specimen.py'):
        done = subprocess.run([python, os.path.join(ROOT, 'tools', tool)], cwd=ROOT,
                              stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
        if done.returncode:
            sys.exit('tools/%s failed:\n%s\nRun "make doctor" to see what is missing.' % (tool, done.stderr[-2000:]))


def examples():
    out = []
    folder = os.path.join(ROOT, 'examples')
    for name in sorted(os.listdir(folder)) if os.path.isdir(folder) else []:
        if not name.endswith('.html') or name == 'index.html':
            continue
        text = open(os.path.join(folder, name), encoding='utf-8').read()
        title = re.search(r'<title>(.*?)</title>', text, re.S)
        about = re.search(r'<meta name="description" content="(.*?)">', text, re.S)
        out.append(('examples/' + name, title.group(1) if title else name, about.group(1) if about else ''))
    return out


def start_page():
    e = html.escape
    bridge = ('on: outside models answer what the font cannot (%s)' % serve.MODEL) if serve.KEY else \
             'off: no AI_GATEWAY_API_KEY, so nothing leaves this machine (the font does not need one)'
    rows = lambda items: ''.join('<li><a href="/%s">%s</a><span>%s</span></li>' % (e(p), e(t), e(d)) for p, t, d in items)
    return ('''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Hunch, on this machine</title>
<style>
:root { --paper:#fff; --ink:#14182c; --dim:#5d6380; --line:#d9dce8; --accent:#3442e8; color-scheme: light dark; }
@media (prefers-color-scheme: dark) { :root { --paper:#0d1020; --ink:#e8ebf6; --dim:#9aa1bd; --line:#2b3050; --accent:#91a7ff; } }
body { margin:0; background:var(--paper); color:var(--ink); font:1rem/1.6 system-ui,-apple-system,"Segoe UI",sans-serif; }
main { max-width:46rem; margin:0 auto; padding:2rem 16px 4rem; }
h1 { font-size:1.6rem; margin:0 0 .25rem; } h2 { font-size:1rem; margin:2rem 0 .5rem; color:var(--dim); font-weight:600; }
a { color:var(--accent); } .go { display:inline-block; margin:1rem 0 0; padding:.7rem 1.2rem; border-radius:10px; background:var(--accent); color:var(--paper); text-decoration:none; font-weight:600; }
ul { list-style:none; padding:0; margin:0; display:grid; gap:.5rem; }
li { display:grid; gap:.1rem; padding:.6rem .9rem; border:1px solid var(--line); border-radius:10px; }
li span { color:var(--dim); font-size:.9rem; } .note { color:var(--dim); font-size:.9rem; } code { font-family:ui-monospace,Menlo,monospace; }
</style>
<main>
<h1>Hunch, on this machine</h1>
<p>A typeface with a small language model and a neural network compiled into its font tables. Everything
here runs from the files in this folder.</p>
<a class="go" href="/site/guide.html">Start with the guide &rarr;</a>
<h2>The pages</h2><ul>%s</ul>
<h2>Examples: one way to use it on each page</h2><ul>%s</ul>
<h2>Read</h2><ul>%s</ul>
<p class="note" style="margin-top:2rem">Model bridge: %s. Stop the server with Ctrl-C.</p>
</main></html>''' % (rows(PAGES), rows(examples()), ''.join('<li><a href="/%s">%s</a><span>%s</span></li>' % (e(p), e(t), e(p)) for p, t in DOCS), e(bridge)))


class Handler(serve.Handler):
    def do_GET(self):
        if self.path.split('?')[0] == '/':
            raw = start_page().encode('utf-8')
            self.send_response(200)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.send_header('Content-Length', str(len(raw)))
            self.send_header('Cache-Control', 'no-store')
            self.end_headers()
            self.wfile.write(raw)
            return
        return super().do_GET()

    def guess_type(self, path):              # Markdown as text, so the docs open in a browser tab
        return 'text/plain; charset=utf-8' if path.endswith('.md') else super().guess_type(path)


def free_port(start):
    for port in range(start, start + 50):
        with socket.socket() as s:
            if s.connect_ex(('127.0.0.1', port)):
                return port
    sys.exit('no free port from %d to %d' % (start, start + 49))


def main():
    ap = argparse.ArgumentParser(description='Serve Hunch on this machine, with a start page.')
    ap.add_argument('--port', type=int, default=8000)
    ap.add_argument('--no-open', action='store_true', help='do not open a browser')
    a = ap.parse_args()
    make_pages()
    port = free_port(a.port)
    url = 'http://127.0.0.1:%d/' % port
    print('Hunch is at %s   (the guide: %ssite/guide.html, the examples: %sexamples/)' % (url, url, url))
    print('Model bridge: %s. Stop with Ctrl-C.' % ('on' if serve.KEY else 'off (no key needed for the font)'), flush=True)
    if not a.no_open:
        webbrowser.open(url)
    try:
        serve.ThreadingHTTPServer(('127.0.0.1', port), Handler).serve_forever()
    except KeyboardInterrupt:
        print('\nstopped')


if __name__ == '__main__':
    main()
