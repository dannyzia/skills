/* Industrial sci-fi: the patterns and the interface marks, drawn crisp. Load after /kit/lib/print.js.

   Patterns (an element with the class, placed and sized in the page's CSS):
     .it-hatch    data-gap (2.2: px between lines, square to them; the set 2 to 3.5), data-line (1.1 px), --tone; data-dir="down"
                  runs the lines from top left to bottom right (the default rises to the right, as the set's do)
     .it-dots     data-gap (9), data-size (2), --tone; data-x / data-y shift the lattice
     .it-stripes  data-w (26: each stripe's width, square to it), --a (white) and --b (the ground)
   Marks:
     <it-bar value="0.4" w="180" h="6">      a progress bar: the value's share in orange on a --g4 track. class="white"
                                             puts a white lead (data-lead 0.33 of the width) before the orange, as a
                                             rule; class="up" stands it upright (w is then its height)
     <it-btn dir="right" size="34">          an orange chevron on a --g5 square (dir: right, left, up, down)
     <it-ring n="02" size="33">              a callout on a drawing, as a drawing's: a 3 px orange ring filled with the ground,
                                             a white mono number in it, on any band (dark or pale); the lines stop at it
     <it-plus size="14" stroke="2">          a plus mark in the current colour
     <it-sq size="5">                        a tiny white square (3 to 6 px) at a grid point, a panel's corner, a rule's end;
                                             class="org" size 5 to 10: an orange bullet before a code
     <it-icon kind="circle-arrow" size="17" dir="right">  a small line icon (9 to 18 px; lines 1.5 to 2 px) in the
                                             current colour (white by default, grey with style color): circle-arrow
                                             (dir right/left/up/down), cube, diamond, globe, x (a close box)
     <it-axis len="160" dir="down" angle="30"> a dashed axis (6 on, 5 off) ending in an arrowhead, in the current colour;
                                             angle (degrees, clockwise) turns it about its start to run with a drawing's
                                             own axonometric axis
   Each mark is drawn once, at its place: give it left/top in the page's CSS or style attribute. */
(() => {
  const NS = 'http://www.w3.org/2000/svg';
  const num = (el, k, d) => (el.hasAttribute(k) ? parseFloat(el.getAttribute(k)) : d);
  const css = (el, v, d) => (getComputedStyle(el).getPropertyValue(v).trim() || d);
  const uri = (svg) => `url("data:image/svg+xml;utf8,${encodeURIComponent(svg)}")`;

  function hatch(el) {
    const gap = num(el, 'data-gap', 2.2), line = num(el, 'data-line', 1.1), tone = css(el, '--tone', '#2a2a2a');
    const p = gap * Math.SQRT2;                         // the tile's side for lines `gap` apart at 45 degrees
    const down = el.getAttribute('data-dir') === 'down';
    const w = line * Math.SQRT2;
    // three strokes so the lines join across tile edges with no seam
    const d = down ? `M${-p} 0 L${p} ${2 * p} M0 ${-p} L${2 * p} ${p} M${-p} ${-p} L${p} ${p}`
                   : `M${-p} ${p} L${p} ${-p} M0 ${2 * p} L${2 * p} 0 M${-p} ${2 * p} L${p} 0`;
    el.style.backgroundImage = uri(`<svg xmlns="${NS}" width="${p}" height="${p}"><path d="${d}" stroke="${tone}" stroke-width="${w / Math.SQRT2}" shape-rendering="geometricPrecision"/></svg>`);
    el.style.backgroundSize = `${p}px ${p}px`;
  }
  function dots(el) {
    const gap = num(el, 'data-gap', 9), s = num(el, 'data-size', 2), tone = css(el, '--tone', '#2e2e2e');
    el.style.backgroundImage = uri(`<svg xmlns="${NS}" width="${gap}" height="${gap}"><rect width="${s}" height="${s}" fill="${tone}"/></svg>`);
    el.style.backgroundSize = `${gap}px ${gap}px`;
    el.style.backgroundPosition = `${num(el, 'data-x', 0)}px ${num(el, 'data-y', 0)}px`;
  }
  function stripes(el) {
    const w = num(el, 'data-w', 26), a = css(el, '--a', '#ffffff'), b = css(el, '--b', '#161616');
    el.style.background = `repeating-linear-gradient(-45deg, ${a} 0 ${w}px, ${b} ${w}px ${2 * w}px)`;
  }
  function svgOf(el, w, h, inner) {
    const s = document.createElementNS(NS, 'svg');
    s.setAttribute('width', w); s.setAttribute('height', h); s.setAttribute('viewBox', `0 0 ${w} ${h}`);
    s.style.display = 'block'; s.style.overflow = 'visible';
    s.innerHTML = inner; el.innerHTML = ''; el.appendChild(s);
  }
  function bar(el) {
    let w = num(el, 'w', 180), h = num(el, 'h', 6);
    const v = Math.max(0, Math.min(1, num(el, 'value', 0.5))), up = el.classList.contains('up');
    const track = css(el, '--g4', '#353533'), org = css(el, '--orange', '#ff973e'), wh = css(el, '--white', '#ffffff');
    let inner;
    if (el.classList.contains('white')) {
      const lead = num(el, 'data-lead', 0.33);
      inner = up ? `<rect width="${h}" height="${w * lead}" fill="${wh}"/><rect y="${w * lead}" width="${h}" height="${w * (1 - lead)}" fill="${org}"/>`
                 : `<rect width="${w * lead}" height="${h}" fill="${wh}"/><rect x="${w * lead}" width="${w * (1 - lead)}" height="${h}" fill="${org}"/>`;
    } else {
      inner = up ? `<rect width="${h}" height="${w}" fill="${track}"/><rect y="${w * (1 - v)}" width="${h}" height="${w * v}" fill="${org}"/>`
                 : `<rect width="${w}" height="${h}" fill="${track}"/><rect width="${w * v}" height="${h}" fill="${org}"/>`;
    }
    if (up) [w, h] = [h, w];
    svgOf(el, w, h, inner);
  }
  function btn(el) {
    const s = num(el, 'size', 34), dir = el.getAttribute('dir') || 'right';
    const sq = css(el, '--g5', '#3d3d3c'), org = css(el, '--orange', '#ff973e');
    const a = s * 0.16, c = s / 2, sw = Math.max(1.6, s * 0.07);
    const pts = { right: `${c - a / 2},${c - a} ${c + a / 2},${c} ${c - a / 2},${c + a}`, left: `${c + a / 2},${c - a} ${c - a / 2},${c} ${c + a / 2},${c + a}`,
                  up: `${c - a},${c + a / 2} ${c},${c - a / 2} ${c + a},${c + a / 2}`, down: `${c - a},${c - a / 2} ${c},${c + a / 2} ${c + a},${c - a / 2}` }[dir];
    svgOf(el, s, s, `<rect width="${s}" height="${s}" fill="${sq}"/><polyline points="${pts}" fill="none" stroke="${org}" stroke-width="${sw}" stroke-linecap="square"/>`);
  }
  function ring(el) {
    const s = num(el, 'size', 33), org = css(el, '--orange', '#ff973e'), wh = css(el, '--white', '#ffffff');
    const g = css(el, '--ground', '#161616'), sw = Math.max(2, s * 0.09);
    const n = el.getAttribute('n') || '01';
    svgOf(el, s, s, `<circle cx="${s / 2}" cy="${s / 2}" r="${(s - sw) / 2}" fill="${g}" stroke="${org}" stroke-width="${sw}"/>` +
      `<text x="${s / 2}" y="${s / 2}" fill="${wh}" font-family="JetBrains Mono" font-weight="500" font-size="${s * 0.36}" text-anchor="middle" dominant-baseline="central">${n}</text>`);
  }
  function plus(el) {
    const s = num(el, 'size', 14), sw = num(el, 'stroke', 2), c = getComputedStyle(el).color;
    svgOf(el, s, s, `<rect x="${(s - sw) / 2}" width="${sw}" height="${s}" fill="${c}"/><rect y="${(s - sw) / 2}" width="${s}" height="${sw}" fill="${c}"/>`);
  }
  function axis(el) {
    const L = num(el, 'len', 160), dir = el.getAttribute('dir') || 'down', c = getComputedStyle(el).color, hd = 7;
    const v = dir === 'down' || dir === 'up';
    const line = v ? `<line x1="${hd}" y1="0" x2="${hd}" y2="${L - hd}" stroke="${c}" stroke-width="1.5" stroke-dasharray="6 5"/>`
                   : `<line x1="0" y1="${hd}" x2="${L - hd}" y2="${hd}" stroke="${c}" stroke-width="1.5" stroke-dasharray="6 5"/>`;
    const head = v ? `<polygon points="${hd - 5},${L - hd} ${hd + 5},${L - hd} ${hd},${L}" fill="${c}"/>`
                   : `<polygon points="${L - hd},${hd - 5} ${L - hd},${hd + 5} ${L},${hd}" fill="${c}"/>`;
    svgOf(el, v ? 2 * hd : L, v ? L : 2 * hd, line + head);
    const turn = (dir === 'up' || dir === 'left' ? 180 : 0) + num(el, 'angle', 0);
    if (turn) { el.style.transformOrigin = v ? `${hd}px 0` : `0 ${hd}px`; el.style.transform = `rotate(${turn}deg)`; }
  }
  function icon(el) {
    const s = num(el, 'size', 17), kind = el.getAttribute('kind') || 'circle-arrow', c = getComputedStyle(el).color;
    const sw = Math.max(1.5, Math.round(s * 0.1 * 2) / 2), h = s / 2, r = h - sw / 2;
    const st = `fill="none" stroke="${c}" stroke-width="${sw}" stroke-linejoin="miter" stroke-linecap="square"`;
    let inner;
    if (kind === 'cube') {                    // an isometric cube: a hexagon and the three edges to its near corner
      const dx = r * 0.866, dy = r / 2;
      inner = `<path ${st} d="M${h} ${h - r} L${h + dx} ${h - dy} L${h + dx} ${h + dy} L${h} ${h + r} L${h - dx} ${h + dy} L${h - dx} ${h - dy} Z M${h - dx} ${h - dy} L${h} ${h} L${h + dx} ${h - dy} M${h} ${h} L${h} ${h + r}"/>`;
    } else if (kind === 'diamond') {
      inner = `<path ${st} d="M${h} ${h - r} L${h + r} ${h} L${h} ${h + r} L${h - r} ${h} Z"/>`;
    } else if (kind === 'globe') {
      inner = `<circle ${st} cx="${h}" cy="${h}" r="${r}"/><ellipse ${st} cx="${h}" cy="${h}" rx="${r * 0.45}" ry="${r}"/>` +
              `<path ${st} d="M${h - r} ${h} L${h + r} ${h}"/>`;
    } else if (kind === 'x') {                // a close box: a square with an x in it
      const a = s * 0.3;
      inner = `<rect ${st} x="${sw / 2}" y="${sw / 2}" width="${s - sw}" height="${s - sw}"/><path ${st} d="M${a} ${a} L${s - a} ${s - a} M${s - a} ${a} L${a} ${s - a}"/>`;
    } else {                                  // circle-arrow: an arrow in a ring, pointing dir
      const a = r * 0.5, t = { right: 0, down: 90, left: 180, up: 270 }[el.getAttribute('dir') || 'right'] || 0;
      inner = `<circle ${st} cx="${h}" cy="${h}" r="${r}"/><g transform="rotate(${t} ${h} ${h})"><path ${st} ` +
              `d="M${h - a} ${h} L${h + a} ${h} M${h + a * 0.1} ${h - a * 0.9} L${h + a} ${h} L${h + a * 0.1} ${h + a * 0.9}"/></g>`;
    }
    svgOf(el, s, s, inner);
  }
  function sq(el) {
    const s = num(el, 'size', 0);
    if (s) { el.style.width = `${s}px`; el.style.height = `${s}px`; }
  }
  async function draw() {
    if (window.Print && !document.querySelector('link[href="/fonts/fonts.css"]')) await new Promise((res) => { const l = document.createElement('link'); l.rel = 'stylesheet'; l.href = '/fonts/fonts.css'; l.onload = res; l.onerror = res; document.head.appendChild(l); });
    await Promise.all([document.fonts.load('500 16px "JetBrains Mono"', '0A'), document.fonts.load('700 100px "Chakra Petch"', '0A')]).catch(() => {});
    document.querySelectorAll('.it-hatch').forEach(hatch);
    document.querySelectorAll('.it-dots').forEach(dots);
    document.querySelectorAll('.it-stripes').forEach(stripes);
    document.querySelectorAll('it-bar').forEach(bar);
    document.querySelectorAll('it-btn').forEach(btn);
    document.querySelectorAll('it-ring').forEach(ring);
    document.querySelectorAll('it-plus').forEach(plus);
    document.querySelectorAll('it-axis').forEach(axis);
    document.querySelectorAll('it-sq').forEach(sq);
    document.querySelectorAll('it-icon').forEach(icon);
  }
  if (window.Print) Print.extend(draw); else document.addEventListener('DOMContentLoaded', draw);
})();
