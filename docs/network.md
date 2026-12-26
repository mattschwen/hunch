# The network

The font holds a trained network with one hidden layer. It reads a line and gives seven tones,
each from 0 to 1: joy, calm, anger, sadness, fear, urgency and, since 5.54, sarcasm. Since 5.61 it
also gives two readings that no letter is drawn by: worry and contrast (see
[Worry and contrast](#worry-and-contrast-two-readings)). No model runs while you type.

| Part | Where it is | What does the arithmetic |
| --- | --- | --- |
| Layer one: 8,517 words and marks, 12 weights each | `HVAR`, on the `NSUM` axis | The text engine. At position k of `NSUM` every glyph is wider by its weight for hidden unit k, so the extra width of a line is the sum of its weights. |
| Word order: 14,457 corrections, 12 numbers each | `GPOS` (feature `ss07`) and `GDEF` | The text engine. A contextual positioning rule adds a second, learned set of widths to a word by what stands before it. See "Word order" below. |
| The wire | a script | It measures the 12 sums and writes them, unchanged, onto the axes `NH01` to `NH12`. A font cannot pass one of its own widths to one of its own axes. |
| Thresholds | `fvar` and `avar` | Each hidden axis ends where its unit is saturated. A region of the `avar` table starts where the unit begins to respond. So a unit is two ramps, one each side of zero. |
| Layer two: 24 ramps to 7 tones | `avar` version 2 | The text engine. Each tone axis (`NJOY` `NCLM` `NANG` `NSAD` `NFEA` `NURG` `NSAR`) is a weighted sum of the ramps. |
| The readings: worry and contrast (5.61) | `avar` version 2 | The text engine. Two more weighted sums of the same ramps, on the axes `NWOR` and `NCON`. No outline moves on them: a page reads them off the font, as it reads the tones. |
| The look | `gvar` | Each tone axis draws the letters with a pen of its own, a typeface of its own at full strength (`src/pens.py`, since 5.58). Tones add, so mood is a smooth surface. |

With the network on (feature `ss06`), the mood words, the words that hurry and the typed faces
no longer set the look by list. Colour is the one thing left to the page: `hunch.js` reads the six
tones back off the font and mixes the ink from them.

## Which engines apply `avar` version 2

Checked here with a small test font and then with Hunch:
HarfBuzz 15.0, FreeType 2.14.3, CoreText on macOS 27.3 and Chromium 158 all apply it, thresholds
included. DirectWrite could not be tested, and Microsoft's variable-font documentation does not
mention version 2. Since then Firefox and Safari (on the Mac and the iPhone) have been checked with
`net-check.html` through `tools/probe.mjs`: both apply version 2, and 300 of 300 lines agree with
plain arithmetic. So that a page can tell where it is not applied, the font carries a flag: the axis `AVOU`
is set by the `avar` table itself, and it widens a private-use glyph. A script that sees no
widening knows version 2 is not applied; `hunch.js` then runs layer two itself, from the same
numbers, and sets the tone axes directly. `net-check.html` repeats the whole comparison in
whatever browser opens it.

## A line being typed is read in two short pieces

The sums add up word by word, and what a word
adds depends on itself and at most four words before it (three before 3 December, when the rule for
"but" reached four). So `hunch.js` reads a line whose beginning it read at an earlier key as that
beginning, plus its last four words with the last word, less those four words alone (`SPLIT`).
In Safari a reading of a 54-letter line takes 2 to 3 ms; of its last few words, under 1.
`tools/prove.py` checks on every beginning of 500 held-out sentences that the two ways give the same
sums, and stops if `SPLIT` is shorter than word order reaches; the probe checks it in each browser
on the line it has typed.

## The two paths give the same numbers

`tools/prove.py` runs every held-out sentence both ways.

| Check | Result |
| --- | --- |
| HarfBuzz, layer one with word order: sums measured off the widths against plain arithmetic | equal on 2,542 of 2,542 sentences |
| HarfBuzz, layer two: tones from the `avar` table against plain arithmetic | largest difference 0.0005 |
| Chromium 158, 300 sentences: sums | equal on 300 of 300 |
| Chromium 158: tones computed by the font | largest difference 0.0005 |
| Chromium 158: tones computed by `hunch.js` | largest difference 0.0000 |
| Chromium 158: nine lines drawn by the font path and by the script path | 20 of 593,810 pixels differ, by at most 3 of 255 |
| CoreText (macOS 27.3), 60 sentences: sums, and tones computed by the font | equal on 60 of 60; largest difference below 0.0001 |

The check earns its keep. The first build with word order agreed on only 1,939 of the 2,543
sentences: a word with an apostrophe has two glyphs, one for each kind of apostrophe, and the
rules had been attached to one of them.

The small differences are rounding: the tables store weights as 2.14 fixed-point numbers.

## How it was taught

One company's models did all the writing and reading (Anthropic's Claude, through the Vercel AI
Gateway), in two roles that do not see each other's work.

1. **The writer** (`anthropic/claude-haiku-5.5`) wrote every line and scored what it meant by it: joy,
   calm, anger, sadness, fear and urgency, 0 to 9 each. That is 49,691 everyday sentences and eleven
   rounds of [lessons](#the-lessons), 49,111 lines, many of them in pairs that open the same way and
   mean different things.
2. **The reader** (the same model) then read every line again, blind: one line among nine others
   drawn from all the files, with no word of its kind or its twin. It says in a few words what happened to
   the writer, then gives nine scores: the same six, and sarcasm, worry and two opposed feelings
   (`tools/teach.py blind`).
3. **Where the two disagree outright** (one hears the line glad and the other hurt, one sarcastic and the
   other sincere, or the reader hears sarcasm nobody was asked for), a better reader
   (`anthropic/claude-sonnet-5.5`) reads it as blind as the first, and its scores take the first
   reader's place: 9,903 lines (`tools/teach.py settle`).

The network learns the average of the writer's scores and the reader's. A lesson whose writer and
reader still name different moods is left out (11,477 of them): the average of two moods is neither.
Leaving them out read 83.3 in a hundred tuning lines as meant, where keeping them read 82.9 (six
trainings each). Nine lines in ten are for training (78,537), one in twenty for tuning, one in twenty
held out.

**How the reader is asked matters more than which model is asked.** On the lines written by hand that
are not sealed, 206 sarcastic and 261 sincere:

| Asked for | Sarcastic lines heard | Sincere lines left alone |
| --- | --- | --- |
| Haiku: nine digits in a row, 20 lines at a time | 71.6% | 90.0% |
| Haiku: only the feelings that are there, each by name, 10 at a time | 96.6% | 85.4% |
| Haiku: the same, after a few words on what happened | 96.6% | 91.2% |
| Sonnet: the same, 40 at a time | 98.5% | 97.3% |

Asked for a row of digits, the model lets them slip out of their places.

Training is a C core driven from Python and takes under a minute. Weights are rounded to whole font
units (the largest is 127). The words the network weighs are the font's own (training shapes each
sentence with the built font), so a change to the word lists comes first: build the font, train, then
build it again. A word earns weights only if at least two training sentences have it. The marks Hunch
uses for `*stress*` and `(asides)` are left out: the few sentences that had them taught the network
that an asterisk is angry. Trained twice on the same lines, the network comes out the same to the last
digit.

The two blind readings cost about six dollars.

### Until 5.70 another model was the second teacher

Jev, a fast decision model reached through an API, judged every line until 5.70, and "agreement with
Jev" was how the network was measured. An open project needs training data it can give away, so 5.71
was taught again from the start with none of Jev's answers: they are not in the data, the targets, the
choice of lines, the choice of word order or the measuring. Figures for versions before 5.71 in the
[changelog](../CHANGELOG.md) count something else and do not compare with the ones here. The demo
page can still ask Jev about a line, on your own machine and with your own key; that is a use of it
and teaches nothing.

## Six networks teach the one in the font

Six trainings from different random starts each read every training sentence, and their average reading
becomes the target of six new trainings, the students; the student that reads most of the tuning
sentences as they were meant is the one in the font. Six readings averaged are steadier than any one,
and a student, the same size as its teachers, learns the average and keeps it. This is the same idea as
an upscaler or a small speech model taught by a large one: a student learns more from a smooth target
than from the labels it was made from. Everyday sentences went from 87.7% to 89.0% and sarcasm
written by hand from 72.5% to 76.9% (means of six). Taking 85% of the target from the six and
the rest from the two teachers did no better (`DISTIL` in `tools/train.py`).

## How good it is

What counts as right, on lines the network never saw:

- a line **written by hand** counts as what it was written to be: sarcastic (heard as sarcastic, and not
  drawn glad), glad (joy or calm, and not sarcastic), angry, or nothing much;
- a **lesson** asked for as sarcasm counts as sarcastic;
- **any other line** counts where its writer and its reader name the same mood, and has to be read as
  that mood; where they name two, it measures nothing.

| Lines | In the font | 5.70's network | Word lists (version 4) | A large model |
| --- | --- | --- | --- | --- |
| Everyday, held out (2,117) | 89.0% | 87.2% | 60.1% | 100.0% |
| Sarcastic, written by the larger model (248) | 81.5% | 77.0% | 0.0% | 95.2% |
| Sarcastic, by hand, three sets (160) | 79.4% | 69.4% | 0.0% | 98.1% |
| Sincere, by hand, three sets (85) | 83.5% | 84.7% | 52.9% | 76.5% |
| Hard everyday lines, by hand (34) | 73.5% | 76.5% | 41.2% | 100.0% |
| Hostile swearing, by hand (14) | 92.9% | 100.0% | 35.7% | 100.0% |
| Friendly or glad swearing, by hand (12) | 100.0% | 91.7% | 50.0% | 100.0% |
| Chat writing, by hand (43) | 69.8% | 69.8% | 20.9% | 81.4% |
| A feeling named, plain questions, warmth after a question, by hand (149) | 87.2% | 87.9% | 51.0% | 92.6% |
| Praise that is meant and mock praise, by hand (114) | 86.0% | 83.3% | 32.5% | 87.7% |
| Twins that turn on a deciding word, held out (194) | 74.7% | 78.9% | 53.1% | 100.0% |
| Warm messages with no twin, held out (94) | 86.2% | 81.9% | 42.5% | 100.0% |
| Swearing, held out (77) | 75.3% | 77.9% | 32.5% | 100.0% |
| Capitals, held out (33) | 75.8% | 72.7% | 9.1% | 100.0% |
| Everyday lines with a negation (418) | 85.4% | 82.5% | 43.1% | |
| Urgency on everyday lines (F1 score) | 0.90 | 0.84 | 0.38 | |

The last column is Claude Haiku 5.5 seeing only the line: about as far as a student of it can get. On
everyday lines and held-out lessons it is at 100% by the way they were chosen, and 5.70's network was
taught by another teacher, so the lines written by hand are the fairer test between the two. Those sets
are small: 60 lines have a margin of error of about ten points either way, the three sets of sarcasm
together about six. These sets were looked at while this version was made.

Three more sets are sealed: they are read once in a round of work and nothing is chosen by them. They were
read after the first full training of this version, and then the rule about lessons with two moods was
added, for the sake of the open sets above, and the network trained again. So these figures are the first
training's, and the network in the font has not been held to them:

| Sealed, by hand | First training of 5.71 | 5.70's network | A large model |
| --- | --- | --- | --- |
| Emoticons, "but", worried questions, stretched letters (30) | 83.3% | 90.0% | 100.0% |
| Chat writing (37) | 73.0% | 75.7% | 86.5% |
| The mood of worried and mixed lines (75) | 70.7% | 77.3% | 100.0% |

That is 105 of 142 moods where 5.70's network has 113, and worry and contrast a little better. Eight
lines is within what chance does to sets this small, but it points one way: the hard lines of a chat
are not read better for this change of teacher, and may be read a little worse.

## The lessons

Everyday sentences alone do not teach the hard cases. Each round of lessons was written for one way
the network went wrong, with the lines that would measure it written by hand first.

| Round | Lines | What it is for |
| --- | --- | --- |
| 1 (`sarcasm-train.tsv`) | 4,631 | Sarcasm, each line with a sincere twin that opens with the same words (`Love how the printer jams every single time I need it` / `Love how the printer team fixed the jam in ten minutes`). Without the twins the network would learn that `thanks` is angry. |
| 2 (`sarcasm-train2.tsv`) | 9,507 | Variety: twenty voices, ten kinds of trouble, twins that change as few words as they can. A fifth are sarcasm with no pleasant word and a plain twin, because `who are you?` had come out faintly angry. |
| 3 (`lessons-train3.tsv`) | 12,300 | Every mood: twins that differ by one to three deciding words (scared against sad, calm against plain, a feeling turned over by a negation), warm messages, and eight more kinds of sarcasm. 2,785 of the warm messages have no sarcastic twin: with one for each, a warm opening read as sarcastic as often as not. |
| 4 (`swearing-train.tsv`) | 1,913 | The 58 swear words the font reads and never suggests (`data/swearing.txt`), in every mood: at someone, at a thing, for joy, between friends. |
| 5 (`slang-train.tsv`) | 757 | Chat slang, read and never suggested (`data/slang.txt`). |
| 6 (`caps-train.tsv`) | 865 | Lines in capitals: people shout for joy too. |
| 7 (`sarcasm-train4.tsv`) | 1,779 | Sarcasm in those three registers, with sincere twins. |
| 8 (`lessons-train5.tsv`) | 1,903 | Worried questions with plain twins, feelings turned by "but", emoticons. |
| 9 (`lessons-train6.tsv`) | 4,534 | Worry and two opposed feelings, each line with a twin ([below](#worry-and-contrast-two-readings)). |
| 10 (`lessons-train7.tsv`) | 7,608 | A feeling felt and the same word only named (`the meter says sad for some reason`); a complaint put as a question and a plain question that opens the same; warmth after a question and mock praise after a complaint. |
| 11 (`lessons-train8.tsv`) | 3,314 | Praise that is meant and opens as mock praise does, most of it with no mock twin; questions that name the feeling a page shows. |

What they add, in lines read as meant out of a hundred, for trainings that stop after a given round.
Each figure is the mean of six trainings without distilling, all on the same font:

| | none | 1 | 1 to 2 | 1 to 3 | 1 to 7 | 1 to 9 | 1 to 10 | 1 to 11 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Everyday, held out | 88.1 | 87.9 | 87.7 | 88.1 | 87.9 | 88.0 | 87.4 | 87.7 |
| With a negation | 85.0 | 83.7 | 83.9 | 83.7 | 83.2 | 82.4 | 81.7 | 82.2 |
| Sarcastic, by the larger model | 53.6 | 75.3 | 79.8 | 81.5 | 81.8 | 80.8 | 81.7 | 79.2 |
| Sarcastic, by hand | 37.0 | 64.7 | 75.2 | 75.2 | 77.7 | 77.5 | 76.5 | 72.5 |
| Sincere, by hand | 72.5 | 83.7 | 83.3 | 84.1 | 83.5 | 86.7 | 82.9 | 85.1 |
| Twins that turn on a word | 68.3 | 69.0 | 68.0 | 73.1 | 74.6 | 72.8 | 73.3 | 73.7 |
| Warm messages | 68.1 | 69.0 | 68.1 | 83.2 | 78.9 | 80.1 | 78.4 | 80.1 |
| Swearing | 65.4 | 64.9 | 65.4 | 67.5 | 80.5 | 82.2 | 78.6 | 77.5 |
| Capitals | 54.0 | 59.1 | 60.1 | 65.1 | 71.2 | 70.7 | 67.7 | 65.7 |
| Chat writing, by hand | 58.1 | 61.2 | 57.8 | 63.2 | 60.1 | 67.1 | 68.2 | 65.9 |
| Ninth probe, by hand | 69.7 | 70.4 | 71.0 | 70.7 | 68.3 | 69.6 | 85.0 | 85.9 |
| Tenth probe, by hand | 57.0 | 66.1 | 68.3 | 71.0 | 70.5 | 67.8 | 77.9 | 84.2 |

Two trainings differ by about half a point on the everyday sentences and by two to five on the small
sets, so read the small sets in steps of five.

Some things learnt on the way:

- **The trouble has to be in the words.** A sum of words can learn that praise followed by something
  going wrong is not praise. It cannot learn sarcasm that names nothing going wrong.
- **More of the same does not help; other words do.** After a quarter of the first round, sarcasm written
  by hand stopped improving. In the eleventh round, counting the lines two or four times over did
  little, and lines with late trains and broken taps going well for once did the rest.
- **What is rare in the lessons is learnt wrong.** The word `anger` was in 11 training lines, and 6 were
  angry, so naming it counted as feeling it. An opening with `oh` was sarcastic 85 times in 100, because
  every sincere line had been written beside a sarcastic one.
- **A line can ask for what it names.** `This is a test, why is this showing up as anger? I love you!`,
  typed by the project's owner, read as anger; what fixed it was lessons typed into the page about the page.

## Words as the font reads them

Where the font reads a line (feature `ss07`, which the measuring script turns on and drawn text never
does), it reads it more kindly than it draws it:

- a **misspelling** it knows counts as its fix, in word order too: `dont do that` is a negation;
- a **word in capitals** is the word, and its first capital carries one weight for shouting;
- a **letter typed three or more times** in a row is read once: `noooo` is no, `AAAAH` is ah, and `good`
  keeps its double;
- each kind of **emoticon** is one glyph: smile, laugh, sad, cry, wink, tongue, unsure, love, broken heart,
  shock, angry, flat. A time (`12:30`) and a link (`https://`) hold none.

Every word glyph is split by the same length rule whatever its weights, so the font does not depend on
the last training.

## Worry and contrast: two readings

Since 5.61 the network has two more outputs beside the seven tones:

- **worry**: the writer is uneasy about something that may happen or may be true, or dreads an answer.
  A question can be worried with no word for fear in it (`is the lump serious?`);
- **contrast**: the line holds two opposed feelings, one pleasant and one unpleasant, usually turned by
  "but", "though" or "although" (`I love my job but I am so tired.`).

They are readings, not tones: `src/net.py` keeps them in `READS`, apart from `TONES`. Each has an axis
(`NWOR`, `NCON`), a probe glyph and a row of the `avar` table, and no face, so no letter is drawn by
them. That is what keeps them light: an output is 24 numbers, where a face of its own is about 0.4 MB
of `gvar`. A page reads them with `Hunch.net.reads(sums)`, or from `data-hunch-worry` and
`data-hunch-contrast` on a line. Twelve hidden units carry them at no cost to the tones; fourteen did
no better.

The ninth round was written for them: 1,420 worried questions over ten kinds of trouble and 449 worried
lines with no question, each with a plain twin, and 449 lines with two opposed feelings, each with a twin
that has the same joining word and one feeling only. What the writer meant counts for two thirds of the
target there and the reader for one: the reader hears some worry in half of the plain twins (`the
surgeon said the word biopsy and then went over the consent forms`). Of every other line the reader's
score is the target. It scores how strong a worry is, and a clear one gets 5 to 7 of 9, so its scores are
stretched until 4 is over one half (`PRESENT` in `tools/train.py`).

| | Meant so | Right | Right, 5.70 | F1 | F1, 5.70 |
| --- | --- | --- | --- | --- | --- |
| Worry, everyday, held out | 321 of 2,542 | 91.9% | 88.6% | 0.65 | 0.60 |
| Contrast, everyday, held out | 32 of 2,542 | 98.7% | 97.8% | 0.42 | 0.32 |
| Worry, by hand, sealed | 49 of 141 | 90.1% | 83.7% | 0.85 | 0.75 |
| Contrast, by hand, sealed | 30 of 141 | 90.8% | 88.6% | 0.73 | 0.76 |

The lines by hand are the sealed eighth probe, read by the first training of 5.71 (see above).

## Word order

A sum of words cannot tell `not happy` from `happy, not sad`. Four cases of order are in the font, each
as a correction added to a word's twelve weights, 14,457 in all:

| Case | Key | Rule in the font |
| --- | --- | --- |
| The word follows a given word | `oh great`, `no longer`, `so alone` | after a space, or after a comma and a space: the 12,000 commonest pairs |
| A negation stands shortly before | `~happy`, `~miss` | one of 27 negations within three words, with only spaces between |
| A turning word stands shortly before | `>awful`, `>fun` | "but", "though" or "although" within four words, with only spaces between |
| The word opens the line | `^thanks`, `^excuse` | nothing at all stands before its first letter |

Nothing is substituted, so the corrections add up: `happy` in `not happy` gets its own weights, the
correction for following `not`, and the correction for standing under a negation. `tools/order.py`
picks the cases from the training sentences (each must be in at least three). The rules are plain
`GPOS` contextual positioning whose value records carry no fixed advance, only a variation index
into `GDEF`: the correction is twelve deltas on the `NSUM` axis, like the word weights in `HVAR`.
They sit under feature `ss07`, which only the measuring script turns on, so drawn text is untouched.

What it adds, as the mean of six trainings without distilling, with the lessons in both:

| | Without order | With order | Spread between trainings, in points |
| --- | --- | --- | --- |
| Everyday, held out | 85.3% | 87.7% | 0.4 |
| With a negation | 78.5% | 82.2% | 1.4 |
| Urgency (F1 score) | 0.87 | 0.89 | 0.6 |
| Sarcastic, by the larger model | 74.4% | 79.2% | 1.4 |
| Sincere twins of sarcasm, held out | 74.5% | 75.3% | 1.8 |
| Sarcastic, by hand | 70.6% | 72.5% | 2.0 |
| Sincere, by hand | 84.5% | 85.1% | 2.3 |

Tried and dropped, because they did not help on the tuning sentences: pairs with one word between, the
word before `!` or `?`, the last word of the line, more pairs, sixteen or twenty-four hidden units in
place of twelve, and a rule that weighs a word differently when praise stands up to nine words before it.

## Tried, and left as it is (4 December)

Both trials were made on 5.61, with the labels and the measure of that time; what they found is about
the network and not about the labels.

**Making it smaller.** The network is about a fifth of the font file: of the tables compressed one by
one, `GPOS` (the order rules) is 152 KB, `GDEF` (their deltas) 122 KB and `HVAR` (the word weights) 97 KB,
out of 1,992 KB; `GSUB`, the replies, is 1,106 KB. Dropping small rows gains nothing: the weights are not
sparse. Training with a quarter fewer words and a third fewer order rules read the tuning and the
everyday sentences no worse, and then did not hold on the probes written by hand: they fell by one to
four points. The rare words and the small rules are what the hard lines are read by, and sentences
drawn like the training ones cannot show it. The weight of the file is in the replies, and that is
where a lighter font would have to come from.

**Learning from pairs.** A second kind of lesson asked, of each pair of twins, that the one meant higher
reads higher. It did what it asks, and twins read further apart. It did not read better, and it called
twice as many sincere everyday lines sarcastic. If twins that read further apart are ever wanted for
their own sake (the letters bend with the strength of a tone, so it would show), the arm to take up is
the mildest: half weight or a quarter, no urgency, students taught line by line.

## Where it fails

- Sarcasm that names nothing going wrong reads as it is written: `Glad you could finally join us`,
  `Good to see the roadworks are back for their fifth summer.`, `So proud of the printer for managing
  half a page.` The trouble there is in what the reader knows, not in any word.
- Of the 190 sarcastic lines written by hand, 156 are heard as sarcastic (four in five); a large model
  hears all but a few.
- Of the 139 pleasant lines written by hand, most of them opening as mock praise does, 19 are taken for
  sarcasm, about one in seven. `Really smart to book the tickets before they sold out.` reads as anger.
  `Lovely weather for a picnic, bring a blanket.` is glad, but only just, and its sarcasm is 0.51.
- Mild warmth after a question is lost: `why is it purple? I really like it` and `is it meant to do that?
  I like it a lot` read as nothing. `I love it` is heard.
- A question that names two things at once can read as a mood: `why is it telling me this is sarcastic?`
  reads anger 0.42.
- It cannot follow a thought across a line. Order reaches three words (four after "but") and stops at
  punctuation.
- A few bare words can be too little: `happy, not sad` reads as nothing (5.70 heard joy), where `I am happy,
  not sad` reads as joy.
- A plain fact in friendly words can read as glad: `Everyone but Sam has signed` reads joy 0.53.
- Two opposed feelings are noticed more surely than which of them wins: `I love my job but I am so
  tired.` has contrast 1.00, and joy over sadness by 0.33 to 0.32.
- Worry is heard in a plain question that opens the way worried ones do: `what if we had pasta tonight?`
  reads worry 0.60, for its "what if". Of the held-out twins written for worry, seven in ten are told
  apart, fewer than 5.70 managed, while worry on everyday lines is right more often than it was.
- A line whose feeling is all in the situation reads as nothing (`there is an empty chair at the table
  this year`).
- A racing heart reads as fear whether the ride was fun or not.
- A word the font does not know, or met in fewer than two sentences, weighs nothing.
- Writer, reader and the better reader are all models from one company. Where they share a blind spot,
  nothing here shows it, except on the lines written by hand.
- The training sentences were written by a model, in one register of English. Text that looks different
  will be read less well than these figures say.

## Watching it

The home page, the guide and the specimen hang the network from the line itself: under each word stands
a mark as wide as the word, and from the marks the path to the strongest tone runs through the twelve
hidden sums. On the guide, the specimen and in Hunch Notes, "Network" also opens it at the right edge of
the window, or at the foot of a phone, for the line you are writing.

How to read it:

- **A wide ribbon** is a share. From a sum to the tone it is as wide as that sum's part in the tone, and
  from a word to a sum as wide as the word's part in the sum. The thicker the mark under a word, the more
  the word counts.
- **A dashed line** pulls away from the strongest tone. A thin one feeds another tone, or is a word's
  strongest wire off the path. All other wires are left out: a line of twelve
  words has about 250.
- **A disc** is a sum above nothing, a ring one below it; the fuller, the stronger.
- **No path** means that no tone is strong. A tone is named, and its path drawn, from 30 out of 100, where
  the page also takes its colour. Plain lines have a little of this and that: "How are you doing today?" has
  13 of anger, which the numbers show and nothing more.
- **An arrow** from one word to a later one says that the second is weighed by the first.
- **The graphs** show the last 40 keys. Worry and contrast are read too, but no letter is drawn by them.

You can also play it, on the home page, the guide and the specimen:

- **Lift a word out.** Point at a word's mark and only its ribbons stay, with what the line would read as
  without it. Press the mark and the word leaves the line. It leaves a hole as wide as itself, and the font
  reads the line as if the word were not there. Press it again, or "Put it back".
- **Push the line to a tone.** Press a tone, and the page looks for the change that brings the line nearest
  to it: another word in the place of one of yours, a way to begin or to end. It has the font read each
  candidate, types the best one, goes on from there three times at most, and says what it changed and how
  many it tried. "the meeting is at noon" becomes "oh great, the meeting is at noon".
- **Go back.** Move along the graphs under the tones, with the mouse or the arrow keys, and the figure shows
  the line as it stood at that key.

**[Every word on one map](https://hunch-ebon.vercel.app/words.html)** shows the first layer whole: 7,800
words, each placed by the seven tones the font reads in it as the first word of a line. The line you write is
a walk over that map, placed by the same rule after each word. The places are worked out from
`data/net/weights.json` when the pages are built (`tools/wordmap.py`), and the browser checks hold them to
what the font says. Swear words are weighed too, and left off the map.

Of a line longer than twelve words it draws the twelve that count most. Ribbons, sums and bars ease to
their new values, and a dot runs along each ribbon that a newly typed word has just fed. The drawing is
`src/netfig.js`; it reads everything it shows off the font, the arrows included: it compares what a
word adds where it stands with what the same word adds on its own.
