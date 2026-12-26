<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/art/logo-dark.svg">
    <img src="docs/art/logo.svg" width="760" alt="Hunch. The letters H, u, n, c are typed, and the font finishes its own name with a faint h. Tab takes it. Below, someone types: what is a hunch? The font answers: a feeling about what's next.">
  </picture>
</p>

<p align="center">
  <b>Hunch is a font with a small language model and a neural network built into its font tables.</b>
  As you type, it finishes your words, answers simple questions, does sums, marks misspellings, and
  changes its letters to fit the mood of the line. The text engine that lays out the letters does the
  work: no server and no API call, offline, in any browser or Mac app.
</p>

<p align="center">
  <a href="https://hunch-ebon.vercel.app"><b>Type to it in your browser&nbsp;→</b></a> &nbsp;·&nbsp;
  <a href="https://hunch-ebon.vercel.app/guide.html"><b>Learn it by typing&nbsp;→</b></a> &nbsp;·&nbsp;
  <a href="https://hunch-ebon.vercel.app/draw.html"><b>Draw a tone&nbsp;→</b></a><br><br>
  <a href="docs/tour.md">The tour</a> ·
  <a href="docs/how-it-works.md">How it works</a> ·
  <a href="docs/usage.md">Use it</a> ·
  <a href="docs/network.md">The network</a> ·
  <a href="docs/README.md">All the docs</a> ·
  <a href="CHANGELOG.md">Changelog</a>
</p>

<p align="center">
  <img alt="Font license: OFL-1.1" src="https://img.shields.io/badge/font-OFL--1.1-11162e">
  <img alt="Code license: MIT" src="https://img.shields.io/badge/code-MIT-4263eb">
  <img alt="Version 5.73" src="https://img.shields.io/badge/version-5.73-e8a100">
  <img alt="Seven tones" src="https://img.shields.io/badge/tones-7-c2255c">
  <img alt="444 font tests" src="https://img.shields.io/badge/font%20tests-444%20passing-1fa37a">
</p>

<p align="center">
  <b>New here?</b> <a href="https://hunch-ebon.vercel.app/guide.html">Type into the guide</a> (1 minute) ·
  run it all locally with <code>make play</code> (5 minutes) ·
  <a href="docs/getting-started.md">Getting started</a>
</p>

<br>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/art/hero-dark.svg">
    <img src="docs/art/hero.svg" width="780" alt="A conversation typed into Hunch. are you a font? The font: yes. the one you're reading. thank y, and the font finishes: ou for. 12 + 9 = gets 21. I will definately gets a red wave and the fix definitely. I feel so alone. gets: i'm sorry. i'm here. it went better than e, and the font closes the sentence: xpected. what is the capital of Peru? gets: lima.">
  </picture>
</p>

<p align="center"><sub><i>Solid is what you type. Hairline is what the font says. Every letter in these pictures, and every
reply, was drawn by <code>dist/Hunch-Regular.ttf</code> itself (<a href="tools/readme_art.py">tools/readme_art.py</a>).<br>
When it says "the one you're reading", it means it.</i></sub></p>

<br>

## Type, and it has a hunch

Set any text in Hunch and it answers in a faint hairline voice, right after the caret. Press
<kbd>Tab</kbd> and the hairline thickens to ink: the reply is yours.

| You type | Hunch says | What happened |
| :-- | :-- | :-- |
| `Hun` | `ch` | it guesses your word |
| `thank y` | `ou for` | and the word after it |
| `it went better than e` | `xpected.` | and where your sentence ends |
| `who are you?` | `a font with a hunch.` | it answers 2,400 questions |
| `84/7=` | `12` | and does your sums |
| `I will definately` | <code>→ definitely</code> | it marks 800 misspellings with a wave |
| `could of` | <code>→ have</code> | and slips that hang on the next word |
| `I feel so alone.` | `i'm sorry. i'm here.` | it replies in kind |
| `this is amazing!` | `glad to hear it.` | (it is a little proud) |

It never phones home. Every guess is a substitution rule, every answer was worked out when the font
was built, and it all fits in a 1.68 MB web font. **[The guide](https://hunch-ebon.vercel.app/guide.html)**
lets you try every one of these by typing into it; [the tour](docs/tour.md) is the same walk on
paper, and [what the font knows](docs/knowledge.md) has the full list.

## It feels the line

A small neural network lives in the font's tables. It reads each line in seven tones, and every
letter is redrawn to match: joy bounces, calm breathes, anger leans in and shakes, sadness sinks,
fear trembles, urgency lunges, and sarcasm draws itself up tall. At full strength each tone is a
typeface of its own, drawn with a pen of its own: round and bubbly, a broad nib, black and spiked,
a dragging hairline, a thin shaky pen, a hard condensed italic, and a pointed pen with ball ends.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/art/tones-dark.svg">
    <img src="docs/art/tones.svg" width="700" alt="Seven lines, one per tone, each drawn by the font at that tone's full strength and moving on the font's own clocks: joy, so happy to see you; calm, tea, and no plans; anger, absolutely furious, heavy and leaning; sadness, the first winter; fear, who is out there?; urgency, boarding now, run!, leaning forward; sarcasm, oh great, a meeting.">
  </picture>
</p>

Tones mix, the way feelings do: *"Lovely, the parcel was left in the rain again"* reads as sarcasm
and anger together, and the letters carry both. On everyday sentences it has never seen, the network
reads the mood as it was meant **89%** of the time.

It also reads two things it draws no letter by: worry, and two opposed feelings in one line. A page
can show them beside the tone, as the margin of the website does.

## The model is in the font

A font cannot run code. While text is laid out it can only swap glyphs by rule, move them, and bend
their outlines along variation axes. Hunch does everything with those three:

```text
   you type ─┬─▶ GSUB   51,000 word contexts, 2,400 answers, 800 fixes  ─▶  a hairline reply, zero width
             │
             ├─▶ HVAR   the network's first layer, as glyph widths      ─▶  hunch.js measures 12 sums
             │          on a hidden axis: laying out the line adds them       and writes them back as axes
             │
             ├─▶ avar2  the second layer: thresholds and weights       ─▶  seven tone axes
             │
             └─▶ gvar   every outline bends with every tone             ─▶  letters that feel
```

The text engine does the arithmetic. `tools/prove.py` checks it against plain arithmetic on 2,542
sentences: the sums come out **exact**, the tones within **0.0006**. And a page can read the font
back (a hidden `PROB` axis spells the reply out in widths), which is how <kbd>Tab</kbd>, screen
readers and a page that changes colour with your mood all work. [How it works](docs/how-it-works.md)
goes through it piece by piece; [The network](docs/network.md) tells how it was taught, and where it
fails.

## Put it on a page

Copy `dist/hunch.js` and `dist/Hunch-Regular.woff2` next to your page, then:

```html
<script src="hunch.js" data-font="Hunch-Regular.woff2" data-font-bold="Hunch-Bold.woff2"></script>

<p data-hunch>thank y</p>
<div data-hunch contenteditable></div>
<input data-hunch>
```

That is all. Every `data-hunch` element guesses, answers, fixes, moves and reads its tone;
<kbd>Tab</kbd> takes a reply and <kbd>→</kbd> takes one word. The font's reading reaches your CSS
(`data-hunch-mood`, `--hunch-mood`, `--hunch-mood-strength`) and your code:

```js
await Hunch.ready
Hunch.read('who are you?')            // " a font with a hunch."
Hunch.attach(el, { onMood: m => console.log(m.tones) })   // { joy, calm, anger, sad, fear, urgent, sarcasm }
```

<details>
<summary><b>Without the script</b>: just the font</summary>
<br>

Replies, answers, fixes and word-list moods work wherever OpenType features are on. Motion, the
network and <kbd>Tab</kbd> need the script.

```css
@font-face { font-family: Hunch; src: url(Hunch-Regular.woff2) format("woff2"); }
textarea   { font-family: Hunch, monospace; text-rendering: geometricPrecision; }
```
</details>

<details>
<summary><b>On your computer</b>: TextEdit, Pages, Keynote, Notes</summary>
<br>

Install `dist/Hunch-Regular.ttf` and `dist/Hunch-Bold.ttf`. In apps on a Mac, Hunch draws its replies
and its word-list moods as you type. An app has no script, so there is no motion and no network, and
Tab types a tab. [Installed, in apps](docs/performance.md#installed-in-apps-on-a-mac-30-november-5531)
has the details.
</details>

[`dist/example.html`](dist/example.html) is a complete page in one short file. [Using Hunch](docs/usage.md)
documents every attribute, method, OpenType feature and axis.

## By the numbers

Measured on sentences the model and the network never saw. Every figure comes from a tool in this
repository, and the [changelog](CHANGELOG.md) has them for every version.

| | |
| :-- | --: |
| Letters you don't have to type | **20.9%** |
| The guess is your word after one letter | **40.2%** |
| Pressing only <kbd>Tab</kbd>, a larger model calls the result a whole sentence | **30.0%** |
| Everyday sentences whose mood the network reads as it was meant | **89.0%** |
| The font's network against plain arithmetic, 2,542 sentences | **exact** |
| Size, as a web font | **1.68 MB** |
| Shaping a line as you type it (HarfBuzz) | **119 µs** |

Checked in HarfBuzz, macOS CoreText, Chrome, Firefox and Safari (Mac and iPhone). [Limits](docs/limits.md)
is honest about everything else.

## Run it on your machine

```bash
git clone https://github.com/mattschwen/hunch.git && cd hunch
make doctor     # what this machine has, and the command for anything missing
make setup      # once: a Python virtual environment with fontTools and HarfBuzz
make play       # serves everything on this machine and opens a start page
```

The start page links the guide, the five pages and six [examples](examples/), each one way to use
Hunch on your own page. [Getting started](docs/getting-started.md) walks through it step by step, with
what you should see and what to do when something does not work.

## Build it yourself

```bash
make setup      # Python virtual environment with fontTools and HarfBuzz
make fonts      # dist/Hunch-Regular.* and dist/Hunch-Bold.* (about two minutes each)
make check      # 444 font tests, the proofs, the docs links, the local servers, the letters
make pages      # the demo pages and the website
make art        # the pictures in this README, drawn by the font you just built
```

No key needed for any of it. [Building and training](docs/building.md) covers the browser checks,
CoreText, the word-guess corpus, and teaching the network again with two outside models.

<details>
<summary><b>What's where</b></summary>
<br>

```text
src/      the font's sources: letter skeletons, the guessing model, answers, the network's font side, the build
data/     word lists, phrases, moods, misspellings, counted runs, the network's training data and weights
dist/     the fonts, hunch.js, a minimal example
tools/    tests, proofs, measures, the page builder, teaching and training, this README's pictures
design/   for type designers: the brief, the default letters as UFO, today's tone shapes
docs/     the documentation
examples/ six small pages, each one way to use Hunch (make play serves them)
site/     the website, as deployed
```

[Project layout](docs/project-layout.md) describes every file.
</details>

## Join in

Hunch is a hunch, and a hunch is sometimes wrong. Help it be wrong less often:

- **Type designers**: the shape of each tone is yours to draw. A sarcastic `o`? A frightened `v`?
  [`design/BRIEF.md`](design/BRIEF.md) explains how, and the build takes your drawing letter by letter.
- **Anyone with a browser we haven't tried** (Windows, Android, Linux): open `net-check.html` and tell
  us what it says.
- **Anyone with a better idea**: claims here come with numbers, before and after.
  [CONTRIBUTING.md](CONTRIBUTING.md) shows how.

Please report security problems privately ([SECURITY.md](SECURITY.md)), and be kind
([code of conduct](CODE_OF_CONDUCT.md)).

## License

The fonts are under the [SIL Open Font License 1.1](OFL.txt); everything else (the build, the tools,
`hunch.js`, the pages and the data) is under the [MIT License](LICENSE). Citing it?
[CITATION.cff](CITATION.cff).

<br>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/art/footer-dark.svg">
    <img src="docs/art/footer.svg" width="780" alt="Typed into Hunch: this is amazing! The font replies: glad to hear it. Then: thanks for reading, have a nice d, and the font finishes: ay.">
  </picture>
</p>
