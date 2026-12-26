# Project layout

The repository holds sources, data and the released fonts. Pages that carry the fonts inside them
are made by `tools/specimen.py` (`make pages`) and are not tracked; nor is `build/`, a working
folder for proofs, benches and screenshots.

## At the top

| Path | What it is |
| --- | --- |
| `README.md` | The front page. |
| `docs/` | The documentation; [`docs/README.md`](README.md) is the index. |
| `CHANGELOG.md`, `FONTLOG.txt` | Every version with what it measured; the font log the OFL asks for. |
| `LICENSE`, `OFL.txt` | MIT for the code and data; SIL Open Font License 1.1 for the fonts. |
| `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `SECURITY.md`, `CITATION.cff` | How to take part, how to behave, how to report a problem, how to cite. |
| `Makefile` | `make setup`, `fonts`, `check`, `pages` and the rest (`make help`). |
| `requirements.txt`, `package.json` | The Python packages; Node's version and scripts for the browser checks. |
| `.env.example` | The one setting the optional outside models need. Copy it to `.env.local`, which git ignores. |
| `.github/` | CI (build both faces, test, prove, check the docs), issue and pull-request templates. |

## Everything else

| Path | What it is |
| --- | --- |
| `dist/Hunch-Regular.ttf`, `.woff2` | The font. Install the TTF, or load the WOFF2 on a page. |
| `dist/Hunch-Bold.ttf`, `.woff2` | The bold companion: same skeletons, heavier pen, same knowledge. |
| `dist/hunch.js`, `dist/example.html` | Drop-in script that drives the font on any page, and a minimal page using it. |
| `specimen.html` | Stand-alone demo page with the font embedded (made by `make pages`). |
| `notes.html` | Hunch Notes: a small writing app built only on `dist/hunch.js`. One file, works offline (made by `make pages` from `src/notes.html`). |
| `src/glyphs.py`, `src/glyphs_ext.py` | The letter drawings, as centre-line skeletons. |
| `src/draw.py`, `src/outlines.py` | Turns skeletons into outlines at any weight, slant or tilt. |
| `src/pens.py` | The seven tone faces: draws each skeleton again with each tone's pen and proportions, point for point compatible (since 5.58). |
| `src/model.py` | The word-guessing model (ranked words plus two- and three-word contexts). |
| `tools/guess.py` | Measures the word guesses on held-out sentences; `corpus` writes `data/runs.txt`, the counted runs. |
| `tools/chains.py` | What pressing only Tab writes: from the first two words of 400 held-out sentences, every guess after a space taken until none is shown, and a larger model's judgement of each result as a sentence. Takes data folders to compare. |
| `design/BRIEF.md`, `design/masters/`, `design/reference/`, `tools/masters.py` | For a type designer: what each tone should look like is theirs to draw. `tools/masters.py` writes every typed letter as a UFO (`design/masters/default.ufo`) and today's code-made tone shapes as references; a drawing saved as `design/masters/<tone>.ufo` takes the place of the code for each letter it holds (`masters()` in `src/build.py`). `tools/masters.py check` holds the round trip to the font, point for point. |
| `tools/people.py`, `src/panel.html`, `data/people/lines.json` | The tone panel: a hundred lines the network never trained on, which people label by what the writer means (`lines` chooses them and writes the page; `score` measures the network, a larger model and the word lists against the people). The page shows only the words. |
| `src/answers.py` | Questions the font answers, and the sums it knows. |
| `src/build.py` | Compiles everything into the font. |
| `src/net.py` | The network's font side: its axes, widths, `avar` version 2 table and tone shapes. |
| `data/net/weights.json` | The trained weights, as the whole numbers the font stores, with the measurements. |
| `data/net/*.tsv` | The labelled sentences: what the larger model wrote and how it scored them. `blind-<file>` holds the second reading of each line, by a reader who saw only the line (nine scores; an `s` marks the ones a better reader settled). `sarcasm-train.tsv` holds the lessons in sarcasm, `sarcasm.tsv` and `probe.tsv` are for measuring only. |
| `data/net/probe.txt`, `probe2.txt` | The hand-written probes for sarcasm: 60 sarcastic lines and 30 sincere ones each. The second was kept sealed until the second round of lessons was trained. |
| `data/swearing.txt`, `data/net/swearing-train.tsv`, `data/net/probe4.txt` | Swear words and insults the font reads but never suggests; the lessons in them (every mood); and 40 hand-written lines with swearing, kept sealed until the network trained on the lessons was measured. |
| `data/slang.txt`, `data/net/slang-train.tsv`, `data/net/probe5.txt` | Chat slang the font reads but never suggests; the lessons in it; and 54 hand-written lines of everyday chat writing (capitals, misspellings, slang, emoticons, and more) that showed what the network had not been taught. |
| `data/net/lessons-train6.tsv`, `data/net/probe8.txt` | For the two readings, worry and contrast: the lessons in them (worried questions and lines with plain twins, two opposed feelings with twins that have one); and 141 hand-written lines kept sealed until the network was measured. |
| `data/net/lessons-train7.tsv`, `data/net/probe9.txt` | The tenth round of lessons (5.69): a feeling felt and the same word only named, a complaint put as a question and a plain question that opens the same, warmth after a question and mock praise after a complaint; and 150 hand-written lines of the same six kinds, written before the lessons. The probe is not sealed: it is read before the round and after it. |
| `data/net/lessons-train8.tsv`, `data/net/probe10.txt` | The eleventh round of lessons (5.70): praise that is meant and opens as mock praise does, some of it with a mock twin, and questions that name the feeling a page shows; and 114 hand-written lines of the same kinds with their controls, written before the round and read before and after it. |
| `src/site.html`, `site/` | The website: its source, and the folder to put on a host (page, fonts, script, and the three other pages). |
| `tools/teach.py` | Has a larger model write the training sentences and score them, and has every line read again by a reader who sees only the line. |
| `tools/order.py`, `data/net/order.json` | Chooses the cases of word order the network may learn, and the choice. |
| `tools/train.py`, `tools/net_core.c` | Trains the network and measures it. |
| `tools/prove.py` | Checks the font against plain arithmetic, and writes `net-check.html`. |
| `tools/colours.py` | The colours of every page: eleven variations, the mood hues the script mixes into a line's ink, and a check that every text colour reads on every paper in every tone (the build stops if one does not). |
| `tools/coretext_check.swift` | The same check in macOS CoreText. |
| `tools/probe.mjs`, `tools/probe.html`, `tools/probe-walk.js` | The pages checked from the inside in any browser, no driver needed: `node tools/probe.mjs safari` (or `firefox`, `chrome`, `ios` for the iPhone Simulator). 30 checks, and the memory an instance takes there. The last check is a walk from page to page by the site's own links, in the same window, to see the change of page (`probe-walk.js`, which the probe's server adds to each page it serves). |
| `tools/speed.html`, `tools/control.html` | What a key costs on the website, part by part, in any browser: `node tools/probe.mjs safari /speed.html`. The website is loaded afresh, parts are switched off one at a time, forty keys are typed, and each key and frame is timed; the control is one editable box with no script. |
| `src/follow.css`, `src/follow.js` | The page following the writing: the same on the website, in Hunch Notes and on the specimen. |
| `tools/coretext_replies.swift` | Holds CoreText to the glyphs HarfBuzz gives 660 texts with replies (`build/reply-proof.json`, written by `tools/prove.py`), and checks that no cluster has a space in it. |
| `src/shell.css`, `src/shell.js`, `tools/shell.py` | What every page of the site has: the head with the seven pages, the panel under "Look" (colours, motion), the strip of chapters, the field that a line's tone floods, buttons, chips, the foot; and lifting words out of a line and pushing it to a tone (`HunchShell.player`). `tools/shell.py` writes the head and the strip; a page's own rules come after the shell's. |
| `src/netfig.js` | The animated drawing of the network: hung from a line, upright, as a panel at the side of the page, and the timeline of the tones. Put into the pages by `tools/specimen.py`. |
| `net-check.html` | Open it in any browser: it says whether that browser runs layer two in the font, and whether the numbers match (made by `make prove`). |
| `data/` | Word lists, phrases, mood words, misspellings. Edit these and rebuild. |
| `tools/shape.py` | Shapes text with HarfBuzz and runs the test suite. |
| `tools/specimen.py` | Rebuilds the demo page from `src/specimen.html`, Hunch Notes from `src/notes.html` and the website from `src/site.html`. |
| `tools/serve.py` | Serves the demo and bridges it to the outside models. Gives out no hidden file and answers this machine only. |
| `tools/check_serve.py` | Holds `tools/serve.py` and `tools/play.py` to that, on a folder with a made-up key (`make serve-check`, part of `make check`, and CI). |
| `tools/check_letters.py` | Draws every letter in every tone and both weights from `src/` and looks for closed counters, cracks and parts that run together (`make letters`, part of `make check`, and CI). |
| `tools/film.py` | Renders `dist/hunch-demo.gif` from the font, without a browser. |
| `tools/preview.py` | Draws `dist/preview.png`, the picture a shared link to the site shows, with the same renderer. |
| `build/bench/` | The measuring bench behind [Speed and memory](performance.md), a local working folder that is not in the repository: a bare page (`harness.html`), older copies of the script, and the Playwright scripts in `scripts/`. |
| `tools/instance_cost.swift` | Times, step by step, what one more instance of a font costs in CoreText. |
| `tools/browser_check.mjs` | Runs the pages in a headless Chrome and checks that they load, read, answer, move and stay fast. `HUNCH_SITE_DIR` points it at another copy of the site. |
| `tools/check_docs.py` | Checks that every relative link and anchor in the Markdown files resolves (`make docs`, and CI). |
| `tools/readme_art.py`, `docs/art/` | The README's pictures, drawn by the font itself: text shaped by HarfBuzz, outlines taken from `dist/Hunch-Regular.ttf`, typing animated in CSS, light and dark (`make art`). |
| `src/guide.html`, `guide.html` | The guide: a page where every example is a live line in Hunch, built by `tools/specimen.py` (`make pages`) like Hunch Notes, standalone and into `site/guide.html`. |
| `src/words.html`, `tools/wordmap.py`, `words.html` | The map of the words: `tools/wordmap.py` works out from `data/net/weights.json` where each word stands, and `tools/specimen.py` puts that into the page. Run it alone for the strongest words of each tone. |
| `examples/` | Six small pages, each one way to use Hunch on your own page, with an index; served by `make play`, and copied into the website (`site/examples/`) by `tools/specimen.py` with their paths to the files rewritten. |
| `tools/play.py` | `make play`: makes the pages if they are missing, serves the project on this machine with a start page, and brings the model bridge of `tools/serve.py` along. |
| `tools/doctor.py` | `make doctor`: checks what each part needs (Python, the packages, the fonts and their glyph map, the pages, Node, Chrome, swiftc, a key) and says the command for anything missing. Standard library only. |
| `dist/hunch-netfig.js` | The drawing of the network (`src/netfig.js`, copied by `tools/specimen.py`), for any page: `HunchNetFigure`, `.panel`, `.timeline`. |
| `dist/hunch-meta.json` | The glyph names of the built fonts, written by the build beside them, so a clone can test, make pages and draw pictures without building. |
