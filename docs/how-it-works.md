# How it works

A font cannot run code. While text is laid out it can only do three kinds of thing: swap glyphs
for other glyphs by rule (`GSUB`), move them (`GPOS`), and change their outlines and widths along
variation axes (`gvar`, `HVAR`, `avar`). Hunch does everything with those three, and enumerates
ahead of time everything it could ever need to say.

```mermaid
flowchart LR
    T["typed text"] --> G["GSUB rules<br/>(words, contexts, answers,<br/>misspellings)"]
    G --> R["hairline reply glyphs<br/>(zero width)"]
    G --> M["mood and inflection glyphs"]
    T --> W["HVAR widths on NSUM<br/>(network layer one)"]
    W -->|"hunch.js measures 12 sums,<br/>writes them to NH01-NH12"| A["avar v2<br/>(network layer two)"]
    A --> TA["seven tone axes"]
    TA --> O["gvar: every outline<br/>takes the tone"]
    R -->|"PROB axis: hunch.js<br/>reads it back"| P["Tab, proofreading,<br/>screen readers, page colour"]
```

## Replies: guesses, answers, fixes

Everything the font says is a substitution rule. The last glyph of what was typed is swapped for a
*state glyph* that stands for it and carries a reply; a later pass draws the reply after it in the
hairline voice and swaps the state back. Reply glyphs have no width, so a reply never pushes text
around, and every word stays a cluster of its own, so a line can break at any space.

- **Word guesses** come from a small back-off n-gram model (`src/model.py`) compiled into contexts:
  the letters typed so far, after one, two or three words. About 51,000 contexts, built from hand
  lists in `data/` and from runs of words counted in 65,000 training sentences (`data/runs.txt`).
  Since 5.56 the model also knows where sentences end: a guess stops there, or closes the sentence
  with its mark.
- **Answers** (`src/answers.py`): about 2,400 questions, capitals, facts, and sums worked out at
  build time (`12 + 9 =`, `84/7=`).
- **Fixes**: about 800 misspellings, and grammar slips that depend on the next word (`could of`,
  `its a`, `a apple`). A wavy line marks the word; the reply is the fix.
- **By default** the font only finishes a word that is not yet a word. Guessing past a finished
  word (the next word, after a space) is the eager feature `ss01`, because where text wraps the
  font is handed one row at a time and would take the end of every row for the end of the text.

[What the font knows](knowledge.md) lists it all, with how well the guesses do.

## Reading the font back

A page cannot ask a font which glyphs it chose. Hunch has a hidden axis for that, `PROB`: at
position k, the k-th character of the reply (and nothing else) grows wider by an amount that names
the character. `dist/hunch.js` sets a line off screen at each position, measures, and so reads the
reply as text. That is how Tab takes a reply, how a screen reader hears it, how a whole text is
proofread, and how the page learns the mood. [Using Hunch](usage.md#reading-the-font-back) has the
details and the API.

## The tone network

A neural network with one hidden layer of twelve units reads the tone of a line: joy, calm, anger,
sadness, fear, urgency and sarcasm.

| Layer | Stored in | Computed by |
| --- | --- | --- |
| Layer one: a weight per word for each hidden unit | `HVAR`, on the `NSUM` axis | the text engine: at position k of `NSUM` a line is wider by the sum of its words' weights for unit k |
| Word order: corrections by what stands before a word | `GPOS` (feature `ss07`) | the text engine |
| The wire | `dist/hunch.js` | a script measures the twelve sums and writes them onto `NH01` to `NH12` (a font cannot pass its own widths to its own axes) |
| Layer two: thresholds and weights to seven tones | `avar` version 2 | the text engine |
| The look | `gvar` | every outline moves with each tone, to a typeface of that tone's own at full strength |
| Two readings: worry and contrast | `avar` version 2 | the text engine; no outline moves by them, a page reads them off the font |

The network was taught by a larger model in two roles, one that wrote the lines and one that read them
blind, and distilled from six networks of its own size. On everyday sentences it has never seen it reads
the mood as it was meant 89% of the time, and it reads swearing (see [The lessons](network.md#the-lessons)). A word
the font does not know adds nothing, rather than reading as a short word it starts with ("Nazareth"
is not "na", "Madison" is not "mad").
`tools/prove.py` checks that the font's arithmetic equals plain arithmetic on every held-out
sentence. [The network](network.md) tells the whole story, failures included.

## Mood, inflection and motion

Mood words, typed faces, `!`, `?`, `...`, capitals and `*stress*` select redrawn letters
(`liga`, `kern`). With the network on (`ss06`), the network's tones set the look instead of the word
lists. Motion comes from clock axes (`TIMC`, `TIMS`, `JITR`) and a key-press axis (`KICK`) that CSS
or `hunch.js` animates; the font decides how each letter responds to them. A type designer can
replace the code-made shape of any letter in any tone with a drawing ([`design/BRIEF.md`](../design/BRIEF.md)).

## Seven typefaces in one

Each letter is a set of centre-line strokes. Since 5.58 every tone draws those strokes again with a
pen and proportions of its own (`src/pens.py`), so a tone at full strength is a different typeface,
not the text face leaning or thickening:

| Tone | Pen | Proportions |
| --- | --- | --- |
| joy | round and heavy, round ends | taller x-height, round curves, fuller dots, letters that bounce |
| calm | a broad nib at 30°, thick and thin by direction, tapering ends | wider, a little lower |
| anger | a square black pen, spiked ends | narrower, squarer curves, leaning forward |
| sadness | a hairline that tapers | a small x-height, a sag |
| fear | a thin pen that tapers | narrow, leaning back, points that tremble |
| urgency | a condensed pen | a hard italic |
| sarcasm | thick stems and diagonals, hairline bars, ball ends | raised, wider dots |

A variable font can only blend drawings that have the same points in the same order. So the strokes
are not merged into one outline: each stroke is its own contour, expanded by a rule that gives the
same number of points whatever the pen, and the overlaps are flagged as variable fonts do. The curves
of all eight drawings are turned into TrueType curves together, which keeps them point for point.
Tones still add, so a line that is half joy and half anger is drawn halfway between the two pens.

The text face itself (the default pen) has a little contrast; a stroke that leaves a stem alongside it
(the arch of an n, the bowl of a b) is drawn thinner there, so joins stay light; and the ends of curves
are cut at an angle. Since 5.59 every other glyph at text weight (é, symbols, the word-list moods) is
drawn by the same pen, so they all match.

Round and spiked ends are drawn inside the skeleton's ends, so a stem stops on the baseline in every
face, and letters cut flat at the baseline or x-height (v, w, x, y, z) are cut where that face puts
those lines.

What stays the same: every face shares the skeletons, so a letter keeps its structure (the `a` has
two storeys in every tone), and every letter is still 600 units wide.

## What the script adds

`dist/hunch.js` supplies what a font cannot have: a clock, the time of day, the rhythm of typing,
the wire for the network, and reading the font back. Without it the font still guesses, answers,
fixes and shows moods by word list wherever OpenType features are on; it does not move, and the
network does not read.

## Where things live

| Piece | Source |
| --- | --- |
| Letter skeletons and outlines | `src/glyphs.py`, `src/glyphs_ext.py`, `src/draw.py`, `src/outlines.py` |
| The seven tone faces | `src/pens.py` |
| Word-guessing model | `src/model.py`, `data/words_*.txt`, `data/next*.txt`, `data/phrases*.txt`, `data/runs.txt` |
| Answers and sums | `src/answers.py`, `data/capitals.txt`, `data/facts.txt` |
| Misspellings, moods | `data/typos.txt`, `data/moods.txt` |
| The network's font side | `src/net.py`, `data/net/weights.json` |
| Everything compiled into the font | `src/build.py` |
| The page-side driver | `dist/hunch.js` |

The full map is in [Project layout](project-layout.md). To see each piece at work, type into
[the guide](https://hunch-ebon.vercel.app/guide.html) or take [the tour](tour.md).
