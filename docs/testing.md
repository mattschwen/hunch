# Tests, proofs and measures

Hunch makes claims about a font file: that it says what the model says, that its arithmetic is the
arithmetic, that browsers draw it the same. Each claim has a check. Run them before a pull request;
CI runs the first group on every push.

## Without a browser or a key (CI)

| Command | What it holds | Time |
| --- | --- | --- |
| `make test` (`tools/shape.py --test`) | 444 tests through HarfBuzz: replies, answers, fixes, moods, line breaks inside apps, backwriting and sentence ends sampled against the model, reading back, cv01 for Safari | about a minute |
| `make prove` (`tools/prove.py`) | the network in the font against plain arithmetic on 2,542 held-out sentences (sums exact, tones within 0.0006); 660 replies whose clusters hold no space; 15,806 line beginnings read in two pieces give the same sums | about a minute |
| `make docs` (`tools/check_docs.py`) | every relative link and anchor in the Markdown files points at something that exists | seconds |
| `make serve-check` (`tools/check_serve.py`) | the two local servers (`make play`, `tools/serve.py`) give out no hidden file, `.env.local` with the key first of all, and answer only this machine by its own name: 220 requests against a folder with a made-up key | seconds |
| `make letters` (`tools/check_letters.py`) | 5,024 drawings straight from `src/`, no font built: every character in the plain face and all seven tones, in both weights. Each has the counters it should have, no crack inside a stroke, and as many separate parts as in the plain face, so no accent runs into its letter and no dot into its stem | seconds |
| `node --check dist/hunch.js` | the script parses | instant |
| `make doctor` | this machine has what each part needs (Python, the packages, the fonts and their glyph map, the pages, Node, Chrome); prints the fix for anything missing | seconds |

`make test` and `make prove` need the fonts in `dist/`; after a change to `src/` or `data/`, run
`make fonts` first.

## On a Mac

| Command | What it holds |
| --- | --- |
| `make coretext` | macOS CoreText gives the same sums and tones as HarfBuzz on 60 sentences, applies `avar` version 2, and shapes 660 replies to the same glyphs |
| `.venv/bin/python tools/masters.py check` | the designer masters round trip: 94 letters read back point for point; a drawn sarcastic `o` moves the tone, a drawing with a point missing is refused |

## In browsers

| Command | What it holds |
| --- | --- |
| `make browsers` | 100 checks in a headless Chrome: the pages load without script errors, answer, correct, read moods, keep the network exact, move in steps, keep their colour from one tone to the next, drop no frame while typing, take a reply with Tab |
| `make probe BROWSER=safari` | 32 checks from inside the pages in Safari, the last a walk from page to page by the site's own links; also `firefox`, `chrome`, and `ios` for the iPhone Simulator |
| `net-check.html` | open it in any browser: it says whether that browser applies `avar` version 2 and whether its numbers match |

A browser window that is hidden during a probe pauses its animations, and the motion checks fail;
keep it in view.

## Measures

These are not pass or fail. They are how the changelog's figures are made, so a change that claims
to improve the guesses or the network shows them before and after.

| Command | Measures |
| --- | --- |
| `make measure` (`tools/guess.py`) | the word guesses on 3,897 held-out sentences: letters saved, the guess after one, two and three letters, the next word after a space, rambling after a sentence ends, closing marks |
| `tools/chains.py [data folders]` | what pressing only Tab writes from 400 openings, judged by a larger model (needs the key) |
| `tools/train.py measure` | the stored network on every held-out set: how many lines are read as they were meant, negations, urgency, sarcasm, worry and contrast |
| `tools/people.py score` | the network, a larger model and the word lists against people's labels from the tone panel |

## Adding a test

Font tests live in `tools/shape.py` (`run_tests`). Each prints `ok` or `FAIL` with what it shaped
and what it expected, and counts towards the total. A good test names the behaviour, shapes a short
text with `shape(text, eager)`, and compares to what the model or a hand-written expectation says.
Where a rule is sampled (backwriting, sentence ends), compare the font to `src/model.py` on a fixed
random sample, so the test follows the data without being rewritten.
