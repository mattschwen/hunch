# Changelog

Newest first. Since 5.71 the network's figures count lines it never saw that are read as they were
meant ([docs/network.md](docs/network.md#how-good-it-is) says how). Up to 5.70 they are agreement with
Jev, the second teacher of that time (mean of six trainings unless it says "shipped"), and the two do
not compare.

Entries before "Ready to open the source" refer to sections of the README that now live in `docs/`:
Speed is [docs/performance.md](docs/performance.md), Limits [docs/limits.md](docs/limits.md), the
network [docs/network.md](docs/network.md), and the rest are listed in [docs/README.md](docs/README.md).

## The site after 5.73: the writing panel fits the window (25 December)

The panel on the home page was as high as the window or higher: 745 px in a window of 717, 691 in one of
720, and what the line reads as stood below the first screen in all of the seven sizes measured.

- **One screen.** On a laptop the claim, the line, its network and what it reads as are in the first screen now.
  The panel takes 75% of a window of 1000 by 717 (it was 104%), 70% of 1440 by 900 (82%) and 84% of a phone
  (104%). The line and the drawing follow the window's height, and the claim above takes less of it.
- **Less text in it.** The sentence under the drawing stands in one row, and so do the lines to try. On a phone
  that row slides sideways.
- **Nothing moves.** The panel is as high for "thank y" as for "oh great, another meeting". On a phone the reading,
  the note under it and the two readings beside it broke into a second row for some lines and moved the page. A
  Chrome check holds this and the height, in five window sizes.
- **Words that ran together.** Of a line in two rows the drawing writes the words itself, and on a phone they ran
  into one another. Only those that have room are written now, the ones that count most first.

## Hunch 5.73: accents, curly quotes and dashes take the tones (23 December)

Until now the tones moved the 94 ASCII characters. The é of a joyful "café" and the ’ of an angry "don’t"
stayed in the plain face. The network, the word list and the replies are those of 5.71.

- **Every character takes the tones,** all 314. An accented letter is now its letter and a mark, put together in
  the font: it takes every tone its letter takes, rides the same wave, and follows a designer's own drawing of
  the letter. A mark is drawn with a lighter pen in the heavy tones, or a ring closes and a tilde is a lump.
- **’ is read as '.** The straight apostrophe had a small weight of its own in the network and the curly one had
  none, so 27 of 700 lines with an apostrophe read up to 6 out of 100 apart. They read the same now.
- **`make letters` covers all of it:** 5,024 drawings, and a new question, whether two parts of a character run
  together. It found faults that 5.72 has too, all mended: in Bold the dot of `!` and `?` melted into the stem in
  joy and sarcasm, and the caron of `ď` touched it. The hook of `ę` `į` `ų` was a hair, `²` and `½` had a stray
  one at the top.
- **A faint tone is not named any more.** "How are you doing today?" was said to read as anger, 13 out of 100,
  with its path drawn in black. The pages, the word map and the drawing of the network now name a tone from 30
  up, where the page takes its colour, and say "even: no tone is strong" below that. The numbers still show 13.
- **Size.** The web fonts are 1,680,120 and 1,698,124 bytes, 3% more. Whole drawings of every character came to
  1.73 and 1.75 MB. The curves of what is not ASCII may stray 2 units from the drawing, where a letter's may 1.

## Hunch 5.72: every letter whole in every tone (22 December)

The infinity sign was two solid blobs and the sarcastic z had bars as thin as a hair. Looking for more of
the kind, all 1,944 drawings (the 94 ASCII characters in the plain face and seven tones, the rest in the
plain face, in both weights) were measured and looked at: 112 faults. The network, the word list and the
replies are those of 5.71.

- **Counters.** ∞ is open. `@` no longer clogs in anger, urgency, sarcasm and joy: its inner bowl moved 14
  units to the left, and a stroke can now say how thick a heavy tone may draw it, which also opens `*`. The
  `e` and `Q` of fear, the `A` of Bold urgency and the `4` of Bold sarcasm have their counters back.
- **Fear no longer tears.** Its tremble moved the end of a ring away from its start, so the dots of `:` `;`
  `?` `i` `j` and the rings of `0` `6` `8` `9` `Q` `%` stood open. A line now trembles the same way where it
  comes back to a place it has been, and the end of an open curve moves as a whole instead of making a hook.
- **Sarcasm's bars are thicker:** 44 units where they were 36, and 59 in `z` `Z` `-` `=` `_` `+`, which are little else.
- **Calm's thin strokes can be seen:** the arms of `<` `>` `*` `k` `K` were 16 units and are 30. Its
  letters are a little lighter where they were thickest.
- **Corners.** Where two straight strokes meet, their edges now end where they cross. That closes about 100
  hairline cracks inside `M` `N` `W` `A` `4` and others, and takes away the thin spurs at the top right of
  the urgent `1` `4` `M`. The lump where the leg of `k` `K` `R` begins and the notches in the corners of `B` `D` `P` `R` are gone.
- **What else moves:** nearly every letter of calm and sarcasm changes a little, by up to about an eighth of its
  ink, because their pens changed. In the plain face only ∞ and `@` look different.
- **The page holds still under the network.** The sentence below the drawing takes one row for some lines
  and two for others, and all that stands under it moved by a row while you wrote. It now keeps room for the
  longest it can say (`dist/hunch-netfig.js`). Where scroll bars take room, as on Windows, it showed more often.
- **`make letters`** (`tools/check_letters.py`) measures all 1,944 drawings from the source in a second, and
  is part of `make check` and CI. It finds the 112 faults in 5.71 and none now.

Known, not changed: the tones move the 94 ASCII characters. Accented letters, curly quotes, dashes and
symbols stay in the plain face, so the é of a joyful "café" does not join in.

## The site after 5.71: a network to play with, and a map of its words (22 December)

The drawing of the network answered "why does my line read like this?". Now it can be asked "and if?". The
fonts and `dist/hunch.js` are those of 5.71; `dist/hunch-netfig.js` has new options and does all it did.

- **Lift a word out of the line.** Point at a word's mark in the drawing and only its ribbons stay, with
  what the line would read as without it. Press, and the word hangs over its own hole while the letters,
  the colour and the network answer to the line without it: "happy" out of "I am so happy to see you"
  halves the joy. The word stays there while you write on, and a press on it, or "Put it back", brings it back.
- **Push the line to a tone.** Press "sarcasm" under "the meeting is at noon", and the page types "oh
  great, " before it. It tries other words, ways to begin and ways to end, has the font read each one, and
  says what it changed and how many it tried. No model is asked: the font is the judge.
- **Go back key by key** along the graphs under the tones, with the mouse or the arrow keys.
- **The home page shows the first by itself:** two of its lines lose a word while they stand there.
- **A new page, [Words](https://hunch-ebon.vercel.app/words.html): every word the network weighs, on one
  map.** 7,800 dots, each towards its tone and the further out the stronger, and the line you write as a
  walk among them: "I love waiting in line for hours" goes up to joy at "love" and right across to sarcasm
  at "waiting". Pressing a word adds it to the line; pressing a tone shows its words alone. It is in the head of every page.
- **The network check no longer says "It does not." by mistake.** WebKit on a Mac sometimes calls the font
  loaded and still lays out the first text without its word order: 3 of 28 openings of the page measured
  wrong and gave a false verdict. It waits for the next frame now: 60 of 60 right. The other pages read
  later and were never wrong (48 openings).
- **For people who use the drawing:** `onword`, `ontone`, `onhold`, `tell()`, `push(sums, text)` and
  `HunchNetFigure.towards()` ([Using Hunch](docs/usage.md#drawing-the-network-on-your-page)).
- **Checks:** six more in the browser (99), and two in the probe for the other browsers (32). A line with a word lifted out reads as the same line written without
  it; a lifted word stays with its line while you write on; a push ends at its tone, and undone gives the line back letter for letter; the figure goes back and returns; the
  map has the tone and strength the font itself reads in each word; and a walk has a leg to each word, with no
  name on the map over another. The last two found the first version of the map wrong: it left out what
  the network adds to a word that begins a line, so "great" stood with sarcasm, where the font reads a line
  that is only "great" as joy.

## The site after 5.71: a new interface (21 December)

Every page of the site is drawn anew, on one shell. The fonts and `dist/hunch.js` are those of 5.71, so
there is no new number; `dist/hunch-netfig.js` can do more and does all it did. Nothing a page could do
was taken out. [DESIGN.md](DESIGN.md) describes the new look and its rules.

- **A line stands in a field as wide as the window, and the tone the font reads in it floods the field.**
  It lands where the line ends and spreads to every side, and the ink on the field turns over with it.
  Before, a tone was a thin wash over the page and a dot beside the line. Every proof on the home page,
  every chapter of the guide and the reader of the specimen has such a field; two lines in two tones
  are two fields.
- **The network hangs from the words, and shows what made the line read as it does.** Under each word
  stands a mark as wide as the word and as thick as the word counts. From there broad ribbons run through
  the twelve hidden sums to the strongest tone, each as wide as its share. What pulls away from that tone
  is dashed, what feeds another is thin, and the rest is left out: 21 wires for "oh great, another
  meeting", where all alike were a tangle. In the margin stands what each row is, and under the figure
  one sentence on how to read it. It was a small drawing in a column beside the writing, with the words
  written out again.
- **A line of more than twelve words shows the twelve that count most.** The figure used to draw the
  first twelve, so in a long line the word that set the tone could be missing from it.
- **The network stays beside the page.** On the guide, the specimen and in Hunch Notes a panel stands
  along the right edge and follows the line being written, or the line of the chapter in sight. The page
  gives it room, so it covers nothing; on a phone it comes from the foot of the window. It was a card
  that lay over the text.
- **One head on every page:** the same six pages from anywhere, and "Look", one panel with the eleven
  colours, the switch for following the writing and the switch for motion. These stood in the head on one
  page, in the foot on another. On a phone the pages come down as a sheet, in letters a thumb can hit.
- **A strip of chapters** on the guide and the specimen says where you are, and goes to the chapter
  before and the one after where they do not all fit.
- **Hunch Notes is a writing app from edge to edge.** Down its left edge the whole note stands as a bar
  of colour, a patch to a line, and each line has its tone named in the margin.
- **A line and its reply are set as large as the window allows**, and get smaller in one step as you
  write, by a zoom that lays nothing out twice. No frame is dropped while a field floods and its line
  is typed.
- **The network check gives its verdict in one great word**, and the drawing page and the six examples
  have the same head, sizes and margin as the rest.
- **For people who use the drawing:** `HunchNetFigure` takes `fall`, `at`, `height` and `margin`, its
  panel takes `dock` and `button`, `rows` is in px, and the timeline names the tones the line has ([Using Hunch](docs/usage.md#drawing-the-network-on-your-page)).
- **Checks:** a new part of the browser suite holds the shell (one head on eight pages, its panel shut by
  Escape; fields flooded whole and dried; a mark under each word, at five widths, and no name in the
  figure over another; the path that ends at the strongest tone, in few wires and no lettering under 13 px; the panel's room; the strip; the colour bar; the verdict), the contrast check
  reads every field in every tone and variation, and the probe that runs in Safari, Firefox and on the
  iPhone has two checks of the field and the network.

## The site after 5.71: five faults (21 December)

Found by reading the whole project again. The fonts and `dist/hunch.js` are those of 5.71; the pages,
the two local servers and the checks change, so there is no new number.

- **The local servers handed out hidden files.** `make play` and `tools/serve.py` serve the project
  folder, and gave `.env.local`, with the gateway key in it, to any program on the same machine that
  asked. They also answered to any host name, which a website can use to have its own page read a
  server on the visitor's machine. Now no file or folder whose name starts with a dot is served, nor
  a link that leads to one or out of the folder, and only requests to `127.0.0.1` or `localhost` are
  answered. If you ran either with a key in `.env.local` on a machine you share, change the key.
- **The specimen's lines stood in no tone, and still, since 5.66.** Its style sheet called the day of
  the week `--wd`, and in 5.66 the sheet the pages share took that name for a delay. A time where the
  font wants a number makes the whole list of axes invalid, and the browser drops it without an error:
  the letters kept their plain shapes, while the ink, the meter and the script's clock went on. The
  day is `--dow` now.
- **The specimen misread some lines with "but" in them** when they were typed and not pasted. It reads
  a line again in two short pieces at each key, and looked three words back where word order reaches
  four; `dist/hunch.js` was put right when "but" came, the specimen's own script was not. "I like the
  view but the staff were rude" had 0.16 of joy and has none.
- **One line, one tone, on every page.** Hunch Notes, the guide and the specimen washed the page in the
  strongest of the seven tones and set their buttons, rules, dots and words by the strongest of five
  moods: "oh great, another meeting" had a red button, and the word "anger", on a page in sarcasm's
  colour. The tone the page takes now names them all, sarcasm and urgency too. The bars at the foot of
  Hunch Notes are seven, and its count of lines, like the specimen's, names sarcasm.
- **The specimen printed "undefined 0.00"** where it lists the tones it reads: it had six names for
  seven. It names sarcasm, and its text no longer says that the network cannot hear it.
- **Checks that would have caught them:** `tools/check_serve.py` (220 requests to both servers, in
  `make check` and CI); `tools/prove.py` holds the specimen's script to the reach of word order; and
  four more in the browser: every line of the specimen is set through the font's axes, its seven tones
  are named, a "but" line typed there is read as the whole line is, and a sarcastic and an urgent line
  have one tone everywhere on three pages (85 checks). The contrast check reads the guide as well.

## The site after 5.71: the font file, to scale (20 December)

The project is open source now, at [github.com/mattschwen/hunch](https://github.com/mattschwen/hunch),
and the home page did not say so. It also said that a model is built into the font's tables without
showing it. Only the site changes here, so there is no new number: the fonts are those of 5.71.

- **The font file, drawn to scale, under the line that types itself.** A strip like the colour bar at
  the edge of a press sheet: the letters are 22% of `Hunch-Regular.ttf`, what it says 37%, its seven
  tones 30%, how it reads 10%. When the line above is whole, the parts that did something to it are
  lit: a reply lights what it says, a tone lights the network and the tones. What is lit is read off
  the line, not listed by hand, and the widths are measured from the file when the pages are built
  (`file_parts` in `tools/specimen.py`). Each name in the key goes to the section that shows that part.
- **The way to the source.** "Source" in the head and the foot; under "Put it on a page" a new part,
  "Build it yourself", with the three lines that fetch it and serve it; and the foot names the two
  licences. "Free to try; made as a demonstration" is now "Free, and open source".
- **The tables say how large they are**, and GPOS, which holds the word-order corrections, has a row
  of its own: five tables, where there were four.
- The grey paragraph under the definition no longer repeats the table's figures: it says that the
  letters are under a quarter of the file.
- The two buttons that copy a block say what they copy. Two new browser checks: the strip is to scale
  and lights what each of its eight lines used, and each button copies its own block (81 checks).

## Hunch 5.71: taught again, with data that can be given away (17 December)

The network is taught again from the start without Jev, the model that judged every line until now. An
open project needs training data it can give away. The site says what Hunch is and does, in plum.

- **A blind reader is the second teacher** (`tools/teach.py blind`): the larger model that wrote the
  lines reads all 99,939 again, each among nine others from all the files, with no word of what it was
  written to be. Where writer and reader disagree outright, a better reader settles it (`settle`, 9,903
  lines). None of Jev's answers is left in the data, the targets, the choice of lines and of word order,
  or the measuring: 69 files of them are gone.
- **How it is asked matters more than which model**: asked for nine digits in a row, the reader heard
  56 to 72 sarcastic lines in a hundred; asked to name only the feelings that are there, 97.
- **Lessons whose two readings name different moods are left out** (83.3 in a hundred tuning lines read
  as meant, and 82.9 with them in).
- **A measure of its own**: a line counts as right when it is read as it was meant, and for lines written
  by hand that is what the person wrote them to be. By that measure, 5.70 and 5.71 in the font: everyday
  sentences 87.2% and 89.0%; sarcasm written by hand 69.4% and 79.4%; sincere lines written by hand 84.7%
  and 83.5% (one line of 85); sarcasm written by the model 77.0% and 81.5%; urgency (F1) 0.84 and 0.90.
- **What it cost**: twins that turn on one word 78.9% to 74.7%, and worry told from its plain twin in the
  held-out lessons 77% to 69%. The sealed probes were read once, by the first of two trainings: 105 of 142
  moods, where 5.70's network has 113.
  `happy, not sad` on its own now reads as nothing, where 5.70 heard joy; `I am happy, not sad` is joy, and
  the pages show that.
- **The sealed probes are measured only when asked for** (`tools/train.py measure sealed`).
- `tools/chains.py` has a larger model judge what pressing only Tab writes: 30.0% whole sentences; Jev's
  last figure was 31.5%.
- [The network](docs/network.md) is written again, shorter, with figures from this training only.

### The site

The claude.ai copy of the home page had been set to plum, one of the eleven colour
variations, and looked better than the white page everyone else was given.

- **Plum is where every page starts** (`DEFAULT` in `tools/colours.py`), whatever scheme the system
  asks for: the home page, the guide, the specimen, Hunch Notes, the network check, the brief and the
  site's examples. The other ten are still at the foot of the home page, and a reader's earlier pick
  is kept. The examples in the repository, which people copy from, stay white with night.
- **The home page says what Hunch is and what it does, first.** Straight under the claim: a font with a
  small language model and a neural network built into its font tables, the five things it does as you
  type, and what those tables hold. The README, the package and the description a shared link shows open
  with the same sentence. The section on the tables is now called "The model is in the font"; it was
  "There is no model in the room".
- **Printed sheets are white**, with dark ink, whatever the page was on the screen. A dark variation
  used to print pale letters on white paper. A new browser check holds this.
- **The picture a shared link shows** (`dist/preview.png`) is in plum too. Its renderer
  (`tools/film.py`) had left holes where strokes cross since 5.58, when strokes became contours of
  their own; the picture had not been redrawn since, so nobody saw it. Overlaps are now joined first.
- `Everyone but Sam has signed` is no longer heard as two feelings but as joy: the list of what Hunch gets
  wrong says so.
- Stale figures put right: 435 font tests (the documents said 404), and the version in
  `CITATION.cff` and the bug report form (5.56).

## Hunch 5.70: praise that is meant (15 December)

5.69 taught the network mock praise, and some praise that is meant paid for it: `Great idea` and
`Lovely weather for a picnic, bring a blanket.` read as sarcasm. The network is retrained with an
eleventh round of lessons and compiled into the fonts, and the writing pads keep other people's
marks off the font's replies.

- **The cause**: the openings alone carried the sarcasm. In the training lines an opening with
  `great` was sarcastic 71% of the time and with `oh` 85%, because every sincere line had been
  written with a sarcastic twin.
- **A tenth probe first** (`data/net/probe10.txt`, 114 lines by hand, written before any lesson of
  the round): praise that is meant and opens as mock praise does, mock praise, questions that name
  the feeling a page shows, and angry questions. Not sealed.
- **The lessons** (`tools/teach.py lessons9`, `data/net/lessons-train8.tsv`): 3,314 lines, 3,023
  kept. Most are praise with no mock twin. The first 1,331 were too few in their words: a second
  batch has late trains, long waits and broken taps going well for once, and praise of a few words.
- **Measured**, in the font: sincere lines written by hand 83.3% to 89.4%, where 5.68 stood; the
  probe's meant praise 82.5% to 87.5%; warm messages with no twin 74.4% to 81.1%; everyday sentences
  87.8% to 88.2% (six students 87.9% to 88.0%). `why is this showing up as anger?` reads anger 0.19,
  under the floor, where it read 0.33.
- **What it cost**: sarcasm written by hand 81.8% to 79.0%, and 126 of 160 such lines heard, where
  it was 131. Sealed probes, read once: four kinds 87.9% to 90.9%, chat 92.7% to 90.9%, worry and
  contrast 80.5% to 77.2%. The picnic is joy over anger now, and its sarcasm is still 0.53.
- **Three everyday lines dropped** that were also in a measured file, one of them trained on. It was
  due at 5.69 and missed.
- **Grammarly stays off the pads.** Its badge covered the end of the font's reply and its underlines
  crossed the font's own. All 14 writing pads of the site ask it to stay out, and it does (tried with
  the extension in Chrome). `docs/usage.md` says how to do the same on your own page.
- **The foot of the home page** names the browsers the site is checked in: it still said Chromium.
- Four new shaping tests (435 in all) and one new browser check (78).

## Hunch 5.69: a feeling named is not a feeling felt (7 December)

Asked for: a line the owner typed into the website, `This is a test, why is this showing up as
anger? I love you!`, read as anger, 73 out of 100. Both teachers call it glad. The network is
retrained with a tenth round of lessons and compiled into the fonts. The pages are as they were,
but for one figure in the guide.

- **Three faults**, found by taking the line apart with each feature left out in turn. The word
  `anger` counted as anger though it was only named (11 training lines had the word, 6 of them
  angry). A question that opens with `why is this` counted as a complaint (of 771 training lines
  with `why`, 48% were angry). And `I love you!` after such a question could not turn the line: no
  training line had a question and then `I love`, and praise after a complaint is what mock praise
  looks like.
- **A ninth probe first** (`data/net/probe9.txt`, 150 lines by hand, written before any lesson of
  the round): 34 lines where a feeling is named and not felt, 34 plain questions that open as a
  complaint might, 34 with a question or a plain remark and then something warm (the owner's line
  among them), and 48 controls that should read as they did. It is not sealed: it is this round's
  measure, read before and after.
- **The lessons** (`tools/teach.py lessons8`, `data/net/lessons-train7.tsv`): 7,608 lines in
  twins, 6,858 kept. A feeling felt and the same word only named (1,318 and 1,318); a complaint put
  as a question and a plain question that opens the same (756 and 1,257); warmth after a question
  and mock praise after a complaint (1,922 and 1,037).
- **Two top-ups, and why.** With the first 4,674 lines the probe rose from 69.4% to 83.2%, and the
  owner's line still read as anger in two trainings of six and in the student that would have
  shipped (anger 0.53). Counting the round twice or three times over did not steady it, and picking
  the cases of word order again did not help (83.0%); neither is in. What did: lessons in what
  people type into the page about the page, a test or a question about what it shows and then
  something kind. First with sarcastic twins (1,875 lines: the probe 85.3%, the line glad in three
  trainings of six), then with no twin, because half of what is typed to a page is not mock praise
  (1,059 lines: 88.1%, six of six).
- **Measured**, with the sealed probes read once, after the last training:

  | | Before | 5.69 |
  | --- | --- | --- |
  | The ninth probe, shipped (133 lines Jev is sure of) | 69.2% | 87.2% |
  | of it: a feeling named and not felt | 54.2% | 79.2% |
  | of it: plain questions | 67.7% | 87.1% |
  | of it: a question or a remark, then warmth | 51.6% | 80.7% |
  | of it: the controls | 89.4% | 95.7% |
  | The ninth probe, six trainings without the round and with it | 69.4% | 88.1% |
  | Everyday sentences (2,157), six students | 88.3% | 87.9% |
  | Everyday sentences, shipped | 88.6% | 87.8% |
  | Sealed probes, shipped: four kinds, chat, worry and contrast | 90.9%, 92.7%, 74.8% | 87.9%, 92.7%, 80.5% |

- **The owner's line** reads joy 0.42 over anger 0.29. The controls hold: `why is this so slow?`
  anger 0.55, `I am so angry right now` anger 0.77, `why is this broken again? I love it.` anger
  0.71 and sarcasm 0.73.
- **What it cost.** Everyday sentences give up 0.4 of a point over six students (about nine lines
  of 2,157). Some sincere praise is now taken for mock praise: of the 66 sincere hand-written lines
  the shipped network reads 55 as Jev does, where it read 59 (`Lovely weather for a picnic, bring a
  blanket.`); six students, 88.9% to 87.9%. Warm messages with no twin, shipped, 83.3% to 74.4%,
  though the means of six are 77.6% and 78.9%: the old shipped figure was a lucky student. The
  sealed probe of four kinds lost one line of 33.
- **Still wrong:** `why is this showing up as anger?` on its own reads anger 0.33 (0.61 before),
  over the line at 0.24. The owner's line carries sarcasm 0.41, under the half at which a line is
  called sarcastic. Mild warmth after a question reads as nothing (`why is it purple? I really like
  it`).
- **The network now:** 8,535 words (8,477), the same 14,227 cases of word order, mood floor 0.24.
  The web font is 1.64 MB (1.62). The guide and the README say 87.9% where they said 88.3%.
- **Teachers:** about 0.43 million tokens of the larger model and 10.1 million of Jev.
- **Not done:** the three lines of `data/net/sentences.tsv` that are also in a measured file were
  to be dropped at the next retraining. They are still there.
- **Tests:** five new shaping tests hold the font to the round: a feeling felt against the same
  word named (twice), a complaint against a plain question, warmth against mock praise, and the
  owner's line.
- Checks: shaping 431 tests (five new), proofs 2,543 of 2,543, masters, CoreText 60 of 60 sentences
  and 660 of 660 texts, Chrome 77 of 77, Safari 28 of 28, Firefox 28 of 28 (in a Firefox started
  for the run). Not run: the iPhone Simulator.
- **claude.ai pages:** Hunch, Hunch Notes, the network check and the Specimen were republished at
  5.69 on 7 December.

## Hunch 5.68: by way of the hues between (6 December)

Asked for: the grey-purple the accent showed for about a third of a second between a blue tone and
a brown one. The fonts are rebuilt for the version only: the change is in the pages
(`src/follow.css`, `src/follow.js` and the four pages that follow the writing).

- **The fault:** a colour that glides between two tones takes a straight line through OKLab, and
  between tones on opposite sides of the hue circle (sadness and joy, calm and anger) that line
  passes close to grey. At its dullest the accent kept 20% of the colour of the duller end on the
  light papers and 7% on the dark ones, and it was under 60% for about 200 ms.
- **Mended:** while it changes, a thing that shows the accent is pulled towards a waypoint, the two
  tones mixed in OKLCH (the shorter way round the hues). The pull is nothing at either end and 70%
  half way, so the colour leaves from the old tone and arrives at the new one exactly as before, in
  the same 1.1 s, and on the way it keeps about half its colour or more: from sadness to joy 0.51
  of the duller end in Chrome, 0.55 to 0.62 in Safari, 0.57 to 0.65 in Firefox. 5.66 looked at
  mixing along the hue circle and left it out, because between inks far apart it leaves the
  screen's range. This is the straight line bent part of the way, not replaced: between the
  tone inks themselves it is at most 0.045 (of 1, in linear light) outside the screen's range, on
  one pair (sadness to calm on the light papers), which a browser brings back in.
- **How:** three registered properties on each such thing: `--of`, the colour it takes; `--by`, the
  waypoint, which glides in 0.55 of the time so that a turn cut short by another does not jump (the
  largest step in a frame then is 1.2 to 2.3 times that of a whole turn);
  and `--turn`, the count of turns, which `src/follow.js` keeps (`HunchFollow.turn`). Only a change
  from one tone straight to another is a turn. The home page gives the followers to each thing
  that shows the accent, so each still waits for the drop's edge; the guide and Hunch Notes glide
  them on `body`, the specimen on its sheet.
- **Contrast on the way** is checked by the build now, not only at the two ends: every pair of the
  seven tones in each of the eleven variations, a quarter, a half and three quarters of the way, on
  the paper of both tones, as text and as a rule (11,088 more pairs in `tools/colours.py`). The
  least is 5.58 to 1 for text and 3.57 to 1 for a rule.
- **Where a browser has no** `CSS.registerProperty`, no `color-mix` in OKLCH or no `sin()`, the
  root is not given the class `turns` and the colour takes the straight line, as in 5.67. With
  motion stopped, or less motion asked for, colours change at once, as before.
- Checks: Chrome 77 of 77 (two new: the home page, and Notes, the guide and the specimen), Safari
  28 of 28 and Firefox 28 of 28 (one new), proofs 2,543 of 2,543, shaping, masters and CoreText as
  before. Not run for this change: the iPhone Simulator.
- **The probe in Firefox** gave no report, or nine false failures, in a Firefox that had been left
  running since an earlier run: its animations did not advance there (no frame seen on the way of
  a colour, no line stepping). In a Firefox started for the run it passes. Quit Firefox before
  `make probe BROWSER=firefox`.
- **claude.ai pages:** Hunch, Hunch Notes, the network check and the Specimen were republished at
  5.68 on 6 December.

## Hunch 5.67: Safari reads `:(` as the font does (5 December)

Asked for: the Safari and Firefox check of 5.66. The motion of 5.66 holds in both; the check found
an older fault in how Safari is read, which is mended here. The fonts are rebuilt for the version
only: the change is in `dist/hunch.js`.

- **Mended, in Safari:** the script reads the font by measuring lines, and Safari measures a line in
  pieces, cut wherever a line could be broken: at every space (known, and worked around since the
  script first read Safari), and inside a word too, between `:` and `(` and after a hyphen. So `:(`,
  `:-)` and `e-mail` were measured in two parts, the font's rule for the pair never counted, and
  the network's sums for the line were not the font's: 67 of 823 lines with such marks, and one of
  the 311 on the network check ("my flight got cancelled :(" read without its frown). The script's
  four measuring benches now carry `word-break: keep-all`, under which Safari does not cut there:
  823 of 823 lines give the sums HarfBuzz gives, read whole or key by key. Chrome and Firefox
  measure the same with it and without (823 of 823 both ways). What a page shows was always drawn
  whole; what was wrong was the tone the page took from such a line.
- **The specimen too, one commit after the tag:** the specimen page reads the font with a script of
  its own, on benches of its own, and had the same fault (of sixty marked lines, seven with wrong
  sums in Safari and five more left without a tone). Its bench style carries `word-break: keep-all`
  now, and Safari gives what Chrome gives on all sixty. This was found while the pages were being
  made ready for claude.ai, after `v5.67` was tagged and pushed: the tag has the specimen
  unmended; `main`, the live site and the claude.ai pages have it mended.
- **5.66 in Safari 27.3:** the drop lands in the pad and spreads (0.3 of its size to 5.8 in 0.4 s),
  the parts of the page wait for its edge, nothing is left after; `linear()` curves are known;
  a disclosure fades in (0.83 of full strength 0.15 s after the click); pages change as view
  transitions that run to their end. Typing: the longest frame 29 ms.
- **5.66 in Firefox 161:** the same, except that Firefox has no view transitions between pages, so
  pages change at once, as meant; and the fade of a disclosure could not be read there (it opens to
  its whole height). Typing: the longest frame 9 ms.
- **The probe** (`make probe BROWSER=safari`) had gone stale: it looked for a `.hero h1` that the
  home page lost in 5.63, so one of its 21 checks threw. It is mended, and it has 27 checks: four
  new ones for the motion of 5.66 (the drop, no drop when stopped, the curves, a disclosure), one
  that the specimen gives a line with `:(` in it the sums the website reads for it, and a walk
  from page to page by the site's own links in the same window, which is the only way to see a
  change of page (`tools/probe-walk.js`; the probe's server adds it to each page it serves, and
  it does nothing until the test page hands over).
- Checks: Safari 27 of 27, Firefox 27 of 27, Chrome 75 of 75, proofs 2,543 of 2,543, shaping,
  masters and CoreText as before. On an iPhone 18 Pro in the Simulator (Safari 27.0), run after the
  release: 27 of 27; the drop, the curves, a disclosure that fades in and pages that change as view
  transitions, as in Safari on the Mac; the longest frame while typing 33 ms.
- **claude.ai pages:** Hunch, Hunch Notes, the network check and the Specimen were republished at
  5.67 on 5 December, with the specimen mended.

## Hunch 5.66: like water (4 December)

Asked for: "how can the colors and transitions be more fluid like water? do research in 11 areas come
back with ideas and implement". Eleven areas were read up on: easing and springs, colour spaces,
typed custom properties, view transitions, scroll-driven animation, entry and exit, SVG filters,
canvas and WebGL, variable-font axes, the principles of fluid interfaces, and the limits (speed and
accessibility). What came of it is below and in `DESIGN.md` under Motion. Nothing a page can do was
taken out. The font and the network are those of 5.61.

- **A new tone lands as a drop and spreads.** The paper used to take a tone everywhere at once. Now
  the tone lands where the writing is (the caret; before anyone writes, the end of the line that types
  itself) and spreads from there until it covers the window, in 1.8 s. The wash is drawn once as a
  small soft-edged disc and only made larger, so nothing is painted while it spreads.
- **The page waits for the drop's edge.** While a drop spreads, each part of the page in the window
  takes the new colour and the new corners when the edge reaches it, not before. The waits are taken
  off when the drop has passed, so hover and focus never wait.
- **Three curves in place of `ease`.** `ease` starts slowly, and a tone that changes again while it is
  still arriving started slowly again at every key. A colour or a level now arrives on a curve that
  is off at once and takes a long way to rest (1.1 s); the drop, the wash and the glow move on a
  spring that just fails to swing; corners go a little too far and come back once. The two springs
  are worked out from the damped oscillator and written as points for `linear()`.
- **The inks mix in OKLab.** A colour gliding between two tones written as `#rrggbb` was mixed in
  sRGB, through a darker and greyer one on the way. The seven inks are now also said in OKLab
  (`--w-joy` and the others), and are mixed there, evenly.
- **The glow is a cloud.** Three soft lobes that thin out with no edge, in place of one disc on a
  straight ramp. It comes in a little small and opens out, breathes, and turns slowly at a pace of
  its own, so it never comes round to the same place. Only the layer moves.
- **One tone leaves exactly as the next arrives,** so the two together never tint the paper further
  than one at its fullest: the contrast table holds in the middle of a change too.
- **The tone is steadied before it is shown.** A tone the page has is kept until another leads by
  more than 0.06, and until it has fallen to 0.26 (it comes in at 0.3). A page that changed at each
  of those flickered.
- **From one page to the next** the old page thins away as the new one comes up, and the name in the
  head stays where it is: a cross-document view transition, on the four pages, the six examples,
  their index and the network check. A browser without it changes pages as before.
- **A part that opens** lets its text come up over 0.6 s. Its height is not animated.
- **Mended:** the home page had no wash and no glow for urgency and sarcasm; its own markup listed
  five tones. It has all seven.
- **Stopped, or less motion asked for:** no drop, no waits, no page transition; colours change at
  once and the glow stands still, as before.
- **Looked into and left out:** SVG turbulence and displacement filters (drawn again on every frame,
  on the processor, with open faults in Safari); water on a canvas or in WebGL (a loop that never
  rests, for a tint of a tenth); gradients animated through typed properties (painted again on every
  frame: the reason the wash and the glow became layers); scroll-driven reveals (the same entrance
  on every section says nothing); animated heights (layout); and mixing along the hue circle, which
  keeps the middle of a change vivid but leaves the screen's range between inks far apart. So the
  accent still passes through a greyish colour for a moment between a blue and a brown.
- Speed: frames as in 5.65 (the longest 17 ms in a headless Chrome at 1280 px and at 390 px wide,
  none over 34 ms, across nine changes of tone). Laying a drop takes 2.5 ms, once for each new tone.
- **claude.ai pages:** Hunch, Hunch Notes, the network check and the Specimen were republished at
  5.66 on 4 December.
- Checks: 75 of 75 in the browser (five new: the drop, no drop when stopped, the tone held, the
  curves, page to page), proofs 2,543 of 2,543, shaping, masters and CoreText as before. Not run in
  Safari or Firefox: what they lack falls back to the page as it was.

## Hunch 5.65: the other sheets (4 December)

Asked for, with 5.64: "continue with all your recommendations". Those were to thin the pages the home
page's treatment had not reached, to set the network check and the six examples as the rest of the
site is, and to try making the network smaller. Nothing a page can do was taken out. The font and
the network are those of 5.61.

- **The specimen shows less at once.** It is 11,332 px tall at 1280 px wide (was 16,339). Every
  demonstration stays in sight. The account of how each one works waits behind a disclosure under it
  ("How it does it", "How this pad works", "How good is it", "Where it fails"): sixteen in all. The
  pad's ten switches are behind one too. In "Moving", the list of what moves stays open and its CSS
  is one press away.
- **The network check is a sheet like the others.** It was a narrow column in the system's font with
  blue links. Now: the name and the links in the head, the title "Does the font add up?", a verdict
  of ruled rows each marked `note`, `pass` or `fail` in a word (not by colour alone), and the first
  fourteen lines each drawn by the font in the feeling it read, with the tones and readings it put
  at 0.25 or more named under it. Every number for those lines is behind a disclosure. The table's
  heading named seven tones over rows of nine numbers (since 5.61); it names the two readings now.
- **The six examples and their index** share the sheet through `examples/examples.css`: the name at
  the left of the head and where you are at the right, a larger title, a rule with a cross above
  each part, and from 981 px up each part's heading in a margin column. The pages' markup changed by
  one line each (the head), so their sources stay as short as they were. The index lists the pages
  as ruled rows in place of six bordered cards.
- **The guide and Hunch Notes** were looked at for the same and left as they are: a chapter of the
  guide is already a sentence, a line to type in and one disclosure, and Notes is a sheet and a bar.
- **A smaller network was tried and not shipped** ([docs/network.md](docs/network.md), "Making it
  smaller"). Dropping small rows from the network in the font gains nothing: its weights are not
  sparse. Training with 27% fewer words and 37% fewer word-order rules read the tuning sentences and
  the held-out everyday sentences as well as before (85.7% and 87.0%, against 85.3% and 87.3%), and
  then failed the hand-written probes, looked at once: `probe7` 89.4% against 91.8%, `probe6` 84.4%
  against 88.4%. It would have taken about 6% off the file. The network is a fifth of the font file;
  the replies are more than half of it.
- **claude.ai pages:** Hunch, Hunch Notes and the network check were republished at 5.64 and again
  with this release. The Specimen page there had stayed at 5.60 and was republished at 5.65.
- Checks: 70 of 70 in the browser, proofs 2,543 of 2,543, shaping, masters and CoreText as before.

## Hunch 5.64: less at once (4 December)

Asked for: restyle the guide, the specimen and Hunch Notes to match the home page; then, of the home
page, "so it's not just flooded with stuff". Mobbin's references for the second: Ada and Framer (a row
of names, one feature showing at a time), Lemon Squeezy and TheyDo (a first screen of one headline,
one line and one button). Nothing the pages can do was taken out. The font and the network are those
of 5.61.

- **The home page shows less at once.** It is 6,028 px tall at 1280 px wide (was 7,983), and 7,741 on
  a phone (was 11,149).
  - *One proof at a time.* "It answers in hairline" and "It feels the line" were eleven rows of sample,
    words and button. Each is now a row of names, and the name pressed shows its proof alone, with a
    larger sample. They are tabs: the arrow keys move between them.
  - *The title sheet* keeps the claim, the line that types itself and the definition, with one button
    and two quiet links beside it.
  - *The head* is the name, six links and "Stop motion". The eleven colour swatches and the switch that
    makes the page follow the writing are at the foot.
  - *The press* keeps the pad, the reading, worry and contrast, and five lines to try. The seven ink
    swatches, "Pull a print", "Misregister" and "Draw this tone" are behind one line, "Pull it apart:
    the seven inks". The slug is at the foot.
  - *The second table* of "By the numbers" is behind a line of its own; "What it gets wrong" keeps four
    rows of six (the other two are in [the network](docs/network.md#where-it-fails)).
- **The guide, the specimen and Hunch Notes are set as the home page is.** The same head (the name, a
  link home, and small dim links), the same sheet, a rule and a small registration cross where a
  section starts, and from 981 px up its heading in a margin column.
  - *The guide* opens with "Learn it by typing." as its claim, then what to do beside the ten chapters,
    numbered and ruled (they were pills). Lines to try are the home page's chips.
  - *The specimen* keeps its great name. Its link row and its facts are no longer in capitals: the facts
    are set as the slug is.
  - *Hunch Notes*: the page you write on is a bed, with a cross outside each corner.
  - *The tone of a line*, in the specimen's pad and in Notes, is a dot in the line's margin, as on the
    press (it was a 3 px rule down the left of the line).
- **Worry and contrast** are shown wherever a page says a tone: under "Reads as" in the guide, as two
  more bars on the specimen's meter, and after the tone in the status line of Notes.
- **Fixed.**
  - The "Try this" buttons under "It feels the line" did nothing (since 5.63): only the first proof
    sheet listened.
  - A margin note with a long tone name put its figure on a second row, onto the note of the next line.
  - Of a whole note that is not being written in, worry and contrast were the sum over all its lines,
    and so nearly always on. They are said of one line (`dist/hunch.js`).
  - The guide said the network agrees with its teacher 87.7% of the time; it says 88.3%, as the README
    does. The specimen said "the eight bars" of a meter that had nine, and now has eleven.
- No sideways scroll on any page at 390, 768 or 1280 px. Every test and proof passes: shaping, plain
  arithmetic 2,543 of 2,543, CoreText 60 of 60 and 660 of 660, masters 94 of 94, and 70 of 70 browser
  checks.

## Hunch 5.63: a title sheet (4 December)

Asked for: the home page did not make clear what Hunch is; follow the README's format more closely,
as a designer would for designers meeting it for the first time. Mobbin's references this time: Aqua
(a headline with the product showing itself directly under it), Frontify (a large statement with a
short definition and an action beside it) and Intercom (text beside a live typing demonstration).
Only the home page changed; the font and the network are those of 5.61.

- **The page opens by saying what it is.** A title sheet stands above the press: the claim, "The font
  that reads what you type.", as the largest type on the page; under it the line that types itself,
  moved up from inside the press and set large, so the font is seen answering, fixing, adding and
  feeling before anything is read; then the README's own sentence, "Hunch is a typeface with a small
  language model and a neural network compiled into its font tables", and three ways in: type into it,
  learn it by typing, and, for type designers, draw a tone. Before, that sentence was small grey type
  far down inside the press.
- **The claim takes the tone of the line under it.** Until someone writes, the page follows the line
  that types itself, so the headline is redrawn in joy, in sarcasm, in hurry as the strip plays.
- **The README's order, section for section.** The press is headed "Type, and it has a hunch"; the
  proof sheet is two sections, "It answers in hairline" (with a new row, "Replies in kind") and "It
  feels the line"; "Draw a tone" follows the tones; "What is inside" is "There is no model in the
  room" and opens "A font cannot run code", with a table of the four font tables, what each holds and
  what comes out; "By the numbers" is new; "Get it" is "Put it on a page".
- **By the numbers** shows the README's table, read from `README.md` when the pages are built
  (`tools/specimen.py`), so the page and the README cannot disagree.
- **"Type into it"** scrolls to the press and puts the caret at the end of the pad.
- **Fixed:** the longest sample on the proof sheet lost its last letter in windows about 1000 px wide
  (since 5.62). A sample is now sized so that it stands whole there too.
- No sideways scroll at 390, 768, 1000 or 1280 px; one `h1`. Every test and proof passes: shaping,
  plain arithmetic 2,543 of 2,543, CoreText 60 of 60 and 660 of 660, masters 94 of 94, and 70 of 70
  browser checks.

## Hunch 5.62: the sheet, set wider (4 December)

Asked for: make the website better in all areas, in the same design, with references from Mobbin. The
references: Jasper's font specimen (a label and details beside each sample), Aave's typography section
(the heading at the left, its matter at the right), In Common With's sample rows, and Family's quiet
footer. Only the home page changed; the font and the network are those of 5.61.

- **Margin heads.** From 981 px up, a section's heading stands in a margin column and stays in sight
  while its matter passes, as a line's tone stands beside the press. The right half of each section,
  empty before, is where the matter now is.
- **The readings, said under the reading.** Below "reads as", one quiet line: "also read, and not
  drawn", then worry and contrast, each with a small bar and a figure. A phone has no margin, so until
  now it showed the two readings only in the drawing of the network.
- **Two more pulls on the proof sheet.** "Notices worry" and "Hears two feelings": each a live pair
  that opens alike, with a small tag after the line the font reads that way. A screen reader hears of
  each sample whether the reading is made ("worry", "no worry"), since the twin is the point.
- **Draw a tone.** The opening is one question and a short paragraph, where it was ten large lines.
  Each separation names the pen that draws it.
- **What it gets wrong** is ruled like the proof sheet, with two failures of 5.61's readings added: a
  "but" that turns nothing ("Everyone but Sam has signed" reads as two feelings) and a plain "what if"
  ("what if we had pasta tonight?" reads as worry).
- **Smaller things.** The three steps of "What is inside" stand abreast, and its count of sentences
  comes from the build (74,279; the page said "about 60,000"). The snippet in "Get it" has the width of
  its column and no longer scrolls sideways. The sheet has a foot: the name, the colophon, and the way
  back to each part. At a tablet's width the drawing of the network was three times the page's scale;
  it is now no wider than 30rem. A sample on the proof sheet is sized by its own column, so the longest
  one always stands whole.
- No sideways scroll at 390, 768, 1000 or 1280 px. Every test and proof passes: shaping, plain
  arithmetic 2,543 of 2,543, CoreText 60 of 60 and 660 of 660, masters 94 of 94, and 70 of 70 browser
  checks. The first two runs failed one of them, rightly: a plain sample in a new row said nothing to a
  screen reader.

## Hunch 5.61: worry and contrast (4 December)

Asked for: better training, and more categories for the network to read, while keeping it very light.

- **Two readings beside the seven tones.** The network has nine outputs now. Worry (unease about what
  may come, or dread of an answer) and contrast (two opposed feelings in one line) are read by the font
  and draw no letter: each has an axis (`NWOR`, `NCON`) and a probe, and no face. An output costs one
  row of the `avar` table; a face of its own would have cost about 0.4 MB of `gvar`.
- **On the pages.** The margin of the press names them under a line's tone, from a half up. The drawing
  of the network has two rows for them under the tones. `Hunch.net.reads(sums)` returns the two, every
  attached line carries `data-hunch-worry` and `data-hunch-contrast` where the font reads them, and
  `onMood` is told them. `Hunch.net.tones` is still seven: nothing that draws by tone sees a reading.
- **A ninth round of lessons** (`tools/teach.py lessons7`): 4,534 lines. 1,420 worried questions and
  449 worried lines with no question, each with a plain twin that opens the same way; 449 lines with two
  opposed feelings, each with a twin whose "but" turns nothing. 3,874 are trained on; the rest are
  lines whose mood the two teachers read differently.
- **Jev teaches both readings** (`tools/teach.py reads`): asked of each of some 88,000 lines whether it
  is worried and whether it is mixed. On the new probe below it agreed with the hand labels on 140 of
  141 lines. Where a lesson's writer meant a reading, the two are averaged, as for sarcasm. An output
  nobody said anything of passes no error back (`tools/net_core.c`).
- **Measured once on a new sealed probe** (`data/net/probe8.txt`: 141 lines written by hand before the
  outputs or the lessons existed). Worry: right on 86.5% of the lines; 37 of 45 worried lines found, 5
  of 36 plain ones called worried. Contrast: right on 92.9%; 30 of 30 found, 10 of the 30 lines with one
  feeling or none called contrast. On 2,543 held-out everyday lines, against Jev: worry F1 0.81,
  contrast 0.67. Before Jev was asked of every line (worry taught from the lessons alone), those were
  0.41 and 0.36.
- **The seven tones held.** Everyday sentences 88.3% (was 87.7%; shipped 88.6%, was 88.1%). Shipped:
  the sealed chat probe of 5.57 92.7% (was 81.8%), the sixth probe 90.9% (was 78.8%); over six
  trainings the worried questions of round eight 82.3% (was 69.7%). Sarcasm F1 0.900 (was 0.901) and
  negations 84.3% (was 85.2%) over six trainings, inside the spread between them. Fourteen hidden units
  in place of twelve gained nothing, so twelve stay.
- **Still wrong.** Which of two opposed feelings a line ends on: mood agrees with Jev on 10 of 21 such
  lines of the probe. And contrast is heard in a third of the probe's lines with one feeling or none,
  a "but" that only leaves something out among them ("everyone but Sam"): the network sees words and
  their near neighbours, not what the word is doing.
- 8,477 words with weights (54 more), 14,227 corrections for word order, 42 axes (two more). The web
  font is 1.62 MB (was 1.64). Every test and proof passes: shaping, plain arithmetic 2,543 of 2,543
  over all nine outputs, CoreText 60 of 60 and 660 of 660, masters 94 of 94, and 70 of 70 browser
  checks (one more: the readings). Two runs straight after a rebuild failed the timing check of a
  line's clock steps, the flake seen on 5.58 and 5.60; the same check passes on the next run.

## Hunch 5.60: a cleaner press (4 December)

Asked for: fix how the site looks, with ideas from Mobbin. The references (Grammarly, Fabric, Jasper,
Canva and other writing tools) show one ink for what was written, suggestions in a quieter voice, and
notes in the margin beside the sentence they are about.

- **No more doubled lines.** The seven ink passes sat a hair off register behind every line of the
  press, so each line read as a smudged double of itself. At rest they are no longer shown: the
  letters themselves take the tone. Misregister still lays the seven inks on and slides them apart,
  and pressing an ink turns it on.
- **The margin names the tone.** Beside each line, the tone it reads strongest (from a quarter up),
  with its colour and its strength, level with the line and moving with it. On a phone there is no
  room; the reading under the press says it for the line being written.
- **The reply holds together.** The hairline the font answers in is 38 units (was 30; Bold 50, was
  42), so a reply at text size no longer breaks into dots.
- **The press's focus ring** stands clear of the letters instead of touching them.
- The web font is 1.64 MB. Every test and proof passes: shaping, plain arithmetic 2,543 of 2,543,
  CoreText 60 of 60 and 660 of 660, masters 94 of 94, and 69 of 69 browser checks (a second run
  failed one timing check, a line's clock steps within a turn, the same flake seen on 5.58).

## Hunch 5.59: the text face redrawn, the faces refined (3 December)

Asked for: a refinement pass on the weakest of the seven tone faces; then, "I don't like how the font
looks", a real improvement to the letters, starting with the text face.

- **The text face**, which every tone face is drawn from:
  - **Joins**: where an arch or a bowl leaves a stem alongside it (n, m, h, a, b, d, p, q, u, r, g),
    the stroke is drawn up to 42% thinner, so the crotch stays light and the letters stop going dark
    where strokes meet. Strokes that meet square on (the foot of an i, the arms of E) keep their
    weight. Found on the skeleton (`meeting` in `src/pens.py`), so every face has it.
  - **Ends**: the end of a curve (c, e, s, a) is cut at 16°, its outer side the longer.
  - **Contrast**: horizontal strokes are 78% of a stem (was 88%), and round letters a little
    squarer.
  - **r** has a top serif and a foot, as i and l have, so it fills its cell; its arm ends sooner.
  - **y** ends in a short hook to the left instead of a straight stick.
- **Every regular glyph is drawn by the same pen**: accented letters, symbols, the word-list mood
  sets and the volume ramps were still stroked by the old engine, so they would not have matched.
  Now é matches e. Only the hairline voice of the replies keeps the old engine.
- **Fear's tremble** shook each curve handle on its own, which kinked tight curves; a whole curve
  now shakes together, and an end that sits on another stroke stays on it.
- **Bold**: dots were drawn at Regular size by the pens since 5.58; they grow with the weight
  again.

- **Sarcasm**: z, Z, 7 and 2 were nearly all hairline, because the tilted pen drew one diagonal thin.
  The pen is now upright and squarer (`p` in `src/pens.py`), so diagonals stay nearly as heavy as
  stems, as in a Didone, and never heavier.
- **Calm** read too close to the text face. It is now a broad nib at 30° with tapering ends: thick
  and thin by direction, wider, a little lower.
- **Joy** read too close to anger (both heavy). It is rounder, a little wider and taller, and its
  letters bounce: each letter is lifted or dropped by up to 34 units, the same wherever it stands.
- **Fear** reads apart from sadness: narrower, leaning back further, and it trembles more.
- **Two flaws in every face but the default, fixed**: letters cut flat at the baseline or x-height
  (v, w, x, y, z) were cut at the text face's x-height, so joy's v was 65 units shorter than its o
  and sadness's v 64 taller. They are now cut where each face puts those lines. And round or spiked
  ends reached past the end of the stroke, so joy's stems stood up to 58 units below the baseline;
  each such stroke is now drawn shorter, so its end lands where the text face's flat end does. Only
  ends at those lines: an end in the open, like the arm of an r, keeps its length.
- The web font is 1.64 MB (was 1.65). Every test and proof passes: shaping, plain arithmetic 2,543
  of 2,543, CoreText 60 of 60 and 660 of 660, masters 94 of 94 read back, and 69 of 69 browser
  checks. CoreText draws every face without seams where strokes overlap.

Asked for: each tone, at full strength, should turn the font into a different typeface, not the same
letters a little heavier or leaning.

- **Eight pens** (`src/pens.py`, new): the default face and one per tone. Each draws the letters'
  centre-line skeletons again with a pen and proportions of its own: joy a round heavy pen with a
  taller x-height; calm a broad nib at an angle, thick and thin by direction; anger a square black
  pen with spiked ends; sadness a tapering hairline with a small x-height that sags; fear a thin
  narrow pen that leans back and trembles; urgency a condensed hard italic; sarcasm thick stems,
  hairline bars and ball ends. Tones still add, so a mixed line is drawn between pens.
- **How they stay one variable font**: the strokes are no longer merged into one outline (a union
  gives a different outline for every pen). Each stroke is its own contour, expanded by a rule that
  gives the same points whatever the pen, with the overlaps flagged. The curves of all eight faces
  are turned into TrueType curves together, so every face has the same points in the same order:
  checked for all 94 letters that tones draw.
- **The default face is the drawing of 5.57.** A drawing in `design/masters/` still takes the place
  of a generated face; `design/reference/` now holds the pen faces, and `tools/masters.py check`
  reads back 94 of 94.
- **Seen**: Chrome draws every face cleanly at full and half strength, and CoreText (macOS) draws
  them all without seams where the strokes overlap.
- **Limits**: the faces share their skeletons, so a letter keeps its structure in every tone (the
  `a` keeps two storeys), and every letter is still 600 units wide.
- The web font is 1.65 MB (was 1.61). Every test and proof passes: shaping, plain arithmetic 2,543
  of 2,543, reading in two pieces, CoreText 60 of 60 and 660 of 660, and 69 of 69 browser checks.
  One timing check (a frame, or a line's steps in a turn) can fail on the first run after a
  rebuild while the browser takes the new font in; it passes on the runs after.

## Hunch 5.57 (3 December)

Everything below, back to "Ready to open the source", in one release: the website became a print bed
that follows the writing in all seven tones, and the network learned to read the way people chat.

- **What it reads now**: swearing and insults (58 words, never suggested); chat slang (51 words, never
  suggested); 96 more misspelt feelings, read as their fix, with word order (so "dont" negates);
  words in capitals, as the words plus one shout; stretched letters ("noooo" is no); emoticons, one
  glyph of each kind; a turn on "but"; worried questions. A word it does not know is no longer read
  as a short word it starts with ("Nazareth" was "na").
- **Lessons**: 7,217 new labelled lines in five rounds (swearing, slang, capitals, a fourth
  round of sarcasm in chat registers, and worry, "but" and emoticons).
- **Training**: repeatable (the same sentences give the same network), with a margin of error printed
  for every set and the hand-written sets pooled.
- **Measured**: everyday sentences 88.1% (give or take 1.4; 5.56 shipped 87.7%). A seventh probe of
  everyday chat writing, written by hand for this release and measured once (`data/net/probe7.txt`):
  81.8% (give or take 10.2), where the word lists of version 4 read 30.9%. By kind it gets
  misspellings, slang, sarcasm in chat and plain lines all right; capitals, emoticons, swearing and
  warm lines 5 of 6; "but" and worried questions only 1 of 4. Those two are what to teach next.
- The web font is 1.6 MB. Every test and proof passes: shaping, plain arithmetic 2,543 of 2,543,
  reading in two pieces 13,181 of 13,181, CoreText 60 of 60 and 660 of 660, and 69 of 69 browser
  checks.

## Emoticons, stretched letters, "but", worried questions (3 December)

Asked for: close the four gaps the chat probe still showed. A sixth probe was written by hand first
and kept sealed (`data/net/probe6.txt`, ten lines of each kind).

- **Stretched letters** (`READ_STRETCH` in `src/build.py`, under `ss07` like `CAPS`): a letter typed
  three or more times in a row is read once, so "noooo" is no and "yessss" is yes. A double letter
  is left alone ("good"). Ligatures, in two passes, with no deleted glyphs.
- **Emoticons** (`READ_EMO`): each kind (smile, laugh, sad, cry, wink, tongue, unsure, love, broken
  heart, shock, angry, flat) is one glyph with a weight of its own when the font reads a line. A
  time ("12:30") and a link ("https://") hold none. Where the font draws, its faces are drawn as
  before. Before this, ":)" and ":(" read the same.
- **"but"** (`src/net.py`): a word up to four words after "but", "though" or "although" carries a
  correction of its own (`>word`), as a negated word does (`~word`). Font rules and Python twin
  come from one helper. `dist/hunch.js` now reads four words back (`SPLIT`), and `tools/prove.py`
  stops if that is ever shorter than word order reaches.
- **Lessons**: `tools/teach.py lessons6` wrote 1,903 (847 worried questions with plain twins, 646
  pairs turning on "but" with the halves swapped, 410 messages with emoticons), judged by Jev; round
  8 in `tools/train.py`.
- **Two slips the proofs caught**: `tools/train.py` filed the new `>word` rows under words, not word
  order, so the font did not compile them (it disagreed with plain arithmetic on 58 of 2,543
  sentences). And a window of three words was too short for a four-word rule (9 lines read in two
  pieces differed). Both are fixed; every proof agrees again.
- **Measured** on the sealed probe: the font change alone gave 63.6%; after training, 78.8% for the
  network in the font, 82.3% averaged over six trainings. Emoticons went from 66.7% to 88.9%,
  worried questions from 66.7% to 77.8%, "but" from 28.6% to 57.1%, and stretched letters reached
  87.5% from the font change alone. Each kind has nine or fewer lines that Jev is sure of. Everyday
  sentences: 88.1%. Averaged over six trainings: warm messages +4 points, lines in capitals +5, the
  chat probe 77% to 84%, hand-written sarcasm within a point.
- Checks: `tools/shape.py --test` adds six; the CoreText sample leads with four more fixed lines.
  CoreText 60 of 60 and 660 of 660, the check page 311 of 311. The browser suite passed on a
  rerun: one first run had a single 167 ms frame while typing, and the next ran at 60 frames a
  second, longest 17 ms.

## Steady trainings (2 December)

Asked for: a network that stops swinging from one retraining to the next. There were two causes.

- **Training was not repeatable.** The rule for unknown words (`UNKNOWN` in `src/build.py`) split only
  the words the network had given a weight. So every training changed the font that the next
  training read through, and two trainings of the same sentences gave two different networks.
  It now splits every word glyph, whole word or known start, by the same length rule, whatever the
  weights. Trained twice on the same sentences, the weights now come out identical. (A first try
  that used the vocabulary alone missed known starts such as "na", and `tools/shape.py --test`
  caught "Nazareth" reading as "na" again.)
- **The hand-written sets are small.** 57 lines carry a margin of error of about six points, so
  swings of five meant little. `tools/train.py` now prints each set's margin ("give or take", a 95%
  interval), and pools the three hand-written sets of sarcasm (148 lines) and of sincere lines (66).
- **The network now in the font** reads everyday sentences at 87.7% (give or take 1.4), pooled
  hand-written sarcasm at 81.1% (give or take 6.3), and pooled sincere lines at 86.4% (give or take
  8.3). Averaged over six trainings, every set is within a point or two of before. Lines in
  capitals read 91.3% and the chat probe 81.6%.
- Every test and proof passes: shaping, CoreText 60 of 60 and 660 of 660, the browser check page 307
  of 307, and 69 of 69 browser checks.

## A fourth round of sarcasm (2 December)

Asked for: win back the sarcasm the last three rounds cost. Most of the misses were sarcastic lines
read as joy: in about a third of them the network saw the sarcasm, but the pleasant words carried the
mood. The swearing, slang and capitals rounds were mostly sincere lines full of glad words and
exclamation marks.

- `tools/teach.py lessons5` wrote 1,779 lines (886 sarcastic, 893 sincere twins that open the same
  way) in the registers of those rounds: chat style, capitals for stress, a mild swear word, short
  deadpan replies, a one-word reaction, a reply in a chat. Jev judged them. They are round 7 in
  `tools/train.py`, with two held-out sets of their own.
- **Measured over six trainings each** (before -> after):
  - hand-written sarcasm: 69.9% -> 75.4% (first set), 75.5% -> 77.9% (second), 91.2% -> 94.4% (third)
  - hand-written sincere lines: 86.5% -> 88.9%
  - everyday sentences: 87.5% -> 88.0%
  - the larger model's sarcasm: 86.2% -> 84.8%
  - chat slang: 76.6% -> 74.0%
  - warm messages: 73.7% -> 72.4%
  Trained with and without the round on the same font, the first hand-written set is 75.1% and
  75.7%, so most of its recovery comes from the distilling step, not the lessons. The network in
  the font reads 75.4% of that set (it was 66.7%), its everyday sentences hold at 88.0%, and new
  sarcasm in chat registers reads 82.9%.
- Every test and proof passes: shaping, CoreText 60 of 60 and 660 of 660, the browser check page 307
  of 307, and 69 of 69 browser checks.

## Words in capitals are read as words (2 December)

Asked for: capitals next. The font read a word in capitals as a row of capital letters, not as the
word: "I AM SO HAPPY" read as nothing, "THANK YOU SO MUCH" as fear, and all six lines in capitals in
the chat probe were wrong.

- **`CAPS`** (`src/build.py`) is a substitution under feature `ss07`. The measuring bench, training,
  CoreText and every page that reads a line turn `ss07` on; drawing never does. Inside a word, a
  capital after a letter reads as its small letter, so "HAPPY" is built and weighed as "happy", with
  word order and negation ("DON'T DO THAT" negates). The first capital of the word becomes a twin
  (`A.up` to `Z.up`, and their `.init` forms) that carries one learned weight for shouting, once a
  word. Nothing changes where the font draws, which `tools/shape.py --test` checks.
- **Lessons in capitals**: `tools/teach.py caps` wrote 865 lines typed in capitals across every mood,
  labelled by Jev; they are round 6 in `tools/train.py`. Training now shapes with `ss07`, as the
  bench does.
- **Measured**: lines in capitals, held out, went from 56.5% (the font change alone) to 82.6%. The six
  capitals lines in the probe went from 0 to 6, and the chat probe as a whole from 65.3% to 79.6%.
  Everyday sentences hold at 88.0%. Hand-written sarcasm fell: 74.9% to 69.9% averaged over six
  trainings, and 71.9% to 66.7% for the network in the font. Trained with and without the
  capitals lessons on the same font it is 71.4% and 72.5%, so the swing comes from distilling, not
  the lessons; over this session's trainings it has gone from 79.0% to 66.7%, which needs a round of its own.
- **Proof**: `tools/prove.py` now puts seven fixed lines (capitals, a misspelt negation, swearing,
  slang, an unknown word) first in the sample the CoreText check reads. CoreText agrees on 60 of 60,
  and Chrome's check page on 307 of 307. All 69 browser checks pass.

## Chat writing: misspellings, missing apostrophes, slang (2 December)

Asked for: the trainings that were missing. A hand-written probe of everyday chat writing
(`data/net/probe5.txt`, 54 lines) agreed with Jev on only 55.1% of the lines Jev was sure of. All
capitals scored 0 of 6, misspelt feelings 0 of 6, chat slang 4 of 8 and missing apostrophes 3 of 6.
This round fixes the cheapest of those.

- **Misspelt feelings**: 96 common misspellings of feeling words ("hapy", "angy", "terible") joined
  `data/typos.txt`. The font marks each with a wave, offers the fix, and the network reads it as the fix.
- **Misspellings in word order**: a marked misspelling now counts as its fix for the rules of word
  order (`NODE` in `src/net.py`). "dont" negates the words after it as "don't" does.
  `tools/shape.py --test` checks that "I dont like it at all" adds up exactly as "I don't like it at
  all", and two more pairs.
- **Chat slang**: 51 words and interjections ("omg", "smh", "idk", "pls", "ugh", "yay";
  `data/slang.txt`) are known and never suggested. `tools/teach.py slang` wrote 757 lessons in them
  across every mood, and Jev judged them. They are the fifth round of lessons in `tools/train.py`.
- **Building**: with the misspellings in the word-order rules, the GPOS lookup list outgrew its 16-bit
  offsets. Each set of word-order corrections is now one subtable, where it was hundreds
  (`values()` in `src/net.py`). Same values, same results; build time is unchanged (about 100 s).
- **Measured**: the probe went from 55.1% to 61.2% with the font change alone, then 65.3% after
  training. Chat slang went from 4 of 8 to 7, misspellings from 0 of 6 to 3, missing apostrophes
  from 3 of 6 to 4. Everyday sentences went from 87.2% to 88.0%. Averaged over six trainings,
  sarcasm is up about a point and warm messages down about four (a set of 38 lines).
- Still to do: capitals, emoticons, worried questions, and "but". The web font is 1.61 MB.
- Every test and proof passes: shaping, CoreText 60 of 60 and 660 of 660, and 69 of 69 browser
  checks.

## The network reads swearing (1 December)

Asked about: why "What the hell is happening you bitch!" read as joy 30. The font knew no swear word.
"bitch" counted for nothing, "you" and "!" lean warm, and "hell" was the only anger it saw. It now
reads anger 76.

- **58 swear words and insults** (`data/swearing.txt`, no slurs) are in the font's vocabulary: each
  gets a glyph and a weight, and none is ever suggested. No completion and no next word leads into
  one (`silent_words` in `src/model.py`), so "bitc" gets no reply while "thank y" still gets "ou for".
- **Lessons in swearing**: `tools/teach.py swearing` had the larger model write 1,913 lines that
  swear in every mood. The first pass was half friendly, and its exclamation marks were all glad,
  so the network took "what the hell" for joy. A second, hostile pass (`swearing 36 hostile`)
  balanced it. Jev judged every line, and 40 hand-written lines were kept sealed for measuring
  (`data/net/probe4.txt`).
- **Word order**: `tools/order.py` counts every round of lessons now and keeps 12,000 pairs, up from
  10,000 from the first two rounds. "hell yeah" (joy 87) and "what the hell" (anger) now read
  apart, and the pairs sarcasm leans on are kept.
- **Measured** (the network in the font, before and after): everyday 87.9% to 87.2%; held-out
  swearing 75.0% to 88.9%; sealed hand-written swearing, hostile 78.6% to 100%, friendly 54.5% to
  90.9%, other moods 53.8% to 84.6%; warm messages 71.0% to 76.3%. The cost is sarcasm: the larger
  model's 88.3% to 86.1%, the first hand-written set 79.0% to 71.9%. Averaged over six trainings,
  sarcasm by hand goes from 75.7% to 74.0%, so most of that drop is which network was kept. Details
  in [docs/network.md](docs/network.md#the-lessons).
- The web font is 1.58 MB, up from 1.54 MB (the extra word-order pairs and the new words).
- Checks: `tools/shape.py --test` adds six (no completion into a swear word; a swear word counts in
  the line). Every test and proof passes: CoreText 60 of 60 and 660 of 660, and 69 of 69 browser
  checks. One check, "a line takes the steps of its grain in one turn", failed once on timing
  (43 settings at 24 steps) and passed on the two runs after it.

## A word the font does not know is not read as a word it starts with (1 December)

Asked about: why "I am watching Jesus of Nazerath" read as anger 39. The cause was not "Jesus" (on its
own it read nothing) but "Nazerath". The font builds the rest of a word into one glyph, letter by
letter, and where no known word goes on, that glyph stopped at the longest known start. "Nazerath",
"Nazareth" and "Nazi" were all read as "na" ("na, I'm good"), which the network learned as dismissive
(anger 37, sarcasm 27). In the same way "Madison" read as "mad" (anger 35) and "Sadie" as "sad"
(sadness 45).

- **The rule** (`UNKNOWN` in `src/build.py`, run right after the word is built): a word with a weight,
  or a part in word order, that is three letters or fewer goes back to one glyph per letter when more
  letters follow it; a longer one does when four or more letters follow. So an unknown word adds
  nothing, while a short ending still reads as its start ("happyish" is "happy"). An apostrophe or a
  digit is no letter here. Training reads lines through the same glyphs (`tools/train.py`), so nothing
  else had to change, and the weights are the same.
- **Measured through the new font, with the same weights**: no set gets worse and three get better.
  Everyday sentences went from 87.7% to 87.9% agreement with Jev, sincere twins from 82.3% to 83.0%,
  and twins that differ by a deciding word from 77.7% to 79.0%.
- `tools/shape.py --test` checks five lines for it (Nazareth, Madison, Sadie, watchtower, happyish).
  Every other test and proof passes: shaping, the network's arithmetic in HarfBuzz and in CoreText
  (60 of 60 sentences), the replies in CoreText (660 of 660), and 69 of 69 browser checks.
- Not this rule: "a nap on the sofa" reads sarcasm 34 because the network knows "nap" and its learned
  weight leans sarcastic. That is a weight, not a misreading of the word.

## The whole page follows the writing again, in all seven tones (1 December)

Asked for: the original feel, where the whole page changed and its letters updated with the line
being written. The new press had lost some of it. The headline had shrunk to a small running head,
the large line "Write a line. Watch the letters change" was gone, and only two lines on the page
still took the mood. The page also followed only five moods, so the line it opens with (sarcasm, 100
out of 100) left it plain.

- **24 lines now follow**: the headline (larger again), the reading line, the network's heading,
  every section heading and lede, the proof-sheet names, the three steps of "What is inside" and the
  "Get it" subheads. When typing pauses, the font's own network redraws each of them with the twelve
  hidden sums of the line being written, as hunch.js does for the line itself. So they take the line's
  whole mix of tones. Where a browser cannot run the network in the font, the script sets the seven
  tone axes instead. Widths never change, so nothing moves aside.
- **Seven tones, not five**: urgency and sarcasm are in the colour table (`tools/colours.py`), and
  the page follows them as it follows the others: paper wash, glow, accent, corners (1px for urgency,
  0.4em for sarcasm). `src/follow.js` lets any of the seven lead. Hunch Notes and the guide pass it
  sarcasm too. Their large lines, which take a mood through the font's features, draw urgency and
  sarcasm on those tones' axes.
- The build's contrast check covers the two new tones in every colour variation, and so does the
  browser check (275 looks); every pair passes. The follow check now types a sarcastic line too.
- Browser checks: 69 of 69 pass.
- Fixed: once someone has written in the pad, the line that types itself at the top no longer steers
  the page when the pad is left, and going back into the pad takes its line again at once. Before, the
  head of the page could say "sadness" (from the top line's "sad, not happy") while the pad read anger.

## The press: the home page as a print bed (1 December)

Asked for: a more creative interface and experience. Chosen direction: "The Overprint", for type
designers first, so that the page delights and then gets shared.

- **The home page is a print bed** (`src/site.html`): registration crosses at its corners, the line you
  type as the key plate, and behind it seven translucent ink passes of the same line, one for each tone.
  The font draws each pass at that tone's full strength and lays it on as strongly as the network read
  it. Where passes overlap they multiply (on dark paper they add light). Tones never change a letter's
  width, so every pass lands in register, a hair off at rest, the way a real pull does.
- **The pass strip**: seven ink swatches under the press, each a patch of its ink at the strength the
  line under the caret was read, with its value. Press one to lift that pass or lay it on again.
- **Misregister** slides every pass its own way, so each tone's letter shapes stand apart from the key.
  It uses transforms only, so nothing reflows.
- **Pull a print** makes a link that opens the page with your lines on the press. The lines live in the
  link itself and are not sent anywhere. Phones share it; desktops copy it.
- **Draw this tone**: the button is named after the tone the line reads ("Draw sarcasm") and leads to a
  new section showing the seven separations ("Hamburgefontsiv" in each tone at full strength), with that
  tone's row marked. Two new files are built with the site: `site/draw.html`, a brief for type designers,
  and `site/hunch-masters.zip`, the default letters as a UFO, to draw a tone in Glyphs, FontLab or
  RoboFont. The brief takes the site's colours (`tools/colours.py`), including the one a reader picked.
- **The examples** (`examples/`) take the site's look: the colours from `tools/colours.py` (white, and
  night for dark; on the website, every variation and the one a reader picked), Hunch for the page's
  own text with its features off, and the site's 2px corners. The lines the font works in still speak.
  `tools/specimen.py` keeps the colour block of `examples/examples.css` in step with the colour table.
  Example 6's input stays in the system's sans serif on purpose: it shows the box is plain text.
- **`DESIGN.md`** records the design system as shipped: tokens, type, the press and its passes, the
  pass strip, and the rules that keep the passes in register and typing fast.
- **The network column** stays beside the press. Its key-by-key graph now opens already drawn, with the
  opening line typed out key by key, and the names at the line ends no longer overlap.
- **On a phone** the links and the colours are one sliding row each, so the press starts in the first
  screen (at 386 px, down from about 690). The bed's margins are narrower, so the opening line's whole
  reply fits at 375 px.
- **Fixes**: the old home page listed only six tones in its reading and never named sarcasm; it lists all
  seven now. The
  urgency ink is darker (`#c2410c`) so that it passes contrast. Two samples in "What it does" were printed
  on top of each other; they now sit on rows of their own. The slug's separators had lost a space. A
  screen reader used to hear three regions change on every key; it now hears one reading after the
  writer pauses.
- **Speed**: the passes are laid on after the typed letter is painted, and each pass lays out and paints
  on its own (`contain: strict`). Typing runs at 60 frames a second; the longest frame is 17 ms.
- Browser checks: 69 of 69 pass.

## A place to start, and the network as categories (1 December)

Asked for: an environment a new user can follow, understand, use and try, that works; and the
network's look, showing what category a line reads as, not just its words, with line graphs.

- **The network shows its category** (`src/netfig.js`, shipped as `dist/hunch-netfig.js`): the
  strongest tone is named in bold, urgency and sarcasm have colours of their own, and the corner card
  leads with what the line reads as ("Reads as sarcasm 95, with anger 61"). It listed only six tones
  before: sarcasm never showed in its summary. New, `HunchNetFigure.timeline()`: each of the seven
  tones as a line over the last 40 keystrokes, named at its end with its value, the leading one drawn
  heavier. It is in the corner card, and in the guide's tone chapter with the full network figure.
- **The guide's tone chapter** draws the network reading the line (words, hidden units, seven named
  tones), the line graph under it, and "Reads as ..." above. Its examples are lines the network reads
  clearly (calm 72, sadness 74, fear 80, urgency 98, sarcasm 100), and it shows one it gets wrong.
- **`make play`** (`tools/play.py`): one command makes the pages if they are missing, serves the project
  on this machine with a start page (the guide, the five pages, the examples, the docs) and opens it; the
  model bridge of `tools/serve.py` comes along, off without a key.
- **`make doctor`** (`tools/doctor.py`, standard library only): checks Python, the packages, the fonts
  and their glyph map, the pages, Node, Chrome, swiftc and the key, and prints the fix for each miss.
- **Examples** (`examples/`): six small, commented pages, each one way to use Hunch: the font alone; one
  tag; colour by mood; a chat box; the network drawn; the font read back from code. On the website too
  (`site/examples/`, made by `tools/specimen.py`).
- **A fresh clone works without building the fonts**: the tools read the glyph map from `build/`,
  which only a build here makes. The build now also writes `dist/hunch-meta.json` beside the fonts, and
  the tools fall back to it; `tools/specimen.py` and `tools/film.py` make `build/` when it is missing.
- **Getting started** (`docs/getting-started.md`): four paths (try it, run it, use it, build it), each
  step with what you should see, and a table for when something does not work. The README opens with
  "New here?"; the specimen and the network check link the other pages.
- **Browser checks**: five more (the guide's network and line graphs; the examples load without
  errors; Tab in example 2; sending in example 4; the network in example 5).

## Docs you type into (1 December)

Asked for: better docs for interacting with Hunch, so that reading them means trying it.

- **The guide** (`src/guide.html`, built by `make pages` into `guide.html` and `site/guide.html`): ten
  chapters (words, the next word, sentence ends, questions, sums, spelling, tone, voice, replies in
  kind, and reading the font back), each with a live line set in Hunch to type into, things to try one
  click away, a Take button for phones, the reply repeated as text with what Tab would make of the line,
  and how it works underneath. The tone chapter has a meter of all seven tones; the builders' chapter
  shows what a script reads back (`Hunch.read`, the network's sums and tones) as you type. The page
  follows the writing, as the website does, and the network's corner card watches the line in use.
  The website links to it. Three new browser checks (`tools/browser_check.mjs`, 64 in all, all passing):
  every chapter's line answers, Tab takes a reply, no script error; and the guide joined the phone-width
  checks, which caught its links and toggles at 21 to 22 px tall (now 28 px and more). Checked by hand in
  Chrome too: Take and "Fix every wave" work, and the clock answer comes from the page.
- **The tour** (`docs/tour.md`): the same chapters on paper, every reply shaped from the font.
- **Using Hunch** (`docs/usage.md`): options and the script API as tables, the CSS hooks, and recipes
  (a Take button for phones, colour by mood, the tones in code, a cut-off reply in words, proofreading).

## A README drawn by the font (30 November)

Asked for: a README as creative as the project.

- **The pictures are the font.** `tools/readme_art.py` (`make art`) shapes text with HarfBuzz and writes
  each glyph's own outline from `dist/Hunch-Regular.ttf` into SVG, once per outline, with the typing
  animated in CSS: the logo (`Hun` is typed and the font guesses `ch`, its own name), a conversation
  (questions answered, a word finished, a sentence closed, a misspelling fixed with its red wave, Tab
  taking each reply), the seven tones at full strength moving on the font's own clocks, and a sign-off
  (`this is amazing!` gets `glad to hear it.`). Light and dark versions; a reader who asks for less
  motion sees the last frame. 30 to 245 KB each.
- **The README** was rewritten around them, and every example in it was shaped with the font first.

## Ready to open the source (30 November)

Asked for: the project prepared as a high-quality open-source repository, structure and docs.

- **Licenses**: the fonts under the SIL Open Font License 1.1 (`OFL.txt`), everything else under
  MIT (`LICENSE`). The fonts' name tables now carry the OFL description and address (rebuilt: 404 of
  404 font tests pass). `FONTLOG.txt` as the OFL asks.
- **Documentation**: the 1,000-line README is now a short front page, and its content moved,
  whole, into `docs/`: how it works (new, with a diagram), using Hunch, what the font knows, the
  network, speed and memory, limits, building and training, tests and measures (new), project
  layout, and before version 5. Stale statements were corrected on the way (seven tones, not six;
  Safari and Firefox are checked; the `NSAR` axis and the U+E007 probe). Every example on the front
  page was shaped with the font and says what the font says.
- **Taking part**: `CONTRIBUTING.md` (claims come with numbers; held-out data stays held out),
  `CODE_OF_CONDUCT.md`, `SECURITY.md` (private reporting; what is in scope, each claim checked
  against the code), `CITATION.cff`, issue and pull-request templates.
- **Tooling**: a `Makefile` (`make setup`, `fonts`, `check`, `pages`, `coretext`, `browsers`, `probe`),
  `.env.example`, `.gitignore` (the key, `build/`, and the pages `tools/specimen.py` makes),
  `.gitattributes`, `.editorconfig`, `package.json`, and `tools/check_docs.py`, which checks every
  relative link and anchor in the docs. CI (GitHub Actions) builds both faces from source and runs
  the font tests, the proofs, the docs check and a syntax check of `hunch.js`.
- **Privacy**: an account name was taken out of this changelog.

## 5.56: the guesses know where a sentence ends (30 November)

Asked for: tabbing through guesses should give a sentence with structure, not random words. The
guesses never knew where a sentence stops, so taking guess after guess ran on ("thank you for the
first time in the morning and the").

- **Where sentences end** (`tools/guess.py corpus`, `src/model.py`): the training sentences now count,
  after each run of one, two or three words, how often the sentence ended there and with which mark
  (`.`, `!`, `?`, or none at the end of a message), and how often those words were seen at all (`#`
  lines in `data/runs.txt`). Where a sentence ends after the words 40% of the times they are seen or
  more, the guess after a space stops there; from 70% a guess closes the sentence with its mark when
  writers agree on one mark (three times in four): `before my deadlin` guesses `e.`. On held-out
  sentences a closing mark is right 76% of the time it shows.
- **Honest shares** (`TRUE_LEVELS`): the runs kept in `data/runs.txt` are only the common followers,
  so a guess one or two words back looked surer than it was ("about the" was followed by "new" in
  most kept runs, and in a sliver of the 2,826 times it was seen). A guess after a space one word back
  now needs 25% of every sighting, two words back 15%.
- **What tabbing writes now** (`tools/chains.py`, new): from the first two words of 400 held-out
  sentences, taking every guess after a space until the font shows none, Jev judges 31.5% of the
  results complete, sensible sentences (5.55: 20.0%, 5.54: 21.0%); none runs to 30 words (5.55: 6),
  37 close with a mark. Examples: "i'm really sad the summer is ending so soon.", "really glad the
  surgery went well and she's resting now.", "the train leaves in ten minutes and i haven't started".
  Still weak: chains drift into phrases the training sentences repeat ("…the new hire starts monday").
- **Guesses** (`tools/guess.py`, 3,897 held-out sentences): after a sentence's last word a next word
  is still guessed 23.3% of the time (54.3%); the next word after a space is right 17.7% (17.5%), and
  36.6% of the times one is shown (34.4%); letters saved 20.9% and the guess after one letter 40.2%,
  as before.
- **Taking one word** (the right arrow, `dist/hunch.js` and the specimen): takes the word without the
  mark that would close the sentence; Tab takes both.
- **Faint full stops** (`src/build.py`): an eager guess fades, so `.`, `!` and `?` gained faded twins.
- **Font**: 5.56, with backwriting (below) released at last. WOFF2 1.51 MB (5.55: 1.48 MB, 5.54: 1.30
  MB); shaping a line takes 119 microseconds, as 5.55. 404 of 404 font tests (four new: the font closes
  as the model does on 300 of 300 sampled closing guesses, and stops after a space on 83 of 83 two-word
  ends where one word back alone would guess). Proofs, CoreText and the masters check pass.
- **Tone network**: not retrained. Seventeen words joined the font's vocabulary ("phew", "miserable",
  "breathtaking"...), which moves a few features; measured again on 5.56, everyday mood 87.7% (87.8%),
  one held-out negation line of 26 changed its reading.
- **Released**: the website (https://hunch-ebon.vercel.app) and the four private pages are on 5.56.
  Pages in headless Chrome 61 of 61; probes in Safari, Firefox and the iPhone Simulator 21 of 21 each
  (Firefox on its second run: the first failed 3 motion checks after its window was hidden). The
  gateway key is in none of the published files.

## Backwriting, a first try: built and measured, not released (30 November)

(Released in 5.56, above, together with the sentence ends.)

Asked for: "if I just tab through things, it'll create randomness, but the structure needs to be
understood." The guesses look one or two words back, so a line built by taking guess after guess is
plausible word by word and aimless as a whole.

- **Three words back** (`QUAD` and `EAGER4` in `src/build.py`; `quad` in `src/model.py`; four-word runs
  in `data/runs.txt`, a history kept when seen 8 times and each ending when seen twice): 18,585 rules
  and 2,098 after a space. Built as 5.55: 400 of 400 font tests (three new), the proofs, CoreText.
  The font says what the model says on 1,497 of 1,500 sampled rules (the three: a word typed twice is
  marked as a slip, and "pi" is answered).
- **What it does:** with the words before it right, the guess after one letter is right 40.1% of the
  time (38.6% before), the next word after a space 17.5% (16.2%), letters saved 20.9% (20.4%). The
  font grows 14% (1.30 to 1.48 MB as WOFF2) and takes 12% longer to shape a line (116 microseconds).
- **What it does not do:** tabbing. Typing one letter a word of 800 held-out sentences and taking
  each guess, 18.0% of the words come out right (17.9% before): one wrong early guess spoils every
  history after it. With no letters typed, taking guess after guess, the line runs on longer (2.3
  words where 1.5) and is as plausible step by step (89% of three-word phrases seen in training), and
  still has no shape: "thank you for the first time in the morning and the". Word groups learned from
  the sentences (48, by what comes before and after each word), as the fallback when no history
  matches, did little more: 19.2% of words right.
- **Not released:** the gain does not reach what was asked, and costs 14% of the font. The live
  site stays on 5.54. The work is kept (the code paths are on; `data/runs.txt` has the four-word
  runs), and the local build in `dist/` and `site/` is 5.55.
- **Next:** teach the guesses where a sentence ends (how often a run of words is the end of its
  sentence), so a chain stops or closes with a full stop instead of running on; and judge the lines
  a chain makes with a model ("is this a complete, sensible sentence?"), not by counting phrases.

## 5.54, sarcasm as a tone of its own, and room for a type designer (30 November)

From a type designer's feedback: the network reads tone well, but what a tone looks like was a few
lines of code, and there was nothing for sarcasm to look like at all: the network knew a sarcastic
line, and called it anger. "It would be rad if the parameters the model were wired into were actually
designed by a type designer. That put some real thought into how to make a Helvetica o or p or v ...
sarcastic."

- **A seventh tone, sarcasm** (`NSAR` axis; `net.TONES`). Jev was asked one more question of all
  72,800 sentences, "is the writer being sarcastic?" (`tools/teach.py sarc`, 25.6 million tokens of
  Jev, about a dollar by the earlier rounds' rates); for the lessons it is averaged with what the
  writer meant (sarcastic 1, sincere 0). The network learns it alongside the six others, and the
  font computes it in the same avar table.
- **What the network does with it** (the font's network): on held-out everyday sentences it calls
  9% sarcastic, F1 0.89 against the teachers; it calls sarcastic 87% of the larger model's sarcastic
  set, 82% of each of the first two hand-written sarcastic sets and 89% of the third, and 0 to 14% of
  the hand-written sincere and warm lines. Sincere twins of sarcasm, which open with the same words,
  are the hard case: 20%.
- **The moods got better with it** (means of six trainings, against 5.53): everyday 87.1% to 87.7%;
  warm messages with no twin 76.5% to 81.9%; sarcasm lessons 79.8% to 81.3%; hand-written sarcasm,
  first set, 74.9% to 75.7%. The font's network: everyday 87.8% (larger model 87.9%), negations
  87.2% (85.4%), urgency F1 0.79.
- **What a tone looks like is now a designer's to draw** (`design/`). `tools/masters.py` writes every
  typed letter (94) as a UFO, `design/masters/default.ufo`, and today's code-made shape of each tone
  as `design/reference/<tone>.ufo`. A designer copies the default to `design/masters/<tone>.ufo`
  and moves points; the build (`masters()` in `src/build.py`) takes each drawn letter whose points
  match the default and uses the drawing as that tone's extreme for that letter, in place of the
  formula. A letter that does not match is left out and named. `tools/masters.py check`: the default
  reads back point for point (94 of 94); a sarcastic "o" moved 20 units becomes exactly its
  sarcasm; an "e" with a point missing is refused. `design/BRIEF.md` is the brief.
- **Sarcasm's stand-in** until a designer draws it: the letter rises (12% of its height, like a
  raised eyebrow) and gains a little weight. A first try leaned it back, and that cancelled against
  the forward lean of the anger sarcasm usually comes with: the line looked unchanged.
- The website's figure, the specimen's meters and `hunch.js` (`onMood` gives `tones.sarcasm`) know
  the seventh tone; the figure sizes itself from the network.
- Checks: 397 font tests; the proofs (2,543 of 2,543 with seven tones, largest difference 0.00055;
  0 of 660; 15,806 beginnings read in pieces, none differ); CoreText 60 of 60 and 660 of 660; 61 of
  61 page checks in Chromium; 21 of 21 from inside Safari, Firefox and the iPhone Simulator.
- Deployed (WOFF2 1.30 MB, 19 KB more for the new axis); the private pages republished.
- Next for the designer side, from the same designer: a tone should be free to become a different
  typeface, not a variation of this one, and morphing only works between drawings with the same
  points. So the designer should own the default drawing too (`default.ufo` read back into the
  build), and every tone match their skeleton rather than this code-drawn one.

## 5.531, the font in apps: a reply on every line (30 November)

Asked for: try the installed font in the apps on this Mac (approved: the Regular face copied into
the user's Fonts folder, `~/Library/Fonts/Hunch-Regular.ttf`).

- **Found:** in TextEdit only the last line of a document had its reply. "who are you?", "12 + 9 =",
  "I will definately" got none; "thank y", the last line, got "ou for". An app shapes a paragraph
  with its line break at its end, and the font had no glyph for the break: it came through as
  `.notdef`, something after the last letter, and every rule that wants the end of the text
  stood down. (A browser shapes each line without its break, so no page ever showed it.)
- **Mended** (`src/build.py`): the breaks (U+000A, U+000D, U+0085, U+2028, U+2029) are an empty
  glyph of their own, `eol`, left out of the class `@any` that the end-of-text rules look for. Now
  every line in TextEdit has its reply, and typing shows them live.
- **15 new font tests** (397 in all): five lines, each with three kinds of line break at its end,
  reply as they do alone, and no `.notdef` is left.
- **What works in an app with no script:** replies, word-list moods and urgency. Not: the
  network's tones, colour, taking a reply with Tab. In Pages, a long reply is cut at the right
  margin (a reply has no width) and a question that wraps loses its answer. Keynote is the same
  (a reply is cut at the edge of its text box). Notes keeps Hunch for text pasted or imported in
  it, replies and moods included, but a new paragraph typed after it takes the note's own font
  until Hunch is chosen again. (Notes and Keynote were tried after the screen was unlocked; the
  test note was deleted and the test documents closed unsaved.)
- Checks: 397 font tests; the proofs (2,543 of 2,543; 0.00055; 0 of 660; the line read in pieces
  on 15,806 beginnings, none differ); CoreText 60 of 60 and 660 of 660; 61 of 61 page checks in
  Chromium (one run failed the typing check with a 133 ms frame; run again beside a copy of the live
  site, the live copy failed it with 117 ms and this one passed with 17: the machine, not the
  font); 21 of 21 from inside the iPhone Simulator, Safari (longest typing frame 24 ms) and
  Firefox (9 ms), the last two once the screen was unlocked.
- Deployed to https://hunch-ebon.vercel.app (the TTF to download is this one; no key in any live
  page); the four private pages republished.

## The tone panel: measured against people (30 November)

Asked for: start on the limit "agreement with the teacher models, not proven against people".

- **A page where people say what a line means** (`src/panel.html`, built by `tools/people.py lines`
  into `build/people/panel.html`), published privately as an artifact. A hundred lines, each shown
  alone: glad, calm, angry, sad, scared or nothing much, and whether it is sarcastic or urgent.
  Keys 1 to 6, S and U. Each person meets the lines in an order of their own, can stop and come
  back, and cannot see anyone else's answers; the owner can read them all.
- **The lines** (`data/people/lines.json`): 48 held-out everyday sentences (eight for each mood Jev
  names, and eight it calls neutral), 32 from the sealed third hand-written set (sarcastic, warm,
  hard everyday), 10 from the second, 10 held-out twins that turn on one word. None was trained on.
  No model's reading is in the page.
- **Scoring** (`tools/people.py score`): on lines where most of the people agree, how often the
  network, Jev, the larger model and the word lists say the same; by mood; how many lines people
  call sarcastic; and how often two people agree with each other, which is the ceiling.
- Checked: the page in Chromium at phone and desktop width, light and dark (every text colour 5:1 or
  better); answers kept, Back, resuming, the finish; a shuffle bug found and fixed (a signed number
  dropped lines out of the order; every seed now gives each line once); the access rules (the owner
  reads every record, an ordinary rater none but their own); the scoring on made-up answers.
- Not yet: no answers. People need a claude.ai account and Contributor access to the page (or, from
  outside the organization, Editor by email), or their answers stay in their own browser.

## Less work on each key in Safari and on the iPhone (29 to 30 November, night)

Asked for: go after the 28 to 32 ms typing frames in Safari and on the iPhone. The font is the
same (5.53; only its build date moved). Nothing was taken out.

Found first, by measuring and not by guessing (`tools/speed.html`, a page `tools/probe.mjs` serves,
which loads the website afresh, switches parts off one at a time, types the probe's forty keys and
times each key and each frame):

- At rest, Safari draws the website at a steady 60 frames a second; every slow frame comes with a key.
- A key's own work was 5 to 5.6 ms, and 4 to 5 ms of it was the script measuring the font. Laying
  out the page is 0.4 ms of that. The rest is CoreText shaping the thirteen copies of the line on
  the sums bench: 2.9 ms for a line of 54 letters, 0.9 ms for its last four words.
- The website read the sums twice on every key. The second reading was its figure of the network,
  and a listener for caret moves drew the figure on every key, so the saving made earlier in the
  evening (no figure while it is off screen) had never taken effect.
- Not the cause, each switched off on its own with no change past the spread between runs: the
  motion, the colour, the glide, the breathing glow behind the page, the glyphs of the reply
  machinery (a feature with the word recogniser alone shapes the bench only 13% faster in CoreText,
  15% in HarfBuzz; tried and dropped), how the bench is laid out (three layouts, the same time).
- The floor: one editable box with no script and no Hunch (`tools/control.html`) also has slow frames
  while typing, 0 to 3 in forty keys in Safari and the iPhone Simulator.

What changed:

- **A line is read in two short pieces** (`netSums` in `dist/hunch.js`, and in the specimen's own
  engine). The sums add up word by word, and what a word adds depends on itself and at most three
  words before it. So a line whose beginning (up to the space before its last word) was read at an
  earlier key is read as that beginning, plus its last three words with the last word, less those
  three words alone; the second is kept from the key before. A line is read whole the first time.
  Checked before it was built, in HarfBuzz, on 31,898 beginnings: none differ. `tools/prove.py` now
  holds every build to it (15,806 beginnings of 500 held-out sentences, none differ), and the probe
  checks it in each browser on the line it has just typed (`net.sums(text, true)` reads a line
  whole: new, for checking).
- **The website's figure is drawn after the frame** in which the key shows, while it is on screen;
  off screen, when the keys stop for 300 ms or when it comes into view. The page's colour still
  follows the key in the same frame. A caret move redraws it only when it moves to another line.
- The name of the tone and the line under the figure are written only when they change.

| Safari 27.3, Mac, the website | Before | After | A bare box, no script |
| --- | --- | --- | --- |
| A key's own work (mean, slowest) | 5.0 to 5.6 ms, 10 to 11 | 3.8 ms, 8 | 2.4 ms, 6 |
| Slow frames (over 20 ms) in forty keys | 5 to 9 | 0 and 6 | 2 and 3 |
| The probe's longest typing frame | 23 to 28 ms, 8 to 9 ms of it measuring | 22 ms, 7 of it measuring | |
| iPhone Simulator, the probe's longest typing frame | 26 to 32 ms, 11 to 14 ms measuring | 26 ms, 8 measuring | |
| Firefox 161, the probe's longest typing frame | 10 ms | 9 ms | |

Runs differ by a few frames from one to the next; the table shows each run, or the range of several.

- **Checks.** 382 font tests; the proofs, with the new one; CoreText 60 of 60 and 660 of 660; 61 of
  61 page checks in Chromium; 21 of 21 from inside Safari, Firefox and the iPhone Simulator (one
  new: the line read in pieces). Two runs of the page checks failed the typing check with frames of
  133 and 283 ms while Spotlight was indexing the disk (load average 10 to 11). Run again beside a
  copy of the live site, under the same load, both took 17 ms at most, and all 61 passed.
  (`HUNCH_SITE_DIR` points `tools/browser_check.mjs` at another copy of the site, for such a
  comparison.)

## 5.53, more teaching for every mood, better guesses, less work per key (29 November, evening)

Asked for: more training on everything (empathy, sincerity, every category), more rounds, better
predictions; then updates that are clean, smooth and fast; "something like what AI upscaling does".
Nothing was taken out.

- **A third hand-written test set, sealed first.** `data/net/probe3.txt`: 40 sarcastic lines, 25
  warm and sincere ones, 45 hard everyday ones. Scored by both teachers and measured once, in
  totals only, before any new lesson was written; not looked at line by line since.
- **A third round of lessons, for every mood** (`tools/teach.py lessons4`, `kindly`): 12,300
  sentences. Twins that differ by one to three deciding words in sixteen kinds of turn (5,369); warm
  messages with sarcastic twins (999) and without (2,785); new kinds of sarcasm with sincere twins.
  The warm messages without twins came second: with twins only, one warm message in five was read
  as anger. 7.0 million tokens of Jev, 0.9 million of the larger model; about a dollar by the
  earlier rounds' rates.
- **Six networks teach the one in the font** (`DISTIL`, `soften()` in `tools/train.py`). The six
  trainings' average reading is the target of six more; the best of those on the tuning set ships.
  Chosen on the tuning set: no distilling 84.7%, 70% of the target 85.7%, 85% 85.9%, all of it
  86.0%, a second generation 85.9%. This is the "upscaling" idea as it applies to a network: a
  student learns more from a smooth target than from the hard labels the target was made from.
- **Tried and not kept**, all judged on the tuning set: more or fewer passes, a smaller or larger
  step, more or less weight decay and dropout, a word in one sentence or three (none moved it by
  more than 0.2 points); 16 or 24 hidden units (no gain, tried first).

Means of six trainings, on the same font:

| | First two rounds | Third round too | And distilled |
| --- | --- | --- | --- |
| Everyday, held out | 86.2% | 86.7% | 87.1% |
| With a negation | 84.1% | 85.6% | 85.8% |
| Twins that differ by a deciding word | 72.6% | 79.3% | 81.1% |
| Warm messages (with a twin, without) | 64.0%, 62.0% | 70.6%, 78.5% | 72.8%, 76.5% |
| Warm and sincere, by hand, sealed | 84.1% | 92.7% | 95.7% |
| Sarcastic, by hand, three sets | 73.4, 74.6, 94.0% | 71.6, 74.6, 92.6% | 74.9, 78.2, 94.4% |
| Sarcastic, written by the larger model | 87.3% | 85.5% | 86.4% |
| Sincere, by hand, second set | 86.4% | 83.3% | 83.3% |

The font's network against 5.522's: everyday 86.8% (86.6), negations 85.4% (84.3), the larger
model's sarcasm 86.5% (84.4), the sealed third set 94.4% sarcasm (91.7), 95.7% warm (87.0), 81.0%
hard everyday (81.0). Two small sets fell: hand-written sarcasm, first set, 70.2% (75.4; the mean of
six is 74.9%), and sincere lines, second set, 86.4% (90.9: one line of 22).

- **Word guesses from the training sentences** (`tools/guess.py`, `data/runs.txt`, `src/model.py`).
  There was no measure of the guesses; there is now, on 3,897 held-out sentences and 290 written by
  hand. The two- and three-word runs that the 65,000 training sentences use eight times or more are
  counted, and the most common continuation wins. Letters a writer need not type: 14.4% to 20.4%
  (15.3% to 20.3% on the hand-written lines, another writer, so this is not only the larger
  model's style). The guess after one letter is the word 38.6% of the time (was 26.3%); after a
  space (eager) 16.2% (5.7%). The first try put the runs in as plain phrase lines, which lose how
  often each occurs, and `not happy` was guessed to go on with `to`; counted, it is `with` again.
  The second word a guess runs on with stays as the hand lists have it, which four font tests held
  it to (`I don't k` gave `now what`). Runs the teaching prompts quoted are left out.
  The font: 48,695 glyphs (43,766), 36,090 contexts (26,487), 1.28 MB as WOFF2 (1.16 MB); HarfBuzz
  shapes a line being typed in 104 microseconds (103).
- **Less work on each key on the website.** A key cost the script about 34 width measurements in
  Chromium; 26 of them were two readings of the network, and one of those was for the website's
  figure of the network alone. On a phone the figure is under the pad and the keyboard while one
  types, so it is drawn now only while it is on screen, and otherwise once the keys stop for 300 ms
  or when it comes into view. The page still follows every key, from the line's own reading. (In
  Safari and on the iPhone, the longest frame while typing had been 23 and 26 ms, of which 9 and 11
  were these measurements.)
- **Checks.** 382 font tests; HarfBuzz against plain arithmetic on 2,543 sentences (largest
  difference 0.00055); 660 replies with no cluster across a space; CoreText 60 of 60 (0.0001) and
  660 of 660; 61 of 61 page checks in Chromium (one was changed: the sample `thank y` may now also
  say it is read as joy); 20 of 20 from inside Safari, Firefox and Safari on the iPhone Simulator.
  The longest frame while typing in the probe's pad: Safari 28 ms, Firefox 10 ms, iPhone 32 and
  30 ms in two runs. That pad is not the figure's, so the change above does not reach it, and these
  are within the spread of earlier runs (23 to 28, 10, 26): the larger font did not slow typing
  that could be measured, and did not speed it either.
- Deployed to https://hunch-ebon.vercel.app (the live font is this one; no key in any live page);
  the four private pages republished. Seen on the iPhone Simulator from the public address.

## 28 to 29 November, in short

Nothing was taken out of the font, the script or the pages. The entries below have the detail and
the measurements; this is what they come to. Everything was measured in Chromium on one Mac with
a 120 Hz screen, and nowhere else. The speed figures are the 5.51 font's: the 5.52 font of the
afternoon passes every check that guards them, but the table was not measured again with it.

### The night: speed

| | Before | Now (5.51) |
| --- | --- | --- |
| A note of 28 lines, at rest | 21 frames a second, 86% of a processor core | 120, 5% |
| Typing in it | 16 frames a second, longest frame 109 ms | 120, longest 10 ms, 20% of a core |
| A note of 300 lines, at rest | 10 frames a second | 120, 5% of a core |
| Reading those 300 lines | 9.1 s, 136 frames over 34 ms | 1.0 s, none |
| Scrolling through them | 8 frames a second | 120 |
| The specimen page, typing in its pad | 21 frames a second | 120 |
| The specimen page, 30 lines in its pad, at rest | 30% of a core | 7.5% |
| A new instance of the font | 2.7 ms | 0.6 ms |
| The website left alone, its first 20 s | up to 1.9 GB | under 700 MB |

"Before" is the 5.4 script on the same text, measured the same day; but the rows on reading and
scrolling 300 lines and the specimen's typing were first measured partway through the night, the
last two an hour or two before its end, and the specimen's 30 lines in the morning, against the
page as it then stood.

What did most of it, in the order found:

1. A browser makes a font for every set of axis values, and drops it when nothing uses it. So the
   clocks step, each line follows only the clocks it needs, and the fonts of one turn are kept.
2. Fonts are made before a line starts to move, a few a frame, and lines step in up to four lanes, so
   no frame has a screenful of work in it.
3. **The font had no hinting program**, and for that the browser's font engine set up its
   auto-hinter for every instance, walking the whole language model each time: 2 of the 2.7 ms.
   A seven-byte program ended that (5.51).
4. The clocks were CSS animations, which a browser restyles on every frame whether anything
   changed or not. The script gives each line its step now: resting text takes a third of what
   it took.
5. Chromium on a Mac copies the model for every instance (2.7 MB) and does not count that against
   its collector. The script now tells it when fonts have been let go.

### The morning: every other way a page is read

With the speed where it could be brought, each page was gone through as other readers meet it.
Most passes found something that had been wrong all along.

| Read how | What was wrong | Now |
| --- | --- | --- |
| On a phone | The line being typed sat under the floating button; switches and links too small for a finger; the specimen's samples and opening line cut off | The caret's line stops clear of the button; 29 px to touch; samples wrap; the line fits |
| At any width | The website's own opening line had lost its full stop: a reply cannot wrap, and the pad held 32 letters of 33 | The pad's type is sized so 34 fit; where a reply is still cut it is said in words |
| On a phone, taking a reply | Tab was the only way, and a phone has no Tab key | A button under the website's pad |
| With less motion asked for | Nothing moved, but the specimen kept 96 fonts (260 MB) for steps that never came | It keeps none |
| In the dark scheme | Nothing; all text has the contrast the guidelines ask, in both schemes | A standing check |
| With the keyboard alone | Eight buttons on the website all called "Try this" | Each says its line; no trap in any pad |
| By a screen reader | No main part on two pages; the website's samples said what was typed and not what the font added | Both have one; each sample is followed by the font's own answer, unseen |
| By someone motion troubles | No way to stop the website's or the notes page's letters | "Stop motion", and "Still" |
| With wider letter spacing | The specimen's samples cut off; the example page scrolled sideways | They wrap; it is clipped |
| With colours forced | Every switch on the specimen an empty box, on or off; bars and meters blank | Drawn in the system's colours |
| Printed | Lines caught mid-step; a floating button over the text; one windowful of a long note | Lines stand still in their tones; nothing floats; the whole note |
| As the example to copy | Text boxes with no name, no heading, replies cut on a phone, a sample that said "you?" twice | All mended |

### The afternoon: the font mended (5.52)

Found in the morning, in the font: a long line that ends in a question it answers was not broken
where it should be, because the font shaped the question as one cluster and a browser cannot
break inside one. Asked to mend it, and looking closer: the same held for a sum, and for the
last two or three words of any text the font was guessing from, which is to say for the line
being typed. All of them are mended in 5.52.

| A line in a box, 41 box widths from 20 to 60 letters | 5.51 | 5.52 |
| --- | --- | --- |
| "... what is the capital of Peru?" | past its box in 33, by up to 27 letters | in none |
| "... what time is it?", "... who are you?" | in 16 and 12 | in none |
| "... as 12 + 9 =" | in 10 | in none |
| "... and I want to th", "... back to the sto", "... thank y" (a line being typed) | in 14, 9 and 6 | in none |
| The same lines where a word may break (the script's rule) | a word cut in two in up to 23; the sum and "thank y" still past | no word cut, none past |

The font says what it said: the same reply, glyph for glyph and place for place, on all 26,487
contexts it stores and on 269,502 beginnings of held-out sentences. It is also smaller: 43,766
glyphs where there were 60,010, 6.6 MB where there were 7.4 (1.17 MB as WOFF2, was 1.33), and an
instance of it takes Chromium 2.25 MB where it took 2.65.

### Yours to decide

Each is one switch or one rule to undo.

- **The hinting program in the font** (`prep` in `src/build.py`). With it, text set in Hunch
  *without* `hunch.js` needs `text-rendering: geometricPrecision`, or its motion is drawn snapped.
- **A line arrives in its tone.** On its first reading a line is set in its tone at once; only its
  ink glides in (`css()` in `dist/hunch.js`). It used to morph from plain.
- **The nudge to the collector** (`Hunch.nudge = false`): a workaround, measured only here.
- **Two buttons**: "Stop motion" at the head of the website (its links moved left by the button's
  width), and "Still" in the notes page's bar.
- **The website's pad is set a pixel smaller** on a wide screen, 22.9 px where it was 24, so that
  its opening line shows its whole reply. One line of CSS on `.pad` in `src/site.html`.
- **A word may break** in anything the script drives (`overflow-wrap: break-word` on `.hunch`).
  It was put there so that a long line ending in a question stayed in its box. Since 5.52 the
  font sees to that itself, and the rule only matters for a word longer than its box. A page's
  own rule wins.
- **The page follows the writing, and the colours** (asked for: white paper, more colours, and
  the whole page changing as one writes). How far the paper is washed (8%) and the glow (10%),
  where each mood's glow sits and how fast it breathes, the corner of each mood, and the eleven
  variations themselves are all mine, in `tools/colours.py` and `src/site.html`.
- **Deeper mood ink on the pages.** A line in a mood now takes the page's mood colour into its ink,
  deepened a little on light paper, and not the script's bright one, which could not be read at
  full strength. Joy is brown-gold where it was orange-gold. A page that gives no hues of its own
  gets the old ones.
- **The 5.52 font.** It stores its replies another way (see its entry), and the "=" of a sum now
  lands like any other last key. The 5.51 fonts are in `build/` (`Hunch-Regular-5.51.ttf`,
  `Hunch-Bold-5.51.ttf`, and the `.woff2` of each), with `build/build-before-clusters.py`.
- **On paper a line stands still.** It used to be printed wherever its last step had left it.
- **The example page** has a heading, a button and two samples reworded. It is still one screen
  of markup, but it is not the page it was.

### Broken on the way, and mended

- A stray `}` got into the specimen's style sheet at about four in the morning, and the browser
  dropped the rule after it: for some hours the published specimen had no width, no edges and no
  spacing between its sections. It worked, so no check saw it. The build now counts the braces of
  every style sheet, and the browser check looks for the frame.
- The same slip again in the morning, moving a block of CSS. The count stopped the build before
  a page was written.
- The specimen's speed figures for 5.51 were taken while its frame was gone, and read better
  than the page deserved. They are marked in the README, with the true ones beside them.

### Where it stands

379 tests of the font; the network in the font equal to plain arithmetic on 2,543 held-out
sentences through HarfBuzz, 60 through CoreText and 300 in the browser; 660 texts with replies
shaped alike by HarfBuzz and CoreText, with no cluster that has a space in it; every colour of
every page against every paper it can be on (`tools/colours.py`, at each build); and
`node tools/browser_check.mjs`, which runs 61 checks on the pages in five minutes; and
`node tools/probe.mjs`, 19 checks from the inside in Safari, Firefox, Chrome and on an iPhone.
Twenty-nine of those were added in the morning, as each thing was found. Eight of them were run
against the page as it had been, and failed as they should; the entries say which. The rest
were not.

The four published pages were opened inside claude.ai itself, in Chrome on this Mac, after the
last republish (website version 28, specimen 45, notes 37, network check 20). Each drew with the
font. The website's opening line and its pad answered, with the network figure beside the pad;
the specimen's opening line answered; the notes page showed its note and its row of buttons; the
network check passed all of its lines (300 of 300 sums exact, largest difference 0.0005). That
was a look at each page, not the 55 checks run again there. The pages were published once more
with the 5.52 font (website version 29, specimen 46, notes 38, network check 21), and again in
the afternoon with the page following the writing (website 30, specimen 47, notes 39, network
check 22), and in the evening once more for every browser (website 31, specimen 48, notes 40,
network check 23). Those were checked from this folder, 61 of 61, and have not been opened
inside claude.ai.

In the evening every page was checked in Safari, Firefox and Safari on an iPhone (the Simulator)
too, mended where it broke, and the website made public at https://hunch-ebon.vercel.app, with
your yes (see "in every browser, and in public").

Not tested: Chromium on Windows, Linux or Android, a real phone, a screen reader, a printer,
Windows' own high contrast. No model was called.

## Next

The overnight loop worked down this list, one item at a time, each verified (tests, both proofs, a
browser pass) and republished before the next started. Nothing was cut to make something faster.
It stopped at midday on 29 November, after thirty-five rounds, because what was left could not
be moved without a decision or another machine. The decision on 3 came that afternoon ("yes,
mend it"), and 5.52 is the result; it took a sixth off 1 on the way.

1. An instance in use takes 2.25 MB in Chromium on a Mac (2.65 up to 5.51), most of it a copy of
   GSUB, which is the model itself. With 5.51 a note of 28 lines, 22 moving, held 750 MB and the
   notes page 470 MB with nothing typed; neither was weighed again. What is left in GSUB is
   mostly the word tree and the replies themselves, one rule each.
2. Safari and Firefox are checked now (from the inside, `tools/probe.mjs`): an instance holds a
   small fraction of what it holds in Chromium on a Mac. Chromium on Windows, Linux and Android is
   still not known.
3. Mended in 5.52: a long line that ends in a question, a sum or a guess breaks at its spaces.
   And a question split over two rows, which the font cannot answer because it is handed one row
   at a time, has its reply drawn by the script. Text in Hunch without the script still shows
   none there.
4. Typing takes a fifth to a quarter of a core at eleven keys a second: its floor while a letter
   lands in steps of a quarter of a pixel. Left as it is.

Looked at and left: with a reader's wider letter spacing, on a phone of 375 px and under, the
line under the specimen's name still loses up to three letters of its reply (its words are in
its label, for a screen reader). Sizing it for that would make it smaller for everyone. The note in the notes page shows no ring when the keyboard brings the focus
to it, only its caret, at the start of the text. For a text being edited the caret is the usual
sign, and a ring round the whole note would be on for as long as anyone wrote. What remains of the specimen's accent glide (15 ms of style work a second
while two moods turn) is the pad's own lines, the network figure and the rest of the page, which
do show the colour. Letting the browser skip the sections that are off screen
(`content-visibility: auto`) changed nothing there: 61 ms a second with it, 62 without. A reply
already slides in with the typing rhythm on any input, so there is
nothing to ease where no key was pressed. A page published as a single file must carry its fonts
inside; only the hosted pages in `site/` can name a font file beside them, and they do.

No more paid model calls without being asked: the two rounds of lessons were the agreed spend.

## 5.522, Safari as it should be (29 November)

Asked for: give Safari and the iPhone the full experience (the rules that read across words, and
colour), prove it next to Chrome, record the site in use, and draft a launch post.

- **First, a correction to the last entry.** I wrote that Safari hands the font a line one word at
  a time, so that in Safari "could of", "not happy", a mood flowing on and the like could not be
  shown. That was wrong. Safari *measures* a line a word at a time (its widths are cut at every
  space, which is what the script's reading had tripped on), but it *draws* the line whole. Drawn
  by the font alone, with no script and ordinary spaces, Safari on the iPhone shows every one of
  those rules: the answer to a question, a sum, a guess from the words before, the wave under
  "could of", "not happy" turned sad, a mood flowing into the next words, and no stray ending on a
  part-typed word. I had inferred what Safari showed from what it measured, and had not looked.
  What was right in 5.521: measuring with the space the font is heard whole across. What was not
  needed, and is gone: the script drawing a whole line's reply after the line in Safari (it drew a
  second copy over the font's own), and leaving out the font's guess at the next word there.
- **Broken on the way, and taken out again.** Before I had looked, I built what was asked for: each
  line drawn a second time over itself in Safari, its words glued. It matched Chrome on a test page,
  so I published it; on the website's opening line it dropped every reply on the iPhone (seen in
  the recording, and live for about half an hour). Looking into why is what showed that Safari draws
  lines whole. The copy is removed; the opening line answers again.
- **Colour, mended in the font.** Safari draws colour glyphs of the newer kind (COLR version 1) as
  filled blocks, and those of the older kind (version 0) as it should. Found by elimination, a test
  font for each guess, the ink of the fading words counted in Safari's canvas: composite glyphs
  (21.5% before and after; no), a palette colour (19.8; no), clip boxes (21.5; no), no variations
  (21.5; no), the older form (5.7, against 9.1 for plain hairline: yes). So since 5.522 the mood
  tints and the red wave under a misspelling are in the older form, their strength in the palette
  (22 entries, was 6): Safari draws them, and Chromium draws the new font exactly as the old one,
  pixel for pixel (three rows of samples, light and dark, 0 pixels apart). Only the fading later
  words of a reply need the newer form, which can fade the text's own colour; Safari draws those
  plain (`cv01`, as before). The font is a little smaller (6.60 MB).
- **Proof.** `build/bench/look/safari-next-to-chrome.png`: the same page in Chrome and in Safari on
  the iPhone, line for line the same.
- **Also broken by me, and mended:** two names declared twice, which JavaScript allows (the later
  silently replaces the earlier). In `hunch.js` the joiner test's `settle` had replaced the older
  `settle(it)`, which brings the line being typed to rest: from the first Safari fix until now
  (about four hours, every public deploy included) a line you had typed could keep the lean of your
  typing speed and the push of its last landing letter after you stopped. It is `hearWhole` now. In
  the specimen the copy's `glue` replaced the measuring benches' `glue` for an hour (caught by the
  probe). The build now stops on any function declared twice in a page's script.
- **The probe** checks that no script-drawn reply is added where the font draws one (20 checks),
  and lets a dark system start the paper as night (the Mac turned dark in the evening, and both the
  probe and the page check had taken that for a fault).
- **Checks.** 382 font tests; HarfBuzz 2,543 of 2,543; CoreText 60 of 60 and 660 of 660; the probe
  20 of 20 in Safari (worst typing frame 28 ms), Firefox (10 ms) and on the iPhone (26 ms).
- **Recorded from the live site, and a launch post drafted** (not posted): `build/launch/`
  holds `hunch-desktop.mp4` and `.gif` (Chrome, typing four lines into the pad, the page turning
  with each, and Tab taking "a font with a hunch.") and `hunch-iphone.mp4` and `.gif` (the iPhone
  Simulator, the opening line typing itself, answering, and the page washing gold, pink and blue).
  The first iPhone take showed the missing replies above; this one is after the mend. The draft is
  `LAUNCH.md`.
- **Published:** redeployed to https://hunch-ebon.vercel.app; the private pages are website 32,
  specimen 49, notes 41, network check 24.
- **Not tested:** a real iPhone.

## 5.521, in every browser, and in public (29 November)

Asked for: test every page in Safari (Mac and iPhone) and Firefox as thoroughly as in Chrome, fix
what breaks without removing anything, say plainly what a browser cannot do; make Hunch Notes and
the specimen follow the writing as fully as the website; then put the site on a public address,
asking first.

- **A way to check any browser from the inside.** `tools/probe.mjs` serves the site and a test page
  (`tools/probe.html`) that loads each page into a frame and checks it there: replies read back,
  moods, the network and its agreement with arithmetic, motion, typing frame by frame, the page
  following the writing, a split question, colours, every page's errors, and the memory an
  instance takes. It posts what it found back; no browser has to be driven. Firefox was installed
  for it (with your yes); the iPhone was the Simulator, through Xcode's own tool, because the
  app's Simulator panel wants Xcode selected (`sudo xcode-select -s /Applications/Xcode.app/Contents/Developer`,
  yours to run).
- **Found: Safari hands the font a line one word at a time** (in its measuring only, as 5.522 found;
  it draws the line whole). It cuts at every space before the font
  sees it, so no rule could look from one word to the next. First run, Safari read back nothing
  for "who are you?", "…the capital of Peru?" and "12 + 9 =", the split question had no reply,
  and the network's sums were near but not exact (0 of 300; word order reads across words). It
  does not cut at a no-break space, which the font draws with the same glyph. **Firefox is the
  mirror:** it reads across spaces and cuts at no-break spaces. So the script asks once which the
  font hears whole, and measures with it. In Safari it also draws the whole line's reply after the
  line, and leaves the font's own guess at the next word out of what is shown (it landed on the
  following word). Read back, the network check (300 of 300 exact) and the split question now
  agree in all four browsers.
- **Found: Safari draws the font's colour glyphs as filled blocks**, on the Mac and the iPhone:
  letters tinted by mood, a misspelling with its red wave, and the fading later words of a reply
  ("looking ██████ ██"). Seen only on the iPhone screenshots; no number had shown it. The font now
  has a feature that draws the fading words plain (`cv01`, version 5.521, nothing else changed in
  it), and the script tests once, in a canvas, whether colour glyphs come out as blocks (19% of
  their cells inked in Safari, 2.4% in Chromium and Firefox) and there leaves colour off and turns
  `cv01` on. Now "teh" has its wave and "looking forward to" its hairline on the iPhone.
- **Found: one frame of about 80 ms in Safari**, typing, the first time the large lines were drawn
  in a new mood's letters. They now take their letters when typing pauses (0.7 s after the last
  key); the colours, the wash and the glow still follow at once. Safari's worst frame typing is
  25 to 27 ms since (60 a second), the iPhone's 26, Firefox's 9 (120 a second).
- **Broken on the way by me, and mended:** a comment written into the middle of a line of the
  specimen's script took the line's closing brace with it, and the whole script stopped (its
  lines stood still; the probe caught it). The build now parses every page's scripts and stops
  if one does not parse, as it already counted the braces of every style sheet.
- **Hunch Notes and the specimen follow the writing** as fully as the website: the wash and the
  glow, the accent (deepened on the specimen: its full mood colour read only 3.75 to 1 on paper
  washed with the same mood), corners, the line across the top, and their names in the mood (the
  big "hun" of the specimen, "hunch notes"). One stylesheet and one script for all three
  (`src/follow.css`, `src/follow.js`). Notes no longer paints its paper with the tone; the layers do.
- **What Safari cannot do** (wrong, as 5.522 found: Safari draws lines whole, and all of this shows
  there), plainly: rules that read across a space are not applied in the text
  it shows. The replies are made up for by the script; a slip that needs the word before ("could
  of"), "not" turning a mood over, a mood flowing into the next words, and a part-typed word in
  the middle of a line (its ending is drawn over the next word) are not. No tinted mood letters
  there, and the wave under a misspelling is in ink. The network's tone still colours and moves
  the whole line, and the page follows it as anywhere else.
- **Memory**, weighed as the whole of each browser's page processes before and after 200 more
  instances (rough): Safari about 0.05 MB an instance, Firefox 0.08, the iPhone 0.05; Chromium on
  a Mac 2.25. Safari and Firefox do not seem to copy the model for each instance.
- **Public.** With your yes, `site/` is deployed on Vercel (project `hunch`) at https://hunch-ebon.vercel.app. The link preview names its picture by its full
  address now (`og:image`, `og:url`). `vercel link` wrote a short-lived access token into
  `site/.env.local`; it was not published (404), the file is private to you (mode 600), and
  `site/.vercelignore` keeps `.env*` out of every deploy. The live pages hold no key. Opened on the
  iPhone Simulator from the public address after the last deploy: the website and Hunch Notes
  draw and answer there, "teh" with its wave and "looking forward to" in hairline. (The first
  public deploy, before the colour-glyph mend, showed the blocks there for an hour.)
- **Checks.** 382 font tests (three new: `cv01` says the same reply, as wide, with no fading glyph);
  HarfBuzz 2,543 of 2,543; CoreText 60 of 60 and 660 of 660; the Chromium page check 61 (one new:
  Notes and the specimen take the tone, and contrast is read on both in every variation and tone,
  209 looks); the probe, 19 checks, all passing in Chrome, Safari, Firefox and on the iPhone.
- **Not tested:** a real iPhone or Android phone; Chromium on Windows or Linux; Safari's own
  private-browsing canvas noise on the colour-glyph test (the margin is wide: 19% against 2.4%).

## 5.52, the page follows the writing (29 November)

Asked for, in the afternoon: white paper in place of the blue-grey, more colours to try, the reply
of a split question drawn, and, above all, that the original idea be carried through: the whole
workspace changing as one writes, in real time.

- **The website follows the writing.** It takes the tone of the line being written (in the pad;
  until someone writes there, the line that types itself at the top). The paper is washed with
  the tone's colour, and a soft glow of it sits behind the page where that mood puts it (joy high
  and to the right, calm wide in the middle, sadness low and to the left, anger low in the middle,
  fear small and low to the right) and breathes, faster when the line is in a hurry, and fastest
  for anger and fear. The accent turns towards the tone: rules,
  buttons, links, the caret, the drawing of the network. Corners round for joy and calm and go
  square for anger. A line across the top of the window grows with the tone's strength. And the
  page's two large lines are set in the mood by the font itself (its features `ss11` to `ss20`).
  Nothing changes size, so nothing moves aside. "The page follows the writing" in its head says
  which tone, and turns it all off.
- **White paper, and eleven colour variations**: white, mist (the old blue-grey), cream, mint,
  rose, sky, stone; night, black, plum, forest. A row of swatches in the head of the website; the
  choice is kept in the browser, and the specimen, Hunch Notes and the network check take it.
  With no choice the paper is white, or night where the system asks for dark. One table
  (`tools/colours.py`) gives every page its colours.
- **Every colour is checked against every paper it can be on**, by arithmetic at every build and
  in the browser: 11 variations, each at rest and in each of the five tones, with the paper tinted
  as far as it ever is. The first browser pass found faint text: a line in a mood takes a hue into
  its ink, and the script's own hues are bright. At full strength joy reads 3.95 to 1 even on
  plain white, where 4.5 is asked (this was so before today; the tinted paper made it show). The
  script now takes the hue from the page where the page gives one (`--hunch-joy` and so on), and
  the pages give their own mood colours, deepened 15% towards the ink on light paper: two moods at
  full strength on the most tinted paper read 4.82 to 1 at worst. 17,182 pieces of text read in 154
  looks; none faint.
- **Broken on the way, and mended.** At first the paper's colour and the glow's gradient themselves
  glided from tone to tone. With a graphics card that cost nothing (worst frame 9 ms); in the
  check's headless Chrome, which paints without one, every frame of the glide repainted the page,
  and one frame took 100 to 190 ms, now and then. The wash and the glow are now layers drawn once,
  one pair for each mood in its own colour, that only fade; a colour that turns glides on the
  few elements that show it. Fifteen cold starts, typing across a change of tone: worst frame
  17 ms, which is one frame at 60 a second.
- **The reply of a split question is drawn.** Where a line wraps, the font is handed one row at a
  time, and a question split over two rows is no question to it. The script reads the line whole:
  where the line has a reply and its last row alone has none, it writes the reply after the line
  in the font's own hairline, taking no room, as the font's own reply would. The next key takes it
  away; Tab takes it as text. In the pad: "well then, tell me this: what is the capital of Peru?"
  on two rows now ends in a hairline "lima.".
- **Checks.** Five new (60 in all, none failing): the paper is white and all eleven variations
  can be picked and are taken by the other pages; all text reads in every variation and tone;
  the whole page takes the tone of the line (wash, glow, accent, corners, the large lines' letters)
  and lets it go for a plain line or when switched off; the page follows the line at the top
  until someone writes; a split question has its reply drawn, a key takes it away, Tab takes it.
- **Not tested.** Any browser but Chromium; a real phone; how the glow looks on a screen with a
  wide colour gamut.

## 5.52, every word its own cluster (29 November)

Asked for: "mend the font so a long question breaks at its spaces". Done, and for more than
questions.

- **What was wrong.** A browser can only break a line between clusters. Up to 5.51 a reply was
  found by a ligature that swallowed its whole context into one glyph, spaces and all, and that
  is one cluster: a question ("hat is the capital of Peru?", 27 letters), a sum ("12 + 9 ="),
  and, at the end of any text, the last two or three words the font was guessing from ("hank y",
  "ant to th"). The last of these was not seen in the morning. It is the line being typed.
- **What Chromium did with it** (Chrome 158, plain text in a box, 41 box widths from 20 to 60
  letters): the row ran past its box in 33 widths for the Peru line, by up to 27 letters; in
  16, 12 and 10 for "what time is it?", "who are you?" and "12 + 9 ="; in 14, 9 and 6 for lines
  broken off at "I want to th", "to the sto" and "thank y". Where a word may break (the rule
  the script gives what it drives) the question lines stayed in, but a word was cut in two in
  up to 23 widths, and the sum and "thank y" ran past all the same.
- **The mend.** The state that carries a reply now stands in for one glyph only: the mark that
  ends the question, the "=", the last glyph of the last word, the space after a finished word.
  The words before it are context, read and left alone, so each stays a cluster of its own. The
  rules are the same rules (20,584 contexts, 3,173 ways of asking 2,412 questions, 1,196 sums),
  now chaining rules where they were ligatures. A state is shared by every context that ends in
  the same glyph and leads to the same reply, so there are 10,243 of them where there were
  26,487, and they turn back into one glyph each where each used to be spelled out again.
- **In the browser now:** none of those lines past its box in any of the 41 widths, and no word
  cut, with the script's rule or without. In the website's pad, a line of 75 keys typed across
  two row ends: after no key was a word cut or a row past the edge (5.52 only; the old font was
  not typed into the pad for this).
- **It says what it said.** Old font against new through HarfBuzz: every one of the 26,487
  stored contexts, alone, after other words and (questions and sums) with more after it, with
  replies alone and with everything on; and every beginning of the 2,543 held-out sentences,
  269,502 texts, with the eager guesses on and off. The same reply, the same glyphs, the same
  places, in all of them, but for one thing meant: a sum used to be drawn as one glyph, which
  never landed; now its digits are digits and its "=" lands like any last key.
- **CoreText** shapes 660 texts with replies glyph for glyph as HarfBuzz does, and has no cluster
  with a space in it. (With the old font it had one in 246 of 542 texts.) `tools/prove.py` now
  writes those texts and `tools/coretext_replies.swift` checks them.
- **Smaller, on the way.** 43,766 glyphs (60,010). GSUB 1.64 MB (2.07). The font 6.6 MB (7.4), as
  WOFF2 1.17 MB (1.33); the single-file pages 3.3 MB (3.7). An instance in Chromium on this Mac
  2.25 MB (2.65; two runs each, 200 instances). The font builds in about a minute (two and a
  half).
- **Shaping time** (HarfBuzz alone, best of several hundred): a sentence, a paragraph and a line
  being typed, the same within 2%. Lines with questions faster: 91 to 72 millionths of a second
  for the Peru line, 123 to 74 for three questions, 49 to 22 for "what is 3 plus 5?", because
  a question is now looked for at its mark and not at every "what" and "is". A line of nothing
  but digits slower, 15 to 17; a line of a word or two slower by up to one and a half.
- **Broken on the way.** The first set of rules would not pack: the font library merges
  neighbouring rules that own a single glyph into a form that takes a table per rule, 15,000 of
  them. The rules now start at the word before, which is also quicker to find. And the first
  page that measured the line breaks showed nothing wrong with the old font: its test box had
  a border, and with a border the old font happens to break rightly. The border is gone from
  `build/bench/wrap.html`, and the figures above are from after that.
- **Checks.** 379 tests, ten of them new (a reply is given and no cluster has a space in it);
  HarfBuzz 2,543 of 2,543, tones within 0.00054; CoreText 60 of 60 on the network and 660 of 660
  on replies; the browser check 55 of 55, its long-line check rewritten to ask for what is now
  true (every row ends at a space, none past its box, in all 41 widths, with the script's rule
  and without). That check was not run against the old font; the page of the table above was.
- **Not done, not tested.** A question split over two rows still has no reply drawn (see Next).
  Safari, Firefox and Windows' own text engine have not seen either font.

## 5.51, the shaper's own account (29 November)

A correction. Two entries down I said why a long line ending in a question is broken in the
wrong place, and said I had inferred it. The inference was wrong; this is read from HarfBuzz.

- **Not**: "the browser takes the question, all but its last word, to have no width". Every
  letter has its width, at its place, and the total is right.
- **But**: the font shapes a question it answers, from its second letter to its end, as **one
  cluster**, spaces and all. "hat is the capital of Peru?" is 27 characters in one cluster of 32
  glyphs; "ho are you?" eleven in one of 27 (the letters, then the reply, which has no width);
  "12 + 9 =" eight in one. An ordinary word is a cluster of its own; so is a misspelled one,
  with its fix inside it; a line with a mood has no cluster with a space in it. With replies off
  every letter is its own.
- A browser cannot break a line inside a cluster: the places to break that it sees in the text,
  at the spaces, are inside one. What Chromium then does (most of the question kept on the
  first row) I have only watched; I did not read it in its source.
- The remedy stands as it was: a word may break in what the script drives. The README, the
  script's comment and Next say it rightly now. Pages rebuilt for the comment; nothing else in
  them changed.

## 5.51, forced colours, and paper (29 November)

Two more ways a page is read: with the system's own colours forced on it (high contrast), and
printed.

- **With colours forced, every switch on the specimen was an empty box.** A filled shape takes
  the colour of the page there, and the switches showed their state by a fill and a filled knob:
  on or off, nothing to tell them apart. Its bars and meters were blank the same way (53 shapes
  gone), and the six bars of the notes page's mood. They are now drawn in the system's own
  colours where colours are forced, which are left alone: an "on" switch is filled and its knob
  stands at the right, an "off" one is empty with its knob at the left. The website and the
  check page lost nothing: what they draw is text, borders and a drawing whose colours are kept.
- **Printed, every moving line was caught mid-step.** The script has a rule for paper (every line
  in its tone, at rest), but the rule for the screen was the stronger and held on paper too:
  1 line on the website, 5 in the notes page, 4 on the specimen were printed wherever their last
  step had left them. The screen's rule is now for a screen only, in `hunch.js` and on the
  specimen; on paper all stand still, and keep their tones.
- **The floating button printed over the text**, on the notes page and the specimen. What floats
  is left off paper.
- **The notes page printed one windowful.** The note scrolls inside the page, and printed as
  that, a long note stopped at the foot of the window, with the bar of buttons above it. On
  paper it is now the note, all of it (70 lines: a sheet 3,152 px high for a note of 3,093),
  under its name, and nothing to press.
- A slip of mine on the way: moving a block of CSS I left a `}` behind. The count of braces
  added three entries ago stopped the build before the page was written.
- Three checks added, 55 in all, none failing: with colours forced a switch shows whether it is
  on and no bar or meter is blank; printed, every line stands still and nothing floats over the
  sheet (24 lines mid-step on screen, none on paper); the notes page prints the whole note and
  nothing to press. 369 tests; HarfBuzz 2,543 of 2,543, tones within 0.00054; CoreText 60 of 60.
- Not done: forced colours were emulated by Chromium with one palette (black on white); a dark
  palette, and Windows itself, were not tried. Nothing was sent to a printer.

## 5.51, a long line that ends in a question (29 November)

Followed from the example page, where a line that wrapped showed "you?" twice.

- **What happens.** A line too long for its box, ending in a question or a sum the font answers,
  is not broken where it should be. "well then, tell me this: what is the capital of Peru?" in a
  box of 32 letters breaks before "Peru?": the first row is 48 letters and runs 16 past the box.
  Tried in every box width from 20 to 60 letters: that sentence runs past 33 of the 41, by up to
  27 letters; "… what time is it?" past 19; "… who are you?" past 11; a line ending "12 + 9 ="
  past 8. The two lines tried that end in a mood and in a misspelling: none.
- **Why.** It is the replies (`calt`): with them off the same lines break as any text. Every
  letter measures its full width, alone and at its place in the line. (What I wrote here next,
  about where the widths lie, was an inference and was wrong: see "the shaper's own account"
  above. The question is one cluster, and a browser cannot break inside one.)
- **In the pads** this was already held: they let a word break (`overflow-wrap: break-word`),
  so the row ends at the edge, in a word if it must ("who ar" and "e you?"), and nothing ran
  past. Outside them it was not: the example page's lines, and any page's own.
- **The script now gives everything it drives that rule** (`.hunch` in `css()`), so a page need
  not know. It changes nothing for a line that fits or breaks as it should. The specimen's
  samples, which may wrap since this morning, have it too.
- The font is unchanged. The mend belongs there (each word of a question keeping its own width),
  and is in Next.
- One check added, 52 in all, none failing: a long line ending in a question stays in its box
  with the script's rule (it runs 21 letters past without it). 369 tests; HarfBuzz 2,543 of
  2,543, tones within 0.00054; CoreText 60 of 60.

## 5.51, the example page (29 November)

`dist/example.html` is the page someone copies from, and had been through none of the morning's
passes. All of them now: a phone's width, the keyboard alone, what a screen reader is told,
contrast, a reader's spacing, less motion.

- **Three text boxes had no name and no role.** The editable lines were bare `div`s. Each is now
  a named text box, as the pads of the other pages are.
- **No first heading and no main part.** It has both.
- **On a phone the replies were cut.** At 24 px with edges of 40 px, 19 letters fit across a
  phone of 375 px: "what time is it?" lost six letters of its reply, "I will definately" eight.
  The edges and the type now come down on a narrow window (16 px at 375, 33 letters across;
  unchanged on a desk), and no sample's reply is cut.
- **One sample said "you?" twice.** The bold line, "Bold knows the same things: who are you?",
  wrapped on a phone after "who are"; the font takes the end of a row for the end of the text,
  and finished the question there. It is now a caption and a sample of one row.
- **Another finished a letter.** The sample of symbols ended in "a != b", and the font made the
  "b" into "be". It ends in "3 != 4" now.
- **No way to stop the motion.** A button at the top, "Stop motion", in a dozen lines that also
  show how: every driven element has a handle (`Hunch.of`) and motion is one of its settings.
  The line switched off in its markup stays off.
- **It scrolled sideways for a reader with wider letter spacing**, by 73 px on a phone: spacing is
  added to every glyph of a reply, so a reply then has width. The page is clipped at the
  window's edge. (The other pages clip their own pads and samples, and did not scroll.) Noted
  under Limits in the README.
- Its fields showed no ring on focus (`outline: none`); they have the browser's own again.
- Sound already: contrast (it stays light in the dark scheme), no trap for the keyboard, nothing
  moving or kept with less motion asked for.
- Two checks added, 51 in all, none failing: the example has a heading, a main part, a name for
  every text box and a button that stops and starts its motion; on a phone it pushes nothing off
  the page and cuts no sample's reply. They were not run against the page as it was: it has no
  such button, so they could not be. The font and `hunch.js` are unchanged.

## 5.51, a reader's own spacing, and the narrowest phones (29 November)

Every page tried with the spacing some readers set for themselves: lines 1.5 high, letters 0.12
em apart, words 0.16 em, 2 em after a paragraph. At 1,440 and 375 px.

- The website, the notes page and the check page: nothing cut off, nothing pushed off the page,
  no two things to press laid over each other.
- **The specimen's samples were cut off**, and not only with wider spacing. Each sample line was
  kept on one row and hidden past the column's edge. As the page comes, one sample lost its end
  at 375 px ("stop it >:( we broke up </3 I cried :'(", 39 letters in a column of 36) and five
  at 320; with wider spacing, six at 375. A sample that does not fit now wraps, its second row
  set in by two letters. Nothing changes where the samples fit (414 px and up, as it comes).
- **The line under the specimen's name lost the end of its reply on small phones**: "who are
  you? a font with a hunch." without its full stop at 375 px, two letters short at 360, six at
  320. The same fault the website's pad had, and the same mend: its type is never so large that
  34 letters do not fit across it. 16.1 px at 375 where it was 16.8, 15.3 at 360, 13.4 at 320;
  unchanged from 390 px up.
- Two checks added, 49 in all, none failing: on phones of 320 and 360 px the specimen cuts off
  no text and its opening line shows its whole reply; with a reader's wider spacing no page cuts
  text off or scrolls sideways. Both fail on the specimen as it was. The font and `hunch.js` are
  unchanged, so the font's tests and the proofs stand.
- Left: with wider letter spacing on a phone, that opening line still loses up to three letters
  of its reply.

## 5.51, a way to stop what moves (29 November)

- **The website had none.** Its letters move for as long as it is open: the headline types
  itself, and every line with a mood breathes, sways or shakes. The Pause button by the headline
  stopped the typing and nothing else. Short of the system's own setting for less motion, a
  reader could not make the page hold still. Anything that moves on its own for more than a few
  seconds should be something a reader can stop.
- **"Stop motion"**, a quiet button at the head of the page after its links. It stops every
  letter the script drives (the headline, the pad, the ten samples: twelve elements) and pauses
  the headline's typing; "Start motion" sets all of it going again. Stopped, the page still
  answers, corrects and reads moods: only the motion is off, and the fonts kept for it are let
  go. Where the system asks for less motion nothing moves, and the button is not shown.
- **"Still"** in the notes page's bar, beside Bold, does the same for the note, and is
  remembered with the note as Bold is. The specimen has had its switch, "Font moves", all along.
- The head of the website: its links have moved left by the width of the new button. On a phone
  the button sits on a row of its own under them.
- Two checks added, 47 in all, none failing. On the website: letters moving (48 pictures in 1.6
  s), then stopped (none of twelve alive, one picture, nothing kept, the headline not typing),
  then moving again. On the notes page the same, 96 kept fonts let go and made again. The font
  and `hunch.js` are unchanged (the pages use `set('motion', ...)` and `Hunch.of`, which were
  there), so the font's tests and the proofs stand.

## 5.51, what a screen reader is told (29 November)

Read off each page: its language and title, its headings in order, its landmarks, the name and
role of every pad and drawing, what is announced, and what is hidden from a reader.

- Sound already: every page has a language and a title, one first heading and none skipped;
  every pad is a named, multi-line text box; the drawings of the network and the bars have
  names; the lines that type themselves and the meters are hidden, with words beside them.
- **No main part.** The website and the specimen had a head, sections and a foot, but nothing
  marked as the page proper, which is where a reader jumps to. Both have a `main` now, laid out
  as the sheet around it lays out. The boxes of every heading, section, paragraph, button and
  pad were recorded before and after, at 1,440 and 375 px: all in the same place, to a tenth of
  a pixel.
- **The website's samples said half.** Each card on what the font does shows a sample, "thank
  y", and the font draws "ou for" after it. That is drawn, not written: a reader got "thank y"
  and the point of the card was lost. Each sample is now followed by text nobody sees, made from
  what the font itself answers: "(Hunch adds: ou for)", "(Hunch adds: did you mean definitely)",
  "(read as sadness)". The one that tells the time is told again every half minute.
- The specimen's pad now has a description, as the other two have: what the hairline is, that it
  is said after typing stops, and that Tab takes it.
- Two checks added, 45 in all, none failing: the structure above on all four pages, and that
  each sample on the website says what the font adds. Both fail on the pages as they were. The
  font and `hunch.js` are unchanged, so the font's tests and the proofs stand.
- Not done: no screen reader was run. This is what the pages expose, read from their markup;
  how VoiceOver or NVDA speaks it was not heard.

## 5.51, with the keyboard alone (29 November)

Every page walked with Tab from its top to its end, and each pad tried for a trap.

- **Found: eight buttons with one name.** The website's eight cards on what the font does each
  end in a button, "Try this", and each tries a different line. By ear they were eight of the
  same. Each now says its line too ("Try this: thank y"), in its `aria-label`; what is drawn has
  not changed.
- Nothing else was wrong. The focus goes down the page in the order things are read (36 stops on
  the website, 8 on the notes page, 40 on the specimen), every stop shows where it is, and none
  is off screen or hidden. The check page has nothing to press.
- **No trap in a pad.** Tab takes a reply where there is one and leaves the pad where there is
  none. With guesses at the next word on, a line can be taken further more than once ("the
  meeting is at" became "the meeting is at the end of the" in three), but the guesses run out:
  four presses at most left the pad, on all three pages. Shift+Tab leaves at once, always.
- Three checks added, 43 in all, none failing: with Tab alone the focus can always be seen and
  never sticks; Tab takes a reply and then leaves the pad, and Shift+Tab leaves at once; no two
  things to press are called the same and do different things. Run against the website as it
  was, the last one fails, as it should ("Try this" eight times). The font and `hunch.js` are
  unchanged, so the font's tests and the proofs stand.

## 5.51, a look in the dark (29 November)

- Every page photographed in the dark scheme at 1,440 and 375 px, the parts changed this morning
  among them (the button and the worded reply under the website's pad, the specimen's frame and
  its worded reply, the notes page): nothing wrong found, and nothing changed in any page.
- The contrast of every piece of text against what is behind it was worked out, on four pages in
  both schemes: all of it is at 4.5 to 1 or better (3 to 1 for type of 24 px and up). Two labels
  on the specimen looked like failures and are not: they hang outside the bars they belong to,
  over the page.
- That is now a check, the fortieth: all text stands out from what is behind it, light and dark
  (1,336 pieces of text read; it also makes sure the dark scheme it asked for was dark). It was
  not tried against a page with faint text put in on purpose; the same sum did flag the two
  labels at 1.1 and 2.2 to 1 before they were excluded.
- Not judged: the hairline of a reply. It is drawn in the colour of the text, so it passes by the
  numbers, and it is thin on purpose.

## 5.51, the specimen says a cut reply too (29 November)

- The specimen's pad keeps 17 letters free at its right for replies, 8 on a narrow window, and
  hides what runs past them. Measured: nothing tried was cut from 768 px up; at 375 px "I hate
  waiting for this, it makes me furious!" loses 11 letters of its reply, and at 320 "how are
  you?" loses 6.
- The specimen did say every reply in words, but only to a screen reader (a hidden status line).
  Now a reply that is cut is also said under the pad for the eye ("Hunch says: fine. a little
  thin."), and the line goes when the reply fits. The sum is the one `cut()` does in `hunch.js`.
  It had its button to take a reply already.
- One check added, 39 in all, none failing: at 320 px the cut reply is said under the specimen's
  pad, at 1,440 nothing is. Only the specimen's source changed, so the font's tests and the
  proofs stand as in the entry below.

## 5.51, replies that are cut off, and a phone with no Tab key (29 November)

A reply has no width: the font draws it past the end of the line, it cannot wrap, and where the
column ends it is cut off. That is a limit of the font. What a page does about it was not.

- **The website's own opening line was cut, on a desk.** Its pad opens with "who are you?" and
  the reply "a font with a hunch.": 33 letters. From 1,200 px up the pad's column is 467 px and
  its type 24 px, which is 32.4 letters, and the full stop was not there. At 375 px, 32.5
  letters, the stop just showed; at 360, two letters were gone; at 320, six. Now the pad's type is never so large
  that 34 letters do not fit across it (`cqi`, a hundredth of the pad's own column), and never
  under 16 px: 22.9 px on a wide screen where it was 24, 19.8 at 1,024 where it was 20.5, 16.1
  at 375 where it was 16.8, and as it was from 414 to 900. The line shows whole from 375 px up.
  **This is a change to how the page looks**, by one pixel of type: yours to undo.
- **Where a reply is still cut, it is said in words.** Long lines and long replies still run out
  ("I hate waiting for this, it makes me furious!" and "breathe. i'm listening." lose a letter at
  375 and at 1,440 px; the opening line loses one at 360 px and five at 320). `hunch.js` can now tell: the
  handle has `cut()`, the number of letters of the reply on the caret's line that run past what
  can be seen, from where the line's text ends, 600 units a letter, and the nearest edge that
  hides what sticks out. Under the website's pad the reply then appears as text ("Hunch says:
  a font with a hunch."), in a live region, and goes when the reply fits. The notes page has
  always said every reply in its status line.
- **A phone has no Tab key**, and Tab was the only way to take a reply on the website. There is a
  button under the pad now, "Take the reply", as the notes page and the specimen have. It keeps
  the caret in the pad; from the keyboard it takes the reply of the line the caret was last on.
- `Hunch.of(element)` gives the handle of an element the script drives already (the website's
  pad is driven by its `data-hunch` attribute, and had no handle to ask).
- Checks: 369 tests; HarfBuzz 2,543 of 2,543, tones within 0.00054; CoreText 60 of 60; the
  browser check 0 failed of 38 (three new: the opening line shows its whole reply at 1,440 and
  375 px; at 320 px the cut reply is said in words; the button takes the reply and the caret
  stays in the pad).
- Not done then: the specimen (its own script; done in the entry above). `cut()` counts whole
  letters by their boxes, so it can call a reply cut by one when only the white beside its last
  letter is past the edge.

## 5.51, a look at every page on a phone and with less motion (29 November)

Every page photographed at 375 and 1,440 px wide and read by eye, then loaded with "reduce
motion" asked for. Nothing sticks out sideways, no text is cut, no script fails. Four things were
wrong, and are mended; none of them was a change to how anything looks at rest.

- **The line being written was under the floating button.** On a phone the button for the
  network floats over the foot of the notes page's note, and of the specimen. When the caret
  reaches the foot the browser scrolls just far enough to show it, which put the end of the line
  being written under the button (two rows of it, in the notes page). Now the caret's line stops
  4 rem above the foot (`scroll-padding-bottom`, on the note's scroller and on the specimen's
  page): no row under the button, in nine lines typed in the notes page and twelve in the
  specimen. The website has no such button.
- **Things too small for a finger.** The specimen's ten switches were 21 px high and the
  website's three links to the other pages 19. Each now takes a touch over 29 px, by padding
  that a negative margin gives back, so nothing has moved.
- **The specimen kept 96 fonts with less motion asked for**, 260 MB of them, for steps that never
  come: its plan for kept fonts did not ask whether anything would step. It does now, as
  `hunch.js` always did.
- With less motion asked for, on the website, the notes page and the specimen: no element is
  given a clock number, the headline does not type itself, no animation or transition runs,
  nothing is kept, nothing fails. That was already so, but for the kept fonts.
- Left as it is, and now the next thing to look at: a reply that does not fit on its row in a
  narrow window is cut off at the edge.
- My own measuring had left lines in the notes page's saved note in the test browser. Not a fault
  of the page; the measuring scripts clear what they write now.
- Five checks added, 35 in all, none failing: no page scrolls sideways at 375 px; nothing to tap
  is under 24 px (links inside a sentence not counted); the line being written is never under
  the floating button; with less motion nothing steps, glides or types itself; and no fonts are
  kept then. Run against the pages as they were before, three of the five fail, the three that
  should. The font and `hunch.js` are unchanged since the last entry, so the tests and proofs
  stand as they were there.

## 5.51, colours that glide stop at the kept fonts (29 November)

- **Measured first.** On the specimen the accent colour glides to the mood of the line being
  written. It is an inherited, registered property set on the sheet, so for the 0.6 s of a glide
  the browser works out the style of all 1,400 elements again on every frame. A line whose mood
  turns twice as it is typed (6.5 s) did 61 ms of style work a second; with the glide switched
  off, 35.
- **Where it went.** Not into the sections off screen: letting the browser skip those changed
  nothing. Nearly half of it went into the 96 hidden copies that keep the fonts of a turn in use:
  each has forty numbers for its font to be put together again, and shows no colour. One line of
  CSS on their box (`--mark: initial`) stops the colour there: **61 ms a second became 50**,
  and the glide is as it was (the caret and the headline still pass through the same colours,
  checked frame by frame).
- **The notes page had the same**, with the copies `hunch.js` keeps: its tone colour and its
  wash are handed down from the body. So the script now does this by itself (`keepShut`): when
  it makes its box of kept fonts it reads the page's `@property` rules and sets every inherited
  one to its initial value on the box. Notes page, two moods turning in 7.5 s of typing: 40 and
  44 ms of style work a second before, 34 and 33 after. The kept fonts take nothing from the
  page but what the script copies onto each, so nothing they are for can change.
- Not covered: a property registered from script, and one in a style sheet from another origin.
  A page with neither a gliding colour nor registered properties is untouched (the website).
- Checks: 369 tests; HarfBuzz 2,543 of 2,543, tones within 0.00054; CoreText 60 of 60; the
  browser check 0 failed of 30 (two new: the colour stops at the kept fonts, on the notes page
  and on the specimen).

## 5.51, lanes as many as needed (29 November)

- **At rest, fewer lanes.** `hunch.js` stepped its moving lines in four lanes always, so that no
  frame has a screenful of steps in it. But every frame with a step in it is laid out and
  painted, however little steps: six moving lines in four lanes are four frames of work where one
  would do. Now there are only as many lanes as it takes to have twelve lines in each, four at
  most.
- **While keys come, four, as before.** On a processor slowed four times, 22 lines in two lanes
  had a frame or two more over 12 ms while typing than in four (11 and 19 against 10 and 13, in
  4 s). A key is work of its own, and the frame it lands in should have as little else in it as
  can be: so for a second and a half after a key the lanes are four again.
- **A line changes lanes at a step of its own.** Changing the number of lanes moves half the lines
  to another moment, and moved all at once they all step again in that frame: the frame of the
  first key after a pause. So each line takes its new lane when its own next step comes.
- Measured (`build/bench/scripts/lanes-ab-*.js`, each script in turn, twice or more; ms of work a
  second at rest, four lanes always against as many as needed): 8 lines, 6 moving: 48, 60, 55,
  58 against 46, 45, 42, 50. 300 lines, 23 moving on screen: 64, 63 against 52, 55. 28 lines, 22
  moving: 55, 52, 50, 44 against 45, 46, 50, 48, which is no difference I can be sure of. Slowed
  four times, 28 lines: 74 to 81 against 63 to 70. Typing took the same either way (194 to 228
  ms a second in 8 and 28 lines, 239 to 253 in 300), and no frame at normal speed was over 10
  ms, but for one of 16 ms in one pass of the 300 lines. Slowed, typing had 7 to 13 frames of 13
  to 18 ms in 4 s either way, and in some passes of both one of about 25 ms.
- The specimen page has the same rule (it had the lanes since the last entry, without the four
  while typing and without the change at a line's own step).
- Not measured: a screen of 60 Hz, where a lane is one frame apart and not two.
- Checks: 369 tests; HarfBuzz 2,543 of 2,543, tones within 0.00054; CoreText 60 of 60; the
  browser check 0 failed of 28.

## 5.51, the specimen's clocks, and its frame (29 November)

The last page whose clocks were CSS animations. Measuring it first found two things that were not
on the list.

- **Thirty lines in the specimen's pad took 30% of a core at rest.** Each line stepped at its own
  grain, a turn of them all took far more fonts than the 96 that are kept, and three lines in four
  had a font made at every step. `hunch.js` has had the answer for a while (`cap`: everything
  steps coarser until a turn fits); the specimen had not. It has now, with a fourth grain of 6
  steps to a turn: the same thirty lines rest on **7.5%**, and typing in them went from 117
  frames a second on 49% of a core to 120 on 33%.
- **The specimen had lost its frame.** A line I left behind in its style sheet in the small hours
  (`.sheet { transition: none; } }`, a second copy of the end of the rule before it) has a `}` too
  many. A browser reads that into the selector of the next rule and drops the rule: the one that
  gives the page its greatest width, its edges of 16 px, its top and bottom, and the spacing
  between its sections. The published specimen was like that from about four in the morning (the
  line is in the copy of the source saved at 04:58 and not in the one saved at 03:38) until now.
  Nothing failed, so nothing told: the checks look at what the page does.
  The line is gone. `tools/specimen.py` counts the braces of every style sheet before it writes a
  page (and stops on the old file: checked), and `tools/browser_check.mjs` looks for the frame.
  The rule for reduced motion that the stray line was a copy of stood *before* the rule it was
  meant to change, and so changed nothing; it stands after it now.
- **The clocks are the script's**, as in `hunch.js`: `clockStep` gives each moving line and sample
  its three numbers at each of its steps and leaves it alone between them. The keyframes are gone
  from the page (the numbers they held are the same ones the script uses). A line whose clocks
  change still follows the old ones until the fonts of the new ones are made.
- **Lanes, as many as are needed.** Steps are spread over frames so that none has a screenful in
  it; but every frame with a step in it is a frame laid out. So twelve lines to a lane, four
  lanes at most: ten moving lines step together, twenty-three in two lanes. Measured twice each
  way: ten lines in one lane rest on 89 and 96 ms of work a second, in two lanes on 104 and 109;
  twenty-three lines in two lanes on 75 and 75, in four on 71 and 76. No frame over 10 ms in
  either, but for one of 17 ms in one run of each.
- Measured, the page before and after with its frame in both (a copy of the old page was built
  for this, `build/bench/spec-then-flex.html`): 12 lines, 10 moving, rest on 10% of a core before
  and 9% after; typing in them 36% and 33%. The gain is mostly in many lines. The specimen's
  animations sat on one element, the pad, and never cost what they cost in `hunch.js`.
- The frame itself costs something: the old page without it rested on 9% where with it it rests
  on 10%, and typed on 31% where with it 36%. Part of that is the page's accent colour gliding
  to the mood of the line, which the dropped rule had also switched off. One thing I tried to
  take the rest back changed nothing I could measure and is not in: the sheet as a block with
  margins in place of a column with gaps.
- **Not in the figures before this entry**: the specimen rows for 5.51 in the README were measured
  on the page without its frame. They are marked so there, with the new figures beside them.
- Checks: 369 tests, the browser check 0 failed of 28 (two new: the frame, and steps from the
  script). The font and `hunch.js` are unchanged, so the proofs stand as they were. Looked at by
  eye at 1440, 768 and 375 px wide; reduced motion steps nothing and throws nothing.

## 5.51, the example page and a digest (29 November)

No change to the font, the script or the pages.

- **The minimal example beside the script works** (`dist/example.html`): it had not been opened
  all night. All 11 elements marked `data-hunch` are driven; the happy line moves and the one
  switched off does not; it is drawn un-hinted with nothing on the page asking for it; the bold
  face loads where bold is used; its button fixes the marked words ("teh" to "the", "could of"
  to "could have"). These are in `tools/browser_check.mjs` now: 26 checks, none failing.
- **What an idle page holds**, counted by use: the notes page 103 fonts (95 kept for motion, 13 in
  its text, 3 for measuring); the specimen 117 (96, 23, 4); the website with its first line
  paused 16. So the measuring benches rest as meant, and an idle page's memory is the fonts kept
  for motion. Keeping them is still right: unkept, the same fonts would be made again every turn
  and held until collected.
- A digest of the night is at the top of this file.

## 5.51, memory (29 November)

The font is unchanged. `hunch.js`, the specimen page and the check page.

- **The website stood at 1.9 GB twenty seconds after loading**, with nobody touching it. Found
  while bringing the README's memory figures up to date: they had only ever been taken on the
  specimen page. The first line of the website types itself, in large type, so in many fine
  steps: 2,270 different fonts in 70 seconds. Each holds 2.7 MB in Chromium on a Mac (2.0 MB of
  it a copy of GSUB, which Chromium makes for every instance on Apple systems), and a font
  nothing uses is freed only when the browser next collects garbage. Chromium does not count
  those copies against its collector, so it was in no hurry: nothing was collected for twenty
  seconds, and the page then stayed at 740 to 970 MB.
- **The script now tells the collector.** When fonts have been used and let go (a letter landing,
  a tone gliding, a step in a font that is not kept, kept fonts dropped), it makes a 96 MB buffer
  and drops it at once. The buffer is never written to: no memory (157 MB before and after), under
  a millisecond, no frame late. But the browser counts its size and collects. Only in Chromium on
  a Mac, where it was measured; only after 48 fonts have gone; at most every two seconds.
  `Hunch.nudge = false` turns it off. The specimen page does the same in its own script, and the
  check page once, when its 300 lines are done.
- Figures (a fresh headless Chrome for each, memory of the page's process):

  | | Before | After |
  | --- | --- | --- |
  | The website left alone, its first 20 s | up to 1.9 GB | 275 to 670 MB |
  | The website left alone, after that | 740 to 970 MB | 290 to 530 MB |
  | The check page, after its 300 lines | 985 MB | 385 MB |
  | The specimen page, 20 s after loading | 690 MB | 583 MB |
  | The notes page, 20 s after loading | 473 MB | 469 MB |

- **What it does not change**: fonts in use. The notes page keeps 96 for motion and holds 470 MB;
  a note of 28 lines holds 750 MB. And frames: 8 and 28 lines still rest on 6% and 5% of a core
  and type at 120 frames a second with none over 10 ms.
- **To be judged by you**: this is a workaround for something the browser does not account for,
  and it leans on how Chromium's collector reacts to a buffer. It is harmless where it does
  nothing, and it is one switch to turn off; but it is the kind of thing a browser update could
  make unnecessary, or useless.
- An instance of 5.51 takes 2.65 to 2.68 MB, of 5.5 2.79 MB: the auto-hinter held a little too.
- 369 tests pass. HarfBuzz proof 2,543 of 2,543; CoreText 60 of 60; `tools/browser_check.mjs`
  0 failed of 19. Measured only in Chromium on this Mac.

## 5.51, one command for the browser (29 November)

No change to the font, the script or the pages.

- **`node tools/browser_check.mjs`** runs what was done by hand all night. It serves `site/` to a
  headless Chrome of its own and makes 19 checks in half a minute: the four pages load with no
  script error; the font answers a question, corrects a misspelling, reads a mood; the network in
  the font agrees with arithmetic (0.0004); text the script drives is drawn un-hinted; a new
  instance of the font costs 0.5 ms; lines of the pad move, each in a kept font, in the steps of
  their grain (48 settings at 48 steps), from the script and not from CSS animations; typing drops
  no frame; Tab takes a reply in the notes page; a line that shows the time keeps it when another
  is typed in; the check page reports 300 of 300. It exits 1 if one fails.
- It was tried against a copy of the site with the 5.5 font put back: one check failed, the one
  meant to (a new instance of the font, 2.5 ms). The checks on the script were not tried against
  an older script: the hosted pages carry the script inside them, so that needs a page built
  with one.
- **What a typed key costs, taken apart** (8 lines, eleven keys a second): 24% of a core as it
  is; 22% with the typing rhythm off; 22% with the glide off; 12% with both off. Either one alone
  keeps the line being written in a new font on every frame, so neither can be made cheaper by
  itself, and both are what typing in Hunch looks like. The script's own measuring is 4 ms a key.
  So typing is left where it is.
- 369 tests pass. Nothing was republished: nothing published changed.

## 5.51, the clocks move to the script (29 November)

The font is unchanged. `hunch.js` only.

- **Resting text takes a third of what it took.** The clocks were CSS animations, held between
  steps. A trace of 28 lines at rest showed what that cost: the browser restyled all 22 moving
  lines on every frame, 120 times a second, though their values changed four times a second.
  That was 419 ms of style work in three seconds, against 81 ms of laying out the steps
  themselves. A browser works out the style of an animated element again each frame, changed or
  not. Now one function a frame asks each moving line which step it is at, by the page's own
  time, and gives it its three numbers only when that has changed.
- Figures (Chromium, 120 Hz, the 5.51 font, the same bench; before and after this change):

  | | CSS animations | From the script |
  | --- | --- | --- |
  | 8 lines at rest | 9 to 12% of a core | 6% |
  | 28 lines at rest | 18% | 5% |
  | 300 lines at rest | 19% | 6% |
  | Typing in 28 lines | 26% | 20% |
  | Typing in 300 lines | 33% | 26% |
  | Scrolling 300 lines in jumps | 118 frames a second on 28% | 119 on 18% |

  Everything still runs at 119 to 120 frames a second with no frame over 18 ms.
- **What is the same**: the steps and their values (the same tables give a line its numbers and
  the kept fonts theirs), the four grains, the four lanes 17 ms apart, fonts made before a line
  starts, no clock for what is off screen, at rest under reduced motion. Every line now reads
  the same time, so nothing has to be set to the page's clock when it starts: `--hunch-lag` and
  the animation start times are gone.
- **The question from the last entry goes away with it.** Un-hinted outlines cost a clock step
  half as much again; with so few steps left to pay for, eight lines rest on 6% of a core, as
  they did when they were auto-hinted.
- Checked by script: over one turn a line at 24 steps takes 24 settings, in order, the values of
  `(1 - cos) / 2` and `sin`; twelve photographs of eight lines 120 ms apart are twelve different
  pictures; at each of them every moving line is in a kept font (6 of 6). The side paths as
  before (`paths.js`): one line alone, 28 lines arriving, the page shown again, motion off and
  on, a new line typed, scrolled away and back. No script error.
- 369 tests pass. HarfBuzz proof 2,543 of 2,543, tones within 0.00054; CoreText 60 of 60; the
  browser check page 300 of 300. The four hosted pages load, read, move and answer.
- Not done then, done since (see the top entry): the specimen page, whose own script still uses CSS animations (it rests on 6% of a
  core as it is). Not tested: Safari and Firefox, where no second engine could be run here.

## 5.51, checked on the pages themselves (29 November)

No code changed. Three checks, one of which corrects the entry below.

- **The three pages draw as they did.** On the website, the notes page and the specimen, with the
  clocks held still, the 5.5 font was swapped in for 5.51 and each section photographed both
  ways: the same picture, pixel for pixel, in all eight (headings, the list of what it does, the
  footers, the specimen's 240 px wordmark). The wordmark took two goes: the first pair of
  photographs was not byte for byte the same, the second was, and two photographs of it in the
  *same* font differed in 4 pixels by 1 part in 255. That is the size of the noise.
- **Correction: the extra cost at rest is not the font's.** The entry below said eight lines at
  rest took 9% of a core where they took 6%, and blamed the new font. Run as a square, twice,
  in opposite orders: old font and old script 7%; old font with the rendering rule 12%; new font
  without the rule 12 to 13%; both 10 to 13%. Either change alone brings it. It is what drawing
  outlines that are not auto-hinted costs on a bare page, and a page that already smoothed its
  text was paying it before. Why a clock step costs half as much again then is not known.
- **Keeping fewer fonts saves almost nothing.** Now that a font takes 0.6 ms to make, the 96 kept
  for motion looked like 260 MB to be had back. Measured with 28 lines: 750 MB with 96 kept, 680
  to 740 with 48, 660 to 730 with 24. A browser holds a font until its next collection, kept or
  not. The 96 stay.
- **GSUB cannot be made smaller by repacking.** Every instance in use copies it (2 MB of the 3 MB
  an instance takes). Lookup by lookup: 1.2 MB are three multiple substitutions holding 87,000
  replies as glyph sequences, of which 83,000 are different; 0.7 MB are the ligatures the model
  reads by. It is the model itself, with nothing repeated to share.
- The pacing set for a font that took 3 ms to make was looked at and left: a note of 300 lines is
  read in a second in the background at full frame rate (a third of that second the browser
  idles between slices), and nothing a reader would see depends on it.
- The website was looked at again on a desktop and a phone screen with the new font: nothing out
  of place, no script error.

## 5.51 (29 November)

A new font, and one rule of CSS. What the font knows, draws and answers is unchanged: its GSUB,
GPOS, glyf and gvar tables are byte for byte those of 5.5. It differs in `prep` (new, seven
bytes), `maxp`, `name` and `head`.

- **A new instance of the font costs 0.6 ms, where it cost 2.7.** The font had no hinting program,
  and a TrueType font with none at all is auto-hinted by the engine Chromium draws web fonts with.
  Its auto-hinter, to learn which glyphs belong to which script, walks every substitution GSUB
  can make: 2 ms for a font with a language model in GSUB, again for every instance. The font now
  carries the usual program of an unhinted font (dropout control on, nothing else), counts as
  hinted by hand, and that walk is never made. How it was found, step by step, is in the README
  under Speed.
- **The letters are drawn where they are.** `hunch.js` now sets `text-rendering:
  geometricPrecision` on what it drives, and the three pages set it beside the
  `-webkit-font-smoothing: antialiased` they already had. Without either, Chromium fits outlines
  to the pixel grid: a calm line at 20 px stood still for most of a clock turn and then jumped
  two thirds of a pixel. With it the same line moves by 0.08 px at most in a step. **This changes
  how text looks on a page that had neither**: about a twentieth less ink, and motion that is
  smooth where it jumped. The specimen, the website and the notes page had the smoothing rule
  already, so they should be drawn as before: on the bench, with that rule, the old font and the
  new drew the same picture at each of 25 steps of the clock.
- **To be judged by you**: the two go together. The program without the rule would draw moving
  text worse than before (25 steps of the clock, 2 different pictures). So text set in Hunch
  *without* `hunch.js`, with axes that move, now needs the rule on it; the README says so. If that
  is not acceptable, the way back is to delete the `prep` lines in `src/build.py` and rebuild: the
  rule can stay either way.
- Figures (Chromium, 120 Hz; the same bench, the same day; 5.5 first, 5.51 second):

  | | 5.5 | 5.51 |
  | --- | --- | --- |
  | A new instance of the font | 2.7 ms | 0.6 ms |
  | Typing in 8 lines | 120 frames a second on 50% of a core | 120 on 18% |
  | Typing in 28 lines | 111 on 52%, longest frame 17 ms | 120 on 26%, longest 10 ms |
  | Typing in 300 lines | 108 on 58%, longest frame 27 ms | 120 on 33%, longest 10 ms |
  | 300 lines: until every line is read | 1.6 s, 5 frames over 34 ms | 1.1 s, none |
  | Scrolling through 300 lines | 114, one frame of 51 ms | 120, none over 10 ms |
  | Scrolling in jumps | 93, 8 frames over 34 ms | 118, none |
  | 8 lines at rest, on a bare page | 6 to 7% of a core | 9 to 12% |
  | 28 and 300 lines at rest | 18% and 21% | 18% and 19% |
  | Specimen page, 12 lines at rest | a quarter of a core | 6% |
  | Specimen page, typing in them | 86 frames a second on 84% | 120 on 29% |

- **One figure went the wrong way**: eight lines at rest, 6% of a core to 9%. (This entry first
  said it was the font and not the script. That was wrong: see the next entry up.)
- **A wrong turn, taken back.** The first idea was that Chromium, for each instance, looks through
  GSUB's lookups for the space glyph and finds it late. A lookup naming the space was put first
  and both fonts rebuilt: an instance cost exactly what it had. Chromium's own source then showed
  that check stops at the first hit, and that it was not where the time went. That lookup is out
  again; the 5.51 that ships never had it.
- Checked: 369 tests pass (two new: each face carries the program). HarfBuzz proof 2,543 of 2,543,
  tones within 0.00054; CoreText 60 of 60; the browser check page 300 of 300 with the new font.
  150 of 150 line boxes the same size in the old font and the new, across axes and features. The
  four hosted pages load, read, move and answer, with no script error.
- Not tested: Safari and Firefox; Chromium on Windows and Linux; the font installed in a Windows
  program (which will now run the seven-byte program).

## 5.5, the specimen page arrives too (29 November)

The font and `hunch.js` are unchanged. The specimen page (`src/specimen.html`, its own script) and
the drawing of the network (`src/netfig.js`, on the specimen, the notes page and the website).

- **Fonts first, on the specimen too.** A line or a sample follows its clocks when the fonts of its
  turn have been made, a few milliseconds' worth a frame; the line being written follows at once.
  The same for what scrolls back into sight, a page shown again, and motion switched back on.
- **A line arrives in its tone** there as well: its first reading sets the shape at once, its ink and
  its tick glide in, and every later reading glides.
- **Pasted lines are read a few a frame**, after the line the caret is in and the first two. Read
  all at once, thirty lines stopped the page for a third of a second.
- **A line that shows the time keeps it.** Found on the way: the pad's tidy-up took the page's own
  classes off every line at every key, so a line saying "it is 06:53" lost the time as soon as
  another line was typed in. It was like that since the time was first told only where it shows.
- **The network drawing writes only what changed.** It eases to each new reading over some thirty
  frames and wrote every attribute of its 150 lines, dots and bars on each, changed or not; the
  browser restyled every one. Traced while typing: 876 of 1,441 ms of style work in three seconds.
- Figures (Chromium, 120 Hz, the hosted specimen page):

  | | Before | After |
  | --- | --- | --- |
  | 12 lines pasted into the pad, the 5 s after | 86 frames a second, 17 frames over 34 ms, 1.0 s in all | 110, one frame of 50 ms |
  | Those 12 lines, at rest | 115, longest frame 25 ms | 117, longest 17 ms |
  | Typing in them, the network card open | 82, longest 41 ms | 86, longest 33 ms |
  | Loading the page, the first 6 s | 2 frames over 34 ms (242 ms and 41 ms) | 2 (225 ms and 46 ms) |
  | Scrolling through the page in jumps | 120, none over 34 ms | 120, none over 34 ms |

- **What it did not fix:** typing in the specimen's pad still takes five sixths of a core. A profile
  says nearly all of it is the browser's own style and layout work, and the page's code 5 ms a key.
  My reading, not yet shown: it is the fonts made for the steps of the typing rhythm, counted as
  style on this page because its lines are sized in `ch`. Why it is more than on the bench page
  (half a core) is first on the list above.
- Checked by script (`build/bench/scripts/spec-paths.js`): 30 lines pasted in (23 of them move, all
  23 following a clock within 3 s, 96 fonts kept), the line that shows the time before and after
  another is typed in, a typed line still gliding (12 transitions running), motion off and on,
  samples scrolled to. No script errors. The network drawing on the website and in the specimen's
  card shows the right bars for a happy and an angry line.
- 367 tests pass; CoreText proof 60 of 60. (The HarfBuzz proof was not run again: nothing it covers
  changed.)
- Not tested: Safari and Firefox.

## 5.5, a text that arrives (29 November)

The font is unchanged. `hunch.js` only: what happens in the first second or two after a text
appears, and at every step of the clock after that. Measured as before (Chromium, 120 Hz, 20 px).

- **Fonts first, then the clock.** A screenful of lines used to start moving together, a quarter
  second after it appeared, and the fonts kept for motion were made a second later: so at every
  step of the first turn each line had a font made in the same frame, and the page stopped each
  time. Now a line whose clock may start waits until the fonts of its turn are there. They are made
  as many a frame as take three milliseconds, and each line starts as its own are done: the lines
  begin to move one after another, within a second or so, and no frame waits. The same when a page
  is shown again, when motion is switched back on, and for lines that scroll into sight.
- **A line arrives in its tone.** Its letters used to glide from plain to their tone over a third of
  a second, a font made for every frame of it, for every line being read. The first reading of a
  line now sets its shape at once, and only its ink glides in. Every later reading glides as before:
  typing a line still morphs it. This is the one thing that looks different: say if the glide on
  arrival is missed, it is one rule in `css()`.
- **Clocks in lanes.** Every clock is now set to the page's own time exactly (it used to be right
  only if the clock started in the frame it was set in), and put in one of four lanes, 17 ms apart.
  A step of a line is its text shaped again in another font; a screenful stepping in one frame was
  a frame of 40 ms four times a second. A quarter of the lines now step in each of four frames.
- **A line made by Enter starts clean.** The browser makes it as a copy of the line it was split
  from, classes and all, so its clock was already running, set to the moment the other line's began.
- Figures, before and after (the same text, the same day):

  | | Before | After |
  | --- | --- | --- |
  | 28 lines: until every line is read | 1.2 s, 17 frames over 34 ms | 0.4 s, 0 or 1 |
  | 28 lines, from arriving until 2.5 s after they are read (profiler on) | 24 frames over 34 ms, 1.6 s in all, longest 124 ms | 6, 0.3 s in all, longest 51 ms |
  | 28 lines, at rest | 116 frames a second, longest 27 ms | 120, longest 10 ms |
  | Typing in 28 lines | 107, longest 34 ms; a frame over 20 ms at every step | 111, longest 17 ms; none over 20 ms |
  | Typing in 8 lines | 117, longest 18 ms | 120, longest 10 ms |
  | 300 lines: until every line is read | 2.9 s, 31 frames over 34 ms | 1.6 s, 5 |
  | 300 lines, at rest | 114, longest 25 ms | 120, longest 18 ms |
  | Typing in 300 lines | 96, longest 67 ms | 108, longest 27 ms |
  | Scrolling through 300 lines without a stop | 108, longest frame 142 ms | 114, longest 51 ms |
  | Scrolling in jumps | 67, 42 frames over 34 ms in 6 s | 93, 8 |

  The share of a core is as it was (at rest 6%, 18% and 21%; typing about half): the same work is
  done, at better moments.
- Checked by script (`build/bench/scripts/paths.js`): one line alone, 28 lines arriving, the page
  shown again, motion off and on, a new line typed, scrolled away and back. Each time every moving
  line ends on a clock, in four lanes 51 ms apart at most, with no script error. The four hosted
  pages load, read, move and answer (`pass.js`): the check page 300 of 300.
- 367 tests pass. HarfBuzz proof 2,543 of 2,543, tones within 0.00054; CoreText 60 of 60.
- Not done: the specimen page, which has its own script and still starts everything at once.
  Not tested: Safari and Firefox, and a 60 Hz screen (the lanes are a frame apart there by design).

## 5.5, checked and measured again (29 November)

No code changed: the font, the script and every page are as they were.

- **The published pages are the built ones.** Each of the four was read back from where it is
  published and compared with the local build: the website, the specimen and the notes page hold
  the built page whole, and the three pages published beside the website have the same SHA-256 as
  the files here. The website as published was then opened from a local server, in light and in
  dark: the font loads, the hero answers "a font with a hunch.", the pad reads tone, no errors.
- **One fresh set of figures.** The script was measured again in one pass (8, 28 and 300 lines:
  reading, at rest, typing, scrolling), and so were the two older scripts on the same text. At rest:
  8 lines 120 frames a second on 6% of a core, 28 lines 116 on 19%, 300 lines 114 on 20%. On the
  same 28 lines 5.4 ran at 21 frames a second and the script before it at 7.
- **Two things the pass turned up**, now first on the list above: reading a note of 28 lines takes
  1.2 s and drops 17 frames (it took 0.6 s halfway through 5.5), and typing takes half a core at
  eleven keys a second.
- **The README's Speed section is one account now**: what a browser does with a variable font, what
  the script does about it, where it stands today, where it started, then the specimen page and
  memory. It had grown a table a round, and its last line still said the specimen page ran the
  smooth clock, which stopped being true several rounds ago.
- The scripts are kept: `build/bench/scripts/now-short.js`, `now-long.js`, `then-54.js`,
  `then-old.js`, `now-ab.js`.

## 5.5, lighter hosted pages (29 November)

Only the `site/` folder changed: the font, the script and the stand-alone pages are as they were.

- **The hosted pages name the font files** beside them, where each used to carry the fonts inside.
  The specimen went from 3,698 KB to 146 KB, the notes page from 3,674 to 121, the check page from
  1,901 to 127. All four pages together are 524 KB, where they were 9.4 MB.
- **One font for the whole site.** Measured through a local server: the first page fetches the
  1.3 MB font, the next three take it from the browser's cache. The bold face is fetched only when
  something is set bold (on the specimen, when its Bold switch is turned on).
- **The font is asked for at once** (a preload line in each page), 4 ms after the page starts to
  arrive, not when the first letter needs it.
- The check page has the tab icon too.
- All four hosted pages load and work: replies read back, the check page 300 of 300, no script
  errors. 367 tests pass. Nothing published changed, so nothing was republished.

## 5.5, scrolling (29 November)

The font is unchanged. Scrolling through a long note, which the last round left at 26 frames a
second, is smooth while it moves.

- **One font from near to on screen.** A line was given a second font, drawing the same as its
  first, at the moment it entered the screen: the two rules that set its axes named different
  ones. They are one rule now.
- **Clocks wait for the scrolling to stop.** A line in mid-screen stays in sight for a second or
  more while a text is scrolled, long enough to start moving, and every step was a font made for
  it alone. A clock now starts a quarter of a second after the last scroll.
- **Kept fonts wait too**: the set is not planned again, and no more are made, until the screen
  has been still for a moment.
- 300 lines, scrolled without a stop: 106 frames a second, 6 frames over 34 ms in four seconds
  (was 35, and 8 before the last round). Scrolled in jumps half a second apart: 58 (was 26). The
  website, scrolled top to bottom: 120 frames a second, none over 18 ms.
- Motion starts within 700 ms of a stop, as measured on the website's examples.
- 367 tests pass. HarfBuzz 2,543 of 2,543, CoreText 60 of 60, the browser check 300 of 300. No
  script errors on any page.

## 5.5, the website (29 November)

Looked at in light and dark, at desktop width and on phones of 390, 360 and 320 pixels.

- **Fixed on phones**: the line at the top that types by itself was cut off at the right, reply
  and all. What was typed can wrap; what the font says back cannot, since a reply has no width and
  hangs off the last letter. So on a narrow screen the size follows the screen, small enough for
  the longest reply, and the two longest typed lines wrap into a place two rows high.
- **Fixed on small phones**: the longest example lost its last word. It wraps now.
- **A picture for link previews**, `site/preview.png`, 1200 by 630, drawn from the font itself by
  `tools/preview.py` with no browser: an answer in hairline, a slip marked and mended, a line
  tinted by its mood. The hosted page names it, with a title and a description for sharing. Most
  services want the picture's address in full, which waits for the site to have one.
- Contrast measured in both themes: 6.4 to 1 or better for every text and button.
- Nothing else needed changing. 367 tests pass; no script errors.

## 5.5, long texts (29 November)

The font is unchanged. A note of 300 lines no longer stalls while it is read, nor holds a
processor core afterwards.

- **Slices that cost what they read.** Each slice of a long reading used to ask every line whether
  it had changed and whether it wrapped. One pass now makes a queue, and each slice takes from it.
- **No fonts for lines nobody sees.** The network's numbers reach a line only on screen and a little
  ahead of it: 290 fonts in use became 50. A line off screen is read by script (the same to 0.0005).
- **A clock of 6 steps**, for when more moves on screen than there are fonts kept by half again.
- **A clock starts after a quarter of a second on screen**, so text scrolled past makes no fonts.
- The watchers of lines read every box before they change any line, where they used to lay the
  page out again for each line that left the screen.
- The lean of the typing rhythm holds its step until it is three quarters of a step off.
- 300 lines: read in 3.1 s (was 9.1 s); 30 long frames while reading (was 136); at rest 115 frames a
  second on a fifth of a core (was 31 on a whole one); typing 101 frames a second (was 28);
  scrolling 26 (was 8), which is still poor. Website, scrolled top to bottom: 115 frames a second,
  none longer than 34 ms.
- 367 tests pass. HarfBuzz 2,543 of 2,543, CoreText 60 of 60, the browser check 300 of 300. The same
  231 of 300 lines get a mood as before. No script errors on any page.

## 5.5, memory and typing (29 November)

The font is unchanged. Where the memory goes: the font itself is about 20 MB, and every further
instance in use about 3 MB, given back when nothing uses it.

- **Typing makes a quarter of the fonts it did.** The kick and the lean of the typing rhythm now go
  in steps that move a letter a quarter of a pixel at most. One typed sentence: 67 values of the
  kick to 17, 49 of the lean to 13, a quarter of a core to a fifth, the same 120 frames a second.
- **The specimen page reads a reply back eight letters at a time**, as `hunch.js` does, and stops at
  the first empty block: 9 measurements for most lines where it took 46, and 36 fonts never made.
- **What is seldom asked lets its font go** after eight seconds unused: the far positions of a
  reply, and the word lists' bench while the network reads the tone. What every key asks keeps its
  fonts. A first try rested a whole bench and cost one frame of 125 ms on waking; that was dropped.
- Specimen page: highest memory while a sentence is typed 1,041 MB to 920 MB; after loading about
  800 MB as before; longest frame while typing 26 ms and 27 ms.
- 367 tests pass. HarfBuzz 2,543 of 2,543, CoreText 60 of 60, the browser check 300 of 300. Replies
  still read back whole, and Tab still takes one after the benches have rested. No script errors.

## 5.5

- **The font says how a line moves.** Two more probes beside `ss08`: under `ss09` a moving glyph is
  wider by an amount that tells which of the three clocks it uses, under `ss10` by how fast it
  goes. Of 6,175 moving glyphs, 1,743 use the slow clock only, 2,778 the two slow clocks, 700 the
  second only, 954 the fast one only; none uses all three. A page used to give any such line all
  three clocks at the finest step.
- **Fewer fonts for the same motion.** A line with a hairline reply showing takes 24 fonts a turn
  where it took 48; a line with one smiling face 25; a line that only shakes 3. `hunch.js` and the
  specimen page both read the probes. With a font that lacks them they do as before.
- When a turn of everything on screen would take more fonts than are kept, lines set alike are now
  counted once, since they share theirs.
- The stand-alone pages have an icon for the browser tab.
- Measured from the seventh second on: eight mixed lines 16% of a core to 12%; one line with a
  reply showing 3.4% to 2.4%, with 24 fonts kept in place of 48. 120 frames a second in both.
- 367 tests pass (8 new, for the probes). HarfBuzz 2,543 of 2,543, CoreText 60 of 60, the browser
  check 300 of 300. No script errors on the website, the notes page or the specimen. Safari and
  Firefox not tested.

## 5.4, the script and the website (29 November)

The font is unchanged. `hunch.js` gets what the specimen page got, so the website and the notes
page stay smooth after the first seconds too.

- **Steps sized by the motion, the clock on each moving line, the time only where it shows, and the
  fonts of one turn kept in use** (at most 96; see "Speed" in the README). Lines that start at
  different moments still move in one phase.
- **Fixed**: when a long line made a box scroll sideways, every line in it counted as off screen
  and stopped moving. This was in 5.4 from the start.
- **Website**: a long line in the pad now wraps, where it used to slide the other lines out of
  sight. The line at the top that types by itself waits while it is scrolled off screen; it went
  on typing, and being measured, unseen.
- Measured from the sixth second on, bare page: typing in 8 lines 82 to 118 frames a second, longest
  frame 42 ms to 17 ms; 28 lines at rest 28% of a core to 14%; a 300-line note 10 to 31 frames a
  second. On the website: the examples section a sixth of a core at 119 frames a second, the pad
  5% of a core at 120.
- 359 tests pass. HarfBuzz 2,543 of 2,543, CoreText 60 of 60, the browser check 300 of 300. No
  script errors on the website, the notes page or the specimen. Safari and Firefox not tested.

## 5.4, the specimen page (29 November)

The font and `hunch.js` are unchanged. The specimen page, which has its own script, moves again
without holding a processor core.

- **Found**: Chromium drops a font instance the moment nothing uses it and makes it again a turn of
  the clock later, at 3 to 5 ms each. So stepping the clock was not enough: one moving line cost a
  third of a core for good. A kept instance takes about 2.7 MB.
- **Steps sized by the motion**: clocks of 48, 24 and 12 steps run together, and an element follows
  the coarsest that moves no letter more than a quarter of a pixel at once.
- **The clock sits on what moves**, not on the whole page; ten of the fourteen samples have none.
- **The time only where it shows**: a new minute is no longer a new font for everything.
- **The fonts of one turn are kept in use** by hidden copies, at most 96, the written line first.
- Measured over 10 s and more: 8 lines at rest 23 to 118 frames a second; typing in them 21 to 100;
  32 lines at rest 7 to 110; typing in them 7 to 96, longest frame 267 ms to 35 ms. Memory about
  1 GB before and after. Rendering checked by eye; no script errors. Safari and Firefox not tested.

## 5.4

- **Much faster on the page.** Every line of a note used to cost the browser a new font instance
  on every frame. The clock now moves in steps too small to see, a line follows only the clocks
  its motion needs, and only while it is on screen. 28 lines at rest: 8 frames a second to 106.
  Longest freeze while typing in that note: 5.2 s to 0.11 s. The table is in the README ("Speed").
- **A motion probe in the font** (feature `ss08`): tells a script whether anything in a line moves.
- **Measurements are kept**, replies are read back in blocks, a long text is read in slices.
- Nothing drawn differently: a quiet line and a line with its axes at rest are the same outlines.

## 5.3

- **Second round of lessons in sarcasm.** 9,507 more sentences: twenty voices, ten kinds of trouble,
  twins that differ by a few words, and plain twins for sarcasm that has no pleasant word.
  Hand-written sarcasm, sealed set: 63% to 74%. Sincere lines, sealed set: 70% to 83%.
  Everyday sentences: 87.4% to 86.7%.
- **Lessons two readers take two ways are left out.** A lesson its writer meant one way and Jev is
  sure to read the other way no longer trains or measures (1,616 sentences).
- **A second hand-written probe**, written before the second round and kept sealed until it was trained.
- **Moods glide.** The tone axes are registered numbers with a short transition, so a line morphs
  from one mood to the next instead of snapping. Off under reduced motion.
- **A website.** `site/` is a landing page with the font as a separate file (the page is 90 KB), a
  line that types by itself, a writing pad with the network drawn beside it, eight live examples,
  and download buttons. `build/site-body.html` is the same page with the font inside it.
- Fixed: `who are you?` read as faint anger after the second round (see the README).

## 5.2

- **Lessons in sarcasm.** 4,631 sentences in pairs: a sarcastic one and a sincere twin that opens
  the same way. Sarcastic sentences: 63% to 83%. Hand-written sarcasm: 53% to 72%.
- A hand-written probe for sarcasm (60 sarcastic lines, 30 sincere).

## 5.1

- **Word order.** The word before, a negation within three words, the start of the line: 11,000
  learned corrections, as contextual positioning in `GPOS` (feature `ss07`). Everyday: 86.0% to 87.4%.
- The network is trained six times and the best on the tuning sentences is kept.
- The figure draws arcs for the three strongest cases of order in a line.

## 5.0

- **A trained network in the font.** Layer one in `HVAR`, layer two in `avar` version 2, six tone
  axes that move every outline. Everyday: 87% against 56% for the word lists.
- Proofs that the font and plain arithmetic agree (`tools/prove.py`, `net-check.html`).
- The animated figure of the network, and the card in the corner of the window.
