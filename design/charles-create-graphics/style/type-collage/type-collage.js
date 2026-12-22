/* Brutalist typography: giant words that fill their blocks, and the Japanese squeezed to its cell. Load after print.js:
     <script src="type-collage.js"></script>

   <span class="tc-word" data-x="8" data-y="11" data-w="612" data-h="486">GRID</span>
     The word's INK fills the box x..x+w, y..y+h (CSS px on the canvas), its letters nearly touching (data-track,
     default 0 em: round 3's maker measured -0.01 em, the old default, leaving gaps of 0 to 0.9% of the cap, letters
     touching, where the set's are 0.4 to 5.5%; check.py prints a word whose letters touch). The script tries TC Display's widths (25, 30, 35, 40, 50, 60, 70, 85, 100: the giant face,
     heavy, compressed to normal) and keeps the one whose capitals, at the size that makes the word w wide, come
     nearest h without passing it; then stretches the word taller to h, by at most data-stretch (default 1.06; up to
     1.5 for a word set taller than its face allows, as two of the set's ten are). What it can't fill stays empty, and
     the console says so. data-turn="up" turns the word 90 degrees to read up the box (h is then its length, and its
     letters' tops face the box's left edge); data-face="35" fixes the width instead of choosing.
   <span class="tc-jp" data-x="760" data-y="20" data-w="300" data-h="150" data-squeeze="0.7">整列</span>
     Japanese in Noto Sans JP Black: its ink fills the box's height and is squeezed (never widened) to the box's
     width, down to data-squeeze (default 0.7, the set's narrowest). data-v="1" sets it vertically, one character
     under the next, filling the height (data-gap: the gap between characters as a share of one, default 0.06), every
     character squeezed to one width (the narrowest one's, or the box's if that is narrower), so their sides line up:
     round 3's two makers with a vertical gloss each got characters of different widths, which the kit flags as near
     misses, and each spent a render narrowing the box.
   What was placed is written to <html data-tc> as JSON (face, size, stretch, squeeze, box); the kit doesn't save it,
   so check.py reads each box from the page's data-x/y/w/h. A vertical gloss's characters share one size (the tallest
   one's fit), so the kit counts one size for them.
   Then every giant word, Japanese character and empty flat block is worn: its edges wobble a fraction of a px, as a
   print's do (wear(), proof 3); and the small tier (.tc-mono, .tc-label), the rules (.tc-rule-*) and every inline svg
   diagram take a finer wear and a hair of ink spread (round 1). <print-canvas data-wear="0"> turns both off. */
(() => {
  const P = window.Print;
  const WIDTHS = [25, 30, 35, 40, 50, 60, 70, 85, 100];
  // each width of TC Display is filed under a font-stretch keyword (type-collage.css): a canvas can ask only for those
  const KEY = { 25: 'ultra-condensed', 30: 'extra-condensed', 35: 'condensed', 40: 'semi-condensed', 50: 'normal',
                60: 'semi-expanded', 70: 'expanded', 85: 'extra-expanded', 100: 'ultra-expanded' };
  const PCT = { 25: '50%', 30: '62.5%', 35: '75%', 40: '87.5%', 50: '100%', 60: '112.5%', 70: '125%', 85: '150%', 100: '200%' };
  const S0 = 400;
  const cv = document.createElement('canvas').getContext('2d');
  const num = (el, k, d) => (el.dataset[k] != null && el.dataset[k] !== '' ? parseFloat(el.dataset[k]) : d);
  const placed = [];
  // type-collage.css strokes the Japanese 0.03 em in its own colour (half of it outside each outline), because the
  // set's glosses print heavier than Noto Sans JP Black: its ink over its box 0.64 median against Black's 0.50 to 0.63
  // on the same characters (proof 2's critic: "in bold weight and looks thin"). The fit counts the stroke.
  const JP_STROKE = 0.03;
  // the wear's displacement (wear(), below): its noise's frequency per CSS px and its scale in CSS px. Rendered by the
  // kit and stored as the blind set stores ours, scale 0.9 measures 0.064, 1.3 0.116 and 1.6 0.153 (check.py
  // edge_wobble; the set 0.067 to 0.153, median 0.087): 1.2 sits in the set's middle
  const WEAR_FREQ = 0.18, WEAR_SCALE = 1.2;
  // the small tier's wear: the label cell's mono, the folio, a grotesk label, the rules and the diagram's line work
  // print through the same press as the giant words (round 1: two of three same-hand critics caught all three of ours
  // on "pixel-sharp monospace and rules", "a clean vector icon", where the set's small print "picks up ink spread and
  // wear"). The kit's own filter for small type and line work (paper.js, print-ink): a fine noise at a small scale, so
  // a 15 px capital wobbles without breaking, then a hair of ink spread (blur and an alpha curve: corners round, edges
  // swell a little). SMALL_SCALE 0 turns it off. Round 2: two same-hand critics still saw "vector-crisp" mono and
  // "perfectly ruled bars ... with no ink spread" on all three of ours. In the label cells at 1080, as the blind set
  // stores them, the lower quartile of the edges' 10-90% rise is 1.15 to 1.40 px on the set's nine with one, where
  // WIDOW and BASELINE had 0.94 and 0.95 at scale 0.55 and spread 0.22; at 1.0 and 0.35 they measure 1.12 and 1.21
  // (check.py edge_wobble).
  const SMALL_FREQ = 1.1, SMALL_SCALE = 1.0, SMALL_SPREAD = 0.35, SMALL_SLOPE = 1.5, SMALL_LIFT = -0.2;

  function ink(font, text, track, stretch) {
    cv.font = font;
    cv.fontStretch = stretch || 'normal';
    cv.letterSpacing = `${(track * S0).toFixed(3)}px`;
    cv.fontKerning = 'normal';
    const m = cv.measureText(text);
    return { left: -m.actualBoundingBoxLeft, right: m.actualBoundingBoxRight, top: m.actualBoundingBoxAscent,
             bottom: m.actualBoundingBoxDescent, fa: m.fontBoundingBoxAscent, fd: m.fontBoundingBoxDescent };
  }

  // Set the span so its box IS its ink: as tall as the ink (line-height) and as wide (width, with the first letter's
  // side bearing pulled back by text-indent), so the kit's checks, which read boxes, read the letters themselves.
  // Returns where the ink's top-left corner sits inside the box (px), for placing and transforming.
  function set(el, fam, weight, size, track, m, stretch) {
    const k = size / S0, lh = (m.top + m.bottom) * k, iw = (m.right - m.left) * k;
    Object.assign(el.style, { position: 'absolute', fontFamily: fam, fontWeight: weight, fontSize: `${size.toFixed(3)}px`,
      fontStretch: stretch || '100%', letterSpacing: `${track}em`, lineHeight: `${lh.toFixed(3)}px`, whiteSpace: 'nowrap',
      fontKerning: 'normal', fontSynthesis: 'none', margin: '0', padding: '0', width: `${iw.toFixed(3)}px`,
      textIndent: `${(-m.left * k).toFixed(3)}px`, overflow: 'visible' });
    const base = (lh - (m.fa + m.fd) * k) / 2 + m.fa * k;          // the baseline, below the line box's top
    return { ix: 0, iy: base - m.top * k };
  }

  function place(el, o, x, y, transform) {
    el.style.left = `${(x - o.ix).toFixed(3)}px`;
    el.style.top = `${(y - o.iy).toFixed(3)}px`;
    el.style.transformOrigin = `${o.ix.toFixed(3)}px ${o.iy.toFixed(3)}px`;
    el.style.transform = transform;
  }

  function fitWord(el) {
    const text = el.textContent.trim();
    const x = num(el, 'x', 0), y = num(el, 'y', 0), w = num(el, 'w', 0), h = num(el, 'h', 0);
    const track = num(el, 'track', 0), maxStretch = num(el, 'stretch', 1.06), turn = el.dataset.turn === 'up';
    const along = turn ? h : w, across = turn ? w : h;        // the word's length and its height
    const faces = el.dataset.face ? [parseFloat(el.dataset.face)] : WIDTHS;
    let best = null;
    for (const wd of faces) {
      const fam = '"TC Display"';
      const m = ink(`400 ${S0}px ${fam}`, text, track, KEY[wd]);
      const iw = m.right - m.left, ih = m.top + m.bottom;
      const size = (S0 * along) / iw, hh = (ih * size) / S0;
      const c = { wd, fam, m, size, hh, fits: hh <= across * 1.001 };
      if (!best || (c.fits && (!best.fits || c.hh > best.hh)) || (!c.fits && !best.fits && c.hh < best.hh)) best = c;
    }
    let size = best.size, sy = across / best.hh;
    if (!best.fits) {
      size = (best.size * across) / best.hh; sy = 1;
      console.warn(`type-collage: "${text}" can't fill ${along} x ${across}; it fills ${((along * across) / best.hh).toFixed(0)} px of the length`);
    } else if (sy > maxStretch) {
      console.warn(`type-collage: "${text}" needs a stretch of ${sy.toFixed(2)} to fill its box; data-stretch allows ${maxStretch}, so ${(across - best.hh * maxStretch).toFixed(0)} px stay empty`);
      sy = maxStretch;
    }
    const o = set(el, best.fam, 400, size, track, best.m, PCT[best.wd]);
    if (turn) place(el, o, x, y + along, `rotate(-90deg) scale(1, ${sy.toFixed(4)})`);
    else place(el, o, x, y, `scale(1, ${sy.toFixed(4)})`);
    el.dataset.touch = '';
    el.classList.add('fit');            // the kit's checks then judge it by its ink, as a line fit.js placed
    placed.push({ text, kind: 'word', face: `TC Display ${best.wd}`, size: +size.toFixed(2), track, stretch: +sy.toFixed(3),
      turn, box: [x, y, w, h], cap_px: +((best.m.top * size) / S0 * sy).toFixed(1) });
  }

  function fitJp(el) {
    const text = el.textContent.trim();
    const x = num(el, 'x', 0), y = num(el, 'y', 0), w = num(el, 'w', 0), h = num(el, 'h', 0);
    const minSq = num(el, 'squeeze', 0.7), fam = '"Noto Sans JP"';
    if (el.dataset.v !== '1') {
      const track = num(el, 'track', 0.04);
      const m = ink(`900 ${S0}px ${fam}`, text, track);
      const iw = m.right - m.left, ih = m.top + m.bottom, size = h / (ih / S0 + JP_STROKE), st = JP_STROKE * size;
      let sx = Math.min(1, w / ((iw * size) / S0 + st));
      if (sx < minSq) { console.warn(`type-collage: "${text}" needs a squeeze of ${sx.toFixed(2)}; held at ${minSq}`); sx = minSq; }
      const o = set(el, fam, 900, size, track, m);
      place(el, o, x + (st / 2) * sx, y + st / 2, `scale(${sx.toFixed(4)}, 1)`);
      el.classList.add('fit');
      placed.push({ text, kind: 'jp', size: +size.toFixed(2), squeeze: +sx.toFixed(3), box: [x, y, w, h] });
    } else {
      const chars = [...text], n = chars.length, gap = num(el, 'gap', 0.06);
      const cell = h / (n + gap * (n - 1));
      const cls = el.className;
      el.textContent = '';
      Object.assign(el.style, { position: 'absolute', left: '0', top: '0', width: '0', height: '0' });
      let sq = 1;
      // one size for every character: the one that fits the tallest ink to its cell (proof 1's maker: three sizes
      // made the kit count the gloss as three)
      const ihMax = Math.max(...chars.map((ch) => { const q = ink(`900 ${S0}px ${fam}`, ch, 0); return q.top + q.bottom; }));
      const size = cell / (ihMax / S0 + JP_STROKE), st = JP_STROKE * size;
      // one width for every character: each is squeezed (never widened) to the narrowest one's ink, or to the box
      const nat = chars.map((ch) => { const q = ink(`900 ${S0}px ${fam}`, ch, 0); return ((q.right - q.left) * size) / S0 + st; });
      const target = Math.min(w, ...nat);
      chars.forEach((ch, i) => {
        const s = document.createElement('span');
        s.textContent = ch; s.className = cls.replace('tc-jp', 'tc-jp-ch');
        el.appendChild(s);
        const m = ink(`900 ${S0}px ${fam}`, ch, 0);
        const iw = m.right - m.left;
        const sx = Math.max(minSq, Math.min(1, target / nat[i]));
        sq = Math.min(sq, sx);
        const o = set(s, fam, 900, size, 0, m), cw = ((iw * size) / S0 + st) * sx, cx = x + (w - cw) / 2;
        place(s, o, cx + (st / 2) * sx, y + i * cell * (1 + gap) + st / 2, `scale(${sx.toFixed(4)}, 1)`);
        s.classList.add('fit');
        s.dataset.x = cx.toFixed(2); s.dataset.w = cw.toFixed(2);   // where the kit's checks read this character's ink
      });
      placed.push({ text, kind: 'jp-v', squeeze: +sq.toFixed(3), box: [x, y, w, h] });
    }
    el.dataset.touch = '';
  }

  P.extend(async () => {
    // the kit's faces (Noto Sans JP among them) come from its fonts.css, which print.js loads after the styles'
    // extensions: load it here first, so every face is measured in the face itself and never in a fallback
    await new Promise((res) => { const l = document.createElement('link'); l.rel = 'stylesheet'; l.href = '/fonts/fonts.css'; l.onload = res; l.onerror = res; document.head.appendChild(l); });
    const words = [...document.querySelectorAll('.tc-word')], jps = [...document.querySelectorAll('.tc-jp')];
    const need = new Set();
    words.forEach((el) => (el.dataset.face ? [el.dataset.face] : WIDTHS).forEach((wd) => need.add(`${KEY[wd]} 400 100px "TC Display"`)));
    if (jps.length) need.add('900 100px "Noto Sans JP"');
    await Promise.all([...need].map((f) => document.fonts.load(f, 'AHOR09文字整列').catch(() => {})));
    for (const f of need) if (!document.fonts.check(f, f.includes('Noto') ? '文' : 'AH')) console.error(`type-collage: face not loaded: ${f}`);
    words.forEach((el) => { try { fitWord(el); } catch (e) { console.error('type-collage: ' + e.message); } });
    jps.forEach((el) => { try { fitJp(el); } catch (e) { console.error('type-collage: ' + e.message); } });
    document.documentElement.dataset.tc = JSON.stringify(placed);
    try { wear(); } catch (e) { console.error('type-collage: wear: ' + e.message); }
  });

  // The print's wear (proof 3's critic: "clean, unworn letters", where the set's are "printed unevenly, with ...
  // ink-starved or chipped edges"). Each giant word, Japanese character and empty flat block (an ink bar, a word's
  // block) is drawn through its own seeded displacement, so its edges wobble by a fraction of a px and no two share a
  // pattern. Measured at 1080 (check.py edge_wobble: the residual of each straight run of a giant letter's edge), the
  // set's edges wobble 0.067 to 0.153 px (median 0.087) and the three proofs' vector edges 0.051 to 0.058. A block
  // that holds type or a picture is left straight (the set cuts its photographs on hard straight edges); the small tier
  // and the line work take their own finer wear (SMALL_*). <print-canvas data-wear="0"> turns it off; a number scales it.
  function wear() {
    const canvas = document.querySelector('print-canvas');
    const k = canvas && canvas.dataset.wear != null && canvas.dataset.wear !== '' ? parseFloat(canvas.dataset.wear) : 1;
    if (!(k > 0)) return;
    const NS = 'http://www.w3.org/2000/svg';
    let seed = 0;
    for (const ch of document.body.textContent) seed = (seed * 31 + ch.codePointAt(0)) % 9973;
    const svg = document.createElementNS(NS, 'svg');
    svg.setAttribute('width', '0'); svg.setAttribute('height', '0');
    Object.assign(svg.style, { position: 'absolute', width: '0', height: '0', overflow: 'hidden' });
    const empty = (el) => !el.querySelector('*') && !el.textContent.trim();
    const els = [...document.querySelectorAll('.tc-word, .tc-jp-ch, .tc-jp, .tc-block')].filter((el) =>
      el.classList.contains('tc-block') ? empty(el) && !el.classList.contains('tc-grain') : !(el.classList.contains('tc-jp') && el.dataset.v === '1'));
    els.forEach((el, i) => {
      const f = document.createElementNS(NS, 'filter');
      f.id = `tc-wear-${i}`;
      f.setAttribute('color-interpolation-filters', 'sRGB');
      const t = document.createElementNS(NS, 'feTurbulence');
      t.setAttribute('type', 'fractalNoise'); t.setAttribute('baseFrequency', String(WEAR_FREQ));
      t.setAttribute('numOctaves', '2'); t.setAttribute('seed', String(seed + 17 * i)); t.setAttribute('result', 'n');
      const d = document.createElementNS(NS, 'feDisplacementMap');
      d.setAttribute('in', 'SourceGraphic'); d.setAttribute('in2', 'n'); d.setAttribute('scale', String(WEAR_SCALE * k));
      d.setAttribute('xChannelSelector', 'R'); d.setAttribute('yChannelSelector', 'G');
      f.append(t, d);
      svg.appendChild(f);
      el.style.filter = `url(#tc-wear-${i})`;
    });
    // the small tier and the line work, each through its own seeded filter (see SMALL_*): the mono, the folio, a
    // label, a ruled cell's rules (.tc-rule-*) and every inline svg diagram (the grain overlays are images, untouched)
    const small = [...document.querySelectorAll('.tc-mono, .tc-label, [class*="tc-rule"], print-canvas svg')]
      .filter((el, j, all) => !all.some((o) => o !== el && o.contains(el)));
    if (SMALL_SCALE > 0) small.forEach((el, i) => {
      const f = document.createElementNS(NS, 'filter');
      f.id = `tc-wear-s${i}`;
      f.setAttribute('color-interpolation-filters', 'sRGB');
      // the region in px round the element's box, so a 2.5 px rule keeps room to wobble (a share of its box would clip it)
      const r = el.getBoundingClientRect();
      f.setAttribute('filterUnits', 'userSpaceOnUse');
      f.setAttribute('x', '-4'); f.setAttribute('y', '-4');
      f.setAttribute('width', String(Math.ceil(r.width) + 8)); f.setAttribute('height', String(Math.ceil(r.height) + 8));
      const t = document.createElementNS(NS, 'feTurbulence');
      t.setAttribute('type', 'fractalNoise'); t.setAttribute('baseFrequency', String(SMALL_FREQ));
      t.setAttribute('numOctaves', '2'); t.setAttribute('seed', String(seed + 29 * i + 5)); t.setAttribute('result', 'n');
      const d = document.createElementNS(NS, 'feDisplacementMap');
      d.setAttribute('in', 'SourceGraphic'); d.setAttribute('in2', 'n'); d.setAttribute('scale', String(SMALL_SCALE * k));
      d.setAttribute('xChannelSelector', 'R'); d.setAttribute('yChannelSelector', 'G'); d.setAttribute('result', 'w');
      const b = document.createElementNS(NS, 'feGaussianBlur');
      b.setAttribute('in', 'w'); b.setAttribute('stdDeviation', String(SMALL_SPREAD)); b.setAttribute('result', 'b');
      const c = document.createElementNS(NS, 'feComponentTransfer');
      c.setAttribute('in', 'b');
      const a = document.createElementNS(NS, 'feFuncA');
      a.setAttribute('type', 'linear'); a.setAttribute('slope', String(SMALL_SLOPE)); a.setAttribute('intercept', String(SMALL_LIFT));
      c.appendChild(a);
      f.append(t, d, b, c);
      svg.appendChild(f);
      el.style.filter = `url(#tc-wear-s${i})`;
    });
    document.body.appendChild(svg);
  }
})();
