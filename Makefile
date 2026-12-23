# Hunch: build the fonts, run the tests and proofs, make the pages.
#
#   make play       start here: serve everything on this machine and open the start page
#   make doctor     check that this machine has what each part needs, and say how to fix what is missing
#   make setup      a virtual environment with the Python packages
#   make fonts      dist/Hunch-Regular and dist/Hunch-Bold (about two minutes each)
#   make test       the font test suite (HarfBuzz)
#   make prove      the font against plain arithmetic (writes net-check.html)
#   make pages      the demo page, Hunch Notes, the network check and site/
#   make check      everything that needs no browser and no key: test, prove, docs, serve-check
#   make art        the README's pictures, drawn by the font (docs/art/)
#   make measure    how good the word guesses are, on held-out sentences
#   make coretext   the proofs again in macOS CoreText (macOS only)
#   make browsers   the pages in a headless Chrome (needs Node 22 and Chrome)
#   make all        fonts, then check, then pages
#
# PYTHON points at another interpreter: make test PYTHON=python3

VENV   ?= .venv
PYTHON ?= $(VENV)/bin/python
# play and doctor need only the standard library: they run without the virtual environment too
RUN    := $(if $(wildcard $(PYTHON)),$(PYTHON),python3)

.PHONY: all play doctor setup fonts regular bold test prove pages check docs serve-check letters art measure coretext browsers probe clean help

all: fonts check pages

help:
	@sed -n '1,/^$$/p' Makefile | sed 's/^# \{0,1\}//'

# serve the project with a start page, and open it (makes the pages first if they are missing)
play:
	$(RUN) tools/play.py

doctor:
	@$(RUN) tools/doctor.py

setup:
	python3 -m venv $(VENV)
	$(VENV)/bin/pip install --upgrade pip
	$(VENV)/bin/pip install -r requirements.txt

fonts: regular bold

regular:
	$(PYTHON) src/build.py

bold:
	$(PYTHON) src/build.py bold

test:
	$(PYTHON) tools/shape.py --test

prove:
	$(PYTHON) tools/prove.py

# tools/specimen.py puts net-check.html into the site, so the proof comes first
pages: prove
	$(PYTHON) tools/specimen.py

docs:
	$(PYTHON) tools/check_docs.py

# the local servers (make play, tools/serve.py) keep .env.local and every other hidden file to themselves
serve-check:
	$(PYTHON) tools/check_serve.py

# every letter in every tone and both weights, straight from src/: no counter closed, no crack in a stroke
letters:
	$(PYTHON) tools/check_letters.py

# the pictures in README.md: every letter and every reply in them is drawn by dist/Hunch-Regular.ttf
art:
	$(PYTHON) tools/readme_art.py

check: test prove docs serve-check letters

measure:
	$(PYTHON) tools/guess.py

coretext: prove
	mkdir -p build
	swiftc -O -o build/coretext_check tools/coretext_check.swift
	swiftc -O -o build/coretext_replies tools/coretext_replies.swift
	build/coretext_check dist/Hunch-Regular.ttf build/net-proof.json 60
	build/coretext_replies dist/Hunch-Regular.ttf build/reply-proof.json

browsers: pages
	node tools/browser_check.mjs

# the same pages from the inside in another browser: make probe BROWSER=safari (firefox, chrome, ios)
BROWSER ?= safari
probe: pages
	node tools/probe.mjs $(BROWSER)

# removes what the tools make from the sources; leaves build/ (benches and proofs) alone
clean:
	rm -f specimen.html notes.html net-check.html guide.html words.html
	rm -f site/index.html site/specimen.html site/notes.html site/net-check.html site/guide.html site/words.html site/hunch.js site/preview.png
	rm -f site/Hunch-*.ttf site/Hunch-*.woff2
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
