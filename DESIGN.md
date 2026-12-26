---
name: Hunch
description: A typeface that reads what you type. The line you write stands in a field as wide as the window, and the field is flooded by the tone the font reads in it.
colors:
  paper: "#170d1e"
  wash: "#24162e"
  ink: "#f4eafa"
  dim: "#b39cc2"
  line: "#3c2a4a"
  mark: "#d9a0ff"
  mark-ink: "#170d1e"
  m-joy: "#f0b040"
  m-calm: "#4fd0a8"
  m-anger: "#ff7a80"
  m-sad: "#7fa6ff"
  m-fear: "#b894ff"
  m-urgent: "#ff8a4c"
  m-sarcasm: "#f06595"
typography:
  display:
    fontFamily: "Hunch, ui-monospace, SF Mono, Menlo, Consolas, monospace"
    fontSize: "clamp(2.35rem, min(4.6vw, 7.8vh), 5.75rem)"
    fontWeight: 400
    lineHeight: 0.98
    letterSpacing: "-0.03em"
  heading:
    fontFamily: "Hunch, ui-monospace, SF Mono, Menlo, Consolas, monospace"
    fontSize: "clamp(2rem, 4.2vw, 3.9rem)"
    fontWeight: 400
    lineHeight: 1.04
    letterSpacing: "-0.02em"
  reading:
    fontFamily: "Hunch, ui-monospace, SF Mono, Menlo, Consolas, monospace"
    fontSize: "clamp(1.35rem, 2.2vw, 2rem)"
    fontWeight: 400
    lineHeight: 1.2
  lede:
    fontFamily: "Hunch, ui-monospace, SF Mono, Menlo, Consolas, monospace"
    fontSize: "clamp(1.05rem, 1.35vw, 1.25rem)"
    fontWeight: 400
    lineHeight: 1.5
  body:
    fontFamily: "Hunch, ui-monospace, SF Mono, Menlo, Consolas, monospace"
    fontSize: "1rem"
    fontWeight: 400
    lineHeight: 1.6
    fontFeature: "\"calt\" 0, \"liga\" 0, \"kern\" 0"
  small:
    fontFamily: "Hunch, ui-monospace, SF Mono, Menlo, Consolas, monospace"
    fontSize: "0.8125rem"
    fontWeight: 400
    lineHeight: 1.2
rounded:
  rest: "2px"
  joy: "1.3em"
  calm: "0.6em"
  anger: "0px"
  sad: "0.25em"
  fear: "0.12em"
  chip: "3px"
  swatch: "50%"
spacing:
  edge: "clamp(1rem, 4vw, 4.5rem)"
  hang: "8.5rem"
  part-gap: "clamp(4.5rem, 10vw, 9.5rem)"
  within: "1.5rem"
  dock: "23rem"
components:
  button:
    textColor: "{colors.ink}"
    typography: "{typography.small}"
    rounded: "{rounded.rest}"
    padding: "0.55rem 1.1rem"
    height: "2.5rem"
  button-go:
    backgroundColor: "{colors.mark}"
    textColor: "{colors.mark-ink}"
    typography: "{typography.small}"
    rounded: "{rounded.rest}"
    padding: "0.55rem 1.1rem"
    height: "2.5rem"
  button-quiet:
    textColor: "{colors.dim}"
    typography: "{typography.small}"
    padding: "0.6rem 0.9rem"
  chip:
    textColor: "{colors.ink}"
    typography: "{typography.small}"
    rounded: "{rounded.chip}"
    padding: "0.4rem 0"
    height: "30px"
  field:
    backgroundColor: "{colors.wash}"
    textColor: "{colors.ink}"
  field-joy:
    backgroundColor: "{colors.m-joy}"
    textColor: "{colors.mark-ink}"
  colour-swatch:
    rounded: "{rounded.swatch}"
    size: "2rem"
  look-panel:
    backgroundColor: "{colors.wash}"
    textColor: "{colors.ink}"
    width: "23rem"
    padding: "1.15rem 1.2rem 1.2rem"
  code-block:
    backgroundColor: "{colors.wash}"
    textColor: "{colors.ink}"
    typography: "{typography.small}"
    padding: "1rem 1.15rem"
---

# Design System: Hunch

## Overview

**Creative North Star: "Flood coat"**

A flood coat is a full bed of one ink, printed to the edges of the sheet. That is what the site does with what the font reads. A line stands in a field as wide as the window. When the network in the font reads a tone in the line, the field is flooded whole with that tone's ink, and everything on it turns over to the one dark ink that reads on all seven. Nothing about the tone is a tint, a dot or a badge.

The network is drawn hanging from the words themselves. It answers one question: what made the line read as it does? Under each word stands a mark as wide as the word and as thick as the word counts. From there broad ribbons run through the twelve hidden sums to the strongest tone, each as wide as its share, and that tone is set in reverse. What pulls away from it is dashed, what feeds another tone is thin, and the rest is left out (a line of twelve words has about 250 wires). A reader sees the reading happen under the line, and needs no second picture of the line to follow it.

Around the fields the page is quiet: plum paper, one face, one weight, large headings that hang in a margin at the left, hairline rules, one accent. Every page of the site stands in the same shell (`src/shell.css`, `src/shell.js`, `tools/shell.py`): the same seven pages in the head, one panel called "Look" with the colours and the motion, one strip of chapters on the long pages, one foot.

The page is not flooded with matter. What a first-time reader needs stands on the page; the rest is one press away, and nothing the page can do was taken out. Three devices do it: a row of names that shows one proof at a time, a disclosure (`details`), and the panels that open from an edge.

**Key Characteristics:**
- Full-bleed fields, one line each, flooded by the tone of that line.
- The network hung from the words, on the field, in the field's own ink.
- Hunch everywhere, at weight 400 for display, with alternates, ligatures and kerning off in running text.
- A hanging margin: headings at its left edge, matter at its right.
- Plum paper by default, with 11 named colour variations (7 light, 4 dark) chosen by the reader.
- Flat surfaces, hairline rules, square fields. The one shadow is under the "Look" panel, which stands over the page.

**What it replaced (21 December 2026).** The site before this was a centred sheet, 70rem wide, drawn as a print bed ("Overprint"): registration crosses at the corners, the tone as seven thin passes behind the line, and the network as a small drawing in a column beside it. The passes are still there, one press away under "Pull it apart".

## Colors

A dark plum paper with pale ink and one violet accent, and seven tone inks. A tone is never a hint of colour at the edge of something: where a line has one, the whole field the line stands in is that ink.

The table lives in `tools/colours.py` and is emitted into every page as custom properties. The frontmatter records the default variation, "plum" (`DEFAULT`). The build checks every text pair in every variation and every tone for contrast (4.5 to 1 for text, 3 to 1 for rules) and stops if one fails.

### Primary
- **Mark** (`mark`, `#d9a0ff` on plum, `#3442e8` on white): the accent at rest. Exposed to components as `--accent` (rules, fills, focus outline, caret) and `--accent-text` (links, emphasised words). When the page follows a tone, `--accent` is mixed in OKLab towards the tone by 40 to 100 percent of the tone's strength, and `--accent-text` is that accent mixed 35 percent towards the ink so it stays readable.
- **Mark Ink** (`mark-ink`): text on an accent fill, such as the "Type into it" button, and all text on a flooded field. The build checks it on every tone in every variation.

### Tone inks
- **Joy** (`m-joy`), **Calm** (`m-calm`), **Anger** (`m-anger`), **Sadness** (`m-sad`), **Fear** (`m-fear`): the five mood colours. Each variation may override them; dark variations use a brighter set (for example joy `#f0b040`, sad `#7fa6ff`).
- **Urgency** (`m-urgent`, `#c2410c`) and **Sarcasm** (`m-sarcasm`, `#c2255c`): the two further tones, in the colour table like the five (dark: `#ff8a4c`, `#f06595`). The page can follow them as it follows the five, and the build checks their contrast in every variation.
- Tone inks flood fields, and colour passes, ink swatches, the network panel's bars and timeline, the paper wash and the glow behind the page. They are not used for the head, the strip, panels or controls that stand on paper.

### Neutral
- **Paper** (`paper`): the page.
- **Wash** (`wash`): a field with no tone in its line, the network panel, the panel under "Look" and code blocks; one step off the paper.
- **Ink** (`ink`): text, pressed-state borders.
- **Dim** (`dim`): captions, labels, navigation, secondary text.
- **Line** (`line`): every border and rule, 1px.

### Variations
White, mist, cream, mint, rose, sky, stone (light); night, black, plum, forest (dark). Plum is the default, whatever scheme the system asks for; a reader's pick is stored in the browser and applied on every page of the site. White is used where a host page asks for light (`data-theme="light"`) and on every printed sheet. The examples in the repository, which people copy from, keep white with night for a dark scheme. The colour swatches, in the panel under "Look" in every page's head, show each variation's own paper, a stroke of its ink and a dot of its accent.

### Named Rules
**The Variation Rule.** Every colour on a page comes from the current variation's custom properties. A new colour is added to `tools/colours.py` and passes its contrast check before it is used.

**The Ink Only Where Read Rule.** Tone colours mark tones. They appear where a tone is being shown, and nowhere else. A line with no tone stands in a plain field.

**The Field's Own Ink Rule.** Whatever stands on a field takes `--fg`, never `--ink`, `--dim` or `--accent`: text, rules, buttons, the network's ribbons, the focus ring. On a flooded field there are two colours, the tone and `--mark-ink`, and nothing is dimmed, because a dimmed ink on a bright ground does not reach 4.5 to 1.

**The Blend Follows The Paper Rule.** Inks use `--blend`: `multiply` on light paper, `screen` on dark paper. The page sets this from the paper's lightness (`data-ink`), not from the system scheme.

## Typography

**Display Font:** Hunch (with ui-monospace, SF Mono, Menlo, Consolas, monospace)
**Body Font:** Hunch
**Label/Mono Font:** Hunch
**Alias:** Hunch Page (the same Hunch-Regular file under a second family name). The examples set their own page text in it, so it never shares a family with the "Hunch" that an example loads for itself or hands to hunch.js.

**Character:** One monospaced face does every job, at one weight for display (400). Hierarchy comes from size, from place (the margin or the matter) and from colour (ink against dim). Hunch Bold (700) exists and is loaded by the guide and Hunch Notes, for a writer's bold and for short run-in emphasis.

### Hierarchy
Five sizes are tokens in `src/shell.css` (`--s-1` to `--s3`); a line on a field is sized by its field.
- **Display** (400, `clamp(2.35rem, min(6.4vw, 11vh), 7rem)`, 0.98, -0.03em, 13ch): the one `h1` of a page. The home page's is a little smaller (`4.6vw`, `7.8vh`, 5.75rem), so that the stage under it shows in the first screen of a laptop. The specimen's `h1` is the name of the font, across the whole window.
- **Heading** (`--s3`: `clamp(2rem, 4.2vw, 3.9rem)`, 1.04, -0.02em): a part of a page. On a wide window it stands beside one short paragraph that says what it means (`.head`).
- **Reading** (`--s2`: `clamp(1.35rem, 2.2vw, 2rem)`, 1.2): what a line reads as, in words, under the figure.
- **Lede** (`--s1`: `clamp(1.05rem, 1.35vw, 1.25rem)`, 1.5, 52ch): the paragraph under a title, and names in a row.
- **Body** (`--s0`: 1rem, 1.6, at most 66ch).
- **Small** (`--s-1`: 0.8125rem): navigation, buttons, captions, tables, the foot. Nothing is set smaller.
- **A line on a field:** the size that puts the line and what the font adds to it in one row. A letter is 0.6 of the size wide, so the size is counted from the number of letters (`--cap`) and the width of the field (`100cqi`), never measured.

### Named Rules
**The One Face Rule.** Every page that shows the system is set in Hunch. In display roles the weight is 400, and emphasis is a colour change (`--accent-text`). Bold is Hunch Bold, never a synthesised weight or another face.

**The Silent Font Rule.** Running text turns off `calt`, `liga` and `kern`. The font only speaks (finishes, answers, moves) on elements the script attaches to, such as the pad and `[data-hunch]` samples.

**The Register Rule.** Tones never change a glyph's advance (600 units). So a pass drawn at any tone's full strength stays letter for letter in register with the line, and the mark the network hangs from a word is exactly as wide as the word.

**The Whole Line Rule.** A line on a field and the reply to it are never cut. Where a small window cannot hold both in one row, the reply is said in words under the line.

**The Heavier On Bright Rule.** Dark letters on a bright ground look thinner than light ones on a dark ground. Small type on a flooded field is drawn 0.3px heavier.

## Layout

The page runs to the edges of the window. `--edge` (`clamp(1rem, 4vw, 4.5rem)`, and never less than the safe-area inset) is the distance from the window's edge to the matter; `--gap` (`clamp(4.5rem, 10vw, 9.5rem)`) stands between two parts of a page. There is no centred sheet and no greatest width; lines of running text are held to 66 letters instead.

From 1100px up there is a hanging margin (`--hang`, 8.5rem): headings start at its left, matter at its right, and what belongs beside a line (its tone and strength, the number of a chapter, "pass" in the network check) stands in it. Below 1100px it is nothing, and what stood in it goes above the matter.

- **A part** (`.part`): `--gap` above, a heading, matter in the hang, 1.5rem between things. `.bleed` takes a thing to both edges of the window.
- **A field** (`.field`) is always full bleed, with square corners. Its matter keeps the margin and the hang.
- **Two columns** (`.halves`) in matter set in from the hang: the second stands under the second column of the head above it.
- **The room for the network.** From 1100px up the network's panel stands along the right edge and the page is narrower by `--dock` (23rem), so nothing is covered. When it opens or shuts the page is told as if the window had changed (`resize`), and what is measured is measured again.
- **The strip of chapters** is a container: it holds all the chapters where it is 1160px wide or more, and the one in sight with a button at each side where it is not. The panel beside the page narrows it as a small window does.

Breakpoints in use: 1100px (the hang, and the network at the side), 980px (a heading beside its paragraph), 860px (the pages wait behind one button), 640px (the hanging figure shows the seven tones, and the two readings are said under it), 600px (the network comes from the foot of the window), 480px (the first way in takes a row).

### Named Rules
**The Nothing Moves Aside Rule.** A tone changes colour, opacity, radius or transform only. No layout dimension changes when a field floods, so no content shifts. A proof shown alone takes the same height as every other. The network panel, which a reader opens, is the one thing that takes room.

**The One Line, One Field Rule.** A field holds one line and takes that line's tone. Two lines in two tones are two fields, one under the other. A page has one line that is being written, and the page itself takes the tone of that one.

## Elevation & Depth

The system is flat. A field is told from the paper by its colour, not by a border or a shadow. Depth comes from ink over ink: the passes under "Pull it apart", which multiply on light paper and screen on dark paper, and the wash and glow of the current tone behind the page (`.aura`, at most 8 percent wash and 10 percent glow).

### Shadow Vocabulary
- **Over the page** (`box-shadow: 0 1.5rem 3rem -1.25rem rgb(0 0 0 / 0.45)`): the panel under "Look" only, the one thing that covers matter.
- **Pressed ring** (`box-shadow: 0 0 0 2px var(--wash), 0 0 0 4px var(--ink)`): the selected colour swatch. It is a ring, not a lift.

### Named Rules
**The Overprint Rule.** Layering is shown by ink over ink, never by drop shadows. A new layered element blends with `--blend` or sits flat.

## Shapes

Fields, the strip, tables and the docked panel are square. The corner radius of small things is a live token, `--round`: 2px at rest, and when the page follows a tone it becomes 1.3em (joy), 0.6em (calm), 0px (anger), 0.25em (sadness), 0.12em (fear), 1px (urgency) or 0.4em (sarcasm). Buttons, ink swatches, code blocks and the "Look" panel take it (code blocks capped at 0.6em, the panel at 0.9rem) and go to the new value over 0.9s on the drop's curve: a little too far, and back, once (see Motion). Colour swatches are circles.

## Motion

The page moves as water does: a colour arrives, spreads and settles, and nothing switches. There is one authored moment, the flood, and three curves that everything else shares. What the page does behind the writing is in `src/follow.css` and `src/follow.js`; what a field does is in `src/shell.css` and `src/shell.js`. Both are the same on every page.

- **The flood (signature).** A tone lands where the line in a field ends and covers the field from there, in 1.5s. It is a disc of the tone, drawn once and only made larger; when it has covered the field it becomes the plain background (`data-ground`) and the disc is taken away. The ink on the field turns over a moment later, as the edge of the flood passes under the letters. When the tone goes, the field dries: the colour thins away in 0.7s. Typing drops no frame while a field floods, and a check in the browser holds that.
- **Type that fits.** The line in a field is set in the largest of a few sizes that holds it, with what the font adds to it, in one row (`HunchShell.fitter`). While a line grows its type only gets smaller, in one step, and the step is shown as a zoom of what is drawn: a transform, so the line is laid out once.
- **Panels** come from the edge they belong to: the network from the right of a wide window or the foot of a phone, the pages of the site down from the head. Transform, opacity and `clip-path` only, 0.45s to 0.6s on `--flow`, and out in 0.2s to 0.5s.

- **The drop.** Behind the fields the paper takes the tone too, thinly. A new tone does not come over the whole paper at once. It lands where the writing is (the caret; before anyone writes, the end of the line that types itself; failing both, the top of the window) and spreads from there until it covers the window, in 1.8s. The wash of that tone is drawn once as a small soft-edged disc and only made larger, so nothing is painted while it spreads; when it has covered the window it is the plain sheet again.
- **The wait.** While a drop spreads, each part of the page in the window (`header`, `footer`, and the children and grandchildren of `main`) waits for the drop's edge before it takes the tone: `--wd`, a transition delay worked out from the curve the drop grows on. A page's colours and corners name it as their delay. The waits are taken off when the drop has passed, so hover and focus never wait.
- **Three curves.** `--flow` (`cubic-bezier(0.16, 1, 0.3, 1)`) is a colour or a level arriving: off at once, a long way to rest; 1.1s for a colour (`--ink-t`), 0.5s for a meter. `--settle` is a spring that just fails to swing, written as points for `linear()`: the drop spreads on it, and the wash and the glow come and go on it over 1.6s. `--drop` is a spring that goes about 5% too far and comes back once: corners only, over 0.9s (`--shape-t`), never a colour.
- **No `ease` for what follows typing.** It starts slowly, and a tone that changes again while it is still arriving starts slowly again at every key.
- **One tone leaves as the next arrives,** on one curve and in one time, so the two together never tint the paper further than one at its fullest. The contrast table (`tools/colours.py`) therefore holds in the middle of a change too.
- **Inks mix in OKLab.** `--w-joy` and the six others are the tone inks said in OKLab; a colour that glides between two tones is mixed there, evenly, and not through the darker, greyer middle that two `#rrggbb` colours give.
- **From one tone straight to another, by way of the hues between.** A straight line in OKLab between two tones on opposite sides of the hue circle (sadness and joy, calm and anger) still passes close to grey: the accent kept 7% to 20% of its colour at the middle, for about a fifth of a second. So a thing that shows the accent is pulled, while it changes, towards a waypoint: the two tones mixed in OKLCH, the shorter way round the hues. The pull is nothing at either end and 70% half way (`PULL` in `tools/colours.py`; the square of a sine of the count of turns), and the accent keeps about half its colour or more all the way. Three registered properties carry it: `--of` (the colour the thing takes, 1.1s on `--flow`), `--by` (the waypoint, in 0.55 of that time, so a turn cut short by another does not jump) and `--turn` (the count of turns, which `src/follow.js` keeps). Only a change from one tone straight to another is a turn; to a tone from none, and back, the line is already through the page's own accent. The contrast table checks the colours on the way as well: every pair of tones, a quarter, a half and three quarters of the way, on the paper of both.
- **Where a browser cannot do that** (no `CSS.registerProperty`, no `color-mix` in OKLCH or no `sin()`), the root has no `turns` class and the colour takes the straight line, as before 5.68.
- **The glow is a cloud:** three soft lobes that thin out with no edge, drawn once. It comes up when the drop has nearly covered the window (never while it spreads, so that a field that floods has the frame to itself), at 0.84 of its size, and opens out, breathes at the pace of the line's hurry, and turns once in three or four of those (about a minute at rest), so the breathing never comes round to the same place. Only the layer moves; nothing is painted.
- **The tone is steadied before it is shown.** A tone the page has is kept until another leads by more than 0.06, and until it has fallen to 0.26 (it comes in at 0.3); a step of strength holds a little past the middle between two. Nothing on a page names a tone below 0.3 either, neither a sentence nor the drawing of the network: a plain line always has a little of something.
- **Page to page** is a cross-document view transition: the old page thins away as the new one comes up, 0.45s, and the name in the head stays where it is. Where a browser has none, the page changes as it always did.
- **A part that opens** (`details`) lets its text come up over 0.6s and go in 0.18s. Its height is not animated.
- **Stopped, or less motion asked for:** no drop, no waits, no page transition; colours change at once and the glow stands still.

## Components

### The head
- The name at 1.5rem, then the site's seven pages in small dim type, the page you are on in `ink` over an accent rule, then "Look". The same on every page, from anywhere (`tools/shell.py`, `head`). Hunch Notes adds its own actions; the examples say where you are ("Examples / 2 of 6").
- Up to 860px the pages wait behind "Pages" and come down from the head as a sheet, at 1.5rem, one to a row.
- **Look** opens one panel: the eleven colour swatches, a switch for "the page follows the writing" that names the tone it has, and a switch for motion. Escape, a press elsewhere or the button itself shuts it, and the focus goes back to the button.

### The strip of chapters
- On the guide and the specimen, sticky at the head of the window: numbered names, the one in sight in `ink` over an accent rule, and "Network" at its right, which opens the panel. Where the names do not all fit it shows "7 of 10 Tone" with a button to the chapter before and the one after.

### The field (signature)
- `.field`, in `--wash` with `--fg: var(--ink)` when the line has no tone. `HunchShell.flood(field, tone)` floods it: `data-field` turns the ink to `--mark-ink`, `data-ground` makes the tone the background when the flood has covered it.
- In the hang beside the line: the tone's name and its strength out of 100.
- Buttons on a field are drawn in its own ink, and the first is filled with it. Links and chips are underlined in it.

### The stage (home)
- **It fits the window.** On a laptop the claim, the line, its network and what it reads as stand in the first screen, and the stage takes at most four fifths of the height (88% on a phone). Its sizes follow the window's height: `--row` for the line (`9.5vh`), `--fall` for the network (`33vh`, never under 232px). A line in one row never changes the stage's height. The lines to try are one row; on a phone that row slides sideways.
- One field in the first screen. From top to bottom: a small heading and one line on what to do; the line, which types itself until someone writes; the network hung from it; what it reads as in words, with "Take the reply" at the head of the field; lines to try; "Pull it apart"; and the floor, which is the font file drawn to scale.
- **Pull it apart** (closed): the seven inks as toggles with their strengths, "Pull a print", "Misregister" and "Draw this tone". Misregister slides seven translucent passes of the line out of register, each drawn by the font at that tone's full strength.
- **The font file, to scale:** one row of patches from edge to edge, each as wide as its share of the bytes of `Hunch-Regular.ttf` (measured from the file when the pages are built) and drawn as the page draws that part: solid for the letters, hairlines for what it says, the seven inks for the tones, the accent for the network. When the line above is whole, the parts that did something to it are at full strength and the others at 0.26; what is lit is read off the line, never listed by hand. The key under it is links to the parts of the page.

### The network, hung from the line (signature)
- `HunchNetFigure(host, net, { fall: true, at, height, margin })`. Three rows, and in the hanging margin what each of them is: the marks of the words, the twelve sums, the seven tones and two readings.
- **The path is the picture.** A sum's ribbon to the strongest tone is as wide as its share in that tone, and is made of the ribbons of the words that filled the sum. Where ribbons cross, the upper one has a rim of the ground. All of them together are 42px wide at full strength (28px where the figure is low, 26px on a phone) and never under 1.5px each. Three more kinds of wire may stand beside them, all thin: dashed for what pulls away from the tone, half ink for what feeds another tone at 20 or more, faint for a word's strongest wire that is not on the path.
- **A sum is a disc or a ring.** A disc is above nothing and fills by its area; a ring is below it and gets thicker. A sum on the path is in full ink, any other in half.
- **An arrow between two marks** says that the second word is weighed by the first. Only the three strongest cases are drawn.
- **A tone** is its graph of the last 40 keys with the present strength as a bar at its end, its figure at 22px, its name at 14px. The strongest is set in reverse, and so is a reading at 50 or more.
- **One sentence under the figure** says how to read it and names the tone, in one row on a laptop: "Follow the wide lines from the words to sarcasm; dashed ones pull away. Press a word's mark or a tone to try it."
- A line longer than twelve words shows the twelve that count most, in their order.
- Where the line stands in more than one row the figure writes the words over their marks. Names never touch: where there is no room for all, those that count most are written. Every mark stays.
- No lettering in it is under 13px. On a phone the names of the tones take turns in two rows, and the two readings are said under the figure in words.
- **It can be played.** Pointing at a word leaves only that word's ribbons and says what the line would read as without it; a press lifts the word out. Pointing at a tone and pressing it pushes the line there. Along the graphs of the tones the figure goes back key by key. What a press did is said in the sentence under the figure, with "Put it back" beside it, so nothing new appears on the page for it. The marks, the tones and the graphs are real controls: two toolbars and a slider, by arrow keys as well.
- **A lifted word** hangs over its own hole: two thirds of the field's ink, 0.66em up, a dashed rule where it stood. The hole keeps the word's width, so no other word moves. A press on the hanging word puts it back.
- `HunchShell.places` says where each word stands. It is counted, not measured. Where the line runs on under its edge the figure names the words itself.

### The map of the words (`words.html`)
- Every word the network weighs is a dot on plain paper, no box around it: towards the tones it carries, and the further out the stronger (`tools/wordmap.py`). The seven tones stand round the edge in the shapes the font gives them, in the order that puts those that go together side by side. A dot is in the ink of its strongest tone; under 10 it is `dim`.
- **Names only where there is room for one:** the strongest first, 13px and up, with a rim of the ground. A name gives way to the walk and to whatever is pointed at.
- **The line is a walk.** It starts in the middle and has a leg to each word, in the ink of the tone that leads there; words that hardly move it are said together. Its end is a filled disc. No arrowheads, no numbers on the map: the sentence in the field says them.
- Pointing at the map names the words that stand there, the nearest one large with its tone; a press adds that one to the line. A press on a tone leaves only its words lit.
- The title and how to read it stand in the corners the disc leaves free from 1280px up, over it below that, and on a phone the explanation comes after the map.
- The strongest words of each tone stand under the map as text, for whoever cannot see it.

### The network panel
- `HunchNetFigure.panel(net, { dock: true, button })`: the same path drawn upright, for the line being written or the line of the chapter in sight. The answer in words stands first, then the drawing that shows why, then a timeline of the tones. The path takes the colour of the tone it leads to; each tone has a bar in its own. Beside a page the figure takes the height the window has. At the right edge from 1100px up, a sheet at the foot up to 600px, a card between. It opens again only where the reader left it open; in Hunch Notes it opens by itself once.

### Buttons
- **Default:** no fill, 1px `line` border, `ink` text, small type, at least 2.5rem high, live corner. Hover sets the border to `ink`.
- **Go:** the one first action in a group: `--accent` fill, `mark-ink` text. Its fill turns with the accent over 1.1s, on the flowing curve. On a field it is filled with `--fg`.
- **Quiet:** no fill, no border, `dim` text; on hover the text goes to ink and a `line` border appears.
- **Focus:** a 2px `--accent` outline, offset 3px, on every link, button and pad; `--fg` on a field.
- **Toggles:** state is `aria-pressed`. In the "Look" panel a toggle is a row with its name at the left and a track with a knob at the right.
- **Feedback:** a button that completes an action says so in its own label for a moment ("Copied") and then reverts.

### Chips
- Lines to try, as words underlined in `dim`, small type, at least 30px high and 24px wide. Hover thickens the underline. A chip replaces the line under the caret.

### Names in a row (picks)
- Text buttons, the chosen one in `ink` over a 1.5px accent rule. They are tabs (`role="tablist"`, arrow keys, Home and End). The name pressed shows its proof and the others are hidden. Without the script every proof stands in the list.

### Disclosures
- `details`: a cross that turns, then the summary in small dim type (ink when open or hovered). The matter comes up through the paper under it.

### Proofs
- Under its row of names a proof is one or two fields, each with a live line as large as the window lets it be, flooded by its own tone. A reading the font makes and draws no letter by (worry, contrast) is a small outlined tag after the line. Then a sentence and "Try this", whose accessible name includes the line it tries.

### Separations
- "Draw a tone": seven full-bleed bands, each in one ink, with one word drawn at that axis's full strength and the pen that draws it named at the right (round and bubbly; a broad nib; black and spiked; a dragging hairline; a thin shaky pen; a hard condensed italic; a pointed pen with ball ends).

### Tables and lists
- Small tabular figures, 1px rules between rows, dim header row, the project's own column in `--accent-text`. "By the numbers" is the README's own table, read from `README.md` when the pages are built (`tools/specimen.py`), so the two cannot disagree. "What it gets wrong" states each failure with the line that fails.

### Code
- `wash` fill, no border, live corner capped at 0.6em, small type.

### The foot
- A rule, then what the page is and its links in two columns, then the slug: version, glyphs, axes, words with learned weights, file size, requests to a model, separated by a middle dot.

## The other pages

- **The guide** is ten chapters. Each has its number and heading, one paragraph, a full-bleed field with a line to write in, lines to try, and how it is done behind a disclosure. The tone chapter hangs the network from its line. Each field takes the tone of its own line; the page takes the tone of the line being written.
- **Hunch Notes** is an app: the paper is the whole window, the network stands at the right, and down the left edge runs the note as a bar of colour: a patch to a line, in the line's tone, the line you are on marked. Each line with a tone has its name and a dot of its ink in the margin. The foot holds the status line, a small meter of the seven tones and the actions.
- **The specimen** opens with the name across the whole window, typed as "hun" and finished by the font. Then its parts, eleven chapters of them, under the strip. Its reader is a field with the network hung from it. Every demonstration stays in sight; the account of how each works waits behind a disclosure.
- **The network check** opens with its question at Display size. The verdict is one great word, then a list of findings with `pass`, `note` or `fail` in the hanging margin (the word carries it, not the colour). The first lines each stand at 1.6rem with their tones under them; every number is behind a disclosure.
- **The drawing page** (`draw.html`) is the brief for drawing a tone (`design/BRIEF.md`) in the shell.
- **The examples** share `examples/examples.css`, which stands alone so that people can copy it: the same head, title and sizes, no dependence on the shell. They keep white paper, with night for a dark scheme.

## Do's and Don'ts

### Do:
- **Do** put a line whose tone matters in a field of its own, full bleed, and let `HunchShell.flood` colour it.
- **Do** take every colour from the current variation's custom properties and add new colours to `tools/colours.py`, where the contrast check covers them.
- **Do** use `--fg` for everything that stands on a field.
- **Do** set every new surface in Hunch, with `calt`, `liga` and `kern` off in running text; use 400 for display roles and Hunch Bold only for bold text.
- **Do** change only colour, opacity, radius or transform when a tone changes or a control toggles a state, so nothing on the page moves aside.
- **Do** honour `prefers-reduced-motion` by removing transitions, and give anything that moves for more than a few seconds a way to stop (the motion switch under "Look" stops the self-typing line, the follow animation and every moving letter).
- **Do** keep touch targets at least 24px.
- **Do** announce changing readings through one debounced polite live region (`role="status"`, 800ms after the writer pauses), not on every key.
- **Do** let long names break under a reader's wider text spacing (`overflow-wrap: anywhere`) rather than be cut.
- **Do** keep colour-carrying swatches and patches visible in forced-colors mode (`forced-color-adjust: none`) and mark the selected state with a system `Highlight` outline. The flood is not drawn there, nor on paper.
- **Do** lay heavy work on after the key's own frame is painted (requestAnimationFrame, then a zero timeout), so a typed letter shows first.
- **Do** put what every page has in the shell, once. The words set in the accent get their colour there, since a later rule in a page's own sheet would stop them turning by the hues between.

### Don't:
- **Don't** show a tone as a dot, a badge, a border or a tint where a field can take it. (Hunch Notes, where many lines share one paper, is the exception: its dot in the margin.)
- **Don't** introduce a second typeface on Hunch surfaces, or use weight for hierarchy in display roles.
- **Don't** put a small label above a heading. What belongs to a heading hangs beside it or is said in the paragraph.
- **Don't** add a tone axis or a drawing that changes a glyph's 600-unit advance; it breaks the register between the line, its passes and the network.
- **Don't** show depth with drop shadows; layering in this world is ink over ink.
- **Don't** use tone inks for what stands on paper and is not a tone, such as the head, the strip or a button.
- **Don't** animate layout properties for a state change; animate transforms and opacity.
- **Don't** give `ease` to a colour or a level that follows typing, and don't let a colour overshoot: `--flow` for those, `--drop` for corners only.
- **Don't** let a new tone come in faster than the old one leaves: the paper would be tinted further than the contrast table has checked.
- **Don't** give a thing that shows the accent a transition on `color` or `background` itself where the root has `turns`: a property with a transition of its own does not follow a custom property that is gliding, and the colour would go straight through grey again. Glide its three followers (`--of`, `--by`, `--turn`), as `src/shell.css` does.
