# Using Hunch

To see what it does first, take [the tour](tour.md), or type into [the guide](https://hunch-ebon.vercel.app/guide.html).
This page is for putting Hunch to work.

- [Run the demo pages](#run-the-demo)
- [Put it on a page](#put-it-on-a-page): one tag, options, the script API, CSS hooks
- [Recipes](#recipes): a Take button for phones, colour by mood, tones in your code, proofreading
- [Reading the font back](#reading-the-font-back), [the network from script](#the-network-from-script)
- [Switches](#switches): every OpenType feature and variation axis

## Run the demo

The quickest way is the [live site](https://hunch-ebon.vercel.app) and its
[guide](https://hunch-ebon.vercel.app/guide.html). From a clone, one command serves everything on this
machine with a start page ([Getting started](getting-started.md) has the steps):

```bash
make play
```

Or make the pages and open them as files (they carry the fonts inside, so they work offline):

```bash
make pages
```

Then, without any model (everything the font does on its own):

```bash
open guide.html       # learn it by typing: every example is live
open specimen.html    # every feature, and the network drawn as it reads
open notes.html       # Hunch Notes: write a whole note in the font
```

In Hunch Notes, Tab takes the font's reply, "Fix spelling" corrects every marked word, and the page
takes on the colour of the line you are on.

With the outside models (copy `.env.example` to `.env.local` and fill in `AI_GATEWAY_API_KEY`):

```bash
python3 tools/serve.py
```

Then open http://127.0.0.1:8766/specimen.html.

## Put it on a page

`dist/hunch.js` supplies what a font cannot have: a clock, the time of day, your typing rhythm
and, if you want, the verdict of an outside model. Copy it and `dist/Hunch-Regular.woff2` (and
`Hunch-Bold.woff2` if you set bold text) beside your page.

### One tag, then mark elements

```html
<script src="hunch.js" data-font="Hunch-Regular.woff2" data-font-bold="Hunch-Bold.woff2"></script>

<p data-hunch>thank y</p>                     <!-- any element: it replies, feels and moves -->
<div data-hunch contenteditable></div>         <!-- editable: Tab takes a reply, the right arrow one word -->
<input data-hunch>                             <!-- inputs and textareas too -->
```

[`dist/example.html`](../dist/example.html) is a complete page using it.

Where people write, a helper in their browser may draw its own badge and underlines over the box and
across the font's replies. Grammarly stays out of a box that asks it to, as the pads of this site do:

```html
<div data-hunch contenteditable spellcheck="false" data-gramm="false" data-gramm_editor="false" data-enable-grammarly="false"></div>
```

### Options, as attributes

| Attribute | Default | Does |
| :-- | :-- | :-- |
| `data-hunch-colour="off"` | on | no mood colour in the ink |
| `data-hunch-motion="off"` | on | no movement (a reader who asks for less motion gets none anyway) |
| `data-hunch-replies="off"` | on | no hairline replies: plain letters, still with feeling |
| `data-hunch-feeling="off"` | on | no moods and no inflection |
| `data-hunch-eager` | on where you type, off elsewhere | also guess past a finished word: a longer word, the next word. `="off"` turns it off; it switches itself off on text that wraps |
| `data-hunch-accept="off"` | on | Tab does not take the reply (editable elements, inputs, textareas) |
| `data-hunch-announce` | off | repeat the reply as text in a live region, for screen readers |
| `data-hunch-symbols` | off | arrows, comparisons, curly quotes, long dashes |
| `data-hunch-net="off"` | on | read the tone from the word lists, not from the network in the font |
| `data-hunch-bridge="/tone"` | off | ask an outside model for the tone of each editable line (see `tools/serve.py`; never point it at a third party) |

### From script

`Hunch.attach(element, options)` drives an element and returns a handle; `Hunch.of(element)` gives the
same handle for an element that is driven already, by its attribute or by an earlier `attach`. Options
are the attributes above, without `data-hunch-` (`{ eager: true, motion: false }`), plus `onMood`.

| On the handle | Returns | Does |
| :-- | :-- | :-- |
| `reply()` | string | what the font says on the caret's line, as text |
| `cut()` | number | how many letters of the reply run past what can be seen (0 when it fits). A reply has no width and cannot wrap, so in a narrow column its end is cut off; a page can then say it in words, as the website does under its pad |
| `accept(oneWord)` | boolean | takes the reply, as Tab does (`true`: one word, as the right arrow). Gives `false` when there is nothing to take |
| `proofread()` | boolean | fixes every marked word in the element; `true` if anything changed |
| `set(name, value)` | | changes an option after attaching: `handle.set('motion', false)` |
| `mood(name, strong)` | | puts the whole element in a mood yourself: `joy`, `calm`, `anger`, `sadness` or `fear`, at a third of its strength, or two thirds with `strong`; `''` clears it |

| On `Hunch` | Returns | Does |
| :-- | :-- | :-- |
| `Hunch.ready` | promise | resolves when the font is loaded and can be measured |
| `Hunch.read(text)` | string | the reply the font draws after `text` |
| `Hunch.taken(text, reply)` | string | what the text becomes if the reply is taken: a guess is added, a fix replaces its word |
| `Hunch.proofread(text)` | string | `text` with every marked word fixed |
| `Hunch.feel(text)` | object | the word lists' reading: `{ joy, calm, anger, sad, fear, loud, trail, urgent, letters }` |
| `Hunch.mood(feel)` | object | the strongest of them: `{ mood, strength }` |
| `Hunch.net` | object | the tone network: see [the network from script](#the-network-from-script) |

### Style by the font's reading

Every attached element carries the font's own reading, for your CSS:

| Hook | Value |
| :-- | :-- |
| `[data-hunch-mood="anger"]` | `joy`, `calm`, `anger`, `sad` or `fear`; absent when the line is even |
| `var(--hunch-mood)` | the mood's colour |
| `var(--hunch-mood-strength)` | 0 to 1 |
| `--hunch-joy`, `--hunch-calm`, `--hunch-anger`, `--hunch-sad`, `--hunch-fear` | set these to give the moods your own colours |

In an editable element with several lines (`div`, `p` or `li` children), every line carries its own
`data-hunch-mood` and `--hunch-mood`, and the element carries the reading of the line the caret is in.

## Recipes

**A Take button for phones.** A phone has no Tab key. Keep the caret where it is, then take:

```js
var handle = Hunch.of(editor);
button.addEventListener('pointerdown', function (e) { e.preventDefault(); });   // the caret stays put
button.addEventListener('click', function () { handle.accept(); });
```

**Colour anything by the line's mood.**

```css
.editor { border-bottom: 3px solid var(--hunch-mood, currentColor); transition: border-color 0.4s; }
.editor[data-hunch-mood="anger"] { background: #fff1f1; }
```

**The seven tones in your own code.**

```js
Hunch.attach(editor, {
  onMood: function (m) {
    // m.mood: the strongest of the five moods, or ''; m.strength; m.tones: all seven, 0 to 1
    if (m.tones && m.tones.sarcasm > 0.5) { hint.textContent = 'that reads as sarcastic'; }
  }
});
```

**Say a cut-off reply in words.** Replies have no width; in a narrow box, check `cut()`:

```js
if (handle.cut() > 0) { status.textContent = 'Hunch says: ' + handle.reply(); }
```

**Proofread on a button.** `handle.proofread()` fixes every marked word in the element, including the
slips that are only clear mid-line (`its a shame`, `I ate a apple`).

## Text in Hunch without the script

`hunch.js` sets `text-rendering: geometricPrecision` on what it drives. If you set text in Hunch
yourself and move its axes, set that too: without it Chromium fits the outlines to the pixel grid,
and motion of a fraction of a pixel is drawn as none at all, or as a jump (see [Speed and memory](performance.md)).

## Reading the font back

A script cannot ask a font which glyphs it chose. Hunch has a hidden axis, `PROB`, for that:

- At `PROB` = k (1 to 44) the k-th character of the reply, and no other glyph, grows wider by
  10 units times its place in the hairline alphabet `a-z 0-9 ' . , ! ? - : = → I`.
- At `PROB` = 51 to 58 every letter drawn in a mood grows wider by 10 units times its strength:
  joy, calm, anger, sadness, fear, loud (before `!`, capitals), trailing off (before `...`),
  urgent (a word that hurries, such as `asap` or `deadline`).
- At `PROB` = 60 the font says which told reply it is drawing: 1 the clock, 2 the weekday, 3 the date,
  4 the month, 5 the year. Those replies are drawn from numbers the page supplied, so the page writes them out itself.
- At `PROB` = 0, the default, nothing has any extra width.

`hunch.js` sets the line off screen once per position and compares widths:

```js
await Hunch.ready                         // the font is loaded and can be measured
Hunch.read('who are you?')                // " a font with a hunch."
Hunch.read('I will definately')           // " → definitely"
Hunch.mood(Hunch.feel('I hate this'))     // { mood: "anger", strength: 2.4 }
```

It uses this in three ways:

- **Tab takes the reply** in any attached editable element, input or textarea: a guess is finished,
  an answer is typed out, a misspelling is replaced. With no reply, Tab moves focus as usual.
  The right arrow takes one word. As a reply is taken, the hairline thickens to ink (the `INKS` axis).
- **The font's reading reaches your CSS.** Each attached element gets `data-hunch-mood="joy"`
  (or `calm`, `anger`, `sad`, `fear`, or no attribute), plus `--hunch-mood` (a colour) and
  `--hunch-mood-strength` (0 to 1). `options.onMood` is called with the numbers. In an editable
  element with several lines, every line (a `div`, `p` or `li` child) carries its own reading,
  so a page can show the tone of a text line by line.
- **A line in a mood takes its colour in its ink.** The script mixes a hue for each mood into the
  ink, by the mood's strength (up to 70%). Its own hues are bright, and on light paper too light to
  read at full strength (joy, 3.95 to 1 on white, where 4.5 is asked). A page gives its own with
  `--hunch-joy`, `--hunch-calm`, `--hunch-anger`, `--hunch-sad` and `--hunch-fear`; the pages here
  give theirs for each of their colour variations (`tools/colours.py`).
- **A reply the font cannot draw, the script draws.** Where a line wraps, the font is handed one
  row at a time, and a question split over two rows is no question to it. The script reads the
  line whole; where the line has a reply and its last row alone has none, it writes the reply
  after the line, in the font's own hairline (`data-hunch-said` on the line, drawn by `::after`,
  with no width, like the font's own). The next key takes it away; Tab takes it as text.
- **Every browser is read right.** The script reads the font by measuring lines, and browsers
  measure a line in pieces: Safari a word at a time (cut at every space), Firefox cut at every
  no-break space, Chromium whole. (What a page shows is drawn whole in all three: the cutting is in
  the measuring only.) So the script asks once, with a question the font answers, which space the
  font is heard whole across, and measures with that one; replies, proofreading and the network
  read the same everywhere. Safari also cuts inside a word, wherever a line could be broken there:
  between `:` and `(`, and after a hyphen. The script measures with `word-break: keep-all`, under
  which Safari does not cut there, so `:(` is read as the font reads it and `e-mail` as one word.
  (A page that measures the font with code of its own, as the specimen does, needs the same on its
  measuring elements.)
- **Colour in every browser.** Safari (CoreText) draws colour glyphs of the newer form (COLR
  version 1) as filled blocks, and the older form (version 0) as it should. Since 5.522 the mood
  tints and the red wave are in the older form, which every browser draws; only the fading later
  words of a reply need the newer one. The script tests once, in a canvas, whether those come out
  as blocks, and there draws them plain (`cv01`); the root element gets `hunch-plain-glyphs`.
- **Proofreading.** `Hunch.proofread(text)` returns the text with every marked word fixed. It turns on
  feature `ss05`, reads the line back one word longer each time, and applies what the font says.
  A lone lowercase `i` is fixed this way too; it is never marked while you type.
- **Replies become text.** `reply()` returns what the font is saying, so it can be put in a live
  region for screen readers. The demo page does this.

## The network from script

`hunch.js` runs the network for every attached element, line by line. It measures the twelve sums,
writes them onto the hidden axes, and lets the font compute the tones. Where the browser does not
apply `avar` version 2 it computes them itself and sets the tone axes. `options.onMood` then also
receives `tones`: `{ joy, calm, anger, sad, fear, urgent, sarcasm }`, each 0 to 1. (The
`data-hunch-mood` attribute names the strongest of the five moods; urgency and sarcasm are only in
`tones`.)

```js
var sums = Hunch.net.sums('oh great, another meeting')   // twelve whole numbers, measured off the font
Hunch.net.fromFont(sums)   // seven tones the font computes; null where avar 2 is not applied
Hunch.net.tones(sums)      // the same arithmetic by script
Hunch.net.applied()        // does this browser apply avar version 2?
Hunch.net.byScript(true)   // make the script do layer two everywhere (to test the fallback)
Hunch.net.model()          // the axis names and layer two, for a page that draws the network
```

### Drawing the network on your page

`dist/hunch-netfig.js` draws the network as it reads, as the guide and the specimen do. Load it after
`hunch.js`, then build a model from `Hunch.net`:

```js
var net = Hunch.net, w = net.model();
var model = { up: w.up, down: w.down, vp: w.vp, vn: w.vn, sums: net.sums,
              tones: function (s) { return net.fromFont(s) || net.tones(s); },
              where: function () { return net.applied() ? 'font' : 'script'; } };
var figure = HunchNetFigure(host, model);      // figure.show(text) -> { tones, sums, links }
var lines = HunchNetFigure.timeline(host2);    // lines.push(tones): each tone as a line graph, key by key
var card = HunchNetFigure.panel(model);        // or a small card in the corner: card.show(text)
var side = HunchNetFigure.panel(model, { dock: true, button: myButton });   // or a panel along the right edge
```

The figure shows what made the line read as it does: the path from the words, through the twelve hidden
sums, to the strongest tone, each ribbon as wide as its share ([how to read it](network.md#watching-it)).
Its type is 13 px or more at any width, and `rows` sets the height of a row in pixels. The timeline draws
each tone as a line over the last 40 readings, and names the ones the line has.

With `{ fall: true, height: 360 }` the figure is as wide as its host and hangs down from the line: words
at the top, then the sums, then the tones and readings, each with a graph of its last keys. Give
it `at(i)`, which returns the middle of word `i` and half its width in pixels from the left of the host,
and the ribbons start under the words of your own page; leave it out and the figure names the words itself.
`margin` sets the figure in from the left; with 120 px or more it says there what each row is.

To let people play with the figure, give it one or more of these; without them its words and tones only
answer to pointing:

| Option | Called when | What the site does then |
| --- | --- | --- |
| `onword(w, word)` | word `w` of the line is pressed | lifts it out: writes as many spaces in its place, which the font reads as if the word were not there |
| `ontone(j)` | tone `j` is pressed (`fall` only) | pushes the line there, with `HunchNetFigure.towards` |
| `onhold(on)` | someone begins or ceases to point at the figure (`fall` only) | holds a line that writes itself |

`HunchNetFigure.towards(model, text, j, { max: 60 }, function (r) { ... })` looks for the changes that bring
a line nearest to tone `j`. It works in short slices, so the page stays free, and calls back with
`r.steps` (each `{ text, was, now }`, three at most, none if nothing helps), `r.tried` and `r.tones`.
`figure.tell(says, undo, text)` puts a sentence under the figure, with "Put it back" beside it if you pass a
function to do that. `figure.push(sums, text)` adds a reading to the graphs; with the text given, readers can
go back to it.

A docked panel (`dock: true`) stands along the right edge of a window 1100 px wide or more. While it is
open there, `<html>` has the attribute `data-net-dock`, for your page to keep 23rem free, and the window
gets a `resize` event.

Colours come from `--nf-ink`, `--nf-dim`, `--nf-line`, `--nf-paper`, `--nf-mark` on the host, and the
tones' from `--m-joy` and so on. [Example 5](../examples/05-network.html) is a complete page.

## Switches

OpenType features:

| Feature | Default | Does |
| --- | --- | --- |
| `calt` | on | Replies: guesses, answers, sums, marks under misspellings and grammar slips. |
| `liga`, `kern` | on | Feeling: mood styles, interpolation, inflection, stretched and shouted words, `*stress*`, `(asides)`, hurry, landing letters. |
| `ss01` | off | Eager: also guess past a finished word (a longer word, the next word, the word after a space). For single lines. |
| `ss02` | off | Colour: mood words take a tint, the proofreading wave turns red. |
| `ss03` | off | Curly quotes and long dashes. |
| `ss04` | off | Set your own text in the hairline reply voice (use with `calt` and `liga` off). |
| `ss05` | off | Proofreading probe: every marked word carries its fix, wherever it stands. For scripts, not for reading. |
| `ss08` | off | Motion probe: every glyph that moves with the clock, whatever the tone, is 100 units wider. A script uses it to leave still lines out of the clock. For measuring, not for reading. |
| `ss09` | off | Which clocks: a glyph that moves is 10 units wider for the slow clock `TIMC`, 640 for `TIMS`, 30,720 for the fast clock `JITR`. The extra width of a line is three counts in one number. For measuring. |
| `ss10` | off | How fast: a glyph whose furthest point goes more than 120 units in a turn of the clock is 10 units wider, more than 240 units, 640 wider. For measuring. |
| `ss07` | off | Word order for the network: adds the learned corrections to the widths on the `NSUM` axis. For measuring, not for reading. |
| `ss06` | off | The network reads the tone: mood words, words that hurry and typed faces stop setting the look by list. `hunch.js` turns it on. |
| `ss11`-`ss15` | off | Put a whole run in joy, calm, anger, sadness or fear at two thirds strength. |
| `ss16`-`ss20` | off | The same five moods at one third strength. |
| `dlig` | off | Wide symbols for `->` `<-` `<->` `=>` `!=` `==` `===` `<=` `>=`. |

Variation axes:

| Axis | Range | Does |
| --- | --- | --- |
| `TIMC` | 0 to 1 | Slow clock, cosine half: `(1 - cos wt) / 2`. |
| `TIMS` | -1 to 1 | Slow clock, sine half: `sin wt`. |
| `JITR` | -1 to 1 | Fast clock for shaking and trembling. |
| `KICK` | 0 to 1 | Set to 1 on a key press and let it fall: replies slide in, the newest letter drops. |
| `slnt` | -14 to 0 | Lean of the whole face. |
| `CLOK`, `HRTN`, `HRON`, `MNTN`, `MNON`, `WDAY`, `MNTH`, `DAYT`, `DAYO`, `YRTN`, `YRON` | | Tell the font the time and date: on/off, four digits, weekday, month, two digits of the day, two of the year. |
| `PROB` | 0 to 64 | Read the font back: positions 1 to 44 spell the reply, 51 to 58 report feeling, 60 names a told reply. |
| `INKS` | 0 to 1 | The hairline reply thickens to the weight of typed text. Run it up as a reply is taken. |
| `NSUM` | 0 to 16 | Read a hidden sum: at position k (1 to 12) the line is wider by the sum of its weights for hidden unit k. |
| `NH01`-`NH12` | per unit | The hidden axes. Write the measured sums here, unchanged. Each runs between the two sums that saturate its unit. |
| `NNON` | 0 to 1 | Set to 1 with the hidden axes: the network is on. |
| `NJOY`, `NCLM`, `NANG`, `NSAD`, `NFEA`, `NURG`, `NSAR` | 0 to 1 | The seven tones. Computed by the font from the hidden axes; a script may also set them directly. |
| `AVOU` | 0 to 1 | Set by the `avar` table when `NNON` is 1. Private-use U+E000 is 1,000 units wide when it is set; U+E001 to U+E007 are as wide as 1,000 times each tone. |

A tone below one eighth leaves the letters alone; from there it rises to its full effect at 1.

A page animates the first three with CSS and drives the next two from typing.
The CSS is in the "Moving" section of the demo page. All axes except `slnt` are hidden from font menus.
