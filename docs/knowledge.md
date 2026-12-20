# What the font knows

- Words: about 8,000, and about 51,000 contexts of one, two or three words for guessing what comes next.
  Where no continuation clearly leads, the most common one is shown in the faintest hairline.
  Since 5.53 the guesses also count how often words follow each other in the network's 65,000
  training sentences (`data/runs.txt`, made by `tools/guess.py corpus`: 18,022 runs seen eight
  times or more). Measured by `tools/guess.py` on sentences none of the lists was made from:

  | | 5.522 | 5.53 | 5.56 |
  | --- | --- | --- | --- |
  | Letters a writer need not type (Tab takes a guess that is their word), 3,897 held-out sentences | 14.4% | 20.4% | 20.9% |
  | The same, on 290 lines written by hand | 15.3% | 20.3% | 20.8% |
  | The guess is the word, after its first letter | 26.3% | 38.6% | 40.2% |
  | after two letters | 39.0% | 51.8% | 52.8% |
  | after three letters | 49.5% | 62.3% | 62.7% |
  | Right after a space, the guess is the next word (the eager feature, ss01) | 5.7% | 16.2% | 17.7% |
  | After the last word of a sentence, a next word is still guessed (lower is better) | | 53.5% | 23.3% |
  | Pressing only Tab from two words, the result is a whole sentence (400 openings; judged by Jev, and since 5.71 by a larger model, which says 30.0%) | | 21.0% | 31.5% |

  Since 5.55 three words back can change a guess (backwriting), and since 5.56 the counted runs say
  where sentences end and how often their words were seen at all (`#` lines). Where a sentence ends
  after the words 40% of the times they are seen, the guess after a space stops; from 70%, a guess
  closes the sentence with the mark writers agree on (`before my deadlin` guesses `e.`), right 76% of
  the time it shows. Tab takes the mark with the word; the right arrow takes the word alone.

  The word a guess runs on with after the word it completes (`thank y` gives `ou for`) still comes
  from the lists written by hand alone: a second word shown by default must be a sure one. Two runs
  the teaching prompts quoted as examples (`no longer scared`, `not happy`) are left out: the larger
  model wrote them far more often than people do. The font is 1.28 MB as a web font where it was
  1.16, and HarfBuzz shapes a line being typed in 104 microseconds where it took 103.
- Answers: about 2,400 questions. Itself, capitals, element symbols, opposites, general facts, and things
  worked out at build time: sums in words, division, squares and square roots, halves and doubles,
  primes, odd and even, Roman numerals, days in each month, the alphabet.
- The time, the weekday, the date, the month and the year, once a page has told it (`what time is it?`,
  `what is the date?`, `what year is it?`). Where nothing tells it, it says `i can't tell. i'm a font.`
- Sums: plus and minus to 20, times tables to 12, division where it comes out whole (`84/7=`).
- Misspellings: about 800 common ones, and slips that depend on the next word: `could of`, `more then`,
  `its a`, `their is`, `to much`, `your welcome`, `suppose to`, `a apple`, `an car`, a small word typed twice.
- Mood: about 460 words in five moods. `not` turns a mood over, `a bit` and `kind of` turn it down,
  `so` and `very` carry it at full strength. Words that hurry (`asap`, `urgent`, `deadline`)
  lean forward, and `hunch.js` leans the whole line after them. A sentence that ends on a mood word
  gets a short reply in kind (`I feel so alone.` gets `i'm sorry. i'm here.`).
- Typed faces are drawn as faces and count as moods: `:)` `;)` `<3` `:(` `>:(` `:'(` `</3`. A face that ends the text gets a word back.
- Inflection: letters climb toward `?`, thicken toward `!`, thin out before `...`. Capitals shout,
  a drawn-out word (`sooo`) waves, `*a word between asterisks*` is stressed, and `(words in brackets)`
  are an aside, drawn lighter.
