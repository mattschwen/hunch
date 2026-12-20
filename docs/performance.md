# Speed and memory

Everything here follows from how a browser treats a variable font. Measured in Chromium:

- Every distinct set of axis values is a separate instance of the font, and each has to be made,
  whatever the text. The time shows up as layout (or as style, where a page sizes things in `ch`).
- A list of settings that names more axes is another instance, even with the extra axes at rest.
- An instance nothing on the page uses is dropped at the next garbage collection, and made again
  when it is next asked for.
- The font itself takes about 20 MB. Every further instance in use (another set of values, or
  another size) takes 2.25 MB (2.65 up to font 5.51), and gives it back when it is collected.

So a text whose every line has its own tone, moving on a smooth clock, asks for a new font for
every line on every frame. A note of 28 lines ran at 8 frames a second, and a key could freeze it
for five seconds. `hunch.js` now draws the same from few fonts, made once. Nothing was cut to get
there: every line still has its tone, its motion, its replies and the time.

## What an instance costs, and why

Until 5.51 an instance of this font took Chromium 2.7 ms to make. Taking tables out of copies of
the font one at a time showed where it went: without GSUB, 0.2 ms; with every lookup of GSUB still
there but no feature calling one, 0.5 ms; and no other table mattered. It was not the shaping
(HarfBuzz alone makes a new face and shapes with it in 0.5 ms; CoreText makes a new instance and
measures with it in 0.5 ms), and it was there for an element with no text at all, as soon as it
asked the font for a measure.

The font had no hinting program. A TrueType font with none at all (no `fpgm`, no `prep`,
`maxSizeOfInstructions` 0) is taken by FreeType, and by Skrifa after it, for one to be
auto-hinted; and the auto-hinter, to learn which glyphs belong to which script, walks every
substitution that any feature of GSUB can make. In a font with a language model in GSUB that is
2 ms, paid again for each instance. Since 5.51 the font carries the usual seven-byte program of
an unhinted font (`prep`: dropout control on, nothing else), counts as hinted by hand, and an
instance takes **0.6 ms**.

That alone would have spoilt the motion, and looking into it showed the motion was spoilt
already. Chromium fits the outlines of a web font to the pixel grid unless told not to. Auto-hinted
(as it was), a calm line at 20 px stood still for most of a clock turn and jumped two thirds of a
pixel at once. Hinted by a program that hints nothing (as it would be now), 25 steps of the clock
drew 2 different pictures. With `text-rendering: geometricPrecision` (or
`-webkit-font-smoothing: antialiased`, which the three pages here already had) the outlines are
drawn where they are: the same line moves 0.46 px over the 25 steps, 0.08 px at most in one, and
the old font and the new draw the same picture at every one of them. `hunch.js` now sets
that on everything it drives. **Text set in Hunch without `hunch.js` needs it too, if its axes
move**: `text-rendering: geometricPrecision` on the element.

`tools/instance_cost.swift` times the steps in CoreText; `build/bench/instances.html` and
`build/bench/scripts/flags.mjs` time a new instance of any copy of the font in a Chrome of their
own; the copies are made in `build/bench/variants/`.

## Fewer fonts

- **A quiet line carries no axis values.** Below one eighth a tone moves no outline, so such a line
  shares the plain font with every other quiet line.
- **The time only where it shows.** The eleven axes for the time and the date reach only a line
  whose text shows them (the font says which, through the same measuring that reads a reply back).
  Otherwise each new minute would be a new font for every line.
- **The network's numbers only near the screen.** A line takes them on screen and within three
  quarters of a screen of it (class `hunch-near`), one line to a frame. No advance depends on them,
  so nothing moves when a line takes them. On paper every line has them.
- **One font from near to on screen.** A line's settings name the three clocks from the start, at
  rest, so a line entering the screen does not ask for a second font that draws the same.
- **A line arrives in its tone.** When a line's tone changes its letters glide to the new shape over
  a third of a second, and every frame of that glide is a font. A text that has just arrived has a
  screenful of lines to read, and gliding each of them from nothing cost a second of stalled
  frames. So the first reading of a line sets its shape at once, and only its ink glides in; every
  later reading glides as before (class `hunch-read`).
- **The page's colours stop at the kept fonts.** A page that lets a colour glide (a property
  registered with `@property`, inherited, with a transition, set on the body or the root) has the
  style of everything below it worked out again on every frame of the glide. The hidden copies
  that keep the fonts were up to 96 of the elements below, each with forty numbers for its font,
  and they show nothing. So the script reads the page's `@property` rules and sets every
  inherited one back to its initial value on the box the copies sit in (`keepShut`): the notes
  page, whose tone colour glides with the mood, does 33 ms of style work a second while two
  moods turn, where it did 42. A property registered from script (`CSS.registerProperty`) is not
  found this way, nor one in a style sheet from another origin.

## Motion in steps

- **The clocks move in steps**, exact (`(1 - cos) / 2` and `sin`) and in step with the fast clock,
  so the same sets of values come round again. Four grains run at once: 48, 24, 12 and 6 steps to
  a turn.
- **The script gives each line its step.** The clocks were CSS animations, held between steps. But
  a browser works out the style of an animated element again on every frame, whether its values
  have changed or not: 22 lines stepping four times a second were restyled 120 times a second
  each, and that was seven tenths of all the work a page of resting text did. Now one function a
  frame asks each moving line which step it is at, by the page's own time, and gives it its three
  numbers only when that has changed. A note of 28 lines at rest went from 18% of a processor
  core to 5%.
- **Only what moves follows a clock.** The font says whether anything in a line moves (feature
  `ss08`), on which of the three clocks (`ss09`) and how fast (`ss10`); the tones say the rest. A
  line gets only the clocks its motion needs, and none if the motion would be under a third of a
  pixel. No glyph uses all three clocks, and the 2,778 that ride a wave use two: so a line with a
  hairline reply showing, which is most lines while they are written, takes 24 fonts a turn, not 48.
- **Steps sized by the motion.** A line follows the coarsest grain that moves no letter of it more
  than a quarter of a pixel at once. A calm or sad line needs 7 fonts a turn. The grain of 6 is
  used only when a turn of everything on screen at 12 steps would take half as many fonts again as
  are kept: twenty different lines moving at once then step four times a second.
- **Only what is on screen, and has stayed there.** A clock starts when its line has been on screen
  a quarter of a second and the text has not been scrolled in that time. Text on the move makes no
  fonts for motion nobody could see.
- **The fonts of one turn are kept in use**, by hidden copies of the line with the clock held at
  each step: at most 96 fonts (48 where memory is short, 24 on a phone), the line being written
  first. Lines set in the same font share them, and what does not fit still moves. Nothing is kept
  while the page is hidden, for text off screen, or until the screen has been still for a moment.
- **Fonts first, then the clock.** The kept fonts are made before the line's clock starts, as many
  a frame as take three milliseconds (up to eight on a slower screen). Started without them, every
  line of a screenful had a font made in the frame of each step, and the page stopped at every
  step of the first turn. So the lines of a text that has just arrived begin to move one after
  another, within a second or so, and no frame waits. The same when a page is shown again, when
  motion is switched back on, and for lines that scroll into sight.
- **Clocks in lanes.** Every line reads the same time, so all are in step whenever they began; and
  each is put in a lane, the lanes 17 ms apart. A step of a line is its text shaped again in
  another font, a millisecond or two: a screenful stepping in one frame is a frame of 40 ms four
  times a second, and typing showed it. So while keys come (and for a second and a half after)
  there are four lanes, and a quarter of the lines step in each of four frames. At rest there
  are only as many lanes as it takes to have twelve lines in each, because every frame in which
  something steps is laid out and painted whatever steps in it: six lines in one lane rest on a
  sixth less than in four. A line changes lanes at a step of its own, so the first key after a
  pause is not a step for half the lines at once. The lines are at most 51 ms out of step with
  each other, in a turn of 1,400.
- **Typing rhythm in steps** that move a letter a quarter of a pixel at most: 16 steps of the kick
  and whole degrees of lean at 20 px, finer for larger type. A typed sentence takes its line
  through 17 values of the kick and 13 of the lean, where it took 67 and 49. The lean is never put
  on a whole text.

## Less measuring

- **Measurements are kept.** The sums and tones of a line are measured once, and again only when
  its text changes.
- **A reply is read back eight letters at a time**, and the reading stops at the first empty block:
  a line with a short reply, or none, takes 9 measurements where reading all 45 positions took 46.
- **A long text is read a slice at a time**, from one queue: the line being written, then what is
  on screen, then the rest.
- **A line off screen is read by the script's own arithmetic**, which agrees with the font to
  0.0005 (`tools/prove.py`). Reading it off the font would take a font made for that line alone.
- **A measuring bench that is not asked lets its fonts go** after eight seconds: the positions past
  the eighth letter of a reply, and the word lists' reading while the network reads the tone. What
  every key asks keeps its fonts, so typing never waits for one.

## Where it stands

`hunch.js` with the 5.51 font on a bare page, 20 px type, Chromium on a 120 Hz screen, 1200 by 900.
One pass on 29 November, each figure taken from the sixth second after the text was set. The text
is eight sentences of different tones, repeated. The scripts that measured it are
`build/bench/scripts/now-short.js` and `now-long.js`. In brackets, where the day began: the 5.5
font, and clocks that were CSS animations. The shares of a core at rest are from a later pass
(`lanes-ab-final.js`, `lanes-ab-300.js`: two runs each, 42 and 50 ms of work a second for 8
lines, 50 and 48 for 28, 52 and 55 for 300), after the lanes became as many as needed.

| | 8 lines | 28 lines | 300 lines |
| --- | --- | --- | --- |
| Until every line is read | 0.2 s (0.2) | 0.3 s (0.4) | 1.0 s (1.6) |
| Frames over 34 ms while it is read | none (none) | none (1) | none (5) |
| At rest: frames a second | 120 (120) | 120 (120) | 120 (120) |
| At rest: share of a processor core | 5% (6 to 7%) | 5% (18%) | 5% (21%) |
| At rest: longest frame | 10 ms (10) | 10 ms (10) | 10 ms (18) |
| Typing, eleven keys a second: frames a second | 120 (120) | 120 (111) | 120 (108) |
| Typing: longest frame | 10 ms (10) | 10 ms (17) | 10 ms (27) |
| Typing: share of a core | 21% (50%) | 20% (52%) | 26% (58%) |
| Scrolling through it without a stop | | | 120 frames a second, none over 17 ms (114, one of 51 ms) |
| Scrolling in jumps, half a second apart | | | 119, none over 18 ms (93, eight over 34 ms) |
| Fonts kept for motion | 80 | 96 | 96 |

In the note of 300 lines, 31 are on screen, 23 of them move, and the lines hold 50 different sets
of axis values between them, where every line with a tone used to have its own (290).

What is not as good as it could be, and why:

- **Typing still takes a fifth to a quarter of a core**, and that is about its floor as the font
  is made. While a letter lands or a tone glides, the line being written is in a new font on
  every frame: with both switched off typing costs half as much, with either one off nearly the
  same, because the other still asks for a font a frame. The script's own measuring is 4 ms a key.
  Fewer fonts would mean coarser steps than a quarter of a pixel.
- **An instance in use still takes 2.25 MB** in Chromium on a Mac, most of it a copy of the model
  (see [Memory](#memory), below). It took 2.65 MB up to font 5.51, and a note of 28 lines, 22 of them
  moving, then held 750 MB; the pages have not been weighed again with 5.52.
- **Drawing outlines un-hinted costs a clock step half as much again** as drawing them auto-hinted
  did (measured as a square, twice, before the clocks moved to the script: either the font's
  program or the rendering rule brought it alone). With so few steps left to pay for, it no
  longer shows: eight lines rest on 5% of a core, where auto-hinted they rested on 6.

## Where it started

The two older scripts, measured the same day on the same text (`then-old.js`, `then-54.js`):

| | Before 5.4 | 5.4 | Now |
| --- | --- | --- | --- |
| 8 lines, at rest | 25 frames a second, a whole core | 115, 16% of a core, longest frame 43 ms | 120, 6%, longest 10 ms |
| Typing in 8 lines | 24 frames a second, longest frame 50 ms | 107, longest 18 ms | 120, longest 10 ms |
| 28 lines, at rest | 7 frames a second, a whole core | 21, 86% of a core | 120, 5% |
| Typing in 28 lines | not measured that day | 16 frames a second, longest frame 109 ms | 120, longest 10 ms |
| Until 28 lines are read | 0.1 s, in one go | 0.6 s | 0.3 s |

And from when each was current, on texts of their own:

| | Before 5.4 | 5.4 | Now |
| --- | --- | --- | --- |
| Typing in 28 lines: longest freeze | 5.2 s | 0.11 s | 10 ms |
| 300 lines, at rest | 2 frames a second | 10 | 120 |
| Typing in 300 lines | the tab crashed | 10 frames a second, longest frame 117 ms | 120, longest 10 ms |
| Until 300 lines are read | not measured | 9.1 s (halfway through 5.5) | 1.0 s |
| Scrolling through 300 lines without a stop | not measured | 8 frames a second (halfway through 5.5) | 120 |
| Reading a reply back, no reply there | 16 ms | 6 ms | not measured again |
| Measuring a line a second time | 1.7 ms | nothing | not measured again |

The first figures published for 5.4 were taken in the first seconds after a page loaded, and did
not last: a browser drops a font nothing uses, so one moving line cost a third of a core for good
until the fonts of a turn were kept. That is why 5.4 does so badly here on 28 lines, 22 of which
move. The rounds in between are in `CHANGELOG.md`, each with its own figures.

## The specimen page

`src/specimen.html` has its own script, older than `hunch.js`, and was given the same treatment:
stepped clocks (48, 24, 12 and 6 steps to a turn), clocks only on what moves, the time only where
it shows, the fonts of one turn kept and made before anything follows its clocks, coarser steps
for everything while more moves than there are fonts kept, a line set in its tone at once on its
first reading, the typing rhythm in steps and the reply read in blocks. Lines that have just
arrived are read a few a frame. Its script steps each moving line and sample, as `hunch.js` does
(`clockStep`), and in lanes by the same rule: four while keys come, and at rest only as many as
there are lines to fill them, twelve to a lane.
It differs in three ways. A line whose clocks change goes on following the old ones until the
fonts of the new ones are made, where `hunch.js` follows the new ones at once. It marks the
elements that show the time
(class `told`), where `hunch.js` tells the whole page (`--hunch-ck` and the rest, on the root) and
marks the lines that show neither time nor date (`hunch-plain`); on every key the line being typed
is asked again before the next frame, so a reply about the time never appears without it. And its
kept copies sit in a hidden box on the sheet (`pad keep`), where those of `hunch.js` sit in one
hidden box at the end of the body, with class `hunch-keep`.

| Specimen page, Chromium, measured for 10 s and more | Before | After |
| --- | --- | --- |
| 8 lines in the pad, at rest | 23 frames a second, a whole core | 118, a seventh of a core |
| Typing in those 8 lines | 21 frames a second, longest frame 58 ms | 100, longest 33 ms |
| 32 lines, at rest | 7 frames a second | 110, a quarter of a core |
| Typing in those 32 lines | 7 frames a second, longest frame 267 ms | 96, longest 35 ms |
| The samples section, at rest | not measured | 120, a twelfth of a core |
| 12 lines pasted into the pad, the 5 s after | 86 frames a second, 17 frames over 34 ms (1.0 s in all) | 110, one frame of 50 ms |
| Typing in those 12 lines, the network card open | 82 frames a second, longest frame 41 ms | 86, longest 33 ms |

With the 5.51 font the same page, the same day:

| Specimen page, 12 lines in the pad | 5.5 font | 5.51 font |
| --- | --- | --- |
| At rest | 117 frames a second, a quarter of a core | 120, 6% of a core |
| Typing in them, the network card open | 86 frames a second on five sixths of a core, longest frame 33 ms | 120 on 29%, longest 17 ms |
| Loading the page, the first 6 s | a fifth of a core, 2 frames over 34 ms (225 and 46 ms) | a twelfth, 1 frame (102 ms) |

Those 5.51 figures are lower than the page deserves. From the small hours of 29 November until
the next morning a stray line in its style sheet (a `}` too many) made the browser drop the rule
that gives the page its width, its edges and the spacing of its sections, and the page was
measured, and published, without them: a plainer page is a cheaper one. With the rule back, and
the same font, the page stepped by CSS animations and the page stepped by its script compare so:

| Specimen page, its frame as designed | CSS animations | Stepped by the script |
| --- | --- | --- |
| 12 lines in the pad, 10 moving, at rest | 120 frames a second, 10% of a core | 120, 9% |
| Typing in them | 120, 36% | 120, 33% |
| 30 lines, 23 moving, at rest | 119, 30% of a core, longest frame 17 ms | 120, 7.5%, longest 10 ms |
| Typing in those | 117, 49%, longest frame 18 ms | 120, 33%, longest 10 ms |

Few lines cost a little less than they did: the specimen's animations sat on the pad, one
element, and were never the cost they were in `hunch.js`. Many lines cost a quarter: thirty lines
at their own grains need more fonts than are kept, three in four were made anew at every step,
and now all step coarser until a turn of them fits (`cap`, as in `hunch.js`; thirty lines step
six times a turn).
`tools/specimen.py` now counts the braces of every style sheet it writes, and the browser check
looks for the frame.

The specimen sizes its lines in `ch`, which asks every new font for a measure at once: that is
why it paid the most for the auto-hinter, and gained the most when it went. The drawing of the
network (`src/netfig.js`) used to add to the typing: it wrote every attribute of its 150 lines,
dots and bars on every frame, changed or not, and the browser restyled each. It now writes only
what has changed.

## Memory

Almost all the memory a page with Hunch holds is fonts in use. In Chromium on a Mac one more
instance in use takes **2.25 MB** with font 5.52 (a fresh browser: 107 MB with one element set in
Hunch, 555 to 560 MB with 200 more instances). Most of that is a copy of GSUB, which is the
language model. Chromium's own source says why: on Apple systems it copies each layout table for
each instance, where elsewhere it reads the font's own memory. (How much an instance takes on
Windows, Linux or Android has not been measured.)

Up to 5.51 an instance took 2.65 MB (109 MB, then 640 to 645), 2.0 of it GSUB: with GSUB taken out
it took 0.7. In 5.52 GSUB is 1.64 MB where it was 2.07, because a reply's state now stands in for
one glyph and is shared by every context that leads to it (see "every word its own cluster" in
the [changelog](../CHANGELOG.md)). The figures for whole pages below were measured with 5.51 and not again.

That by itself is bounded: 96 fonts kept for motion are 260 MB (5.51; about 215 with 5.52). What was not bounded is what
nothing uses any more. A font is freed when the browser next collects garbage, and Chromium does
not count those copies against its collector: it sees a few small objects, and is in no hurry.
The website's first line types itself, in large type, and so in many fine steps: 2,270 different
fonts in 70 seconds. Left alone, the page stood at **1.9 GB** twenty seconds after loading, before
anything was collected, and at 740 to 970 MB after that.

So the script tells the collector, in the one way a page can. When fonts have been used and let
go (a letter landing, a tone gliding, a step in a font that is not kept, kept fonts dropped) it
makes a 96 MB buffer and drops it at once. The buffer is never written to, so it takes no memory
(157 MB before, 157 MB after) and under a millisecond, and no frame is late for it;
but the browser counts its size, and collects. It does this only in Chromium on a Mac, where it
was measured, only after 48 fonts have gone, and at most every two seconds. `Hunch.nudge = false`
turns it off.

| Chromium on a Mac, a fresh browser each | Before | After |
| --- | --- | --- |
| The website left alone, its first 20 s | up to 1.9 GB | 275 to 670 MB |
| The website left alone, after that | 740 to 970 MB | 290 to 530 MB |
| The check page, after its 300 lines | 985 MB | 385 MB |
| The specimen page, 20 s after loading | 690 MB | 583 MB |
| The notes page, 20 s after loading (96 fonts kept) | 473 MB | 469 MB |

Keeping fewer fonts would save almost nothing: with 28 lines the page holds 750 MB with 96 kept,
and 660 to 730 MB with 24, since a turn of that note takes 132 fonts either way. So the 96 stay
(`KEEP` in `hunch.js`: 24 on a phone, 48 where memory is short).

What made it smaller before this: the bench that reads a reply back reads eight positions at a
time and stops at the first empty block, so a line with a short reply takes 9 measurements where
it took 46; a position past the eighth lets its font go after eight seconds unused; and the
typing rhythm goes in steps.

## Installed, in apps on a Mac (30 November, 5.531)

Installed in a user's Fonts folder and set in TextEdit, Pages, Keynote and Notes, with no script, Hunch draws
its replies (answers, sums, the fix of a misspelling, the end of a word being typed, live as one
types), and its word-list moods (`happy` heavier, `so alone` drooping, `asap` and `deadline`
leaning). Not there: the network's tones (they need a page's script to measure the font), colour
(the colour feature `ss02` is off unless a page turns it on), and taking a reply with Tab (an app
types a tab). Limits that a browser page does not have: a reply has no width, so a page or a
text box makes no room for it, and a long one is cut at the right margin (Pages) or at the edge of
its box (Keynote); a question that wraps onto a second line loses its answer (the website's script
draws that answer itself); and in Notes, text pasted or imported in Hunch keeps it, but a new
paragraph typed after it takes the note's own font until Hunch is chosen (Format, Font). Up to
5.53 an app showed replies on the last line of a document only: a paragraph is shaped with its
line break at its end, and the font had no glyph for the break.

## Not tested

Safari 27.3, Firefox 161 and Safari on an iPhone (the Simulator, iOS 27) were checked from 29
November with `tools/probe.mjs`: all of it works there, with the limits under Limits. An instance
of the font held about 0.05 MB in Safari and 0.08 in Firefox, against 2.25 in Chromium (weighed
as the whole of their page processes, before and after 200 more: rough). Not yet: Chromium on Windows and on Linux:
whether an instance cost as much there, and how the 5.51 font is drawn there, with and without
`text-rendering: geometricPrecision`, has not been looked at; nor has the font installed in a
Windows program, which will now run its seven-byte program (it only turns dropout control on). A
line whose text runs past the edge of a box that clips it counts as on screen while it is level
with what shows of its element (it used to stop moving once the box scrolled sideways); that was
checked in Chromium on a Mac only, like the rest.
