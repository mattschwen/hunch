# Limits

- Replies, moods and proofreading are English only. The letters cover Western and Central European languages.
- The tones move every character the font has, 314 of them. An accent typed as a character of its own (e, then U+0301) is not in the font: only the ready-made é is.
- The guessing is a small n-gram model and the rest is lists. It cannot reason about anything new.
- Replies have no width, so they are cut off where their container ends. `cut()` on the handle tells a page when, and by how many letters.
- With letter spacing set (by the page, or by a reader for themselves) a reply does take room: the spacing is added to every glyph of it. A page whose lines are not clipped can then scroll sideways; `dist/example.html` clips at the window's edge for that.
- Where text wraps, the font is handed one row at a time and takes the end of each row for the end
  of the text. By default it therefore only finishes a word that is not yet a word, answers and fixes,
  none of which can sit at a soft break. Guessing past a finished word (`ss01`: a longer word, or the
  next word) is meant for single lines; `hunch.js` switches it off on lines that wrap.
- A question that is split over two rows is no question to the font, which is handed one row at
  a time. `hunch.js` reads the line whole and draws the reply after it itself (see "A reply the
  font cannot draw" in [Using Hunch](usage.md#reading-the-font-back)); text in Hunch without the script shows none. Up to 5.51 it was worse.
  The font shaped a question it answers, a sum, and the last two or three words of a text it was
  guessing from, each as one cluster, spaces and all, and a browser cannot break a line inside a
  cluster: Chromium ran the row past its box ("well then, tell me this: what is the capital of
  Peru?" in 33 of the 41 box widths from 20 to 60 letters, by up to 27 letters), or cut a word
  in two where a word may break. Since 5.52 every word is a cluster of its own and such a line
  breaks at its spaces: none of those 41 boxes is overrun, with or without `overflow-wrap`.
  Checked in HarfBuzz, CoreText and Chromium.
- **In Safari** (Mac and iPhone) the later words of a reply do not fade: Safari draws colour glyphs
  of the newer kind (COLR version 1) as blocks, so the script draws those words plain there. All
  else is as in Chromium, the rules that read across words included.
- Motion needs something to drive the axes. Browsers can. Most desktop apps cannot, and there the font is still.
- Word order needs a text engine that varies positioning by axis (`GPOS` value records with
  variation indices into `GDEF`), which is how variable fonts vary their kerning. Checked in HarfBuzz,
  Chromium and CoreText.
- Reading back needs a text engine that varies advance widths (HVAR). The widths were checked in
  HarfBuzz and CoreText; the page-side measuring was checked in Chromium, Safari and Firefox.
- The network reads words and three cases of their order, not sentences; see [where it fails](network.md#where-it-fails).
- The network needs a script to carry twelve widths to twelve axes. An installed font in a desktop
  app has no such script, so there the word lists still do the reading.
- Checked in HarfBuzz, macOS CoreText, Chromium, Firefox and Safari (Mac and iPhone Simulator).
  Windows (DirectWrite) and Android are not yet checked.
  `net-check.html` checks the network in any of them.
