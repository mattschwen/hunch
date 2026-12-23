# A tour: things to type

The best way to meet Hunch is to type into it. **[The guide](https://hunch-ebon.vercel.app/guide.html)**
does exactly this page, live: every example is a line set in the font, and you type into it. This page
is the same tour for reading, with what the font says to each line.

Solid is what you type. Hairline is what the font says. <kbd>Tab</kbd> takes the whole reply;
<kbd>→</kbd> takes one word of it. Every reply below was shaped from `dist/Hunch-Regular.ttf`, the
way a browser does it.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="art/hero-dark.svg">
    <img src="art/hero.svg" width="720" alt="Lines typed into Hunch with the font's replies: questions answered, a word finished, a sum, a misspelling fixed, a sentence closed.">
  </picture>
</p>

## 1. It finishes your words

Start a word and Hunch guesses the rest from up to three words before it.

| You type | Hunch says | <kbd>Tab</kbd> makes it |
| :-- | :-- | :-- |
| `thank y` | `ou for` | `thank you for` |
| `looki` | `ng forward to` | `looking forward to` |
| `tomo` | `rrow` | `tomorrow` |
| `Hun` | `ch` | `Hunch` |
| `have a nice d` | `ay` | `have a nice day` |

It is right about your word 40% of the time after one letter, 53% after two, 63% after three, and saves
a fifth of the letters a writer types ([the figures](knowledge.md)).

## 2. It guesses the next word

After a space it guesses the word that comes next. This is the eager feature, `ss01`, which
`hunch.js` turns on for single lines (where text wraps, the font would take the end of every row for
the end of the text).

| You type | Hunch says | <kbd>Tab</kbd> makes it |
| :-- | :-- | :-- |
| `I am so happy to` <kbd>space</kbd> | `see` | `I am so happy to see` |
| `thank you` <kbd>space</kbd> | `for` | `thank you for` |
| `looking forward` <kbd>space</kbd> | `to` | `looking forward to` |
| `see you to` | `morrow` | `see you tomorrow` |

## 3. It knows where a sentence ends

Where people usually stop, the guess closes the sentence with its mark, and a run of guesses stops
instead of rambling. <kbd>Tab</kbd> takes the full stop too; <kbd>→</kbd> takes the word alone.

| You type | Hunch says | <kbd>Tab</kbd> makes it |
| :-- | :-- | :-- |
| `it went better than e` | `xpected.` | `it went better than expected.` |
| `bring an umb` | `rella.` | `bring an umbrella.` |
| `what a r` | `elief.` | `what a relief.` |
| `before my presenta` | `tion.` | `before my presentation.` |

## 4. It answers questions

About 2,400: itself, capitals, facts, and things worked out when the font was built.

| You type | Hunch says |
| :-- | :-- |
| `who are you?` | `a font with a hunch.` |
| `are you a font?` | `yes. the one you're reading.` |
| `what is a hunch?` | `a feeling about what's next.` |
| `who made you?` | `a person and a machine.` |
| `what is the capital of Peru?` | `lima.` |
| `how many days in february?` | `28. 29 in a leap year.` |
| `what time is it?` | the time, once a page has told the font (`hunch.js` does) |

## 5. It does sums

Plus and minus to 20, times tables to 12, division where it comes out whole, and a few more.

| You type | Hunch says |
| :-- | :-- |
| `12 + 9 =` | `21` |
| `84/7=` | `12` |
| `7*8=` | `56` |
| `what is 7 squared?` | `49.` |
| `is 17 prime?` | `yes.` |
| `what is half of 40?` | `20.` |

Every sum was worked out when the font was built and stored as a rule: it does not calculate, which is
why it stops at small numbers.

## 6. It fixes your spelling

About 800 misspellings get a wave and their fix; so do slips that depend on the next word.

| You type | Hunch says | <kbd>Tab</kbd> makes it |
| :-- | :-- | :-- |
| `I will definately` | `→ definitely` | `I will definitely` |
| `teh` | `→ the` | `the` |
| `recieve` | `→ receive` | `receive` |
| `we could of` | `→ have` | `we could have` |
| `the the` | `→ once` | `the` |

Some slips are only clear in the middle of a line (`its a shame`, `I ate a apple`). They get the
wave, and proofreading fixes them all at once: `Hunch.proofread()` turns
`we could of gone, its a shame` into `we could have gone, it's a shame`, and `I ate a apple` into
`I ate an apple`. Hunch Notes has a button for it.

## 7. It feels the line

A small neural network in the font reads seven tones, and every letter is redrawn to match. The
page around it can follow too: `hunch.js` hands the reading to your CSS and your code.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="art/tones-dark.svg">
    <img src="art/tones.svg" width="640" alt="Seven lines, one per tone, drawn and moved by the font at full strength.">
  </picture>
</p>

Lines it reads clearly, and how strongly (out of 100):

| You type | Reads as |
| :-- | :-- |
| `I am so happy to see you!` | joy 84 |
| `sitting by the lake, everything is quiet and slow` | calm 80 |
| `I am absolutely furious about the bill` | anger 83 |
| `I miss him so much, the house is empty` | sadness 81 |
| `I am terrified of the results` | fear 76 |
| `hurry, the deadline is in ten minutes` | urgency 97 |
| `oh great, another meeting` | sarcasm 100 |

It is a hunch, and sometimes wrong: `I think someone followed me home` should read as fear, and the
network hears only a little (32), the edge of nothing. [The network](network.md) explains how it reads, and where it fails.
The guide draws the network as it reads each line, and each tone as a line graph, key by key.

## 8. It hears your voice

The way you write changes the letters, with no network at all:

- letters climb toward a `?` and thicken toward a `!`, and thin out before `...`
- `CAPITALS` shout, and a drawn-out word (`sooo`) waves
- `*a word between stars*` is stressed, and `(words in brackets)` are drawn lighter, as an aside
- typed faces are drawn as faces: `:)` `;)` `<3` `:(` `>:(` `:'(` `</3`
- words that hurry (`asap`, `deadline`, `urgent`) lean forward

## 9. It answers in kind

End a sentence on a feeling, and the font says something back.

| You type | Hunch says |
| :-- | :-- |
| `I feel so alone.` | `i'm sorry. i'm here.` |
| `I am so happy!` | `glad to hear it.` |
| `this is amazing!` | `glad to hear it.` |
| `what a relief.` | `mm. nice.` |

## 10. Where to try it

| Where | What it is |
| :-- | :-- |
| [The guide](https://hunch-ebon.vercel.app/guide.html) | This tour, live: a line to type into for every chapter, a meter of the seven tones, and what a script can read back. |
| [The website](https://hunch-ebon.vercel.app) | A pad to write in. The whole page takes the colour and mood of what you write. |
| [The map of the words](https://hunch-ebon.vercel.app/words.html) | Every word the network weighs, by its tone, and your line as a walk across them. |
| Hunch Notes (`notes.html`, also on the site) | A small writing app: a note in Hunch, a tone mark on every line, "Fix spelling", read aloud, the network beside the page. |
| The specimen (`specimen.html`, also on the site) | Every feature, every weight, and the network drawn as it reads. |
| `net-check.html` | Says whether your browser runs the font's network itself, and whether its numbers match. |
| Your computer | Install `dist/Hunch-Regular.ttf`: replies and word-list moods work in TextEdit, Pages, Keynote and Notes. |

`make pages` builds the pages from a clone; they carry the font inside, so each works offline from a
file. To put Hunch on your own page, read [Using Hunch](usage.md).
