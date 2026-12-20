/* hunch.js: drop-in runtime for the Hunch typeface.

   The font does its reading, replying and feeling by itself.  This script supplies the
   few things a font cannot have: a clock, the time of day, your typing rhythm, and
   (optionally) the verdict of outside models.

   <link> nothing.  One tag:

     <script src="hunch.js" data-font="Hunch-Regular.woff2" data-font-bold="Hunch-Bold.woff2"></script>
                                                 (data-font-bold is optional)
     <div data-hunch contenteditable></div>          any element; editable ones get more
     <p data-hunch>thank y</p>

   Options, as attributes on the element:
     data-hunch-colour="off"      no mood colour
     data-hunch-motion="off"      no movement
     data-hunch-replies="off"     no hairline replies (plain letters, still with feeling)
     data-hunch-feeling="off"     no moods or inflection
     data-hunch-eager             also guess past a finished word: a longer word, the next word.
                                  On by default in inputs and editable elements, off elsewhere;
                                  ="off" turns it off.  It switches itself off on text that wraps.
     data-hunch-symbols           arrows, comparisons, curly quotes, long dashes
     data-hunch-bridge="/tone"    ask an outside model for the tone of each editable line
                                  (see tools/serve.py; never set this to a third party)
     data-hunch-accept="off"      Tab does not take the reply (editable elements, inputs, textareas)
     data-hunch-announce          repeat the reply as text in a live region, for screen readers
     data-hunch-net="off"         read the tone from the word lists, not from the network in the font

   Or from script:  Hunch.attach(element, { colour: true, motion: true, bridge: '/tone' })
     -> { set(name, value), mood(name, strong), reply(), accept(), proofread() }
   Hunch.ready        a promise: the font is loaded and can be measured.
   Hunch.read(text)   the reply the font draws after `text`, as a string.  The page gets it by
                      measuring: see "reading the font back" below.
   Hunch.proofread(text)   `text` with every marked word fixed, read out of the font the same way.
   Hunch.feel(text)   how the font reads the feeling of `text`: { joy, calm, anger, sad, fear, loud,
                      trail, urgent, letters }.  Hunch.mood(feel) picks the strongest: { mood, strength }.

   Hunch.net          the tone network in the font: net.sums(text) measures its hidden sums (true
                      after the text: read the whole line, not the kept beginning and its end),
                      net.fromFont(sums) reads the seven tones the font computes from them,
                      net.tones(sums) is the same arithmetic by script, net.applied() says whether
                      this browser applies avar version 2 (where it does not, the script's tones are used),
                      net.byScript(true) makes the script do it everywhere, net.model() returns the axis
                      names and layer two (for a page that wants to draw the network).
                      net.reads(sums) gives the two readings the font makes and draws no letter by,
                      [worry, contrast], 0 to 1 each: unease about what may come, and two opposed
                      feelings in one line.

   Every attached element also carries the font's own reading, for your CSS:
     [data-hunch-mood="anger"] { ... }              joy | calm | anger | sad | fear, or absent
     border-color: var(--hunch-mood, currentColor)  the mood's colour
     opacity: var(--hunch-mood-strength)            0 to 1
     [data-hunch-worry], [data-hunch-contrast]      present (with the value, 0.50 to 1.00) where the font reads it
   and options.onMood({ mood, strength, feel }, element) is called when it changes.
   In an editable element with several lines (div, p or li children) the element carries the reading
   of the line the caret is in, and every line carries its own data-hunch-mood and --hunch-mood.
*/
(function (root) {
  'use strict';
  var doc = root.document;
  var still = root.matchMedia && root.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var MOODS = { joy: ['ss16', 'ss11'], calm: ['ss17', 'ss12'], anger: ['ss18', 'ss13'],
                sadness: ['ss19', 'ss14'], fear: ['ss20', 'ss15'] };
  var SURE = 0.6;
  // The tone network.  Every weight of it is in the font (see src/net.py); this block only names
  // its axes and repeats its second layer, for engines that do not apply version 2 of the avar
  // table.  It is written here by tools/specimen.py from data/net/weights.json.
  /* net:begin */
  var NET = {"hidden":["NH01","NH02","NH03","NH04","NH05","NH06","NH07","NH08","NH09","NH10","NH11","NH12"],"tones":["NJOY","NCLM","NANG","NSAD","NFEA","NURG","NSAR"],"reads":["NWOR","NCON"],"up":[[6.13,102.65],[0.18,96.69],[0.85,97.36],[0.36,96.88],[0.01,96.52],[1.1,97.61],[31.69,128.21],[0.54,97.05],[1.18,97.69],[9.93,106.44],[3.22,99.73],[40.44,136.96]],"down":[[4.4,100.91],[26.02,122.53],[2.66,99.17],[6.07,102.58],[0.39,96.91],[30.49,127.0],[24.38,120.89],[0.03,96.55],[9.58,106.09],[65.76,162.27],[14.58,111.09],[0.49,97.0]],"vp":[[0.14856,-0.09806,-0.05648,0.25332,0.35957,-0.13991,-0.00661,-0.11904,0.23783,0.15,-0.11039,-0.18048],[0.08033,-0.1598,0.00919,0.11462,0.20061,0.09671,-0.11064,-0.01054,0.02492,0.00949,0.18099,-0.07785],[-0.08568,0.30277,0.12773,-0.19116,0.16912,-0.02983,-0.02328,0.0559,-0.14774,-0.14565,-0.21894,0.14412],[-0.01223,-0.082,-0.04759,-0.08945,0.10254,-0.01609,-0.05261,-0.03589,-0.06309,0.11651,-0.07748,-0.01859],[-0.00291,0.12944,0.00199,-0.03135,-0.0083,-0.08049,0.18518,-0.03779,0.00546,-0.11661,0.21391,0.04881],[0.11241,0.16126,0.04649,-0.12537,-0.05064,-0.0902,0.06446,-0.08131,0.14225,-0.05358,0.19854,0.01063],[-0.32233,-0.4909,0.17648,-0.38051,0.40034,-0.15074,-0.0321,0.2761,-0.35841,-0.3589,-0.28093,0.4373],[-0.04763,0.06563,0.02332,0.22228,-0.37133,-0.30544,-0.23068,-0.08916,-0.1137,-0.20449,0.39639,-0.04649],[0.18833,-0.29583,-0.22918,0.0727,0.04993,-0.13823,0.42353,-0.21105,-0.33834,-0.15359,-0.14711,-0.12936]],"vn":[[0.12932,-0.01528,-0.23629,0.04505,-0.2414,-0.05174,-0.16958,-0.19836,-0.05086,-0.1058,0.01466,-0.20503],[0.03057,0.11297,-0.15706,0.01046,-0.1125,-0.06096,-0.00059,-0.08702,0.02488,-0.02423,-0.1424,-0.05142],[-0.14311,-0.10233,-0.18544,-0.04683,-0.19654,0.08129,0.153,0.24851,-0.03925,0.01951,0.03674,0.20649],[-0.06478,0.0716,0.28658,0.01245,-0.11518,0.02429,0.00904,0.07113,0.09953,-0.08204,-0.02507,0.11225],[-0.0156,-0.00962,0.29405,-0.01064,-0.17513,0.06564,-0.03503,0.04782,-0.09571,0.02648,-0.02498,-0.08806],[-0.10318,-0.03884,0.04742,0.12187,-0.02397,0.06535,0.00738,0.12448,-0.17312,0.04292,-0.0349,0.09047],[-0.30588,-0.10328,-0.21041,-0.07515,-0.66262,0.21874,0.31462,0.35235,-0.40021,0.17432,0.02485,0.24772],[0.20741,0.10201,0.3437,-0.26448,-0.13039,0.3818,-0.05333,0.2119,-0.05438,-0.22826,-0.17474,0.07379],[-0.20828,0.16096,-0.06911,-0.17523,-0.59372,0.10803,-0.18173,0.09867,0.18381,0.02986,0.08398,-0.02898]],"c":[0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0],"floor":0.32,"quiet":0.125,"moves":100,"sway":{"c":[140,30,0,40,0,34,0],"s":[70,0,0,0,0,0,0],"j":[0,0,30,0,24,0,0]},"probe":{"unit":10,"c":1,"s":64,"j":3072,"mid":1,"fast":64,"most":48,"speeds":[120,240,510]}};
  /* net:end */
  var NETV = '', NETP = '', NETT = '';
  if (NET) {
    NET.hidden.forEach(function (t, k) { NETV += ',"' + t + '" var(--hunch-n' + (k + 1) + ',0)'; });
    NET.tones.forEach(function (t, j) { NETV += ',"' + t + '" var(--hunch-t' + (j + 1) + ',0)'; });
    NETV += ',"NNON" var(--hunch-nn,0)';
    // The sums and the tones are registered as numbers, so that a line glides to a new mood: the
    // browser carries each axis from the old value to the new one, and the letters morph on the way.
    NET.hidden.map(function (t, k) { return '--hunch-n' + (k + 1); })
      .concat(NET.tones.map(function (t, j) { return '--hunch-t' + (j + 1); }), ['--hunch-nn'])
      .forEach(function (name) {
        NETP += '@property ' + name + '{syntax:"<number>";inherits:true;initial-value:0}';
        NETT += name + ' .32s cubic-bezier(.2,.7,.2,1),';
      });
  }
  var styled = false, ticking = false, items = [];
  // resolves once the Hunch font can be measured; read() and feel() return nothing before that
  var fontIsIn = null, measurable = false, ready = new root.Promise(function (resolve) { fontIsIn = resolve; });
  ready.then(function () { measurable = true; });        // a width measured before the font loaded says nothing: none is kept

  // what the page tells the font: the time, the typing rhythm, the ink of a reply being taken
  var TOLD0 = '"CLOK" var(--hunch-ck,0),"HRTN" var(--hunch-h1,0),"HRON" var(--hunch-h2,0),"MNTN" var(--hunch-m1,0),' +
    '"MNON" var(--hunch-m2,0),"WDAY" var(--hunch-wd,0),"KICK" var(--hunch-kick,0),"slnt" var(--hunch-slnt,0),' +
    '"INKS" var(--hunch-inks,0),"MNTH" var(--hunch-mo,0),"DAYT" var(--hunch-d1,0),"DAYO" var(--hunch-d2,0),' +
    '"YRTN" var(--hunch-y1,0),"YRON" var(--hunch-y2,0)';
  var TOLD = TOLD0 + NETV;                  // and the network's numbers: for text on screen (see css())
  // the font files, when the page names them (on the script tag, or as options to attach)
  var faced = {};
  function faces(fontUrl, boldUrl) {
    var rules = '';
    if (fontUrl && !faced[400]) {
      faced[400] = true;
      rules += '@font-face{font-family:"Hunch";font-weight:400;src:url("' + fontUrl + '") format("woff2");font-display:swap}';
    }
    if (boldUrl && !faced[700]) {
      faced[700] = true;
      rules += '@font-face{font-family:"Hunch";font-weight:700;src:url("' + boldUrl + '") format("woff2");font-display:swap}';
    }
    if (rules) { var el = doc.createElement('style'); el.textContent = rules; doc.head.appendChild(el); }
  }
  // The steps of each clock, as text: the same text is given to a line at each step (see clockStep)
  // and to the fonts that are kept (see keepPlan).  Four grains: 48 steps to a turn, 24, 12, and 6
  // (the last only when more moves on screen than there are fonts kept: see cap).  FAST is where
  // each step finds the fast clock, in degrees of its own turn: it comes round every 6 steps of
  // the finest grain, every 3 of the others.
  var GRAINS = [48, 24, 12, 6], STEPS = {}, TURN = 1400;
  var FAST = { 48: [0, 60, 120, 180, 240, 300], 24: [0, 120, 240], 12: [0, 240, 120], 6: [0, 120, 240] };
  function num(x) { return String(Math.round(1000 * x) / 1000 + 0); }
  GRAINS.forEach(function (g) {
    var c = [], w = [], k;
    for (k = 0; k < g; k++) { c.push(num((1 - Math.cos(2 * Math.PI * k / g)) / 2)); w.push(num(Math.sin(2 * Math.PI * k / g))); }
    STEPS[g] = { c: c, s: w, j: FAST[g].map(function (d) { return num(Math.sin(d * Math.PI / 180)); }) };
  });
  function nowMs() { return root.performance ? root.performance.now() : Date.now(); }
  // Every font a page has in use takes some megabytes, and a measuring bench has one for each of its
  // positions.  What is seldom asked lets its font go when it has stood unused for REST ms, and
  // makes it again when next asked: the positions of a reply past the eighth (few replies are that
  // long), and the bench of the word lists' reading while the network reads the tone.  What every
  // key asks (the first eight positions, the network's sums, what moves) keeps its fonts, so
  // typing never waits for one.
  var REST = 8000, rested = [], restTimer = 0, feelOften = false;      // feelOften: the word lists read on every key here
  function lend(node, show) {               // about to measure on this bench, or on this position of one
    if (node.hunchOut) { node.style.display = show; node.hunchOut = false; }
    node.hunchUsed = nowMs();
    if (node.hunchRests === undefined) { node.hunchRests = rested.push(node); }
    if (!restTimer) { restTimer = root.setTimeout(restAll, REST); }
  }
  function restAll() {
    var t = nowMs(), more = false;
    restTimer = 0;
    rested.forEach(function (node) {
      if (node.hunchOut || (node === bench2 && feelOften)) { return; }
      if (t - node.hunchUsed >= REST) { node.style.display = 'none'; node.hunchOut = true; } else { more = true; }
    });
    if (more) { restTimer = root.setTimeout(restAll, REST); }
  }
  // what follows a clock just now: it moves, it is on screen and has stayed there (.hunch-go)
  var MOVES = 'html.hunch-clock .hunch.hunch-alive.hunch-seen.hunch-moves.hunch-go:not(.hunch-many),' +
    'html.hunch-clock .hunch.hunch-alive.hunch-seen>.hunch-in.hunch-moves.hunch-go';
  function css(fontUrl, boldUrl) {
    faces(fontUrl, boldUrl);
    if (styled) { return; }
    styled = true;
    var el = doc.createElement('style');
    el.textContent =
      NETP +
      '.hunch{font-family:"Hunch",ui-monospace,Menlo,Consolas,monospace}' +
      /* The settings are repeated on each line of an editable element (its div, p or li children),
         so that the typing rhythm and the ink of a taken reply can belong to one line only. */
      /* The true outlines, not hinted ones.  Left to itself Chromium fits a font's outlines to the
         pixel grid, and letters that move by a tenth of a pixel then stand still for most of a
         turn and jump two thirds of a pixel at once.  With this they are drawn where they are:
         the largest step of a calm line at 20 px went from 0.67 px to 0.08.  (It is needed, too,
         with the hinting program the font has carried since 5.51: see prep in src/build.py.) */
      /* A word may break where it must: one longer than its box is broken at the edge and not
         left to run past it.  (Up to font 5.51 this rule did more.  A question or a sum the
         font answers, and the last words of a text it was guessing from, were each shaped as
         one cluster, spaces and all, and a browser cannot break a line inside a cluster: the
         row ran past its box.  Since 5.52 every word is a cluster of its own and such a line
         breaks at its spaces, with this rule or without.)  A page's own rule for the element
         wins, as for everything here. */
      '.hunch{text-rendering:geometricPrecision;overflow-wrap:break-word}' +
      /* A reply the font cannot draw, written after the line by the script (see ownReply).  The
         hairline voice is in the font for any text (feature ss04).  The box has no width: like a
         reply of the font's own it takes no room and does not wrap, and what sticks out is cut
         off where the font's would be.  The empty string after the slash keeps it from being
         read out as if it had been typed; a browser that does not know that form draws nothing
         here, which is what every browser did before.  It arrives the way the font's replies
         do, from two tenths of a letter to the right, where the text may move. */
      '.hunch[data-hunch-said]::after,.hunch>[data-hunch-said]::after{content:attr(data-hunch-said);content:attr(data-hunch-said) / "";' +
        'display:inline-block;width:0;white-space:pre;text-indent:0;text-align:left;margin-left:calc(var(--hunch-said-at,0) * .6em);' +
        'font-feature-settings:"ss04" 1,"calt" 0,"liga" 0,"kern" 0;pointer-events:none;' +
        '-webkit-user-select:none;user-select:none}' +
      '.hunch.hunch-alive[data-hunch-said]::after,.hunch.hunch-alive>[data-hunch-said]::after{animation:hunch-said .22s ease-out}' +
      '@keyframes hunch-said{from{opacity:0;transform:translateX(.2em)}}' +
      '.hunch,.hunch>div,.hunch>p,.hunch>li{font-variation-settings:' + TOLD0 + '}' +
      /* The network's numbers reach a line only on screen and a little way ahead of it (.hunch-near:
         see lineNear).  Every line that has a tone is set in a font of its own, some megabytes each
         and milliseconds to make: in a long text that was hundreds of fonts for lines nobody could
         see.  No advance depends on them, so nothing moves when a line comes near and takes them.
         On paper every line has them. */
      /* (The clocks are named here too, at rest: a browser takes a list of settings with three more
         names in it for another font, though it draws the same.  So a line has one font from the
         moment it comes near, and not a second one when its clock is given to it.) */
      /* (On a screen only.  This rule is the stronger of the two, and with it a page was printed
         with every moving line caught wherever its last step had left it.  On paper a line has
         its tone and stands still.) */
      '@media screen{.hunch.hunch-seen:not(.hunch-many),.hunch.hunch-seen>.hunch-near,.hunch.hunch-seen>.hunch-in{' +
        'font-variation-settings:"TIMC" var(--hunch-uc,0),"TIMS" var(--hunch-us,0),"JITR" var(--hunch-uj,0),' + TOLD + '}}' +
      '@media print{.hunch,.hunch>div,.hunch>p,.hunch>li{font-variation-settings:' + TOLD + '}}' +
      /* A line glides to a new mood, and follows the clock, only while it is on screen.  A text of
         several lines (.hunch-many) has no letters of its own, so only its lines do either; of a
         long text that is the few in view, not all of them on every frame.
         The shape glides only in a line that has been read before (.hunch-read: see netWrite).  Every
         frame of a glide is a font made for that line: a text that has just arrived has a screenful
         of lines to read, and gliding each from nothing took a second of stalled frames.  Such a
         line is set in its tone at once, and only its ink glides in. */
      (NETT ? '.hunch.hunch-seen:not(.hunch-many),.hunch.hunch-seen>.hunch-in{transition:color .32s ease}' +
        '.hunch.hunch-seen.hunch-read:not(.hunch-many),.hunch.hunch-seen>.hunch-in.hunch-read{transition:' + NETT + 'color .32s ease}' : '') +
      /* The clocks themselves are not here: the script gives each moving line its three numbers
         (--hunch-uc, -us, -uj) at each step (see clockStep).  They were CSS animations once, held
         between steps; but a browser works out the style of an animated element again on every
         frame, changed or not, and twenty lines stepping four times a second were restyled 120
         times a second each. */
      /* The time and the date are told to the whole page, but a line that shows neither (.hunch-plain)
         does not take them: so a new minute is not a new font for it. */
      '.hunch-plain{' + ['ck', 'h1', 'h2', 'm1', 'm2', 'wd', 'mo', 'd1', 'd2', 'y1', 'y2'].map(function (k) { return '--hunch-' + k + ':initial'; }).join(';') + '}' +
      /* hidden copies that keep the fonts of one turn in use (see keepPlan) */
      '.hunch-keep{animation:none!important;transition:none!important}' +
      '@media (prefers-reduced-motion:reduce){' +
        '.hunch.hunch-seen:not(.hunch-many),.hunch.hunch-seen>.hunch-in,' +
        '.hunch.hunch-seen.hunch-read:not(.hunch-many),.hunch.hunch-seen>.hunch-in.hunch-read{transition:none}}';
    doc.head.appendChild(el);
  }

  // the font cannot know the time or the date: tell it, through eleven axes
  var toldAt = '';
  function tellTime() {
    var d = new Date(), h = d.getHours(), m = d.getMinutes(), s = doc.documentElement.style;
    if (toldAt !== h + ':' + m) {
      toldAt = h + ':' + m;
      keepSoon();                             // a line that shows the time is in new fonts now
      items.forEach(function (it) {           // and a reply the script wrote out for one is out of date
        var stale = false;
        if (field(it.el)) { return; }
        linesOf(it.el).forEach(function (line) { if (line.hasAttribute(SAID)) { line.hunchSaidKey = ''; stale = true; } });
        if (stale) { sayLater(it); }
      });
    }
    s.setProperty('--hunch-ck', 1);
    s.setProperty('--hunch-h1', Math.floor(h / 10));
    s.setProperty('--hunch-h2', h % 10);
    s.setProperty('--hunch-m1', Math.floor(m / 10));
    s.setProperty('--hunch-m2', m % 10);
    s.setProperty('--hunch-wd', (d.getDay() + 6) % 7);
    s.setProperty('--hunch-mo', d.getMonth());
    s.setProperty('--hunch-d1', Math.floor(d.getDate() / 10));
    s.setProperty('--hunch-d2', d.getDate() % 10);
    s.setProperty('--hunch-y1', Math.floor(d.getFullYear() % 100 / 10));
    s.setProperty('--hunch-y2', d.getFullYear() % 10);
  }

  function netOn(it) { return !!NET && it.options.net && it.options.feeling; }
  // Safari draws the font's colour glyphs of the newer form (COLR version 1) as filled blocks.  Since
  // 5.522 only the fading later words of a reply are in that form (the mood tints and the red wave
  // are in the older form, which Safari draws).  Asked once, in a canvas: there the font finishes
  // "looki" as "ng forward to", the last two words fading.  Drawn as hairline they ink a few
  // hundredths of their cells (Chromium, Firefox: 2.4%); drawn as blocks, a fifth (Safari: 19%).
  // Where they are blocks they are drawn plain (cv01), and the root element carries the class
  // hunch-plain-glyphs for a page's own rules.  Nothing else changes.
  var blocky = null;
  function blocks() {
    var c, x, px = 48, cell = 0.6 * px, ink;
    if (blocky !== null || !measurable) { return !!blocky; }
    try {
      c = doc.createElement('canvas');
      c.width = Math.ceil(cell * 16); c.height = 2 * px;
      x = c.getContext('2d', { willReadFrequently: true });
      x.fillStyle = '#fff'; x.fillRect(0, 0, c.width, c.height);
      x.font = px + 'px Hunch'; x.fillStyle = '#000';
      x.fillText('looki', 0, 1.4 * px);
      ink = function (from, to) {
        var d = x.getImageData(Math.round(cell * from), 0, Math.round(cell * (to - from)), c.height).data, n = 0, i;
        for (i = 0; i < d.length; i += 4) { if (d[i] < 128) { n++; } }
        return 100 * n / (d.length / 4);
      };
      blocky = ink(8, 15) > 2 * ink(5, 7) + 2;
    } catch (e) { blocky = false; }
    if (blocky) { doc.documentElement.classList.add('hunch-plain-glyphs'); }
    return blocky;
  }

  // There every word is the end of the text to the font.  An element that is not a field is drawn a
  // second time, glued, over itself (see glue), and the font reads it whole.  A field (input,
  // textarea) cannot be: there the font's guess at the next word (ss01) would be drawn after every
  // finished word, over the words that follow, so it is left out, and the script says the guess.
  function features(it) {
    var o = it.options, f = o.feeling ? 1 : 0, r = o.replies ? 1 : 0, net = netOn(it);
    return '"calt" ' + r + ', "liga" ' + f + ', "kern" ' + f + ', "ss01" ' + (r && o.eager && !it.wraps ? 1 : 0) +
      ', "ss02" ' + (o.colour ? 1 : 0) + (blocks() ? ', "cv01" 1' : '') + (o.symbols ? ', "dlig" 1, "ss03" 1' : '') +
      (net ? ', "ss06" 1' : '') +           // the network reads the tone: the word lists stand down
      (f && !net && it.ambient ? ', "' + it.ambient + '" 1' : '');
  }
  function apply(it) { it.el.style.fontFeatureSettings = features(it); }

  // typing rhythm: KICK jumps on a key and falls back; the lean follows speed
  function frame(now) {
    var busy = false;
    items.forEach(function (it) {
      if (!it.running) { return; }
      var dt = Math.min(64, now - it.last);
      it.last = now;
      it.kick *= Math.exp(-dt / 110);
      it.energy *= Math.exp(-dt / 900);
      // Every new value is a font the browser has to make.  So the values go in steps that move a
      // letter a quarter of a pixel at most, at the size of the type (16 steps of the kick and whole
      // degrees of lean at 20 px; finer for larger type), and stop once nothing shows.
      var kn = Math.max(4, Math.ceil(KICK_FAR * (it.px || 16) / 1000 / STEP));
      var lq = Math.max(1, Math.floor(4000 * STEP / (LEAN_FAR * (it.px || 16))));       // quarters of a degree to a step
      // (The lean holds its step until it is three quarters of a step off: wavering between two
      // neighbours at a steady pace, it made every step of the kick a new font at each key.)
      var lean = 14 * Math.max(it.energy, it.floor, leanOf(it, it.target));
      if (it.lean === undefined || Math.abs(lean - it.lean) >= 0.1875 * lq) { it.lean = Math.round(4 * lean / lq) * lq / 4; }
      var kv = String(Math.round(it.kick * kn) / kn);
      if (it.target.hunchKick !== kv + '|' + it.lean) { it.target.hunchKick = kv + '|' + it.lean; spend(1); }      // a font for this frame only
      it.target.style.setProperty('--hunch-kick', kv);
      it.target.style.setProperty('--hunch-slnt', String(-it.lean));
      if (it.kick > 0.01 || it.energy > 0.02) { busy = true; }
      else { it.running = false; it.lean = undefined; settle(it); if (it.target) { it.target.hunchSet = now; } keepSoon(); }
    });
    if (busy) { root.requestAnimationFrame(frame); } else { ticking = false; }
  }
  // how far the font moves a letter: at the top of the kick, and for each degree of lean (in units; measured off the font)
  var KICK_FAR = 200, LEAN_FAR = 12;
  // the font's own reading of urgency: a line with a word that hurries leans, moving or not
  function leanOf(it, node) { return (node && node.hunchRush && it.options.motion && !still) ? RUSH : 0; }
  function settle(it) {                     // the line being typed comes to rest
    var node = it.target, lean;
    if (!node) { return; }
    lean = leanOf(it, node);
    if (node === it.el) {
      node.style.setProperty('--hunch-kick', '0');
      node.style.setProperty('--hunch-slnt', (-14 * Math.max(it.floor, lean)).toFixed(2));
    } else {                                // a line inside the element: give the settings back to it
      node.style.removeProperty('--hunch-kick');
      if (lean) { node.style.setProperty('--hunch-slnt', (-14 * Math.max(it.floor, lean)).toFixed(2)); }
      else { node.style.removeProperty('--hunch-slnt'); }
    }
  }
  function pulse(it) {
    if (still || !it.options.motion) { return; }
    var line = (it.el.nodeName === 'INPUT' || it.el.nodeName === 'TEXTAREA') ? it.el : lineAt(it.el);
    // A text of several lines with no caret in it was changed by a script, not typed: the rhythm of
    // typing belongs to one line, and is not put on all of them at once.
    if (line === it.el && it.el.classList.contains('hunch-many')) { return; }
    if (line !== it.target || !it.px) { it.px = parseFloat(root.getComputedStyle(line).fontSize) || 16; }
    if (line !== it.target) { settle(it); it.target = line; it.lean = undefined; }
    var now = root.performance.now(), gap = now - it.lastKey;
    it.lastKey = now;
    keyedAt = now;                          // (the clocks step in more lanes while keys come: see clockStep)
    it.energy += 0.4 * (Math.max(0, Math.min(1, (280 - gap) / 200)) - it.energy);
    it.kick = 1;
    if (!it.running) { it.running = true; it.last = now; }
    if (!ticking) { ticking = true; root.requestAnimationFrame(frame); }
  }

  // ---- reading the font back -------------------------------------------------------------
  // A page cannot see which glyphs a font chose.  It can measure a line.  On the font's PROB
  // axis, the reply glyph at position k (and only that one) gains a width that spells its
  // letter.  So: set the same text once per position, off screen, and read the widths.
  var PROBE = 'abcdefghijklmnopqrstuvwxyz0123456789\'.,!?-:=\u2192I', REPLY_MAX = 44, bench = null;
  // Browsers measure a line in pieces.  Safari measures it a word at a time, cut at every space
  // (U+0020), so in its widths no rule of the font looks from one word to the next (it draws the
  // line whole: what a page shows is right); it does not cut at a no-break space (U+00A0), which the
  // font draws with the same glyph.  Firefox is the other way about: it measures across spaces and
  // cuts at no-break spaces.  Chromium measures both whole.  The script reads the font by measuring,
  // so it asks once (hearWhole), with a question the font answers, which of the two the font hears
  // whole in this browser, and every bench measures with that one.  (asIs: as the page has it.)
  // Safari also cuts inside a word, wherever a line could be broken there: between ":" and "(", and
  // after a hyphen.  Then ":(" is measured as a colon and a bracket and "e-mail" as two words, and
  // the network's sums for the line are not the font's (67 of 823 lines with such marks, Safari
  // 27.3).  With word-break: keep-all on the bench it does not cut there, so every bench has it;
  // Chromium and Firefox measure the same with it and without.
  var joiner = null, cutsWords = null;
  function hearWhole() {                   // (not settle: that is the line coming to rest)
    var plain, glued_;
    if (joiner !== null || !measurable) { return; }
    plain = read('who are you?', false, false, true);
    glued_ = read('who\u00a0are\u00a0you?', false, false, true);
    if (!plain && !glued_) { return; }                     // the font is not there yet: ask again later
    joiner = plain ? ' ' : '\u00a0';
    cutsWords = !plain;
  }
  function glued(text, asIs) {
    if (asIs) { return text; }
    hearWhole();
    return joiner === '\u00a0' ? text.replace(/ /g, joiner) : text;
  }
  function read(text, eager, spell, asIs) {
    var k, d, out = '', kids, base, from, to = 0, block;
    text = String(text || '');
    text = text.slice(text.lastIndexOf('\n') + 1);      // a reply belongs to the last line
    if (!text || !doc.body) { return ''; }
    text = glued(text, asIs);
    if (!bench) {
      bench = doc.createElement('div');
      bench.setAttribute('aria-hidden', 'true');
      bench.style.cssText = 'position:fixed;left:0;top:0;width:0;height:0;overflow:hidden;visibility:hidden;' +
        'pointer-events:none;white-space:pre;font:400 100px/1 "Hunch";letter-spacing:0;word-spacing:0;text-transform:none;word-break:keep-all';
      for (k = 0; k <= REPLY_MAX; k++) {
        d = doc.createElement('span');
        d.style.cssText = 'display:block;width:max-content;font-variation-settings:"PROB" ' + k;
        bench.appendChild(d);
      }
      doc.body.appendChild(bench);
    }
    bench.style.fontFeatureSettings = '"calt" 1, "liga" 0, "kern" 0, "ss01" ' + (eager ? 1 : 0) +
      ', "ss05" ' + (spell ? 1 : 0);
    // Eight positions at a time.  No reply has eight blanks in a row, so an empty block is the end:
    // a line with nothing after it costs nine measurements and not forty-five.
    kids = bench.children;
    kids[0].textContent = text;
    base = kids[0].getBoundingClientRect().width;
    for (from = 1; from <= REPLY_MAX; from += 8) {
      to = Math.min(REPLY_MAX, from + 7);
      for (k = from; k <= to; k++) {
        if (from > 1) { lend(kids[k], 'block'); }          // past the eighth position: these rest when unused
        kids[k].textContent = text;
      }
      block = '';
      for (k = from; k <= to; k++) {
        d = Math.round(kids[k].getBoundingClientRect().width - base);
        block += (d > 0 && d <= PROBE.length) ? PROBE.charAt(d - 1) : ' ';
      }
      out += block;
      if (!block.trim()) { break; }
    }
    for (k = 0; k <= Math.min(REPLY_MAX, to); k++) { kids[k].textContent = ''; }
    return out.replace(/\s+$/, '');
  }
  // The same axis has seven positions that report feeling instead of a reply.  There a letter
  // drawn in a mood grows wider by its strength, so the extra width of the line is how much
  // of it is in that mood.  feel() returns those seven sums and the number of letters.
  var FEEL = { joy: 51, calm: 52, anger: 53, sad: 54, fear: 55, loud: 56, trail: 57, urgent: 58, told: 60 };
  var FEEL_NAMES = ['joy', 'calm', 'anger', 'sad', 'fear', 'loud', 'trail', 'urgent', 'told'];
  var RUSH = 0.45;                          // how far a line with a hurried word leans, of the full slant
  var HUE = { joy: '#f5a300', calm: '#1fa37a', anger: '#e6333b', sad: '#3b70e0', fear: '#8c4fe0' };
  var bench2 = null;
  function feel(text, featureSettings) {
    var out = { letters: (String(text).match(/[A-Za-z]/g) || []).length }, k, d, kids, base, parts;
    FEEL_NAMES.forEach(function (n) { out[n] = 0; });
    if (!text || !doc.body) { return out; }
    parts = String(text).split('\n');
    if (parts.length > 1) {                 // the font reads each line on its own: so does this
      parts.forEach(function (line) {
        var f = feel(line, featureSettings);
        FEEL_NAMES.forEach(function (n) { out[n] += f[n]; });
      });
      return out;
    }
    if (!bench2) {
      bench2 = doc.createElement('div');
      bench2.setAttribute('aria-hidden', 'true');
      bench2.style.cssText = 'position:fixed;left:0;top:0;width:0;height:0;overflow:hidden;visibility:hidden;' +
        'pointer-events:none;white-space:pre;font:400 100px/1 "Hunch";letter-spacing:0;word-spacing:0;text-transform:none;word-break:keep-all';
      for (k = 0; k <= FEEL_NAMES.length; k++) {
        d = doc.createElement('span');
        d.style.cssText = 'display:block;width:max-content;font-variation-settings:"PROB" ' + (k ? FEEL[FEEL_NAMES[k - 1]] : 0);
        bench2.appendChild(d);
      }
      doc.body.appendChild(bench2);
    }
    lend(bench2, '');
    bench2.style.fontFeatureSettings = featureSettings || '"calt" 1, "liga" 1';
    kids = bench2.children;
    for (k = 0; k < kids.length; k++) { kids[k].textContent = glued(String(text)); }
    base = kids[0].getBoundingClientRect().width;
    for (k = 1; k < kids.length; k++) {
      out[FEEL_NAMES[k - 1]] = Math.max(0, Math.round(kids[k].getBoundingClientRect().width - base));
    }
    for (k = 0; k < kids.length; k++) { kids[k].textContent = ''; }
    return out;
  }
  // the strongest of the five moods, and its average strength per letter (0 to 3)
  function mood(f) {
    var best = '', top = 0;
    ['joy', 'calm', 'anger', 'sad', 'fear'].forEach(function (n) { if (f[n] > top) { top = f[n]; best = n; } });
    return { mood: best, strength: f.letters ? top / f.letters : 0 };
  }
  // ---- the network ------------------------------------------------------------------------
  // Layer one is in the font's widths: on the NSUM axis at position k, every word is wider by its
  // weight for hidden unit k, so the extra width of a line is the sum.  The script measures the
  // sums and writes them onto the hidden axes; the font's avar table (version 2) turns them into
  // seven tone axes, and those move the outlines.  Where avar 2 is not applied, the script does that
  // last step itself, from the numbers in NET, and sets the tone axes.
  var bench3 = null, bench4 = null, avarTwo = null, scriptOnly = false;
  var TONE_NAMES = ['joy', 'calm', 'anger', 'sad', 'fear', 'urgent', 'sarcasm'];      // in the order of NET.tones
  // The network's outputs are its tones, then its readings: worry and contrast, which the font reads and no
  // letter is drawn by.  A page is told them beside the tones (tagReads, options.onMood, Hunch.net.reads).
  var READ_NAMES = ['worry', 'contrast'];   // in the order of NET.reads
  var NT = NET ? NET.tones.length : 0;
  function tonesOnly(all) { return all.length > NT ? all.slice(0, NT) : all; }
  function bigBench(n) {                    // at 1000px one font unit is one pixel: the sums are exact
    var b = doc.createElement('div'), i;
    b.setAttribute('aria-hidden', 'true');
    b.style.cssText = 'position:fixed;left:0;top:0;width:0;height:0;overflow:hidden;visibility:hidden;' +
      'pointer-events:none;white-space:pre;font:400 1000px/1 "Hunch";letter-spacing:0;word-spacing:0;text-transform:none;word-break:keep-all';
    for (i = 0; i < n; i++) { b.appendChild(doc.createElement('span')).style.cssText = 'display:block;width:max-content'; }
    doc.body.appendChild(b);
    return b;
  }
  var sumsOf = {}, sumsKept = 0, tonesOf = {}, tonesKept = 0;
  // A line is read again at every key, and most of it has not changed.  Its sums add up word by
  // word, and what a word adds depends on itself and at most the SPLIT words before it.  So a line
  // whose beginning (up to the space before its last word) has been read already is read as that
  // beginning, plus its last SPLIT words with the last word, less those SPLIT words alone: two short
  // readings, the second kept from the key before.  A line is read whole the first time.  In Safari
  // a reading of thirteen copies of a 54-letter line takes 2 to 3 ms; of 21 letters, under 1.
  // tools/prove.py holds the font to this: on every beginning of the held-out sentences the two
  // ways give the same sums.  (4 since a word after "but" carries a correction of its own up to four words on:
  // SCOPE_BUT in src/net.py.)
  var SPLIT = 4;
  function netSums(text) {                  // kept: do not change the array it returns
    var key = '$' + text, cut, head, words, win, out, a, b, c;
    if (!NET || !doc.body) { return []; }
    if (sumsOf[key]) { return sumsOf[key]; }
    cut = text.lastIndexOf(' ', text.length - 2);        // (a line that ends in a space: the space before)
    if (measurable && cut > 0) {
      head = text.slice(0, cut + 1);
      words = head.split(' ');
      words.pop();
      a = sumsOf['$' + head];
      if (words.length > SPLIT && a) {
        win = words.slice(-SPLIT).join(' ') + ' ';
        b = netSums(win + text.slice(cut + 1));
        c = netSums(win);
        out = a.map(function (v, k) { return v + b[k] - c[k]; });
        if (sumsKept++ > 4000) { sumsOf = {}; sumsKept = 0; }
        sumsOf[key] = out;
        return out;
      }
    }
    return readSums(text);
  }
  function readSums(text) {                 // the whole line, off the bench
    var kids, k, base, out = [], key = '$' + text;
    if (!bench3) {
      bench3 = bigBench(NET.hidden.length + 1);
      bench3.style.fontFeatureSettings = '"calt" 1, "liga" 0, "kern" 0, "ss07" 1';     // ss07: word order
      for (k = 0; k < bench3.children.length; k++) { bench3.children[k].style.fontVariationSettings = '"NSUM" ' + k; }
    }
    kids = bench3.children;
    for (k = 0; k < kids.length; k++) { kids[k].textContent = glued(text); }
    base = kids[0].getBoundingClientRect().width;
    for (k = 1; k < kids.length; k++) { out.push(Math.round(kids[k].getBoundingClientRect().width - base)); }
    for (k = 0; k < kids.length; k++) { kids[k].textContent = ''; }
    if (measurable) {                        // the same line is asked for again and again: by its element, its line, the figure
      if (sumsKept++ > 4000) { sumsOf = {}; sumsKept = 0; }
      sumsOf[key] = out;
    }
    return out;
  }
  function addUp(list) {                     // the sums of several lines, each read on its own
    var out = NET.hidden.map(function () { return 0; });
    list.forEach(function (sums) { sums.forEach(function (v, k) { out[k] += v; }); });
    return out;
  }
  function netAxes(sums) {
    return '"NNON" 1' + NET.hidden.map(function (t, k) { return ', "' + t + '" ' + sums[k]; }).join('');
  }
  function netProbe(settings) {             // the avar-2 flag and the tones, read off private-use glyphs
    var kids, k, out = [];
    if (!bench4) {
      bench4 = bigBench(NET.c.length + 1);               // the flag, and a probe for every output
      for (k = 0; k < bench4.children.length; k++) { bench4.children[k].textContent = String.fromCharCode(0xE000 + k); }
    }
    kids = bench4.children;
    for (k = 0; k < kids.length; k++) { kids[k].style.fontVariationSettings = settings; }
    for (k = 0; k < kids.length; k++) { out.push(kids[k].getBoundingClientRect().width / 1000); }
    return out;
  }
  function hasAvar2() {
    if (avarTwo === null) { avarTwo = !!NET && netProbe('"NNON" 1')[0] > 0.5; }
    return avarTwo && !scriptOnly;
  }
  function fontTones(sums) {                 // the tones the font computes for these sums: read once, kept
    var key = sums.join(','), out;
    if (tonesOf[key]) { return tonesOf[key]; }
    // sums of nothing give tones of nothing (the network has no constant term): no need to ask
    out = (!sums.some(Boolean) && !NET.c.some(Boolean)) ? NET.c.map(function () { return 0; }) : netProbe(netAxes(sums)).slice(1);
    if (measurable) {
      if (tonesKept++ > 4000) { tonesOf = {}; tonesKept = 0; }
      tonesOf[key] = out;
    }
    return out;
  }
  function netTones(sums) {                 // layer two by script: the arithmetic the avar table encodes
    var up = [], down = [];
    sums.forEach(function (z, k) {
      var a = NET.up[k][0], r = NET.up[k][1], b = NET.down[k][0], q = NET.down[k][1];
      z = Math.max(-q, Math.min(r, z));
      up.push(z > 0 ? Math.max(0, (z - a) / (r - a)) : 0);
      down.push(z < 0 ? Math.max(0, (-z - b) / (q - b)) : 0);
    });
    return NET.c.map(function (c, j) {
      var t = Math.round(c * 16384), k;
      for (k = 0; k < up.length; k++) { t += Math.round(NET.vp[j][k] * 16384) * up[k] + Math.round(NET.vn[j][k] * 16384) * down[k]; }
      return Math.max(0, Math.min(1, t / 16384));
    });
  }
  // The ink, with each mood's hue mixed in by its strength.  A page may give its own hue for each
  // mood (--hunch-joy, --hunch-calm, --hunch-anger, --hunch-sad, --hunch-fear); these bright ones are
  // the fallback.  On light paper they are too light at full strength to read as text (joy, mixed
  // 70% into a dark ink, is 3.95 to 1 on white, where 4.5 is asked), so a light page should give
  // deeper ones: the pages here do (tools/colours.py).
  function netInk(tones) {
    var c = 'currentColor', names = ['joy', 'calm', 'anger', 'sad', 'fear'], j;
    for (j = 0; j < 5; j++) {
      if (tones[j] > 0.12) {
        c = 'color-mix(in oklab, var(--hunch-' + names[j] + ', ' + HUE[names[j]] + ') ' + Math.round(70 * tones[j]) + '%, ' + c + ')';
      }
    }
    return c === 'currentColor' ? '' : c;
  }
  // put one line (or a whole element) under the network; text === null takes it out again
  // What the network says of a text: measured off the bench, so nothing of the page's own text is touched.
  function netRead(text, unseen) {
    var sums = netSums(text), byFont = hasAvar2();
    // Where the font computes the tones, they are read back off the font; the script's own are the
    // fallback.  They are also used for a line that is off screen: asking the font takes a font made
    // for that line alone, and the two agree to 0.0005 (see tools/prove.py).
    var all = (byFont && !unseen) ? fontTones(sums) : netTones(sums);
    return { sums: sums, byFont: byFont, tones: tonesOnly(all), reads: all.slice(NT) };
  }
  // Put one line (or a whole element) under the network; r === null takes it out again.
  function loud(tones) {                    // is any tone high enough to change a letter?
    var j;
    for (j = 0; j < tones.length; j++) { if (tones[j] >= (NET.quiet || 0)) { return true; } }
    return false;
  }
  // A line that has been given its first reading glides to every later one (.hunch-read; see css()).
  // The class comes a frame after the page has taken that first reading in: put on at once, it
  // would make the first reading glide too.
  var readQueue = [], readTick = 0;
  function readMore() {
    readTick = 0;
    readQueue = readQueue.filter(function (q) {
      if (q[1]) { q[0].classList.add('hunch-read'); return false; }
      q[1] = 1;
      return true;
    });
    if (readQueue.length) { readTick = root.requestAnimationFrame(readMore); }
  }
  function netWrite(it, node, r) {
    var k, ink, tones = r ? r.tones : null;
    if (!node.hunchRead) {
      node.hunchRead = true;
      readQueue.push([node, 0]);
      if (!readTick) { readTick = root.requestAnimationFrame(readMore); }
    }
    // Below NET.quiet a tone moves no outline.  Such a line is given no axes at all: it then shares
    // one instance of the font with every other quiet line, and looks exactly the same.
    if (r && !loud(r.tones)) { r = null; }
    k = r ? (r.byFont ? r.sums.join(',') : r.tones.join(',')) : '';
    if (node.hunchWrote !== undefined && node.hunchWrote !== k && (node.hunchNear || node.classList.contains('hunch-seen'))) {
      spend(node.classList.contains('hunch-read') ? 24 : 1);          // it glides there: a font a frame for a third of a second
    }
    node.hunchWrote = k;
    for (k = 0; k < NET.hidden.length; k++) {
      if (r && r.byFont) { node.style.setProperty('--hunch-n' + (k + 1), r.sums[k]); } else { node.style.removeProperty('--hunch-n' + (k + 1)); }
    }
    for (k = 0; k < NET.tones.length; k++) {
      if (r && !r.byFont) { node.style.setProperty('--hunch-t' + (k + 1), r.tones[k].toFixed(4)); } else { node.style.removeProperty('--hunch-t' + (k + 1)); }
    }
    if (r && r.byFont) { node.style.setProperty('--hunch-nn', 1); } else { node.style.removeProperty('--hunch-nn'); }
    ink = (tones && it.options.colour) ? netInk(tones) : '';
    if (ink || node.hunchInk) { node.style.color = ink; node.hunchInk = !!ink; }       // never clear a colour that is not ours
    return tones;
  }
  // Give a line the clocks its motion needs.  stirs: what the font says moves in it whatever the
  // tone (the bits of looks(): on which clocks, and how fast; from a font that cannot say, all
  // three clocks at the finest grain).  tones:
  // joy rides a wave (both slow clocks), calm, sadness and urgency breathe on one, anger and fear
  // shake on the fast one; but a tone only just up moves a letter by a hundredth of a pixel, and a
  // clock that moves nothing by as much as SEEN is left off.  The grain is the coarsest that moves
  // no letter more than STEP of a pixel at once.  px: the size of the type, in pixels.
  var SEEN = 0.3, STEP = 0.25, cap = 48;
  function clocks(node, stirs, tones, px) {
    var q = (NET && NET.quiet) || 0, sway = NET && NET.sway, far = {}, need = {}, own = { c: 4, s: 8, j: 16 };
    var known = (stirs & 128) === 128, all = !known && ((stirs & 1) === 1 || !NET || !NET.moves), any = false, most, g;
    var soon = false;
    px = px || 16;
    ['c', 's', 'j'].forEach(function (k) {
      far[k] = 0;
      if (tones && sway) {
        tones.forEach(function (t, j) { far[k] = Math.max(far[k], sway[k][j] * Math.max(0, (t - q) / (1 - q)) * px / 1000); });
      } else if (tones && loud(tones)) {
        far[k] = 1000;                         // no table of distances: any tone that is up counts
      }
      need[k] = all || (known && (stirs & own[k]) !== 0) || far[k] >= SEEN;
      any = any || need[k];
    });
    // the fastest a letter goes, in pixels a turn: the breath out and back, the wave up, down and back
    most = Math.max(need.c ? Math.PI * far.c : 0, need.s ? 2 * Math.PI * far.s : 0);
    // and what moves of itself, as fast as the font says (the fast clock only shakes: its steps are all it has)
    if (known && (stirs & 12)) { most = Math.max(most, NET.probe.speeds[(stirs & 64) ? 2 : ((stirs & 32) ? 1 : 0)] * px / 1000); }
    g = all ? 48 : (most <= 12 * STEP ? 12 : (most <= 24 * STEP ? 24 : 48));
    node.hunchClock = any ? { g: g, use: 0, c: need.c, s: need.s, j: need.j } : null;
    wind(node);
    if (any && !node.classList.contains('hunch-moves')) {
      // It begins to move where its clock may run: the fonts of its turn first, then the clock (keepPlan).
      if (node.hunchDue || node.classList.contains('hunch-go')) { node.classList.remove('hunch-go'); node.hunchDue = true; soon = true; }
    }
    node.classList.toggle('hunch-moves', any);
    node.hunchSet = nowMs();
    if (soon) { keepIn(60); } else { keepSoon(); }
  }
  function wind(node) {                     // the grain a line steps in: its own, never finer than the cap
    var k = node.hunchClock;
    if (k) { k.use = Math.min(k.g, cap); }
    node.hunchAt = -1;                      // whatever it shows now is to be set again
    moversSoon();
  }

  // ---- the clocks ---------------------------------------------------------------------------
  // One turn takes TURN ms, by the page's own time, so everything is in step whenever it began.  At
  // each frame every line that moves is asked which step it is at, and given its three numbers
  // only if that has changed: a line stepping four times a second is restyled four times a
  // second.  (As CSS animations, held between steps, the same lines were restyled on every frame:
  // seven tenths of all the work a page of resting text did.)
  // Not all in the same frame, though.  A step of a line is its text shaped again in another font,
  // a millisecond or two; a screenful stepping together is a frame of 40 ms, four times a second,
  // and typing shows it.  So the lines step in lanes, LANE ms apart (a frame, on a slow screen),
  // and no frame has more than its share.  The lines are then at most 51 ms out of step with each
  // other, in a turn of 1400.
  // How many lanes?  While something is being typed, LANES: a key is work of its own, and the
  // frame it lands in should have as little else in it as can be.  At rest, only as many as it
  // takes to have PER lines in each: every frame in which something steps is a frame laid out
  // and painted, whatever steps in it, and six lines in one lane took a sixth less than in four.
  // A line changes lanes at a step of its own, not when the count changes: else half the lines
  // would step again in the frame of the first key.
  var LANES = 4, LANE = 17, PER = 12, keyedAt = -1e9, lanes = 0, movers = [], moversAt = -1e9, moversStale = true, clockTick = 0;
  function moversSoon() {                   // what moves may have changed: look again at the next frame
    moversStale = true;
    if (!clockTick && !still) { clockTick = root.requestAnimationFrame(clockStep); }
  }
  function clockOff(node) {                 // at rest: no clock gives it a number
    node.style.removeProperty('--hunch-uc');
    node.style.removeProperty('--hunch-us');
    node.style.removeProperty('--hunch-uj');
    node.hunchAt = -1;
  }
  function clockStep(now) {
    var list, i, node, k, g, t, at, steps, share, off;
    clockTick = 0;
    // (looked for again twice a second whatever happens: a class changed by the page itself is then found too)
    if (moversStale || now - moversAt > 500) {
      list = Array.prototype.slice.call(doc.querySelectorAll(MOVES));
      list.forEach(function (n) { n.hunchMover = now; });
      movers.forEach(function (n) { if (n.hunchMover !== now) { clockOff(n); } });
      movers = list;
      moversAt = now;
      moversStale = false;
    }
    share = now - keyedAt < 1500 ? LANES : Math.max(1, Math.min(LANES, Math.ceil(movers.length / PER)));
    for (i = 0; i < movers.length; i++) {
      node = movers[i];
      k = node.hunchClock;
      if (!k || !k.use) { continue; }
      g = k.use;
      if (node.hunchLane === undefined) { node.hunchLane = lanes++; }
      off = (node.hunchLane % share) * LANE;
      if (node.hunchOff === undefined) { node.hunchOff = off; }
      t = (now - node.hunchOff) % TURN;
      at = g * 64 + Math.floor((t < 0 ? t + TURN : t) * g / TURN);
      if (node.hunchAt === at) { continue; }
      if (node.hunchOff !== off) {            // its step has come: now it may change lanes, and step when the new one does
        node.hunchOff = off;
        t = (now - off) % TURN;
        at = g * 64 + Math.floor((t < 0 ? t + TURN : t) * g / TURN);
        if (node.hunchAt === at) { continue; }
      }
      node.hunchAt = at;
      if (node.hunchLoose) { spend(1); }      // a font that is not kept: used for this step, and gone
      at -= g * 64;
      steps = STEPS[g];
      if (k.c) { node.style.setProperty('--hunch-uc', steps.c[at]); } else { node.style.removeProperty('--hunch-uc'); }
      if (k.s) { node.style.setProperty('--hunch-us', steps.s[at]); } else { node.style.removeProperty('--hunch-us'); }
      if (k.j) { node.style.setProperty('--hunch-uj', steps.j[at % steps.j.length]); } else { node.style.removeProperty('--hunch-uj'); }
    }
    if (movers.length) { clockTick = root.requestAnimationFrame(clockStep); }
  }

  // ---- the fonts of one turn, kept ---------------------------------------------------------
  // A browser drops a font it has made as soon as nothing on the page uses it, and makes it again a
  // turn of the clock later: that, more than the drawing, is what motion costs.  So the fonts of a
  // whole turn are kept in use, by hidden elements set in the same font with the clock held at
  // each step.  A kept font takes about 3 MB, so there are at most KEEP of them: the line being
  // written first, then what else moves on screen.  If a turn of everything would take more
  // fonts than that, the finest clock is left out, then the next (cap).  What still does not fit
  // moves all the same; its fonts are made as they are needed.
  // And they are made before the clock starts (.hunch-go), a few milliseconds' worth a frame: a
  // line whose clock may start (hunchDue: see goNow) waits until the fonts of its turn are there.
  // Started without them, every line of a screenful has a font made in the frame of each step, and
  // the page stops at every step of the first turn.  So the lines of a text that has just arrived
  // begin to move one after another, from the line being written down, and no frame waits.
  var nav = root.navigator || {};

  // ---- telling the browser there is memory to be had ---------------------------------------
  // A font nothing uses any more is freed when the browser next collects garbage.  But Chromium
  // on a Mac gives every instance of a font its own copy of the layout tables, 2.7 MB for this
  // font, and does not count that against its collector: it sees a few small objects, and is in
  // no hurry.  A line that typed itself made 600 fonts in its first twenty seconds, and its page
  // stood at 1.9 GB before anything was collected.  So when fonts have been used and let go (a
  // letter landing, a tone gliding, a step in a font that is not kept, kept fonts dropped), the
  // script tells the collector in the one way a page can: it makes a large buffer and drops it at
  // once.  The buffer is never written to, so it takes no memory and a tenth of a millisecond;
  // but the browser counts its size, and collects.  The same page then stays under 510 MB.
  // Only where that was measured (Chromium on a Mac), only after SPENT fonts, and never more
  // often than every two seconds.  Hunch.nudge = false turns it off.
  var NUDGE = 96 * 1048576, SPENT = 48, spent = 0, nudgedAt = -1e9, nudgeTimer = 0;
  var heavy = /Chrome\//.test(nav.userAgent || '') && /Mac/.test(nav.platform || nav.userAgent || '');
  function spend(n) {                       // n fonts have been used that will not be used again
    if (!heavy || (root.Hunch && root.Hunch.nudge === false)) { return; }
    spent += n;
    if (spent >= SPENT && nowMs() - nudgedAt > 2000) { nudge(); }
    else if (!nudgeTimer) { nudgeTimer = root.setTimeout(nudge, 4000); }       // and the last few, when it has gone quiet
  }
  function nudge() {
    root.clearTimeout(nudgeTimer);
    nudgeTimer = 0;
    if (!spent) { return; }
    spent = 0;
    nudgedAt = nowMs();
    try { spent = new root.ArrayBuffer(NUDGE).byteLength ? 0 : 0; } catch (e) { /* no room for one: then nothing is told */ }
  }
  var KEEP = ((root.matchMedia && root.matchMedia('(pointer: coarse)').matches) || (nav.deviceMemory || 8) < 4) ? 24 :
    ((nav.deviceMemory || 8) < 8 ? 48 : 96);
  // what makes two elements' fonts the same one: these properties, and every number the page hands the font
  var KEEPS = ['font-family', 'font-weight', 'font-style', 'font-stretch', 'font-optical-sizing', 'font-synthesis',
               'font-size-adjust', 'font-kerning', 'font-feature-settings', 'text-rendering', '-webkit-font-smoothing',
               'writing-mode', 'text-orientation', '-webkit-locale'];
  var VARS = TOLD.match(/--hunch-[a-z0-9]+/g) || [];
  var keepBox = null, kept = {}, keepTimer = 0, keepAt = 0, keepStep = 0, keepLast = 0, keepQueue = [], keepWait = [];
  function keepIn(ms) {                     // plan again, no later than ms from now
    var at = nowMs() + ms;
    if (keepTimer && keepAt <= at) { return; }
    root.clearTimeout(keepTimer);
    keepAt = at;
    keepTimer = root.setTimeout(keepPlan, ms);
  }
  function keepSoon() { keepIn(1200); }
  // What is on screen is changing (the page is being scrolled): fonts kept now would be for lines
  // that are gone a moment later, a few milliseconds each.  So nothing is planned, and nothing more
  // made, until the screen has been still for a little.
  function keepWhenStill() {
    root.clearTimeout(keepTimer);
    root.cancelAnimationFrame(keepStep);
    keepStep = 0;
    keepQueue = [];
    keepAt = nowMs() + 700;
    keepTimer = root.setTimeout(keepPlan, 700);
  }
  function startClock(node) {               // it follows its clocks from now
    node.hunchDue = false;
    if (node.classList.contains('hunch-go')) { return; }
    node.classList.add('hunch-go');
    moversSoon();
  }
  // The clocks of an element and of its lines are to start again (motion was off, or the page
  // hidden): each when its fonts are made.
  function pour(el) {
    [el].concat(linesOf(el)).forEach(function (node) {
      if (node.classList.contains('hunch-go') && node.classList.contains('hunch-moves') && !node.classList.contains('hunch-many')) {
        node.classList.remove('hunch-go');
        node.hunchDue = true;
      }
    });
    moversSoon();
    keepIn(0);
  }
  function turnOf(k, g) {                   // the sets of clock values one turn takes a line through
    var t = STEPS[g], out = [], had = {}, i, v;
    for (i = 0; i < g; i++) {
      v = [k.c ? t.c[i] : '0', k.s ? t.s[i] : '0', k.j ? t.j[i % t.j.length] : '0'];
      if (!had[v.join('|')]) { had[v.join('|')] = 1; out.push(v); }
    }
    return out;
  }
  function keepPlan() {
    var want = {}, queue = [], nodes = [], n = 0, again = false, glides = false, t = nowMs();
    keepTimer = 0;
    moversSoon();
    keepWait = [];
    if (!still && !doc.hidden) {
      items.forEach(function (it) {
        var el = it.el, first = null;
        if (!el.classList.contains('hunch-alive') || !el.classList.contains('hunch-seen')) { return; }
        if (!el.classList.contains('hunch-many')) { nodes.push([it, el]); return; }
        if (doc.activeElement === el) { first = lineAt(el); }
        if (first && first !== el && first.classList.contains('hunch-in')) { nodes.unshift([it, first]); }
        linesOf(el).forEach(function (line) { if (line !== first && line.classList.contains('hunch-in')) { nodes.push([it, line]); } });
      });
    }
    nodes = nodes.filter(function (p) {          // what moves, and may: its clock runs, or is waiting for its fonts
      return p[1].hunchClock && p[1].classList.contains('hunch-moves') && (p[1].hunchDue || p[1].classList.contains('hunch-go'));
    });
    // what font each is set in; and how many different fonts a turn of them all would take (lines
    // set alike, and moving alike, share theirs)
    nodes.forEach(function (p) {
      var node = p[1], cs = root.getComputedStyle(node), size;
      // the size to the last digit: a rounded one would be another font
      size = node.computedStyleMap ? node.computedStyleMap().get('font-size') : null;
      p.size = (size && size.unit === 'px') ? size.value + 'px' : cs.fontSize;
      p.font = KEEPS.map(function (name) { return cs.getPropertyValue(name); });
      p.vars = VARS.map(function (name) { return cs.getPropertyValue(name).trim(); });
      p.base = p.size + '|' + p.font.join('|') + '|' + p.vars.join('|');
    });
    function fontsAt(c) {                    // how many different fonts a turn of them all takes, at this cap
      var had = {};
      nodes.forEach(function (p) {
        var k = p[1].hunchClock;
        turnOf(k, Math.min(k.g, c)).forEach(function (v) { had[p.base + '|' + v.join('|')] = 1; });
      });
      return Object.keys(had).length;
    }
    // More than can be kept?  Fonts made over and over cost far more than coarser steps show: so
    // the finest clock is left out, then the next, until a turn of everything fits (or there is
    // nothing coarser).  Twenty different lines moving at once take steps of a quarter second.
    // (Going back to finer steps waits until there is room to spare: a change of steps is new
    // fonts for every line, and a text on the edge would flip at every key.)
    // Below 24 steps the coarseness can be seen, so that far only when half as many fonts again
    // would not do: a few made as needed cost less than that.
    while (cap > 6 && fontsAt(cap) > (cap > 24 ? 1 : 1.5) * KEEP) { cap /= 2; }
    while (cap < 48 && fontsAt(2 * cap) <= 0.75 * KEEP) { cap *= 2; }
    nodes.forEach(function (p) {
      var it = p[0], node = p[1], k = node.hunchClock, font = p.font, vars = p.vars, size = p.size, base = p.base;
      var due = !!node.hunchDue, typed = it.running && it.target === node, keys = [];
      if (Math.min(k.g, cap) !== k.use) { wind(node); }
      // No room for its fonts, or it is being typed (they would be out of date at once): it moves
      // without, and its fonts are made as they are needed.
      if (n >= KEEP || typed) { again = again || typed; node.hunchLoose = true; if (due) { startClock(node); } return; }
      if (due) {
        // on its way to a new tone: the fonts it has for these few frames are not the ones to keep
        if (node.classList.contains('hunch-read') && t - (node.hunchSet || 0) < 350) { glides = true; return; }
      } else if (t - (node.hunchSet || 0) < 900) {          // has just changed while it moved: later
        again = true;
        return;
      }
      turnOf(k, k.use).forEach(function (v) {
        var key = base + '|' + v.join('|'), d;
        if (want[key]) { keys.push(key); return; }
        if (n >= KEEP) { return; }
        n++;
        want[key] = 1;
        keys.push(key);
        if (kept[key]) { return; }
        d = doc.createElement('div');
        d.className = 'hunch hunch-alive hunch-seen hunch-plain hunch-keep';     // plain: it takes no number but those given it here
        d.style.fontSize = size;
        KEEPS.forEach(function (name, i) { if (font[i]) { d.style.setProperty(name, font[i]); } });
        VARS.forEach(function (name, i) { if (vars[i]) { d.style.setProperty(name, vars[i]); } });
        ['c', 's', 'j'].forEach(function (c, i) { d.style.setProperty('--hunch-u' + c, v[i]); });
        d.textContent = 'x';
        queue.push([key, d]);
      });
      if (due) { keepWait.push([node, keys]); }          // its clock starts when these are all there (keepGo)
      node.hunchLoose = keys.length < turnOf(k, k.use).length;          // some of its steps are in fonts nothing keeps
    });
    Object.keys(kept).forEach(function (key) { if (!want[key]) { kept[key].parentNode.removeChild(kept[key]); delete kept[key]; spend(1); } });
    keepQueue = queue;
    root.cancelAnimationFrame(keepStep);
    keepMore();
    if (glides) { keepIn(350); }
    if (again) { keepSoon(); }
  }
  function keepGo() {                       // start the clocks whose fonts have all been made
    keepWait = keepWait.filter(function (w) {
      if (!w[0].hunchDue) { return false; }                // gone, or started some other way
      if (w[1].some(function (key) { return !kept[key]; })) { return true; }
      startClock(w[0]);
      return false;
    });
  }
  // As many a frame as take a few milliseconds.  One that has to be made takes three to five; one
  // the browser already has takes none.  Each is laid out here and now, so the time is known, and
  // so its font is there before the clock that needs it starts.
  // The page's own colours stop at the box of kept fonts.  A page that lets a colour glide (a
  // registered property with a transition, set high up and handed down) has the style of everything
  // below worked out again on every frame of the glide: and these hidden copies, up to 96 of them,
  // each with forty numbers for its font, were a quarter of that work in the notes page, for
  // nothing they show.  So every property the page registers as inherited is set back to its
  // initial value on the box: nothing in it changes when the page's does.  (The kept fonts take
  // nothing from the page but what is copied onto each: see keepPlan.)
  function keepShut(list, depth) {
    var i, j, rules, r;
    for (i = 0; list && i < list.length; i++) {
      r = list[i];
      if (r.inherits !== undefined && String(r.inherits) === 'true' && r.name && String(r.name).indexOf('--hunch-') !== 0) {
        try { keepBox.style.setProperty(r.name, 'initial'); } catch (e) { /* not a name it can take: left */ }
        continue;
      }
      rules = null;
      try { rules = r.cssRules; } catch (e) { /* a style sheet from elsewhere: not ours to read */ }
      if (rules && depth < 4) { j = rules.length; if (j) { keepShut(rules, depth + 1); } }
    }
  }
  function keepMore(now) {
    var began, item, room, flush;
    keepStep = 0;
    if (keepQueue.length && doc.body) {
      if (!keepBox) {
        keepBox = doc.createElement('div');
        keepBox.setAttribute('aria-hidden', 'true');
        keepBox.style.cssText = 'position:fixed;left:0;top:0;width:0;height:0;overflow:hidden;visibility:hidden;pointer-events:none;white-space:pre';
        keepShut(doc.styleSheets, 0);
        doc.body.appendChild(keepBox);
      }
      // (a slower screen has longer between its frames, and room for more in each)
      room = (keepLast && now - keepLast < 60) ? Math.max(3, Math.min(8, 0.4 * (now - keepLast))) : 3;
      keepLast = now || 0;
      flush = keepBox.offsetWidth;           // what the page owes of its own is laid out first, and not counted
      began = nowMs();
      do {
        item = keepQueue.shift();
        kept[item[0]] = item[1];
        keepBox.appendChild(item[1]);
        flush = item[1].offsetWidth;
      } while (keepQueue.length && nowMs() - began < room);
    }
    keepGo();
    if (keepQueue.length) { keepStep = root.requestAnimationFrame(keepMore); }
  }
  // What the font says of a line, measured off one bench.  Does anything in it move with the
  // clock, whatever its tone?  Under feature ss08 every glyph that moves is wider.  (Without that
  // probe in the font, everything is taken to move.)  Does it show the time or the date?  At
  // position 60 of PROB a reply drawn from the clock is wider.  And of a line that moves: on which
  // clocks (feature ss09) and how fast (ss10)?  Their widths are counts packed into one number; see
  // PROBE in src/net.py.
  // -> bits: 1 something moves, 2 it shows the time, 4 8 16 on the clocks c, s, j, 32 no slower
  //    than the middle speed, 64 faster still, 128 the font said how (so 4 to 64 can be trusted)
  var bench5 = null, movesOf = {}, movesKept = 0;
  function looks(text, fs) {
    var key = fs + '|' + text, kids, base, out, P = NET && NET.probe, n, a, b, c, w, j;
    if (!doc.body) { return 3; }
    if (movesOf[key] !== undefined) { return movesOf[key]; }
    if (!text) { return 0; }
    if (!bench5) {
      bench5 = doc.createElement('div');
      bench5.setAttribute('aria-hidden', 'true');
      bench5.style.cssText = 'position:fixed;left:0;top:0;width:0;height:0;overflow:hidden;visibility:hidden;' +
        'pointer-events:none;white-space:pre;font:400 100px/1 "Hunch";letter-spacing:0;word-spacing:0;text-transform:none;word-break:keep-all';
      bench5.appendChild(doc.createElement('span')).style.cssText = 'display:block;width:max-content';
      bench5.appendChild(doc.createElement('span')).style.cssText = 'display:block;width:max-content';
      bench5.appendChild(doc.createElement('span')).style.cssText = 'display:block;width:max-content;font-variation-settings:"PROB" ' + FEEL.told;
      bench5.appendChild(doc.createElement('span')).style.cssText = 'display:block;width:max-content';
      bench5.appendChild(doc.createElement('span')).style.cssText = 'display:block;width:max-content';
      doc.body.appendChild(bench5);
    }
    kids = bench5.children;
    kids[0].style.fontFeatureSettings = kids[2].style.fontFeatureSettings = fs;
    kids[1].style.fontFeatureSettings = fs + ', "ss08" 1';
    kids[0].textContent = kids[1].textContent = kids[2].textContent = glued(text);
    base = kids[0].getBoundingClientRect().width;
    n = kids[1].getBoundingClientRect().width - base;
    out = ((!NET || !NET.moves || n > 1) ? 1 : 0) + (kids[2].getBoundingClientRect().width - base >= 0.5 ? 2 : 0);
    // the bench is set at 100 px, so a pixel of it is ten units of the font
    n = (NET && NET.moves) ? Math.round(10 * n / NET.moves) : 0;           // how many glyphs move
    if (P && n > 0 && n < P.most) {         // (more than that, and the counts would run into each other)
      kids[3].style.fontFeatureSettings = fs + ', "ss09" 1';
      kids[4].style.fontFeatureSettings = fs + ', "ss10" 1';
      kids[3].textContent = kids[4].textContent = glued(text);
      a = Math.round(10 * (kids[3].getBoundingClientRect().width - base) / P.unit);
      b = Math.round(10 * (kids[4].getBoundingClientRect().width - base) / P.unit);
      kids[3].textContent = kids[4].textContent = '';
      if (a > 0) {
        j = Math.floor(a / P.j);
        w = Math.floor((a - j * P.j) / P.s);
        c = a - j * P.j - w * P.s;
        out += 128 + (c ? 4 : 0) + (w ? 8 : 0) + (j ? 16 : 0) + (b % P.fast ? 32 : 0) + (b >= P.fast ? 64 : 0);
      }
    }
    kids[0].textContent = kids[1].textContent = kids[2].textContent = '';
    if (measurable) {
      if (movesKept++ > 4000) { movesOf = {}; movesKept = 0; }
      movesOf[key] = out;
    }
    return out;
  }
  function telling(text, fs) { return (looks(text, fs) & 2) === 2; }
  // A reply about the time must never be drawn without it.  So on every key, before the next frame,
  // a line that had no use for the time is asked again.
  function tell(it) {
    var el = it.el, node = field(el) ? el : lineAt(el), fs;
    if (!measurable || !node.classList.contains('hunch-plain')) { return; }
    fs = features(it);
    if ((field(el) ? el.value : textIn(node)).split('\n').some(function (line) { return telling(line, fs); })) {
      node.classList.remove('hunch-plain');
    }
  }
  function netApply(it, node, text) { return netWrite(it, node, text === null ? null : netRead(text)); }
  function netMood(tones) {                 // the strongest of the five moods, if it clears the floor
    var top = 0, j;
    for (j = 1; j < 5; j++) { if (tones[j] > tones[top]) { top = j; } }
    return { mood: tones[top] >= NET.floor ? TONE_NAMES[top] : '', strength: 3 * tones[top], tone: tones[top] };
  }
  function tagReads(node, reads) {          // worry and contrast: an attribute each where the font reads it, for the page's CSS
    READ_NAMES.forEach(function (name, j) {
      var v = reads ? reads[j] || 0 : 0, s = v >= 0.5 ? v.toFixed(2) : null;
      if (node.getAttribute('data-hunch-' + name) === s) { return; }
      if (s) { node.setAttribute('data-hunch-' + name, s); } else { node.removeAttribute('data-hunch-' + name); }
    });
  }
  function tag(node, m) {                   // the reading, as an attribute and a colour for the page's own CSS
    if (m.mood) {
      node.setAttribute('data-hunch-mood', m.mood);
      node.style.setProperty('--hunch-mood', HUE[m.mood]);
    } else {
      node.removeAttribute('data-hunch-mood');
      node.style.removeProperty('--hunch-mood');
    }
  }

  // A font takes the end of every wrapped row for the end of the text, so on text that wraps a
  // guess at the next word would also hang off each soft break.  Wrapped text goes without it.
  function wraps(node) {
    var lh = parseFloat(root.getComputedStyle(node).lineHeight);
    return lh > 0 && node.offsetHeight > 1.6 * lh;
  }
  // In an editable element with several lines, every line carries the font's reading of it too,
  // so a page can show the tone of a text line by line.
  var lastFelt = root.WeakMap ? new root.WeakMap() : null;
  // Which lines of a text are on screen (.hunch-in): only those follow the clock and glide.  And
  // which are on screen or within three quarters of a screen of it (.hunch-near): those take the
  // network's numbers, so that a line has its font before it scrolls into sight (see css()).
  function watcher(margin, far, then) {
    return new root.IntersectionObserver(function (entries) {
      var high = root.innerHeight || doc.documentElement.clientHeight, m = far(high), boxes = [], rects = [], is;
      // First every reading, then every change: one that followed the other, line by line, would lay
      // the page out again for each (and a text's box is asked for once, not once a line).
      is = entries.map(function (en) {
        var line = en.target, on = en.isIntersecting, r, c, i;
        // A line whose text runs on past the edge of a box that clips it scrolls off to the side with
        // the caret, and its own box leaves the screen though its text has not.  If it is still level
        // with what shows of its element, it is on screen.
        if (!on && line.parentNode && line.parentNode.getBoundingClientRect) {
          r = en.boundingClientRect;
          i = boxes.indexOf(line.parentNode);
          if (i < 0) { i = boxes.push(line.parentNode) - 1; rects.push(line.parentNode.getBoundingClientRect()); }
          c = rects[i];
          on = r.height > 0 && r.bottom > Math.max(c.top, -m) && r.top < Math.min(c.bottom, high + m);
        }
        return on;
      });
      entries.forEach(function (en, i) { then(en.target, is[i]); });
      keepWhenStill();
    }, { rootMargin: margin });
  }
  var watching = 'IntersectionObserver' in root;
  // What has come on screen may start its clock DWELL ms later, if it is still there, and if the
  // text has not been scrolled in that time either.  A line in the middle of a screen that is being
  // scrolled stays in sight for a second or more: long enough to start, and then every step of its
  // clock is a font made for it alone, since none are kept while the screen is changing.
  var DWELL = 250, goQueue = [], goTimer = 0, scrolled = -1e9;
  doc.addEventListener('scroll', function (e) {
    var t = e.target;
    if (t === doc || (t && t.contains && items.some(function (it) { return t.contains(it.el); }))) { scrolled = nowMs(); }
  }, { capture: true, passive: true });
  function goSoon(node) {
    node.hunchSince = nowMs();
    if (goQueue.indexOf(node) < 0) { goQueue.push(node); }
    if (!goTimer) { goTimer = root.setTimeout(goNow, DWELL); }
  }
  function goNow() {
    var t = nowMs(), wait = [], calm = t - scrolled >= DWELL - 8, due = false;
    goTimer = 0;
    goQueue.forEach(function (node) {
      if (!node.classList.contains(node.classList.contains('hunch') ? 'hunch-seen' : 'hunch-in')) { return; }     // gone again
      if (!calm || t - node.hunchSince < DWELL - 8) { wait.push(node); return; }
      // Its clock may start: now, if nothing in it moves (or its lines move, not itself).  If
      // something does, when the fonts of its turn have been made (hunchDue: see keepPlan).
      // (A text of several lines: its lines may be waiting for this, so they are looked at now.)
      if (node.classList.contains('hunch-many')) { startClock(node); due = true; return; }
      if (still || !node.hunchClock || !node.classList.contains('hunch-moves')) { startClock(node); return; }
      node.hunchDue = true;
      due = true;
    });
    goQueue = wait;
    if (wait.length) { goTimer = root.setTimeout(goNow, DWELL / 2); }
    if (due) { keepIn(0); } else { keepSoon(); }
  }
  var lineSeen = watching ? watcher('120px 0px', function () { return 120; }, function (line, on) {
    if (on && !line.classList.contains('hunch-in')) { goSoon(line); }
    if (!on) { line.classList.remove('hunch-go'); line.hunchDue = false; }
    line.classList.toggle('hunch-in', on);
    moversSoon();
  }) : null;
  // A line that comes near and has a tone needs a font made: a few milliseconds each.  A screenful
  // arriving at once would stop the page for a moment, so they are let in one at a time, those
  // already in sight first.  A line with no tone shares the plain font, and comes in at once.
  var nearQueue = [], nearTick = 0, nearLast = 0;
  function nearMore(now) {
    var n = 0, line;
    nearTick = 0;
    // (one every 16 ms at most: on a fast screen a font each frame would leave no frame its time)
    if (now - nearLast < 15) { nearTick = root.requestAnimationFrame(nearMore); return; }
    nearLast = now;
    while (nearQueue.length && n < 1) {
      line = nearQueue.shift();
      if (line.hunchNear && !line.classList.contains('hunch-near')) { line.classList.add('hunch-near'); n++; }
    }
    if (nearQueue.length) { nearTick = root.requestAnimationFrame(nearMore); }
  }
  var lineNear = watching ? watcher('75% 0px', function (high) { return 0.75 * high; }, function (line, on) {
    line.hunchNear = on;
    if (!on) { line.classList.remove('hunch-near'); return; }
    if (!line.hunchTones || !loud(line.hunchTones)) { line.classList.add('hunch-near'); return; }
    if (line.classList.contains('hunch-in')) { nearQueue.unshift(line); } else { nearQueue.push(line); }
    if (!nearTick) { nearTick = root.requestAnimationFrame(nearMore); }
  }) : null;
  // -> true if some lines are still to be read (a long text is read a slice at a time)
  // rest: this is a later slice of a reading already begun; the lines still to read are in it.queue.
  function markLines(it, rest) {
    var el = it.el, ls, w, fs, net, px, eager, began, more = false, fresh = false, caret, line, t, key;
    var todo = [], again = [], first, shown, others, owed = 0;
    if (field(el)) { return false; }
    ls = linesOf(el);
    if (ls.length === 1 && ls[0] === el) {
      it.queue = null;
      el.classList.remove('hunch-many');
      moversSoon();
      w = !!it.options.eager && wraps(el);
      if (w !== !!it.wraps) { it.wraps = w; apply(it); }
      return false;
    }
    if (!el.classList.contains('hunch-many')) { el.classList.add('hunch-many'); moversSoon(); }
    el.classList.remove('hunch-plain');      // each line says for itself whether it shows the time
    if (it.wraps) { it.wraps = false; apply(it); }
    if (!lastFelt) { return false; }
    fs = features(it);
    net = netOn(it);
    eager = !!it.options.eager;
    px = parseFloat(root.getComputedStyle(el).fontSize) || 16;
    caret = doc.activeElement === el ? lineAt(el) : null;
    if (!rest || !it.queue) {
      // Which lines are to be read: those whose text or settings changed.  The line being written
      // comes first, then what is on screen, then the rest.  This is the one pass over every line;
      // the slices that follow take from the queue, so each costs what it reads and no more.
      first = []; shown = []; others = [];
      ls.forEach(function (line) {
        var on;
        if (!line.hunchWatched) {
          line.hunchWatched = true;
          // (A line made by Enter is a copy of the line it was split from, classes and all.  It is
          // not on screen, moving or read until that has been found out for itself: its clock
          // would be running already, set to the moment the other line's clock began.)
          ['hunch-in', 'hunch-near', 'hunch-go', 'hunch-moves', 'hunch-read'].forEach(function (c) { line.classList.remove(c); });
          clockOff(line);                    // (and the numbers the other line's clock had given it)
          moversSoon();
          if (lineSeen) { lineSeen.observe(line); lineNear.observe(line); fresh = true; }
          else { line.classList.add('hunch-in'); line.classList.add('hunch-near'); line.classList.add('hunch-go'); }
        }
        on = line.classList.contains('hunch-in');
        if (lastFelt.get(line) === fs + textIn(line)) {
          if (eager && on) { again.push(line); }         // read already; but on screen it may wrap now where it did not
          return;
        }
        (line === caret ? first : (on ? shown : others)).push(line);
      });
      it.queue = first.concat(shown, others);
    }
    // First every reading (of the layout, and of what the font says, which is measured off a bench
    // and touches nothing of the text); then every change.  Taking them in turn would lay the whole
    // text out again for each line.
    again = again.map(function (line) { return { line: line, own: wraps(line) ? fs.replace('"ss01" 1', '"ss01" 0') : '' }; });
    began = nowMs();
    while (it.queue.length) {
      line = it.queue[0];
      // which of the lines just met are on screen is known a moment from now: only the one being written is read before that
      if (fresh && line !== caret) { more = true; break; }
      // A long text is read a slice at a time, so that the page never stops answering.  (owed: a
      // line with a tone, on screen or near it, will have a font made for it when the page is next
      // laid out; that time is counted against the slice too.)
      if (todo.length && nowMs() - began + owed > 12) { more = true; break; }
      it.queue.shift();
      if (line.parentNode !== el) { continue; }
      t = textIn(line);
      key = fs + t;
      if (lastFelt.get(line) === key) { continue; }
      if (!net) { feelOften = true; }
      todo.push({ line: line, key: key, own: (eager && wraps(line)) ? fs.replace('"ss01" 1', '"ss01" 0') : '',
                  read: net ? netRead(t, line !== caret && !line.classList.contains('hunch-in')) : null,
                  feel: net ? null : feel(t, fs), looks: looks(t, fs) });
      t = todo[todo.length - 1].read;
      if (t && loud(t.tones) && (line.hunchNear || line.classList.contains('hunch-in'))) { owed += 4; }
    }
    again.concat(todo).forEach(function (d) {
      if (d.line.hunchOwn !== d.own) { d.line.style.fontFeatureSettings = d.own; d.line.hunchOwn = d.own; }
    });
    todo.forEach(function (d) {
      var line = d.line, f = d.feel, m;
      lastFelt.set(line, d.key);
      line.classList.toggle('hunch-plain', (d.looks & 2) === 0);
      clocks(line, d.looks, d.read ? d.read.tones : null, px);
      if (d.read) {                          // the network reads this line; the font leans an urgent one itself
        netWrite(it, line, d.read);
        line.hunchTones = d.read.tones;
        line.hunchSums = d.read.sums;
        line.hunchRush = false;
        tag(line, netMood(d.read.tones));
        tagReads(line, d.read.reads);
        return;
      }
      if (NET) { netWrite(it, line, null); }
      line.hunchTones = line.hunchSums = null;
      tagReads(line, null);
      m = mood(f);
      if ((f.urgent > 0) !== !!line.hunchRush) {
        line.hunchRush = f.urgent > 0;
        if (!(it.running && it.target === line)) { var keep = it.target; it.target = line; settle(it); it.target = keep; }
      }
      tag(line, { mood: (m.mood && f[m.mood] >= 4) ? m.mood : '' });
    });
    // the rest in the next slice; when the last slice is done, the page is told again, now of every line
    if (fresh) { it.queue = null; }          // made before it was known what is on screen: made again then
    root.clearTimeout(it.slice);
    if (more) { it.slice = root.setTimeout(function () { if (!markLines(it, !fresh) && it.report) { it.report(); } }, fresh ? 50 : 0); }
    return more;
  }
  // hand the font's own reading to the page: an attribute and two custom properties to style from
  function report(it) {
    var el = it.el, single = field(el) || linesOf(el)[0] === el, tones = null, reads = null, all, f, m, lines, stirs = false;
    var text = field(el) ? el.value
      : (doc.activeElement === el ? textIn(lineAt(el)) : linesOf(el).map(textIn).join('\n'));
    function felt() { return f || (f = feel(text, features(it))); }       // the word lists' reading: measured only if asked for
    markLines(it);                           // the lines first: the reading of the whole is made of theirs
    if (single) {
      stirs = looks(text.slice(text.lastIndexOf('\n') + 1), features(it));
      el.classList.toggle('hunch-plain', !text.split('\n').some(function (line) { return telling(line, features(it)); }));
    }
    if (netOn(it)) {                         // the network's reading replaces the word lists'
      if (single && !field(el)) {
        all = netRead(text);
        tones = netWrite(it, el, all);
        reads = all.reads;
      } else if (single) {                   // an input or a textarea: its text is measured, its own letters are not ours to move
        netWrite(it, el, null);
        all = netTones(addUp(text.split('\n').map(netSums)));
        tones = tonesOnly(all);
        reads = all.slice(NT);
      } else {                               // several lines: the caret's line, or the sums of all that have been read, added
        netWrite(it, el, null);
        lines = doc.activeElement === el ? [lineAt(el)] : linesOf(el);
        all = netTones(addUp(lines.map(function (line) { return (line && line.hunchSums) || []; })));
        tones = tonesOnly(all);
        // worry and contrast are said of one line: of several added together they would rise with the count of lines
        reads = lines.length === 1 ? all.slice(NT) : null;
      }
      m = netMood(tones);
      el.hunchRush = false;
    } else {
      if (NET) { netWrite(it, el, null); }
      feelOften = true;
      f = felt();
      m = mood(f);
      if (!(m.mood && m.strength >= 0.15)) { m.mood = ''; }
      m.tone = Math.min(1, m.strength / 2);
      if (single && (f.urgent > 0) !== !!el.hunchRush) {
        el.hunchRush = f.urgent > 0;
        if (!it.running) { var was = it.target; it.target = el; settle(it); it.target = was; }
      }
    }
    tag(el, m);
    tagReads(el, reads);
    el.style.setProperty('--hunch-mood-strength', m.mood ? m.tone.toFixed(2) : '0');
    if (single) {                            // a field's letters take no tone
      clocks(el, stirs, (netOn(it) && !field(el)) ? tones : null, parseFloat(root.getComputedStyle(el).fontSize) || 16);
    }
    if (it.options.onMood) {
      var told = { mood: m.mood, strength: m.strength,
                   tones: tones ? { joy: tones[0], calm: tones[1], anger: tones[2], sad: tones[3], fear: tones[4], urgent: tones[5], sarcasm: tones[6] || 0 } : null,
                   reads: reads && reads.length ? { worry: reads[0] || 0, contrast: reads[1] || 0 } : null };
      Object.defineProperty(told, 'feel', { enumerable: true, get: felt });
      it.options.onMood(told, el);
    }
    sayLines(it, 0);                         // last: it reads the layout, and everything above has been written
  }

  // A reply about the time or the date is drawn from what the page told the font, with glyphs that
  // do not spell.  The font only reports which of them it is drawing (position 60 of PROB), and the
  // page, which knows the time, writes the same reply out.
  var WEEK = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday'];
  var YEAR = ['january', 'february', 'march', 'april', 'may', 'june', 'july', 'august', 'september', 'october',
              'november', 'december'];
  function toldText(kind) {
    var d = new Date(), two = function (n) { return (n < 10 ? '0' : '') + n; };
    return ' it is ' + [two(d.getHours()) + ':' + two(d.getMinutes()), WEEK[(d.getDay() + 6) % 7],
                        d.getDate() + ' ' + YEAR[d.getMonth()], YEAR[d.getMonth()], String(d.getFullYear())][kind - 1];
  }
  function said(text, eager) {              // the reply after `text`, whichever way the font draws it
    // (asked first of the bench that every key uses: the other one need not wake for a line that shows no time)
    var kind = (doc.documentElement.style.getPropertyValue('--hunch-ck') && telling(String(text).slice(String(text).lastIndexOf('\n') + 1), '"calt" 1, "liga" 0'))
      ? feel(text, '"calt" 1, "liga" 0').told : 0;
    return (kind >= 1 && kind <= 5) ? toldText(kind) : read(text, eager);
  }

  // what the text becomes if the reply is taken: a guess or an answer is added, a fix replaces the word
  function taken(text, reply) {
    var fix = /^\s*\u2192\s*(.+)$/.exec(reply), word;
    if (!fix) { return text + reply; }
    if (fix[1] === 'once') { return text.replace(/\s+[A-Za-z'\u2019]+$/, ''); }
    word = /[A-Za-z'\u2019]+$/.exec(text);
    if (!word) { return text; }
    return text.slice(0, word.index) +
      (/^[A-Z]/.test(word[0]) ? fix[1].charAt(0).toUpperCase() + fix[1].slice(1) : fix[1]);
  }
  // Proofread a whole line.  With feature ss05 every mark says its fix wherever it stands, so the
  // page reads each growing prefix back and applies what it hears, left to right.
  // "-> fix" replaces the marked word, "= fix" the word before the last one, "-> once" drops a repeat.
  function proofread(text) {
    var done = 0, guard = 0, changed = true, re, m, end, head, said, fix, words, w, target, word = /[A-Za-z'\u2019]+/g;
    while (changed && guard++ < 60) {
      changed = false;
      re = /\S+/g;
      while ((m = re.exec(text))) {
        end = m.index + m[0].length;
        if (end <= done) { continue; }
        head = text.slice(0, end);
        said = read(head + ' ', false, true).replace(/^\s+/, '');
        if (!said) { done = end; continue; }
        fix = said.slice(1).replace(/^\s+/, '');
        words = [];
        word.lastIndex = 0;
        while ((w = word.exec(head))) { words.push(w); }
        target = words[words.length - (said.charAt(0) === '=' ? 2 : 1)];
        if (!target || !fix) { done = end; continue; }
        if (fix === 'once') {
          text = text.slice(0, target.index).replace(/\s+$/, '') + text.slice(target.index + target[0].length);
        } else {
          if (/^[A-Z]/.test(target[0])) { fix = fix.charAt(0).toUpperCase() + fix.slice(1); }
          text = text.slice(0, target.index) + fix + text.slice(target.index + target[0].length);
        }
        done = Math.min(target.index, text.length);
        changed = true;
        break;
      }
    }
    return text;
  }
  // ---- lines.  The font reads every line on its own, so the script works a line at a time too:
  //      a block child of an editable element (div, p, li), a line of a textarea, or the element itself.
  function field(el) { return el.nodeName === 'INPUT' || el.nodeName === 'TEXTAREA'; }
  function isLine(n) { return n && n.nodeType === 1 && /^(DIV|P|LI)$/.test(n.nodeName); }
  function linesOf(el) {
    var kids = Array.prototype.filter.call(el.children, isLine);
    return kids.length ? kids : [el];
  }
  function lineAt(el) {                     // the line the caret is in
    var sel = root.getSelection(), n = sel && sel.rangeCount ? sel.focusNode : null;
    if (!n || n === el || !el.contains(n)) { return el; }
    while (n.parentNode !== el) { n = n.parentNode; }
    return isLine(n) ? n : el;
  }
  function textIn(node) { return node.textContent.replace(/\u00a0/g, ' ').replace(/\n$/, ''); }
  function span(el) {                       // in a field: where the caret's line starts, and the caret
    var b = el.selectionEnd;
    return [el.value.lastIndexOf('\n', b - 1) + 1, b];
  }
  function current(el) {                    // the text of the caret's line, up to its end
    if (field(el)) { var ab = span(el); return el.value.slice(ab[0], ab[1]); }
    return textIn(doc.activeElement === el ? lineAt(el) : el);
  }
  function atEnd(el) {
    var sel, r, line;
    if (field(el)) {
      return el.selectionStart === el.selectionEnd &&
        (el.selectionEnd === el.value.length || el.value.charAt(el.selectionEnd) === '\n');
    }
    sel = root.getSelection();
    if (!sel || !sel.rangeCount || !sel.isCollapsed || !el.contains(sel.focusNode)) { return false; }
    line = lineAt(el);
    r = doc.createRange();
    r.selectNodeContents(line);
    r.setStart(sel.focusNode, sel.focusOffset);
    return r.toString().replace(/\n$/, '') === '';
  }
  // How many letters of the reply on the caret's line cannot be seen.  A reply has no width: it
  // does not wrap, and what does not fit on its row is cut off where the element ends, or where
  // something around it hides what sticks out, or at the edge of the window.  The font cannot
  // help that.  A page can ask, and say the reply in words where it is cut (the website does,
  // under its pad).  0: it fits, or there is none, or the caret is not in this element.
  function cut(it) {
    var el = it.el, line, reply, r, rows, last, i, cs, step, edge, a, b, e, over;
    if (!it.options.replies || field(el) || doc.activeElement !== el) { return 0; }
    line = lineAt(el);
    reply = said(textIn(line), it.options.eager && !wraps(line));
    if (!reply) { return 0; }
    r = doc.createRange();
    r.selectNodeContents(line);
    rows = r.getClientRects();
    for (i = rows.length - 1; i >= 0 && !last; i--) { if (rows[i].width > 0) { last = rows[i]; } }
    if (!last) { return 0; }
    cs = root.getComputedStyle(line);
    step = 0.6 * (parseFloat(cs.fontSize) || 16) + (parseFloat(cs.letterSpacing) || 0);   // every letter of Hunch is 600 units wide
    edge = doc.documentElement.clientWidth;
    for (a = line; a && a !== doc.documentElement; a = a.parentElement) {
      if (root.getComputedStyle(a).overflowX !== 'visible') {
        b = a.getBoundingClientRect();
        e = b.left + a.clientLeft + a.clientWidth;
        if (e < edge) { edge = e; }
      }
    }
    over = last.right + reply.length * step - edge;
    return over > 1 ? Math.ceil(over / step) : 0;
  }
  // ---- a reply the font cannot draw ---------------------------------------------------------
  // Where a line wraps, the font is handed one row at a time and takes the end of each row for
  // the end of the text.  A question that is split over two rows is then no question to it:
  // neither row is one.  The script reads the line whole (said()), so it has always known the
  // reply, and Tab has always taken it; but nothing was drawn.  So: where the line as a whole
  // has a reply and its last row, read alone, has none, the script writes the reply after the
  // line, in the font's own hairline (see css()).  Where the last row has a reply of its own,
  // the font is drawing that one, and the script adds nothing.
  var SAID = 'data-hunch-said';
  function lastRow(line) {                  // the text of a wrapped line's last row; null if the line is on one row
    var r = doc.createRange(), rects, a, b, i, k, n, q, w, raw, nodes = [], top = null, half = 0, count = 0;
    r.selectNodeContents(line);
    rects = r.getClientRects();
    for (i = 0; i < rects.length && !a; i++) { if (rects[i].width > 0) { a = rects[i]; } }
    for (i = rects.length - 1; i >= 0 && !b; i--) { if (rects[i].width > 0) { b = rects[i]; } }
    if (!a || !b || b.top - a.top < a.height / 2) { return null; }
    w = doc.createTreeWalker(line, 4, null, false);            // 4: text nodes
    while ((n = w.nextNode())) { nodes.push(n); }
    for (i = nodes.length - 1; i >= 0; i--) {                  // letter by letter from the end, to the first one a row higher
      for (k = nodes[i].data.length - 1; k >= 0; k--) {
        r.setStart(nodes[i], k);
        r.setEnd(nodes[i], k + 1);
        q = r.getClientRects()[0];
        if (q && q.height > 0) {
          if (top === null) { top = q.top; half = q.height / 2; }
          else if (top - q.top > half) {
            raw = line.textContent;
            return raw.slice(raw.length - count).replace(/\u00a0/g, ' ').replace(/\n$/, '');
          }
        }
        if (++count > 400) { return null; }
      }
    }
    return null;
  }
  // What the font itself draws at the end of a line as the page lays it out: where the line wraps,
  // the reply to its last row.
  // null: the line is on one row and read whole, so the font draws the whole reply itself.
  function shown(line, text, eager) {
    var tail;
    tail = lastRow(line);
    return (tail === null || tail.length >= text.length) ? null : read(tail, eager);
  }
  // -> [the reply the script has to draw, after how many letters of the font's own], or null
  function ownReply(it, line) {
    var text, eager, seen, full;
    if (!it.options.replies) { return null; }
    text = textIn(line);
    eager = !!it.options.eager && !wraps(line);                // as the line itself would be set (see markLines)
    if (!text || (!eager && /\s$/.test(text))) { return null; }   // after a space only a guess at the next word could follow
    seen = shown(line, text, eager);
    if (seen === null) { return null; }
    full = said(text, eager);
    if (!full || full === seen) { return null; }
    if (!seen) { return [full, 0]; }
    if (full.indexOf(seen) === 0) { return [full.slice(seen.length), seen.length]; }   // the font drew the start of it
    return null;                                              // the font draws something else there: leave it be
  }
  // Every line whose text, width or settings changed since it was last looked at.  First every
  // reading, then every change (see markLines); a long text a slice at a time.
  function sayLines(it, from) {
    var el = it.el, ls, i, line, key, began = nowMs(), todo = [], opt;
    root.clearTimeout(it.sayAt);
    if (field(el) || !measurable) { return; }
    ls = linesOf(el);
    opt = (it.options.replies ? 'r' : '-') + (it.options.eager ? 'e' : '-');
    for (i = from || 0; i < ls.length; i++) {
      line = ls[i];
      key = opt + line.offsetWidth + '|' + textIn(line);
      if (line.hunchSaidKey === key) { continue; }             // (a line made by Enter is a copy, attribute and all, but has no key)
      todo.push([line, key, ownReply(it, line) || ['', 0]]);
      if (nowMs() - began > 6) { i++; break; }
    }
    todo.forEach(function (d) {
      var say = d[2][0], at = d[2][1];
      d[0].hunchSaidKey = d[1];
      d[0].hunchSaidFor = textIn(d[0]);
      if (!say) { if (d[0].hasAttribute(SAID)) { d[0].removeAttribute(SAID); d[0].style.removeProperty('--hunch-said-at'); } return; }
      if (d[0].getAttribute(SAID) !== say) { d[0].setAttribute(SAID, say); }
      if (at) { d[0].style.setProperty('--hunch-said-at', at); } else { d[0].style.removeProperty('--hunch-said-at'); }
    });
    if (i < ls.length) { it.sayAt = root.setTimeout(function () { sayLines(it, i); }, 0); }
  }
  function sayLater(it) {
    root.clearTimeout(it.sayAt);
    it.sayAt = root.setTimeout(function () { sayLines(it, 0); }, 120);
  }
  // A key was pressed: what the script wrote for a text that is no longer there goes at once.  It
  // is written again, if it still holds, when the line is next read (a tenth of a second on).
  function unsay(el) {
    var line, near, i;
    if (field(el)) { return; }
    line = lineAt(el);
    near = [line, line.previousElementSibling, line.nextElementSibling];
    for (i = 0; i < 3; i++) {
      if (near[i] && near[i].hasAttribute(SAID) && near[i].hunchSaidFor !== textIn(near[i])) {
        near[i].removeAttribute(SAID);
        near[i].style.removeProperty('--hunch-said-at');
        near[i].hunchSaidKey = '';
      }
    }
  }
  function handleOf(el) {                   // the handle of an element that is driven already, by its attribute or by attach()
    var i;
    for (i = 0; i < items.length; i++) { if (items[i].el === el) { return items[i].handle; } }
    return null;
  }
  // Taking a reply.  First the hairline thickens to ink (the font's INKS axis), then it is typed.
  function accept(it, oneWord) {
    var el = it.el, o = it.options, text, reply, next, t0, line;
    if (!o.replies) { return false; }
    if (it.inking) { return true; }
    text = current(el);
    reply = said(text, o.eager && !(field(el) ? false : wraps(lineAt(el))));
    if (oneWord && reply && !/^\s*\u2192/.test(reply)) {      // the next word only, without the mark that would close the sentence
      reply = /^\s*\S+/.exec(reply)[0].replace(/([A-Za-z'\u2019])[.!?]$/, '$1');
    }
    next = reply ? taken(text, reply) : text;
    if (next === text) { return false; }
    if (still || !o.motion || !root.requestAnimationFrame) { put(it, text, next); return true; }
    it.inking = true;
    t0 = root.performance.now();
    line = field(el) ? el : lineAt(el);
    (function step(now) {
      var p = Math.min(1, (now - t0) / 180);
      line.style.setProperty('--hunch-inks', (p * p).toFixed(3));
      if (p < 1) { root.requestAnimationFrame(step); return; }
      it.inking = false;
      if (current(el) === text) { put(it, text, next); }
      line.style.removeProperty('--hunch-inks');
    })(t0);
    return true;
  }
  function put(it, text, next) {
    var el = it.el, r, sel, ab, line;
    if (field(el)) {
      ab = span(el);
      el.value = el.value.slice(0, ab[0]) + next + el.value.slice(ab[1]);
      el.selectionStart = el.selectionEnd = ab[0] + next.length;
    } else {
      line = lineAt(el);
      line.textContent = next;
      r = doc.createRange(); r.selectNodeContents(line); r.collapse(false);
      sel = root.getSelection(); sel.removeAllRanges(); sel.addRange(r);
    }
    el.dispatchEvent(new root.Event('input', { bubbles: true }));
  }
  function fixAll(it) {                     // proofread every line; true if anything changed
    var el = it.el, changed = false, v, next;
    if (!it.options.replies) { return false; }
    if (field(el)) {
      v = el.value;
      next = v.split('\n').map(proofread).join('\n');
      if (next !== v) { el.value = next; changed = true; }
    } else {
      linesOf(el).forEach(function (line) {
        var t = textIn(line), n = proofread(t);
        if (n !== t) { line.textContent = n; changed = true; }
      });
    }
    if (changed) { el.dispatchEvent(new root.Event('input', { bubbles: true })); }
    return changed;
  }

  // an outside model's opinion of the tone, when a bridge is given
  function finished(text) { return /[A-Za-z']$/.test(text) ? text.replace(/\s*\S+$/, '') : text; }
  function ask(it, text) {
    var o = it.options;
    if (!o.bridge) { return; }
    text = (text === undefined ? it.el.textContent : text).trim();
    if (text.length < 3) { it.seq++; it.asked = null; it.ambient = ''; it.floor = 0; apply(it); return; }
    if (text === it.asked) { return; }
    it.asked = text;
    var seq = ++it.seq;
    root.fetch(o.bridge, { method: 'POST', headers: { 'Content-Type': 'application/json' },
                           body: JSON.stringify({ text: text }) })
      .then(function (r) { return r.json(); })
      .then(function (d) {
        if (seq !== it.seq || d.error) { return; }
        var sure = d.confidence === undefined || d.confidence >= SURE;
        it.ambient = (sure && MOODS[d.mood] && d.strength >= 0.7) ? MOODS[d.mood][d.strength >= 1.7 ? 1 : 0] : '';
        it.floor = (!still && o.motion && d.urgent > 0.6) ? 0.6 * d.urgent : 0;
        apply(it);
        if (!it.running) {
          it.el.style.setProperty('--hunch-slnt', (-14 * Math.max(it.floor, leanOf(it, it.el))).toFixed(2));
        }
        if (it.report) { it.report(); }
        if (o.onTone) { o.onTone(d, it.el); }
      })
      .catch(function () {});
  }

  var seen = ('IntersectionObserver' in root) ? new root.IntersectionObserver(function (entries) {
    entries.forEach(function (en) {
      if (en.isIntersecting && !en.target.classList.contains('hunch-seen')) { pour(en.target); goSoon(en.target); }
      if (!en.isIntersecting) { en.target.classList.remove('hunch-go'); en.target.hunchDue = false; }
      en.target.classList.toggle('hunch-seen', en.isIntersecting);
      moversSoon();
    });
    keepWhenStill();
  }) : null;
  function flag(el, name, fallback) {
    var v = el.getAttribute('data-hunch-' + name);
    return v === null ? fallback : v !== 'off' && v !== 'false';
  }

  function attach(el, options) {
    var o = options || {};
    var it = {
      el: el, target: el, ambient: '', floor: 0, energy: 0, kick: 0, lastKey: 0, last: 0, running: false, seq: 0,
      asked: null,
      options: {
        colour: o.colour !== undefined ? o.colour : flag(el, 'colour', true),
        motion: o.motion !== undefined ? o.motion : flag(el, 'motion', true),
        replies: o.replies !== undefined ? o.replies : flag(el, 'replies', true),
        feeling: o.feeling !== undefined ? o.feeling : flag(el, 'feeling', true),
        // guessing past a finished word is for typing on one line: on by default where you type
        eager: o.eager !== undefined ? o.eager
          : flag(el, 'eager', el.nodeName === 'INPUT' || el.isContentEditable),
        symbols: o.symbols !== undefined ? o.symbols : el.hasAttribute('data-hunch-symbols'),
        bridge: o.bridge || el.getAttribute('data-hunch-bridge') || '',
        accept: o.accept !== undefined ? o.accept : flag(el, 'accept', true),
        net: o.net !== undefined ? o.net : flag(el, 'net', true),       // the tone network, where the font has one
        announce: o.announce !== undefined ? o.announce : el.hasAttribute('data-hunch-announce'),
        onTone: o.onTone || null,
        onMood: o.onMood || null
      }
    };
    css(o.font, o.fontBold);
    el.classList.add('hunch');
    el.classList.toggle('hunch-alive', it.options.motion && !still);
    if (seen) { seen.observe(el); } else { el.classList.add('hunch-seen'); el.classList.add('hunch-go'); }
    moversSoon();
    apply(it);
    var timers = [0, 0];
    var moodTimer = 0;
    function reportSoon() { root.clearTimeout(moodTimer); moodTimer = root.setTimeout(function () { report(it); }, 90); }
    it.report = reportSoon;
    ready.then(function () { if (blocks()) { apply(it); } reportSoon(); });
    if (el.isContentEditable) {             // moving to another line: report that line's mood
      doc.addEventListener('selectionchange', function () {
        var line = doc.activeElement === el ? lineAt(el) : null;
        if (line !== it.line) { it.line = line; reportSoon(); }
      });
    }
    el.addEventListener('input', function () {
      unsay(el);
      tell(it);
      reportSoon();
      pulse(it);
      root.clearTimeout(timers[0]); root.clearTimeout(timers[1]);
      timers[0] = root.setTimeout(function () { ask(it, finished(el.textContent)); }, 140);
      timers[1] = root.setTimeout(function () { ask(it); }, 900);
    });
    // Tab takes the reply, but only when there is one and the caret is at the end.
    // Otherwise Tab is left alone, so it still moves focus out of the element.
    // The right arrow, in the same place, takes one word of it.
    if (field(el) || el.isContentEditable) {
      el.addEventListener('keydown', function (e) {
        if ((e.key !== 'Tab' && e.key !== 'ArrowRight') || e.shiftKey || e.altKey || e.ctrlKey || e.metaKey ||
            !it.options.accept) { return; }
        if (atEnd(el) && accept(it, e.key === 'ArrowRight')) { e.preventDefault(); }
      });
    }
    // The reply is drawn, not written, so a screen reader cannot find it.  With "announce" it is
    // repeated as text in a polite live region next to the element.
    if (it.options.announce && (field(el) || el.isContentEditable)) {
      var live = doc.createElement('span'), liveTimer = 0;
      live.setAttribute('role', 'status');
      live.setAttribute('aria-live', 'polite');
      live.style.cssText = 'position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%);white-space:nowrap';
      if (el.parentNode) { el.parentNode.insertBefore(live, el.nextSibling); }
      el.addEventListener('input', function () {
        root.clearTimeout(liveTimer);
        liveTimer = root.setTimeout(function () {
          var r = it.options.replies ? said(current(el), it.options.eager).replace(/^\s+/, '') : '';
          live.textContent = r ? 'Hunch: ' + r.replace(/^\u2192\s*once$/, 'typed twice').replace(/^\u2192\s*/, 'did you mean ') : '';
        }, 700);
      });
    }
    items.push(it);
    // a line that wraps differently has another last row: the replies the script draws are looked at again
    if (root.ResizeObserver && !field(el)) { new root.ResizeObserver(function () { sayLater(it); }).observe(el); }
    if (it.options.bridge) { ask(it); }
    it.handle = {
      element: el,
      reply: function () {                  // what the font is saying on the caret's line, as text
        return it.options.replies ? said(current(el), it.options.eager && !(field(el) ? false : wraps(lineAt(el)))) : '';
      },
      cut: function () { return cut(it); }, // how many letters of that reply run past what can be seen (0: it fits)
      accept: function (oneWord) { return accept(it, oneWord); },
      proofread: function () { return fixAll(it); },
      set: function (name, value) {
        it.options[name] = value;
        if (it.options.motion && !still && !el.classList.contains('hunch-alive')) { pour(el); }
        el.classList.toggle('hunch-alive', it.options.motion && !still);
        moversSoon();
        keepSoon();
        apply(it);
        reportSoon();
      },
      mood: function (mood, strong) {       // set the mood of the whole element yourself, or '' to clear
        it.ambient = MOODS[mood] ? MOODS[mood][strong ? 1 : 0] : '';
        apply(it);
        reportSoon();
      }
    };
    return it.handle;
  }

  function start() {
    var me = doc.currentScript || doc.querySelector('script[data-font]');
    css(me && me.getAttribute('data-font'), me && me.getAttribute('data-font-bold'));
    if (doc.fonts && doc.fonts.load) { doc.fonts.load('400 16px "Hunch"').then(fontIsIn, fontIsIn); } else { fontIsIn(); }
    if (!still) { doc.documentElement.classList.add('hunch-clock'); moversSoon(); }
    tellTime();
    root.setInterval(tellTime, 5000);
    // nothing is kept for a page nobody is looking at; and when it is looked at again, each clock waits for its fonts
    doc.addEventListener('visibilitychange', function () {
      if (doc.hidden) { keepSoon(); } else { items.forEach(function (it) { pour(it.el); }); }
    });
    root.addEventListener('resize', keepSoon);
    Array.prototype.forEach.call(doc.querySelectorAll('[data-hunch]'), function (el) { attach(el); });
  }

  root.Hunch = { attach: attach, of: handleOf, tellTime: tellTime, read: said, taken: taken, proofread: proofread, feel: feel, mood: mood, ready: ready,
                nudge: true,                // false: never tell the browser's collector anything (see spend())
                // the network: the hidden sums of a text, the tones for them by script, the tones the font
                // itself computes for them (null where avar 2 is not applied), and whether it is applied
                net: { sums: function (text, whole) { return (whole ? readSums(text) : netSums(text)).slice(); }, tones: function (sums) { return tonesOnly(netTones(sums)); },
                       fromFont: function (sums) { return hasAvar2() ? tonesOnly(fontTones(sums)).slice() : null; },
                       // the readings for these sums, [worry, contrast]: from the font where it computes them, else by script
                       reads: function (sums) { return (hasAvar2() ? fontTones(sums) : netTones(sums)).slice(NT); },
                       // every output, the tones and then the readings: by script, and from the font (null without avar 2)
                       outs: netTones, outsFromFont: function (sums) { return hasAvar2() ? fontTones(sums).slice() : null; },
                       applied: hasAvar2, trained: function () { return !!NET; },
                       model: function () { return NET; },               // the axis names and layer two, for drawing the network
                       // byScript(true): do layer two by script even where the font could (for testing the fallback)
                       byScript: function (on) {
                         scriptOnly = on !== false;
                         if (lastFelt) { lastFelt = new root.WeakMap(); }
                         items.forEach(function (it) { it.report(); });
                       } } };
  if (doc.readyState === 'loading') { doc.addEventListener('DOMContentLoaded', start); } else { start(); }
})(window);
