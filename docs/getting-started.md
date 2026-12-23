# Getting started

Pick the path that fits. Each step says what you should see, so you know it worked.

| I want to | Time | Path |
| :-- | :-- | :-- |
| see what Hunch does | 1 minute | [1. Try it in the browser](#1-try-it-in-the-browser) |
| play with everything on my machine | 5 minutes | [2. Run it locally](#2-run-it-locally) |
| put it on my own page | 5 minutes | [3. Use it on a page](#3-use-it-on-a-page) |
| change what the font knows, or how it looks | 15 minutes | [4. Build the font](#4-build-the-font) |

Stuck? See [When something does not work](#when-something-does-not-work).

## 1. Try it in the browser

1. Open **[the guide](https://hunch-ebon.vercel.app/guide.html)**.
2. In chapter 1, the line already says `thank y`.
   **You should see** a faint `ou for` after it, and "Hunch says ou for" under the line.
3. Click in the line and press <kbd>Tab</kbd>.
   **You should see** the line become `thank you for`, the hairline thickening into ink.
4. Go to chapter 7 and press one of the "Try" lines.
   **You should see** the network drawn reading it (words, hidden units, seven tones, the strongest in
   bold), a line graph of each tone, and the whole page take the colour of the line.

Nothing you type is sent anywhere: every reply comes from the font file.

## 2. Run it locally

You need Python 3.10 or newer, and `git`. Nothing else for this path.

```bash
git clone https://github.com/mattschwen/hunch.git
cd hunch
make doctor
```

**You should see** a list of ticks and crosses. For this path only the first group, "To play",
matters. If a line has a cross, the line under it says the command that fixes it.

```bash
make setup
make play
```

`make setup` makes a virtual environment with the five Python packages (a minute or two, once).
`make play` makes the pages from the fonts in `dist/` the first time (about a minute), then serves the
project on this machine and opens a start page.

**You should see** "Hunch is at http://127.0.0.1:8000/" in the terminal, and a browser tab with the start
page: the guide, the five pages, the six examples and these docs. Stop it with <kbd>Ctrl</kbd>+<kbd>C</kbd>.

Where to go from the start page:

| Page | What to do there |
| :-- | :-- |
| The guide | Type into each chapter's line; press the "Try" buttons; open "How it does it". |
| Examples | Read them in order, 1 to 6, with the source open beside each. |
| Hunch Notes | Write a whole note. Each line gets its tone; "Fix spelling" fixes every wave. |
| The specimen | Every feature and every weight; the network drawn large. |
| Network check | Whether your browser runs the network inside the font, and whether the numbers match. |

## 3. Use it on a page

1. Copy `dist/hunch.js` and `dist/Hunch-Regular.woff2` (and `dist/Hunch-Bold.woff2` if you set bold
   text) next to your page.
2. Add one tag and mark an element:

   ```html
   <script src="hunch.js" data-font="Hunch-Regular.woff2"></script>
   <div data-hunch contenteditable>thank y</div>
   ```

3. Open the page through a web server, not as a file (a browser will not load a font from `file://`
   for a page). For a quick one: `python3 -m http.server`, then open http://localhost:8000.

   **You should see** `thank y` with a faint `ou for`; <kbd>Tab</kbd> takes it.

Then take what you need from the examples (start them with `make play`, or read them in
[`examples/`](../examples/)):

| Example | Shows |
| :-- | :-- |
| [1. Just the font](../examples/01-just-the-font.html) | No script: replies, answers, fixes and moods from the font alone |
| [2. One tag](../examples/02-one-tag.html) | `hunch.js`: Tab, the network, motion; options as attributes |
| [3. Colour by mood](../examples/03-mood-colours.html) | Styling from `data-hunch-mood` and `--hunch-mood`, CSS only |
| [4. A chat box](../examples/04-chat-box.html) | A composer: the reply as text, a Take button for phones, Enter to send |
| [5. Watch the network](../examples/05-network.html) | `hunch-netfig.js`: the network drawn reading a line, and each tone as a line graph |
| [6. Read the font back](../examples/06-read-back.html) | `Hunch.read`, `Hunch.proofread`, the network's numbers, from code |

[Using Hunch](usage.md) documents every option, method and CSS hook.

## 4. Build the font

```bash
make setup      # once
make fonts      # dist/Hunch-Regular.* and dist/Hunch-Bold.* (about two minutes each)
make check      # 435 font tests, the proofs, the docs links, the local servers, the letters
make play       # see your change
```

**You should see** `0 failed` from the tests, and "equal to plain arithmetic: 2542 of 2542" from the
proofs. Things to change, and where:

| To change | Edit | Then |
| :-- | :-- | :-- |
| answers to questions | `src/answers.py`, `data/facts.txt`, `data/capitals.txt` | `make fonts check` |
| misspellings it fixes | `data/typos.txt` | `make fonts check` |
| words in a mood | `data/moods.txt` | `make fonts check` |
| the word guesses | `data/words_*.txt`, `data/phrases*.txt`, or count the runs again (`.venv/bin/python tools/guess.py corpus 8`) | `make fonts check`, `make measure` |
| how a tone looks | draw it: [`design/BRIEF.md`](../design/BRIEF.md) | `make fonts` |

After a change to the pages (`src/*.html`, `src/shell.css`, `src/shell.js`, `src/netfig.js`), run `make pages`: `make play` only makes
pages that are missing.

[Building and training](building.md) covers the browser checks, CoreText, and teaching the network
again; [Tests, proofs and measures](testing.md) lists every check.

## When something does not work

| What you see | Why | What to do |
| :-- | :-- | :-- |
| No hairline after your text at all | The font did not load: the page was opened as a file, or the font path is wrong | Serve the page (`make play`, or `python3 -m http.server`) and check `data-font` points at the `.woff2` |
| A reply shows, but <kbd>Tab</kbd> moves to the next field | There is no reply where the caret is, or `data-hunch-accept="off"`, or the element is not driven by `hunch.js` | Put the caret at the end of the line; check the element has `data-hunch` |
| The end of a reply is cut off | Replies have no width, so a narrow box cuts them | Make the box wider, or show `handle.reply()` as text when `handle.cut() > 0` |
| No guess after a space | Guessing past a finished word is off where text wraps (and off without the script) | Use a single line, or `data-hunch-eager` |
| The network card says "Computed by the script" | This browser does not apply `avar` version 2; the script does layer two instead | Nothing: the numbers are the same (`net-check.html` proves it) |
| Faded words in a reply look plain in Safari | Safari draws newer colour glyphs as blocks, so the script draws them plain | Nothing: expected |
| `make pages` says "No module named fontTools" | The Python packages are not installed | `make setup` |
| "build/meta.json is from another build of the font" | The glyph map and the fonts come from different builds | `make fonts` |
| `make play` says the port is in use | Another server has port 8000 | Nothing: it takes the next free port and says which |
| Examples are blank when opened from the folder | They load `../dist/` files, which a browser will not do from `file://` | Open them through `make play` |
| A Vercel deploy says "Blocked" | The CLI sent a commit author who is not on the Vercel team | See [Publishing the website](building.md#publishing-the-website) |

`make doctor` checks most of this at once.
