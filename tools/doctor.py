"""Check that this machine has what each part of Hunch needs, and say how to fix what is missing.

    python3 tools/doctor.py          (or: make doctor)

Needs only Python's standard library, so it runs before anything is installed.  Each line says what a
check is for; a cross says the command that fixes it.  Exit status 1 if something needed to play is
missing.  It prints whether a key is set, never the key.
"""
import os
import shutil
import socket
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VENV_PY = os.path.join(ROOT, '.venv', 'bin', 'python')
PACKAGES = [('fontTools', 'fonttools'), ('uharfbuzz', 'uharfbuzz'), ('pathops', 'skia-pathops'), ('brotli', 'brotli'), ('PIL', 'pillow')]
OK, NO, OPT = '✓', '✗', '–'
failed = []


def line(ok, what, detail='', fix='', optional=False):
    mark = OK if ok else (OPT if optional else NO)
    print('  %s %-42s %s' % (mark, what, detail))
    if not ok and fix:
        print('      fix: %s' % fix)
    if not ok and not optional:
        failed.append(what)


def run(cmd):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=20)
    except (OSError, subprocess.TimeoutExpired):
        return None


def exists(*parts):
    return os.path.exists(os.path.join(ROOT, *parts))


def main():
    print('Hunch doctor: %s\n' % ROOT)

    print('To play (make play)')
    v = sys.version_info
    line(v >= (3, 10), 'Python 3.10 or newer', '%d.%d.%d' % v[:3], 'install Python 3.10+ from python.org')
    fonts = all(exists('dist', n) for n in ('Hunch-Regular.woff2', 'Hunch-Bold.woff2', 'hunch.js'))
    line(fonts, 'the fonts and hunch.js in dist/', 'present' if fonts else 'missing', 'git checkout dist/  (or make fonts)')
    pages = all(exists('site', n) for n in ('guide.html', 'index.html', 'notes.html', 'specimen.html', 'net-check.html'))
    line(pages, 'the pages in site/', 'made' if pages else 'not made yet',
         'make play makes them the first time (needs the packages below)', optional=True)
    with socket.socket() as s:
        free = s.connect_ex(('127.0.0.1', 8000)) != 0
    line(free, 'port 8000 free', 'free' if free else 'in use: make play takes the next free one', optional=True)

    print('\nTo build, test and make pages (make setup, then make fonts / make check / make pages)')
    venv = os.path.exists(VENV_PY)
    line(venv, 'virtual environment .venv', 'present' if venv else 'missing', 'make setup')
    py = VENV_PY if venv else sys.executable
    probe = run([py, '-c', 'import importlib.util as u, sys; print(" ".join(n for n in sys.argv[1:] if not u.find_spec(n)))']
                + [m for m, _ in PACKAGES])
    gone = probe.stdout.split() if probe and probe.returncode == 0 else [m for m, _ in PACKAGES]
    line(not gone, 'Python packages (requirements.txt)', 'all importable' if not gone else 'missing: ' + ', '.join(
        p for m, p in PACKAGES if m in gone), 'make setup')
    meta = exists('build', 'meta.json') or exists('dist', 'hunch-meta.json')
    line(meta, 'the glyph map of the fonts', 'build/meta.json' if exists('build', 'meta.json') else
         ('dist/hunch-meta.json' if meta else 'missing'), 'make fonts')
    if venv and not gone and meta:
        same = run([VENV_PY, '-c', 'import json,os,sys; from fontTools.ttLib import TTFont; '
                    'm=next(p for p in ("build/meta.json","dist/hunch-meta.json") if os.path.exists(p)); '
                    'print(len(json.load(open(m))["order"]) == len(TTFont("dist/Hunch-Regular.ttf").getGlyphOrder()))'])
        ok = bool(same and same.stdout.strip() == 'True')
        line(ok, 'the glyph map matches the font', 'yes' if ok else 'no: they come from different builds', 'make fonts')

    print('\nOptional')
    node = run(['node', '--version'])
    nv = node.stdout.strip() if node and node.returncode == 0 else ''
    major = int(nv.lstrip('v').split('.')[0]) if nv else 0
    line(major >= 22, 'Node 22+ (browser checks)', nv or 'not found', 'install Node 22 from nodejs.org', optional=True)
    chrome = os.environ.get('CHROME') or '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
    has_chrome = os.path.exists(chrome) or bool(shutil.which('google-chrome') or shutil.which('chromium'))
    line(has_chrome, 'Google Chrome (make browsers)', 'found' if has_chrome else 'not found',
         'install Chrome, or set CHROME=/path/to/chromium', optional=True)
    swift = bool(shutil.which('swiftc'))
    line(swift, 'swiftc (make coretext, macOS)', 'found' if swift else 'not found', 'xcode-select --install', optional=True)
    key = bool(os.environ.get('AI_GATEWAY_API_KEY'))
    if not key and exists('.env.local'):
        key = any(l.startswith('AI_GATEWAY_API_KEY=') and l.strip() != 'AI_GATEWAY_API_KEY='
                  for l in open(os.path.join(ROOT, '.env.local'), encoding='utf-8'))
    line(key, 'a gateway key (outside models, teaching)', 'set' if key else 'not set: the font never needs one',
         'cp .env.example .env.local, then fill in AI_GATEWAY_API_KEY', optional=True)

    print()
    if failed:
        print('Missing: %s.  Fix those, then run make doctor again.' % '; '.join(failed))
        return 1
    print('Ready. Run "make play" to start.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
