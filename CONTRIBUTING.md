# Contributing to Hunch

Thank you for wanting to make Hunch better. This page says how to set up, what a good change looks
like here, and how to propose it.

## Ways to help

- **Try it where we have not.** Windows (DirectWrite), Android, Linux desktops, other apps with
  OpenType support. Open `net-check.html` and the [live site](https://hunch-ebon.vercel.app), and
  report what you see, with the browser and system version.
- **Draw the tones.** If you are a type designer, the letters' shapes in each tone are yours to
  draw: [`design/BRIEF.md`](design/BRIEF.md) explains how, and the build takes your drawing in place
  of the code's, letter by letter.
- **Improve what it knows.** Word lists, phrases, answers, misspellings and moods live in plain
  text files in `data/` (see [What the font knows](docs/knowledge.md)).
- **Improve the guesses or the network**, with measurements (see below).
- **Report a bug** or **suggest a feature** with the issue templates.

## Set up

You need Python 3.10 or newer. For the browser checks, Node 22 and Google Chrome; for the CoreText
check, a Mac.

```bash
make doctor     # what this machine has, and the fix for anything missing
make setup      # .venv with the Python packages
make fonts      # build both faces (about two minutes each)
make check      # 435 font tests, the proofs, the docs links, the local servers, the letters
```

[Building and training](docs/building.md) has the details; [Tests, proofs and measures](docs/testing.md)
lists every check.

## What makes a good change here

**Claims come with numbers.** Hunch's changelog says what each version was asked to do and what it
measured, before and after. A change that claims to improve the guesses shows `tools/guess.py`
before and after; one that touches the network shows `tools/train.py measure`; one about speed shows
the timing and how it was taken. If a figure got worse, say so and say why the change is still
worth it.

**Held-out data stays held out.** Sentences are split into training, tuning and held-out sets by a
hash (`part()` in `tools/guess.py` and `tools/train.py`). Never train on, tune on or count runs
from held-out sentences, and never pick settings by their score on the held-out set.

**The font and the model must agree.** Anything the font says is compiled from Python
(`src/model.py`, `src/answers.py`). If you change the model, the tests compare the font to it on
samples; keep them passing. If you change `src/build.py`, run `make test` and `make prove`.

**Improve without removing.** Faster or cleaner should not mean fewer features. If something has to
go, explain why in the pull request.

**Keep the key out.** The optional outside models use a key in `.env.local`, which git ignores.
Never commit a key, paste one into an issue, or write one into a page, a font or a log.

**Generated files are not edited by hand.** `dist/Hunch-*` comes from `src/build.py`;
`specimen.html`, `notes.html`, `net-check.html` and the pages in `site/` come from
`tools/specimen.py` (they are not tracked). Edit the sources in `src/` and `data/`, then rebuild.
`dist/hunch.js` is a source file and is edited directly.

## Style

- Python: the standard library plus the packages in `requirements.txt`; four spaces; plain names.
- JavaScript in `dist/hunch.js` runs in every browser as a plain script: no build step, no modules,
  ASCII only.
- Docs and comments: plain, exact sentences. Say what something does and what was measured. Prefer
  a number to an adjective.

## Proposing a change

1. Open an issue first for anything large, so the approach can be agreed before the work.
2. Make the change on a branch, with the checks passing: `make fonts check`.
3. Add an entry at the top of [`CHANGELOG.md`](CHANGELOG.md): what was asked, what changed, what it
   measured.
4. Open a pull request and fill in the template.

By contributing you agree that your contribution is licensed under the project's licenses: the
[SIL Open Font License 1.1](OFL.txt) for the fonts and the designs in `design/`, and the
[MIT License](LICENSE) for everything else. If you change the font software, you may add your name
to [`FONTLOG.txt`](FONTLOG.txt).

Everyone taking part is asked to follow the [code of conduct](CODE_OF_CONDUCT.md).
