# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

- **Type designers first** (confirmed 1 December). People who draw letters for a living meet Hunch as
  a new kind of variable font: one that reads the text set in it and redraws its letters by tone. They
  want to see what it does at the level of the glyph, the axis and the outline, and they are invited to
  draw the tones themselves (`design/BRIEF.md`, `design/masters/default.ufo`).
- **Curious visitors** who hear about "a font that reads you", type into it, and share it.
- **Developers** who put the font and `dist/hunch.js` on their own pages (served by the docs, the
  examples and `make play`).

## Product Purpose

Hunch is a typeface with a small language model and a neural network compiled into its font tables.
Type into it and the text engine itself finishes words, answers simple questions, does sums, flags
typos, and redraws the letters to match the tone of the line, in seven tones (joy, calm, anger,
sadness, fear, urgency, sarcasm).

Success for a first visit (confirmed): **delight, then share**. The visitor types, feels the page
react, sees the network read them, and wants to show someone. For a type designer, success also means
seeing the open invitation to draw the tones.

## Positioning

Everything happens inside the font file, in ordinary OpenType tables (GSUB for replies, GPOS for word
order, HVAR for the network's first layer, avar version 2 for its second, gvar for the shapes). There
is no server and no model call; the browser's text engine does the arithmetic, and `tools/prove.py`
shows it equals plain arithmetic. The shape of each tone is open to a type designer's drawing,
letter by letter.

## Operating Context

- The live site (https://hunch-ebon.vercel.app): home with a writing pad, the guide, Hunch Notes, the
  specimen, the network check, and six examples.
- Locally: `make play` serves everything with a start page; `make doctor` checks the machine.
- Installed: the TTF in Mac apps (TextEdit, Pages, Keynote, Notes) draws replies and word-list moods.
- Type designers work in Glyphs, FontLab or RoboFont on UFO masters; the build takes a drawn tone in
  place of the code-made one, letter by letter.

## Capabilities and Constraints

- Replies (guesses, sentence ends, about 2,400 answers, sums, about 800 fixes), word-list moods,
  inflection, and the seven-tone network. Motion, the network and Tab need `dist/hunch.js`.
- English only. Replies have no width. Safari draws newer colour glyphs as blocks (handled by `cv01`).
- The published pages never call a model, and no key is ever in a published file.
- Typing must drop no frame; the web font is about 1.5 MB.
- The project is open: the fonts under the SIL Open Font License, everything else under MIT.

## Brand Commitments

- Name: Hunch. Voice: plain, exact, measured; claims come with numbers, and the product says when it is
  wrong ("a hunch is sometimes wrong").
- Kept through any redesign (recommended by Claude on 1 December when the owner asked for a
  recommendation; the first two the owner set earlier as the core intent):
  - the whole page follows the line being written (its tone and colour);
  - plum by default (a dark page), with the eleven colour variations;
  - the page's own text set in Hunch;
  - the live network view: what category it reads, the network drawn, the line graphs.

## Evidence on Hand

- Measured figures for every version (`CHANGELOG.md`), the proofs, the browser checks.
- Pictures drawn by the font itself (`docs/art/`, `tools/readme_art.py`).
- The tone panel of people's labels (`data/people/`), not yet answered.
- No testimonials, press, customers or users' quotes exist; none may be invented.

## Product Principles

1. The font is the product; every page is its specimen.
2. Show, then prove: what the page claims, a tool measured.
3. The page answers the line being written, live.
4. Nothing typed leaves the page.
5. Leave the door open for the type designer.

## Accessibility & Inclusion

Motion stops for readers who ask for less; every tap target is 24 px or more at phone width; every
text colour passes WCAG AA on every paper in every tone (checked by `tools/colours.py` and the browser
checks); replies reach screen readers as text.
