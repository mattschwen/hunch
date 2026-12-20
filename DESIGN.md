---
name: Hunch
description: A typeface that reads what you type, shown as a print bed where each tone it reads is a translucent ink pass of the line.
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
  press:
    fontFamily: "Hunch, ui-monospace, SF Mono, Menlo, Consolas, monospace"
    fontSize: "max(0.95rem, min(clamp(1.35rem, 3.2vw, 2.9rem), 4.9cqi))"
    fontWeight: 400
    lineHeight: 1.55
    fontFeature: "\"calt\" 0, \"liga\" 0, \"kern\" 0"
  separation:
    fontFamily: "Hunch, ui-monospace, SF Mono, Menlo, Consolas, monospace"
    fontSize: "clamp(1.6rem, 4.6vw, 3.6rem)"
    fontWeight: 400
    lineHeight: 1.2
  headline:
    fontFamily: "Hunch, ui-monospace, SF Mono, Menlo, Consolas, monospace"
    fontSize: "clamp(1.35rem, 2.6vw, 2rem)"
    fontWeight: 400
    lineHeight: 1.2
    letterSpacing: "-0.01em"
  lede:
    fontFamily: "Hunch, ui-monospace, SF Mono, Menlo, Consolas, monospace"
    fontSize: "clamp(1.3rem, 2.8vw, 2rem)"
    fontWeight: 400
    lineHeight: 1.35
  title:
    fontFamily: "Hunch, ui-monospace, SF Mono, Menlo, Consolas, monospace"
    fontSize: "clamp(1.05rem, 1.6vw, 1.2rem)"
    fontWeight: 400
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
  label:
    fontFamily: "Hunch, ui-monospace, SF Mono, Menlo, Consolas, monospace"
    fontSize: "0.8125rem"
    fontWeight: 400
    letterSpacing: "0.06em"
rounded:
  rest: "2px"
  joy: "1.3em"
  calm: "0.6em"
  anger: "0px"
  sad: "0.25em"
  fear: "0.12em"
  chip: "4px"
  swatch: "50%"
spacing:
  gutter: "16px"
  sheet-gap: "clamp(1.25rem, 2.6vw, 2.25rem)"
  section-gap: "clamp(3rem, 7vw, 5.5rem)"
  section-inner: "1.25rem"
  bed-pad: "clamp(1.4rem, 3vw, 2.6rem)"
components:
  button:
    backgroundColor: "{colors.wash}"
    textColor: "{colors.ink}"
    typography: "{typography.small}"
    rounded: "{rounded.rest}"
    padding: "0.7rem 1.1rem"
  button-go:
    backgroundColor: "{colors.mark}"
    textColor: "{colors.mark-ink}"
    typography: "{typography.small}"
    rounded: "{rounded.rest}"
    padding: "0.7rem 1.1rem"
  button-quiet:
    textColor: "{colors.dim}"
    typography: "{typography.small}"
    padding: "0.6rem 0.9rem"
  chip:
    textColor: "{colors.ink}"
    typography: "{typography.small}"
    rounded: "{rounded.chip}"
    padding: "0.35rem 0.4rem"
    height: "28px"
  ink-swatch:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.ink}"
    typography: "{typography.small}"
    rounded: "{rounded.rest}"
    padding: "0.35rem 0.35rem 0.4rem"
  colour-swatch:
    rounded: "{rounded.swatch}"
    size: "1.75rem"
  bed:
    backgroundColor: "{colors.paper}"
    padding: "clamp(1.4rem, 3vw, 2.6rem) clamp(1.2rem, 3vw, 2.6rem) clamp(1rem, 2.4vw, 1.8rem)"
  code-block:
    backgroundColor: "{colors.wash}"
    textColor: "{colors.ink}"
    typography: "{typography.small}"
    padding: "1rem 1.1rem"
---

# Design System: Hunch

## Overview

**Creative North Star: "Overprint"**

The site is a left-aligned type specimen on dark plum paper, set entirely in Hunch, a monospaced face with 600-unit advances. The Overprint world extends that incumbent system without replacing it: the home page is a print bed held at its corners by registration crosses. The line a reader types is the key plate. Each of the seven tones the font's network reads is a translucent ink pass of the same line, drawn by the font at that tone's full variation-axis strength and laid on at the strength the tone was read. Passes multiply where they meet on light paper and screen on dark paper.

Two things are loud. The first is the claim on the title sheet, the largest type on the page, which says what Hunch is to someone who has never seen it. The second is the line on the press, the largest type on the bed. Everything around them is quiet: hairline rules, dim small text, one accent, flat surfaces. The page also follows the writing, in all seven tones. The paper is washed with the tone of the line, the accent turns towards it, and corners soften or sharpen with it. When typing pauses, the page's large lines (headings, ledes, the reading, the proof-sheet names; class `net-letters`) are redrawn by the font's own network with the line's twelve hidden sums, so they take the line's whole mix of tones. Nothing changes size while this happens, so nothing on the page moves aside.

Density is low at first sight and deep on request (5.64). What a first-time reader needs stands on the page; the rest is one press away or at the foot, and nothing the page can do was taken out. Three devices do it: a row of names that shows one proof at a time; a disclosure (`details.apart`) for what belongs to a thing but is not the thing; and the foot, which holds the page's own controls. A wide sheet (70rem) opens with a title sheet, then carries the bed and an instrument column beside it, then full-width sections that each begin with a small registration cross, as if the next sheet were on the press. The page follows the README's order, so a reader who knows one knows the other: what it is; type, and it has a hunch; it answers in hairline; it feels the line; draw a tone; the model is in the font; by the numbers; what it gets wrong; put it on a page.

**Key Characteristics:**
- Plum paper by default (dark, since 5.71), with 11 named colour variations (7 light, 4 dark) chosen by the reader.
- Hunch everywhere, at weight 400 on the home page, with contextual alternates, ligatures and kerning turned off in running text.
- One accent (`mark`, a light violet on plum), which turns towards the tone of the line being written.
- Seven tone inks, used as translucent passes with `multiply` (light) or `screen` (dark) blending.
- Print-shop furniture as structure: registration crosses, a pass strip, separations, a printer's slug.
- Flat surfaces, hairline borders, almost no shadow.

## Colors

A dark plum paper with pale ink and one violet accent, and seven tone inks that only appear where a tone is being shown.

The table lives in `tools/colours.py` and is emitted into every page as custom properties. The frontmatter records the default variation, "plum" (`DEFAULT`). The build checks every text pair in every variation and every tone for contrast (4.5 to 1 for text, 3 to 1 for rules) and stops if one fails.

### Primary
- **Mark** (`mark`, `#d9a0ff` on plum, `#3442e8` on white): the accent at rest. Exposed to components as `--accent` (rules, fills, focus outline, caret) and `--accent-text` (links, emphasised words). When the page follows a tone, `--accent` is mixed in OKLab towards the tone by 40 to 100 percent of the tone's strength, and `--accent-text` is that accent mixed 35 percent towards the ink so it stays readable.
- **Mark Ink** (`mark-ink`): text on an accent fill, such as the "Pull a print" button.

### Tone inks
- **Joy** (`m-joy`), **Calm** (`m-calm`), **Anger** (`m-anger`), **Sadness** (`m-sad`), **Fear** (`m-fear`): the five mood colours. Each variation may override them; dark variations use a brighter set (for example joy `#f0b040`, sad `#7fa6ff`).
- **Urgency** (`m-urgent`, `#c2410c`) and **Sarcasm** (`m-sarcasm`, `#c2255c`): the two further tones, in the colour table like the five (dark: `#ff8a4c`, `#f06595`). The page can follow them as it follows the five, and the build checks their contrast in every variation.
- Tone inks colour passes, ink swatches, separations, the network figure's bars and timeline, the paper wash and the glow behind the page. They are not used for interface chrome.

### Neutral
- **Paper** (`paper`): the page and the bed.
- **Wash** (`wash`): button and code-block fills; one step off the paper.
- **Ink** (`ink`): text, registration crosses, pressed-state borders.
- **Dim** (`dim`): captions, labels, navigation, secondary text.
- **Line** (`line`): every border and rule, 1px.

### Variations
White, mist, cream, mint, rose, sky, stone (light); night, black, plum, forest (dark). Plum is the default, whatever scheme the system asks for; a reader's pick is stored in the browser and applied on every page of the site. White is used where a host page asks for light (`data-theme="light"`) and on every printed sheet. The examples in the repository, which people copy from, keep white with night for a dark scheme. The colour swatches in the page head show each variation's own paper, a stroke of its ink and a dot of its accent.

### Named Rules
**The Variation Rule.** Every colour on a page comes from the current variation's custom properties. A new colour is added to `tools/colours.py` and passes its contrast check before it is used.

**The Ink Only Where Read Rule.** Tone colours mark tones. They appear where a tone is being shown, at the strength it was read, and nowhere else.

**The Blend Follows The Paper Rule.** Inks use `--blend`: `multiply` on light paper, `screen` on dark paper. The page sets this from the paper's lightness (`data-ink`), not from the system scheme.

## Typography

**Display Font:** Hunch (with ui-monospace, SF Mono, Menlo, Consolas, monospace)
**Body Font:** Hunch
**Label/Mono Font:** Hunch
**Alias:** Hunch Page (the same Hunch-Regular file under a second family name). The examples set their own page text in it, so it never shares a family with the "Hunch" that an example loads for itself or hands to hunch.js.

**Character:** One monospaced face does every job. On the home page it is one weight (400), and hierarchy comes from size, colour (ink against dim) and space. Hunch Bold (700) exists and is loaded by the guide and Hunch Notes, for a writer's bold and short run-in emphasis such as "Hunch says".

### Hierarchy
- **Display** (400, `clamp(2.1rem, 6.4vw, 4.6rem)`, 1.04, -0.02em, 20ch): the claim on the title sheet, and nothing else. Two lines on a wide sheet, three on a phone. It is one of the page's large lines (`net-letters`), so until someone writes it is redrawn in the tone of the line that types itself under it.
- **Proof strip** (400, `clamp(1.05rem, 4.4cqi, 2.6rem)`, 1.4): the line that types itself on the title sheet, sized by its own row so that its longest line and reply, 37 letters, stand in one row; below 760px it may wrap and keeps two rows' height.
- **Definition** (400, `clamp(1.15rem, 2.1vw, 1.5rem)`, 1.4, 56ch): what Hunch is and does, its first sentence in `--accent-text`.
- **Press** (400, `max(0.95rem, min(clamp(1.35rem, 3.2vw, 2.9rem), 4.9cqi))`, 1.55): the pad and every pass. The largest type on the home page. The `4.9cqi` term is measured against the press's own column, so 34 letters always fit across it; the opening line and its reply are 33 letters and a reply cannot wrap. The `0.95rem` floor keeps it near 16px.
- **Separation** (400, `clamp(1.6rem, 4.6vw, 3.6rem)`, 1.2): one specimen word per tone in the separations section, one line, clipped rather than wrapped.
- **Headline** (400, `clamp(1.35rem, 2.6vw, 2rem)`, 1.2, -0.01em): section headings.
- **Lede** (400, `clamp(1.3rem, 2.8vw, 2rem)`, 1.35, 26ch): the one large statement a section may open with.
- **Title** (400, `clamp(1.05rem, 1.6vw, 1.2rem)`): the instrument heading and sub-headings. The bed's own heading is close to this (`clamp(1.2rem, 1.9vw, 1.6rem)`) and is set small on purpose, so the line on the press stays the largest type on the bed.
- **Body** (400, 1rem, 1.6, max 62ch).
- **Small** (400, 0.8125rem): buttons, navigation, captions, tables, the slug.
- **Label** (400, 0.8125rem, 0.06em, uppercase, dim): a short group name beside the controls it names, such as "Colours" beside the swatches.

### Named Rules
**The One Face Rule.** Every page that shows the system is set in Hunch. On the press and in display roles the weight is 400, and emphasis is a colour change (`--accent-text`). Bold is Hunch Bold, never a synthesised weight or another face.

**The Silent Font Rule.** Running text turns off `calt`, `liga` and `kern`. The font only speaks (finishes, answers, moves) on elements the script attaches to, such as the pad and `[data-hunch]` samples.

**The Register Rule.** Tones never change a glyph's advance (600 units), so a pass drawn at any tone's full strength stays letter for letter in register with the key plate. Pad and passes share one font size, line height, padding and wrapping rule, so a long line wraps the same way in all of them.

**The Measured Press Rule.** The press's font size is bounded by its column (`4.9cqi`), not only by the viewport. Do not raise the upper bound without checking that a 33-letter reply still fits on one line.

## Layout

The page is a single sheet, max 70rem wide and centred, with a 16px minimum side gutter that grows with the safe-area inset. The sheet is a flex column (gap `sheet-gap`); `main` inside it is a flex column with `section-gap` between sections.

The title sheet is a flex column: the claim; what the font does in plain words, a dim line under it, and three ways in; then the proof strip between two dashed rules, with the file strip inside them under its caption. It stands closer to the bed than two sections stand to each other (0.6 of the section gap), so the top of the bed shows in the first screen of a laptop.

The hero is a two-column grid (`minmax(0, 1.8fr) minmax(16rem, 1fr)`): the bed on the left, the network instrument column on the right, sticky at 1rem from the top. Below 980px it becomes one column, and the instrument is no longer sticky and no wider than 30rem, so its drawing keeps the page's scale.

Sections have a 1px top rule and top padding `clamp(1.5rem, 3vw, 2.5rem)`. From 981px up a section is a two-column grid (`15rem` and flexible, gap `clamp(2rem, 4vw, 3.5rem)`): its heading stands in the margin column and is sticky at 1.25rem from the top, and its matter fills the column beside it. This is the margin of the press at the scale of the sheet: a line's tone is named beside it, a section's heading beside its matter. Below 981px a section is a flex column with 1.25rem gaps and the heading on top. The foot of the sheet uses the same two columns.

The "What it does" proof sheet is a three-area grid per row (`8.5rem`, flexible, auto) that stacks to one column below 760px; its samples are sized by their own column (`calc((100cqi - 18.5rem) / 21.2)`, between 1.1rem and 1.5rem), so the longest sample, 35 letters, always stands whole. Separations are a three-column grid (`6.5rem`, flexible, up to `9.5rem`) whose word is sized by the row (`6.2cqi`, between 1.6rem and 3.6rem); below 560px the name and the pen share a row above the word. "Put it on a page" is two columns (the font, the pages) over the snippet at full width from 981px, and `auto-fit` columns (`minmax(17rem, 1fr)`) below.

Breakpoints in use: 980px (hero stacks), 760px (proof rows and the self-typing line stack and wrap), 560px (head becomes two sideways-scrolling rows so the press starts in the first screen; ink strip goes from 7 to 4 columns; bed padding tightens to `1.1rem 0.75rem 0.9rem`), 480px (proof samples may wrap).

### Named Rules
**The Nothing Moves Aside Rule.** State changes (following a tone, toggling an ink, misregistering) change colour, opacity, radius or transform only. No layout dimension changes, so no content shifts.

## Elevation & Depth

The system is flat. Surfaces sit on the paper and are separated by 1px `line` borders, dashed rules and space. Depth comes from overprinting instead: translucent passes stacked under the key plate and blended into each other with `multiply` or `screen`, plus a full-page wash and a soft glow of the current tone behind the sheet (`.aura`, opacity at most 8 percent wash and 10 percent glow).

### Shadow Vocabulary
- **Pressed ring** (`box-shadow: 0 0 0 2px var(--paper), 0 0 0 4px var(--ink)`): the selected colour swatch only. It is a ring, not a lift.

### Named Rules
**The Overprint Rule.** Layering is shown by ink over ink, never by drop shadows. A new layered element blends with `--blend` or sits flat.

## Shapes

Rectangles with hairline borders. The corner radius is a live token, `--round`: 2px at rest, and when the page follows a tone it becomes 1.3em (joy), 0.6em (calm), 0px (anger), 0.25em (sadness), 0.12em (fear), 1px (urgency) or 0.4em (sarcasm). Buttons, ink swatches and code blocks take it (code blocks capped at 0.6em) and go to the new value over 0.9s on the drop's curve: a little too far, and back, once (see Motion). The bed, sections, tables and the separations keep square corners. Colour swatches are circles. Registration crosses are two 1.5px ink strokes and a 1.5px ring, 22px across at the bed's corners and 11px (no ring) at each section's start.

## Motion

The page moves as water does: a colour arrives, spreads and settles, and nothing switches. There is one authored moment, the drop, and three curves that everything else shares. All of it lives in `src/follow.css` and `src/follow.js`, the same on every page that follows the writing.

- **The drop (signature).** A new tone does not come over the whole paper at once. It lands where the writing is (the caret; before anyone writes, the end of the line that types itself; failing both, the top of the window) and spreads from there until it covers the window, in 1.8s. The wash of that tone is drawn once as a small soft-edged disc and only made larger, so nothing is painted while it spreads; when it has covered the window it is the plain sheet again.
- **The wait.** While a drop spreads, each part of the page in the window (`header`, `footer`, and the children and grandchildren of `main`) waits for the drop's edge before it takes the tone: `--wd`, a transition delay worked out from the curve the drop grows on. A page's colours and corners name it as their delay. The waits are taken off when the drop has passed, so hover and focus never wait.
- **Three curves.** `--flow` (`cubic-bezier(0.16, 1, 0.3, 1)`) is a colour or a level arriving: off at once, a long way to rest; 1.1s for a colour (`--ink-t`), 0.5s for a meter. `--settle` is a spring that just fails to swing, written as points for `linear()`: the drop spreads on it, and the wash and the glow come and go on it over 1.6s. `--drop` is a spring that goes about 5% too far and comes back once: corners only, over 0.9s (`--shape-t`), never a colour.
- **No `ease` for what follows typing.** It starts slowly, and a tone that changes again while it is still arriving starts slowly again at every key.
- **One tone leaves as the next arrives,** on one curve and in one time, so the two together never tint the paper further than one at its fullest. The contrast table (`tools/colours.py`) therefore holds in the middle of a change too.
- **Inks mix in OKLab.** `--w-joy` and the six others are the tone inks said in OKLab; a colour that glides between two tones is mixed there, evenly, and not through the darker, greyer middle that two `#rrggbb` colours give.
- **From one tone straight to another, by way of the hues between.** A straight line in OKLab between two tones on opposite sides of the hue circle (sadness and joy, calm and anger) still passes close to grey: the accent kept 7% to 20% of its colour at the middle, for about a fifth of a second. So a thing that shows the accent is pulled, while it changes, towards a waypoint: the two tones mixed in OKLCH, the shorter way round the hues. The pull is nothing at either end and 70% half way (`PULL` in `tools/colours.py`; the square of a sine of the count of turns), and the accent keeps about half its colour or more all the way. Three registered properties carry it: `--of` (the colour the thing takes, 1.1s on `--flow`), `--by` (the waypoint, in 0.55 of that time, so a turn cut short by another does not jump) and `--turn` (the count of turns, which `src/follow.js` keeps). Only a change from one tone straight to another is a turn; to a tone from none, and back, the line is already through the page's own accent. The contrast table checks the colours on the way as well: every pair of tones, a quarter, a half and three quarters of the way, on the paper of both.
- **Where a browser cannot do that** (no `CSS.registerProperty`, no `color-mix` in OKLCH or no `sin()`), the root has no `turns` class and the colour takes the straight line, as before 5.68.
- **The glow is a cloud:** three soft lobes that thin out with no edge, drawn once. It comes in at 0.84 of its size and opens out, breathes at the pace of the line's hurry, and turns once in three or four of those (about a minute at rest), so the breathing never comes round to the same place. Only the layer moves; nothing is painted.
- **The tone is steadied before it is shown.** A tone the page has is kept until another leads by more than 0.06, and until it has fallen to 0.26 (it comes in at 0.3); a step of strength holds a little past the middle between two.
- **Page to page** is a cross-document view transition: the old page thins away as the new one comes up, 0.45s, and the name in the head stays where it is. Where a browser has none, the page changes as it always did.
- **A part that opens** (`details`) lets its text come up over 0.6s and go in 0.18s. Its height is not animated.
- **Stopped, or less motion asked for:** no drop, no waits, no page transition; colours change at once and the glow stands still.

## Components

### Buttons
Quiet slabs that warm to ink on hover.
- **Shape:** live corner (`rounded.rest`, then the tone's radius), 1px `line` border.
- **Default:** `wash` fill, `ink` text, small type, `0.7rem 1.1rem` padding. Links styled as buttons use the same class.
- **Go:** the one primary action in a group ("Pull a print"): `--accent` fill, `mark-ink` text, no visible border. Its fill turns with the accent over 1.1s, on the flowing curve.
- **Quiet:** no fill, no border, `dim` text, `0.6rem 0.9rem`; on hover the text goes to ink and a `line` border appears. Used for page-level toggles ("Stop motion", "Pause", the follow-the-writing toggle).
- **Hover / Focus:** hover sets the border to `ink`. Focus is a 2px `--accent` outline, offset 3px, on every link, button and the pad.
- **Toggles:** state is `aria-pressed`, and the label changes when the meaning flips ("Stop motion" and "Start motion").
- **Feedback:** a button that completes an action says so in its own label for a moment ("Copied", the pull button's result for 1.8s) and then reverts.

### Chips
- **Style:** inline text buttons with no fill or border, ink text underlined in `line`, small type, at least 28px tall, 4px corners. The row is introduced by the words "Try a line:".
- **State:** hover darkens the underline to the text colour. A chip replaces the line under the caret.

### Title sheet
- **The claim:** the page's one `h1`, at Display size.
- **The proof strip:** a line that types itself and the font's reply to it, between two dashed rules, with a dim caption of what just happened at the left and a quiet "Pause" at the right. Eight lines in turn: an answer, a fix, a sum, joy, sarcasm, word order, hurry, a finished thought. It is the README's picture of a conversation, drawn live by the font. "Stop motion" and a reader's wish for less motion hold it still on one line.
- **The definition:** straight under the claim, since a first-time reader asks what this is before anything else. One sentence that says what was made (a font with a small language model and a neural network built into its font tables; "small" stays, since it is no large language model), one that lists what it does, at Definition size and at most 56ch wide; then a dim paragraph on how little of the file is letters, and on using it. Table by table is under "The model is in the font".
- **The file strip:** under the proof strip's caption and inside its dashed rules, the font file drawn to scale, like the colour bar at the edge of a press sheet: one row of patches 0.8rem high and 2px apart, each as wide as its share of the bytes of `Hunch-Regular.ttf` (measured from the file when the pages are built). A patch is drawn the way the page already draws that part: solid `ink` for the letters, 1px hairlines of `ink` for what it says, the seven tone inks in stripes for the tones, `--accent` for the network, `dim` for the sliver that is left. When the line above is whole, the parts that did something to it are at full strength and the others at 0.26; what is lit is read off the line (a reply, a tone of 0.3 or more), never listed by hand. Under the patches a key of four small links, each a swatch, a name and a share, in `dim` and in `ink` when its part is lit (the name changes colour, never opacity); pointing at a name lights its patch, and the link goes to the section that shows that part. Then one dim line that says what this is. It is the page's answer to "built into its font tables": under a quarter of the file is letters.
- **The ways in:** under the definition, one Go button, "Type into it" (it scrolls to the press and puts the caret in the pad), and two quiet underlined links, "Learn it by typing" and "Draw a tone".

### Bed
- **Corner Style:** square, 1px `line` border, a registration cross standing just outside each corner.
- **Contents, top to bottom (5.64):** its heading and one small dim line; the press; the button that takes a reply; the reading and its two readings; five lines to try; and, closed, "Pull it apart: the seven inks", which holds the pass strip, "Pull a print", "Misregister" and "Draw this tone". The slug is at the foot of the sheet.
- **Before 5.64, top to bottom:** its heading ("Type, and it has a hunch.") and one small dim line on what to do; the press; the press actions; the reading and the pass strip; the main actions; a dim caption; the try-a-line chips; the slug.
- **State:** `data-loose` on the bed moves every pass its full offset (Misregister).

### Press and passes (signature)
- The pad is a `contenteditable` textbox, one `div` per line, transparent, on top (z-index 1), with an `--accent` caret.
- Behind it, seven absolutely positioned passes, one per tone, each mirroring every line of the pad in `var(--c)` with that tone's axis set to 1 (`NJOY`, `NCLM`, `NANG`, `NSAD`, `NFEA`, `NURG`, `NSAR`) and `mix-blend-mode: var(--blend)`.
- A line's pass opacity is `0.22 + 0.78 × strength` when the tone reads at 0.05 or more, otherwise 0.
- Each pass has its own offset (`--dx`, `--dy`, between about 0.04em and 0.7em) scaled by `--k`: 0.09 at rest, so each ink shows at the edges of the key, and 1 when misregistered. Offsets are transforms only and glide over 0.7s (`cubic-bezier(.16, 1, .3, 1)`).
- Passes have `contain: strict` and `pointer-events: none`.

### Pass strip (ink swatches)
- Seven toggle buttons in a grid (7 columns, 4 below 560px), each a patch of its ink over the tone name and a 0 to 100 reading in tabular figures.
- **Patch:** 1.7rem tall, blended with `--blend`, opacity `0.1 + 0.9 × strength`.
- **State:** pressed means the pass is pulled. Unpressed: dim text, dashed border, patch at 0.06. The strongest tone above 0.1 gets an `ink` border (`lead`).

### Colour swatches
- 1.75rem circles (28px to touch), 1px `line` border, showing the variation's paper, a 2px stroke of its ink and a dot of its accent. Hover gives an ink border; pressed adds the pressed ring.

### Readings line
- Under "reads as", one small dim line: "also read, and not drawn:" and then worry and contrast, each a 1.75rem bar and a 0 to 100 figure in tabular figures. The bar fills in `ink` by the reading; from a half up the name and figure turn to `ink`. Worry and contrast are readings, not tones: they have no ink of their own, no pass and no swatch (The Ink Only Where Read Rule). On a phone the lead-in takes a row of its own. The line is always there, so nothing moves when a reading rises.
- The same two readings are named in the margin of the press, in the network instrument (two rows under the tones) and, in the proof sheet, by a small hairline tag after a sample (`.tagged`): the word in small dim type, 1px `line` border, live corner.

### Separations
- One row per tone: a dim tone name in a 6.5rem column, one specimen word in that tone's ink at full axis strength, blended, and at the right the pen that draws it in small dim type (round and bubbly; a broad nib; black and spiked; a dragging hairline; a thin shaky pen; a hard condensed italic; a pointed pen with ball ends). Rows are divided by 1px rules.
- **Lead:** the row of the tone the press reads, when reached through "Draw <tone>", gets a 9 percent tint of its ink over the paper and the note "your line".

### One proof at a time
- Each proof sheet ("It answers in hairline", "It feels the line") is headed by a row of names: small dim text buttons on a hairline, the chosen one in `ink` with an `ink` rule under it. They are tabs (`role="tablist"`, arrow keys, Home and End). The name pressed shows its proof and the others are hidden; a proof shown alone has no name beside it, a larger sample (up to 2rem) and the same height as every other, so nothing below moves. Without the script every proof stands in the list as rows.

### Disclosures
- `details.apart`: a dashed hairline, then a summary in small dim type (ink when open or hovered) with the browser's own marker. Used for the seven inks under the press and for the second table under "By the numbers".

### Proof sheet rows
- Each row in "What it does" is a pull: a tone-accented name, one or two live samples in Hunch at `clamp(1.1rem, 2vw, 1.5rem)` kept to one line, a dim explanation, and a "Try this" button whose accessible name includes the line it tries. Rows are divided by 1px rules.

### What it gets wrong
- A definition list ruled like the proof sheet: the failing kind in `ink` at body size in a column of up to 17rem, and what happens beside it in small dim type. One column below 760px. Failures are stated with the line that fails.

### Foot
- After a section's gap and a rule with a section cross: the name at title size in `ink`; the slug; the colophon in small dim type; one row of small dim links back to each part of the page and, last, to the source (ink on hover, at least 33px tall to touch); and the page's own controls, the switch that makes the page follow the writing and the eleven colour swatches. (Until 5.64 the switch and the swatches stood in the head, above everything.)

### Tables of words
- **The five tables** ("The model is in the font"): a real table of three columns, the font table's name in `ink` at body size with its size in the file under it in small dim type, what it holds in small dim type, what comes out in small `ink`. Text is set to the left and wraps; rows are divided by 1px rules.
- **By the numbers:** the README's own table, read from `README.md` when the pages are built (`tools/specimen.py`), so the two cannot disagree: what was measured at the left in small dim type, the figure at the right at body size in `--accent-text`.

### Slug
- The printer's line at the foot of the bed: small dim tabular figures after a dashed rule, items separated by a middle dot (version, glyph count, axes, words with learned weights, file size, requests to a model).

### Section registration cross
- An 11px cross of two 1.5px ink strokes, centred on the section's top rule at its left edge.

### Network instrument
- The instrument column holds the network figure and timeline from `src/netfig.js`, which takes its colours from the page (`--nf-ink`, `--nf-dim`, `--nf-line`, `--nf-paper`, `--nf-mark`) and its tone hues from `--m-*`. Under it, a dim line says what the font hears.

### Navigation
- The site name at 1.5rem in ink, then six small dim links (ink on hover, no underline) and the "Stop motion" quiet button, which stays in the head so that motion can be stopped at once. Below 560px the links become one row that scrolls sideways, fading out at the right edge. The follow-the-writing switch and the colour swatches are at the foot.

### Code blocks and tables
- Code: `wash` fill, 1px `line` border, live corner capped at 0.6em, small type.
- Tables: small tabular figures, right-aligned numbers, 1px top rules, dim header row, the project's own column in `--accent-text`.

## The other pages

The guide, the specimen, Hunch Notes, the network check and the six examples are set as the home page is, and keep what each of them is.

- **Head:** the name at 1.5rem in `ink`, a link home, and small dim links to the other pages (ink on hover, the page you are on in ink). Hunch Notes is an app: its head is its bar of actions, with the name first.
- **Sheet:** 70rem wide. A section, or a chapter of the guide, begins with a 1px rule and a section cross, and from 981px up its heading stands in a 15rem margin column, sticky at 1.25rem.
- **The guide** opens with a title sheet: "Learn it by typing." at Display size, then what to do at Definition size beside the ten chapters, numbered and ruled in two columns. A chapter's number stands small and dim above its name. Lines to try are chips as on the home page; an action among them ("Fix every wave") is a slab. The tone chapter has the readings line under "Reads as".
- **The specimen** keeps its great name (`clamp(4.5rem, 21vw, 15rem)`) as its `h1`. The facts under the head (style, version, units, axes, glyphs) are set as the slug is: small, dim, a middle dot between. Its meter has two more bars, worry and contrast, in `ink`.
- **Hunch Notes:** the page you write on is a bed, with a 1px `line` border and a registration cross outside each corner; the bed's corners stay still while the note scrolls inside. The status line says the two readings after the tone ("reads as fear, with worry").
- **The tone of a line** in the specimen's pad and in Hunch Notes is a 0.5rem dot in the line's margin, in the tone's ink, as the dot in the margin of the press. (It was a 3px rule down the left of the line.)
- **Less at once in the specimen:** every demonstration stays in sight, and the account of how each one works waits behind a disclosure under it ("How it does it", "How this pad works"). The pad's ten switches are behind one too ("Switches: what the font may do"). The list of what moves stays open; its CSS is one press away.
- **The network check** opens with a title sheet: "Does the font add up?" at Display size, then what the page does at Definition size. "The verdict" is a ruled list, each finding with one small word in the margin of its row: `note` in `dim`, `pass` in the calm ink, `fail` in the anger ink (the word carries it, not the colour). "The first lines" sets each line at 1.25rem in Hunch with feeling on and replies off, and under it, small and dim, the tones and readings the font put at 0.25 or more with a dot in the strongest tone's ink (a ring when no tone reaches a half), and how far the font is from the arithmetic. Every number for those lines is behind a disclosure.
- **The examples** share `examples/examples.css`: the same sheet, the name at the left of the head and where you are at the right ("Examples / 2 of 6"), the title at up to 3.4rem. Each `h2` of a page draws a rule across the sheet with the cross, and from 981px up stands in the margin column with what it heads beside it; a page needs no markup for that beyond its own `h2`. The index lists the six pages as ruled rows: a dim number, the name at 1.25rem, what the page adds in small dim type.
- **Foot** (guide, specimen and network check): as on the home page, with links to the other pages.

## Do's and Don'ts

### Do:
- **Do** take every colour from the current variation's custom properties and add new colours to `tools/colours.py`, where the contrast check covers them.
- **Do** set every new surface in Hunch, with `calt`, `liga` and `kern` off in running text; use 400 for display roles and Hunch Bold only for bold text.
- **Do** keep tone inks for showing tones, blended with `--blend`, at the strength the tone was read.
- **Do** change only colour, opacity, radius or transform when the page follows a tone or a control toggles a state, so nothing on the page moves aside.
- **Do** honour `prefers-reduced-motion` by removing transitions, and give anything that moves for more than a few seconds a way to stop ("Stop motion" stops the self-typing line, the follow animation and every moving letter).
- **Do** keep touch targets at least 24px, as the site does at 28px or more (swatches, chips, link rows).
- **Do** announce changing readings through one debounced polite live region (`role="status"`, 800ms after the writer pauses), not on every key.
- **Do** let long names break under a reader's wider text spacing (`overflow-wrap: anywhere`) rather than be cut.
- **Do** keep colour-carrying swatches and patches visible in forced-colors mode (`forced-color-adjust: none`) and mark the selected state with a system `Highlight` outline.
- **Do** lay heavy work on after the key's own frame is painted (requestAnimationFrame, then a zero timeout), so a typed letter shows first; keep passes on `contain: strict`.

### Don't:
- **Don't** introduce a second typeface on Hunch surfaces, or use weight for hierarchy in display roles.
- **Don't** add a tone axis or a drawing that changes a glyph's 600-unit advance; it breaks register between the key plate and the passes.
- **Don't** raise the press's size beyond what fits a 33-letter line in its column.
- **Don't** show depth with drop shadows; layering in this world is overprinting.
- **Don't** use tone inks for interface chrome, such as buttons, borders or navigation.
- **Don't** animate layout properties for a state change; animate transforms and opacity.
- **Don't** give `ease` to a colour or a level that follows typing, and don't let a colour overshoot: `--flow` for those, `--drop` for corners only.
- **Don't** let a new tone come in faster than the old one leaves: the paper would be tinted further than the contrast table has checked.
- **Don't** give a thing that shows the accent a transition on `color` or `background` itself where the root has `turns`: a property with a transition of its own does not follow a custom property that is gliding, and the colour would go straight through grey again. Glide its three followers (`--of`, `--by`, `--turn`), as `a` and `.btn.go` do in `src/site.html`.
