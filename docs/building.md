# Building and training

Everything in `dist/` is made from the sources in `src/` and `data/`. You need Python 3.10 or newer
(tested with 3.12). Node 22, Google Chrome and macOS are needed only for the browser and CoreText
checks. No key is needed for anything on this page except [teaching the network](#teaching-the-network).

## The short way

```bash
make doctor     # what this machine has, and how to fix what is missing
make play       # serve everything with a start page (makes the pages if they are missing)
make setup      # .venv with fontTools, uharfbuzz, skia-pathops, brotli and Pillow
make fonts      # dist/Hunch-Regular.* and dist/Hunch-Bold.* (about two minutes each)
make check      # the font tests, the proofs, the docs links, the local servers and the letters
make pages      # specimen.html, notes.html, net-check.html and site/
```

`make help` lists every target. `make all` runs fonts, check and pages in that order.

## Step by step

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python src/build.py          # the regular face, about two minutes
.venv/bin/python src/build.py bold     # the bold companion
.venv/bin/python tools/shape.py --test # the font test suite: 444 tests, HarfBuzz
.venv/bin/python tools/prove.py        # the font against plain arithmetic; writes net-check.html
.venv/bin/python tools/specimen.py     # the pages: specimen.html, notes.html, and site/
```

`tools/specimen.py` copies `net-check.html` into the site, so `tools/prove.py` runs first.

The build prints what it made: how many guesses, contexts, answers and glyphs, the sizes, and the
network's figures. A designer's drawing that does not match the default letter point for point is
left out, and the build says which (see [`design/BRIEF.md`](../design/BRIEF.md)). The pages stop
being written if a text colour fails its contrast check on any paper in any tone
(`tools/colours.py`).

## On a Mac: CoreText

```bash
make coretext
```

compiles two small Swift programs and holds macOS CoreText to the same numbers as HarfBuzz: the
network's sums and tones on 60 sentences, and the glyphs of 660 texts with replies.

## In browsers

```bash
make browsers                 # headless Chrome: 102 checks, about ten minutes
make probe BROWSER=safari     # or firefox, chrome, ios (the iPhone Simulator): 30 checks each
```

`tools/browser_check.mjs` needs Node 22 and Google Chrome (or `CHROME=/path/to/a/chromium`). It
serves `site/` and `dist/example.html` to a browser of its own and checks that the pages load
without a script error, that the font answers, corrects and reads a mood, that the network in the
font agrees with arithmetic, that lines move in the steps of their grain and in kept fonts, that
typing drops no frame, that Tab takes a reply, that a line showing the time keeps it, that a new
instance of the font is cheap to make, and that the check page reports every line. It exits 1 if
one fails. `HUNCH_SITE_DIR` points it at another copy of the site.

`tools/probe.mjs` needs no driver: it serves the pages, opens them in the browser you name and
collects what the page reports from the inside. A browser window that is hidden while it runs
stops its animations, and the motion checks then fail; run it again with the window in view.

## The pictures

```bash
.venv/bin/python tools/preview.py      # dist/preview.png, the picture a shared link shows
.venv/bin/python tools/film.py         # dist/hunch-demo.gif, rendered from the font without a browser
```

Run `tools/specimen.py` again afterwards to copy them into the site.

```bash
make art                               # docs/art/*.svg, the README's pictures, drawn by the font
```

Every letter in the README's pictures is an outline from `dist/Hunch-Regular.ttf`, and every reply in
them is what the font says, so after a change to the font run `make art` and look again.

## The word guesses

The guesses come from the word lists in `data/` and from `data/runs.txt`, the runs of words counted
in the network's training sentences (never the held-out ones):

```bash
.venv/bin/python tools/guess.py corpus 8    # rewrite data/runs.txt: runs seen 8 times or more
.venv/bin/python tools/guess.py             # measure the guesses on 3,897 held-out sentences
```

Then build the font again. `tools/chains.py` measures what pressing only Tab writes, judged by a
larger model (it needs the key; see below). [What the font knows](knowledge.md) has the figures.

## Teaching the network

Teaching needs the gateway key and a C compiler. Copy `.env.example` to `.env.local` and fill in
`AI_GATEWAY_API_KEY` (or set it in the environment). `.env.local` is ignored by git and never leaves
your machine; nothing the build writes contains it.

```bash
.venv/bin/python tools/teach.py write      # the larger model writes and scores about 50,000 sentences
.venv/bin/python tools/teach.py sarcasm    # a separate sarcastic set, for measuring only
.venv/bin/python tools/teach.py lessons    # lessons in sarcasm: sarcastic sentences with sincere twins
.venv/bin/python tools/teach.py lessons2   # the second round: many voices, many kinds of trouble
.venv/bin/python tools/teach.py lessons3   # and sarcasm with no pleasant word, each with a plain twin
.venv/bin/python tools/teach.py lessons4   # the third round: every mood, warm messages, new sarcasm
.venv/bin/python tools/teach.py kindly     # warm, sincere messages with no twin
.venv/bin/python tools/teach.py swearing   # swearing and insults in every mood (words: data/swearing.txt)
.venv/bin/python tools/teach.py slang      # chat slang and interjections (words: data/slang.txt)
.venv/bin/python tools/teach.py caps       # lines typed in capitals, in every mood
.venv/bin/python tools/teach.py lessons5   # a fourth round of sarcasm, in chat style, capitals and swearing
.venv/bin/python tools/teach.py lessons6   # worried questions, feelings turned by but, emoticons
.venv/bin/python tools/teach.py lessons7   # worry and contrast, each line with a twin
.venv/bin/python tools/teach.py lessons8   # a feeling named, plain questions, warmth after a question
.venv/bin/python tools/teach.py lessons9   # praise that is meant, a question that names a feeling
.venv/bin/python tools/teach.py score data/net/probe.txt   # the larger model scores the hand-written probe
.venv/bin/python tools/teach.py blind      # every line read again by a reader who sees only the line
.venv/bin/python tools/teach.py settle     # a better reader, where the writer and that reader disagree
.venv/bin/python tools/order.py            # chooses the cases of word order (needs a built font)
.venv/bin/python tools/train.py            # trains, distils, measures, writes data/net/weights.json
.venv/bin/python tools/train.py rounds     # the same, and what each round of lessons added (an hour or so)
```

Every teaching step can be stopped and run again: it carries on from what is already on disk.
The words the network weighs are the font's own (training shapes each sentence with the built
font), so a change to the word lists comes first: build the font, train, then build it again.
`tools/train.py measure` measures the stored weights again without training. Without
`data/net/weights.json` the font builds with an empty network and the word lists do the reading, as
in version 4.

Reading every line blind and settling the disputes cost about six dollars of model time, and writing the
lines a few more; [the network](network.md#how-it-was-taught) tells how it is done.

## Publishing the website

`site/` is a static folder: put it on any host. With Vercel:

```bash
make pages
cd site && npx vercel deploy --prod
```

`site/.vercelignore` keeps any `.env*` file out of a deployment. From inside a git repository the
Vercel CLI sends the last commit's author with the deployment, and Vercel blocks it ("Blocked") when
that author is not a member of the Vercel team. Then either add the author to the team, connect the
repository in Vercel, or deploy a copy of `site/` made outside the repository (leave out `.env*`, keep
`.vercel/`), which is how the live site was deployed on 30 November. `HUNCH_SITE_URL` sets the address
written into the pages' link-preview tags (by default the public site).
