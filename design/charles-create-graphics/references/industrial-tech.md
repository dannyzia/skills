# Industrial sci-fi

The industrial sci-fi look: a machine's operating screen, printed. One giant code read from across the room,
everything else quiet interface furniture on flat charcoal, and one light carrot orange where the eye should land.
Read it whole before making one.

**Contents:** Goal · 1. The subject and its words · 2. The layout, the light and the picture · 3. Panels and the
giant · 4. The mono · 5. Pattern and marks · 6. Render, check, look · A set · Never · Deliver

## Goal

A sheet that reads on a phone as one giant code in a squared face with cut corners, then one orange block, then a
short mono title, and up close as a working interface: opaque neutral-grey panels stepped on shared edges, a card
lying across one of them, a fine 45° hatch and a dot field as the only texture, and small marks that each state
something true about the subject (a progress bar's real share, a menu of its real parts, its real designations as
tiny codes). Dead flat and crisp throughout: no grain, glow, gradient, blur or see-through part. A machine may be
drawn in thin one-weight lines or rendered clean; on 4 of the 11 originals there is no picture, and the code and the
patterns carry the sheet.

This page is the guide one blind round tested best, the third of five. No round passed: in it, a critic told that
some sheets were copies caught all three of ours in every judging, and a critic judging craft placed ours behind the
originals (mean place 7.89 against 4.06 of eleven); its tunnel-boring sheet (a turned giant on a half-pale spine)
placed third once, ahead of four originals. Critics picked out the copies of the rounds before it in these ways,
which the steps answer:

- **One template, shared.** A heavy three-line mono title in the top-left corner over a parts list with an orange
  dash and superscripts, and squares and plus marks loose on open ground (steps 4 and 5).
- **Nothing stacked.** Every block flat-on and side by side, "nothing overlaps, nothing is rotated" (step 3).
- **A giant that makes no move.** Upright giants cut by the trim or a panel's side "like an accident", a grey or
  ghost giant as the hero, a plain grotesk code with no cut letter (step 3).
- **Pictures that read as generated.** A studio product shot in a card, an outdoor overcast photograph, a drawing of
  crude hollow boxes, gear teeth that wobble (step 2 and the pictures page).
- **Dead props.** An empty dotted rectangle, an empty orange square, a heavy black shadow under a card on dark
  (steps 3 and 5).

Still caught in the tested round, which no step answers yet: panel sheets that read as a catalogue of every part at
equal weight (six kinds of marks, six to eight codes, all three patterns, a code at every panel's corner); a ghost or
outline numeral set beside the hero rather than behind it; a labelled box with nothing in it, read as filler; a line
drawing in heavy black ink, too sparse; the orange card holding a second numeral, read as "the same orange tile"; a
render sheet whose hall is dim, front-on and mirrored, its orange in chunky collars, its type on the machine's body,
its title lighter than the list under it and its hatch band running loose past the letters. In the two rounds after
it, on later climbs, critics named a few big slabs set apart with dead black between them, then a mosaic of flat,
empty grey tiles filling the space, the same orange square with a circled arrow on every sheet, and mono titles
where the display face belongs.

`<kit>` is the skill's `kit/` folder (`<kit>/README.md` lists every command and component). This look's own parts are
in the skill's `style/industrial-tech/` folder (`<style>` below): `industrial-tech.css` (the palette, the two type
voices, the panels and the patterns), `industrial-tech.js` (the hatch, dots, stripes and the interface marks, drawn
crisp), `fonts/` (Chakra Petch Bold, OFL, its licence beside it), `template/poster.html` (a box of parts, unplaced),
`render.py` (brings a render onto the look's one hue), `lines.py` (turns a line drawing into one weight of line and
one orange part) and `check.py` (measures the render as the set was measured). Each explains itself in its first
lines. The picture has its own page, [industrial-tech-pictures.md](industrial-tech-pictures.md). What every poster
in the newer looks shares is in [words-sets-checks.md](words-sets-checks.md); this page points at it where it
applies, and where both give a number for the same thing, this page's wins.

Every size below is a share of the sheet's width (W), and px are CSS px on the template's canvas: on another sheet,
scale them by the ratio of the widths. Counts are of the 11 originals the look was studied from.

## Steps

### 1. The subject and its words

```bash
node <kit>/print.mjs new <dir> --format poster
cp <style>/industrial-tech.css <style>/industrial-tech.js <dir>/
cp -R <style>/fonts <dir>/fonts
cp <style>/template/poster.html <dir>/piece.html
```

Answer "Whose facts" in words-sets-checks.md first. Then write in `<dir>/work/notes.md`, each fact with its source:

- **The code:** 2 to 4 characters the subject really has, one of them a letter the face cuts at 45° (step 3): a
  model number, a designation, a unit number, a count. Never a value with its unit, a dummy code, a brand, a website
  or a year to come.
- **The title:** a code line over one or two words (a designation, then what the sheet is), never a three- or
  four-word description ("azimuth bull gear" and "spot weld robot arm" gave copies away).
- **What the marks state:** the subject's real parts or sections for a menu (one word an item), one real share for
  a bar, and 3 to 6 tiny codes, its real designations (part, stage, site, mission or standard codes, dates). A bar's
  end labels and a page count are marks, not codes.
- **The idea:** the subject as its own operating screen: the menu its parts, the bar a real share, the codes its
  real designations.

The words come as short stacked lists of 2 to 5 lines of one or two words (11 of 11) and as codes, never a sentence.
A line the viewer must act on (a date, a place) is set as a title line, at the title's size or larger, never as a
code (untested: no round carried one).

### 2. The layout, the light and the picture

**The layout,** one of four; each piece in a set takes a different one, and the subject and the picture place the
blocks inside it. Never rebuild an original's arrangement, and never its codes.

- **A, field over tiles** (3 of 11): a dark field takes half the sheet or more and holds the giant (or the title) and
  its furniture (a dot field, codes on a hairline, a ghost numeral), one rectangle of it empty (step 3), never more:
  an A whose top half was bare gave a copy away. A cluster of butted tiles and cards (the orange block, a picture
  panel, tabs) meets or overlaps the field along one edge, above or below. The menu hangs beside the cluster.
- **B, bands** (3 of 11): 2 to 4 bands, or two halves, of different tones and heights, off both sides. Each clips
  what reaches into it (a giant and a drawing stop dead at a seam), and something always crosses the seams: a label
  column or a segmented rule down through the bands, a column of another tone, the giant and the drawing over the
  halves' seam. The type hangs from seams and columns on 2 or more edges, often turned. Each band is full across, a
  card crosses a seam (step 3), and the empty rectangle sits beside a cluster, never a band's whole end. Why: bands
  with a bare half at the foot read as "a tidy infographic of full-width bands", "a large dead area", to every critic.
- **C, spine** (3 of 11): a stepped spine of panels and cards of different widths down one side or the middle, some
  overlapping (one original's spine runs through 12 x-edges), the giant turned and cut mid-letter by a panel's edge
  or the trim, or white and whole in a card with a ghost behind it off the trim (step 3); a stripe block or the
  orange block at an edge, the title at a top corner or turned up the spine, and one stretch of ground left empty.
- **D, render** (2 of 11): the render full bleed, cut by the trims (the pictures page); no panels, tiny codes,
  numbered menu or plus marks; 2 or 3 sizes on one left edge over it, untouched (no scrim, no shadow). With a giant:
  a title of 2 or 3 lines in the regular mono (`.it-title` with `style="font-weight:400"`) at cap 2.2 to 2.7% W, one
  block of 2 or 3 lines at 1.5% W, a white hatch band behind the giant and a white-and-orange bar; with none, a bold
  mono display at cap about 7% W over a 2-line block at 2.5% W. The giant hangs whole on the title's left edge where
  the render is darkest, above the title or the stack in the upper or middle third, never at the foot under the
  title. Why: a giant off the left trim read to three critics as "the designer anchors the big numeral on the text
  margin" broken.

**The light:** a dark sheet (8 of 11), or half pale: a pale band, ground or panel (#DEDBD6). The picture decides: a
drawing on pale draws in the ink, on dark in grey.

**The picture,** decided by the subject: none, the code and the patterns are the picture (4 of 11); a technical line
drawing of one of its parts (5); a clean render of the machine or its place (3). Make it with
[industrial-tech-pictures.md](industrial-tech-pictures.md): a render through `render.py`, a drawing through
`lines.py`.

### 3. Panels and the giant

**Built of rectangles on shared edges** (9 of 11): opaque panels square to the sheet, butted or overlapping in
clusters with no gutters, of different widths and heights so their edges step (one original's spine runs through 12
x-edges, three others have 10 a sheet): never three panels stacked on one pair of edges. Something runs off the trim
on 1 to 4 sides (9 of 11); one rectangle of plain ground, 5 to 13% of the sheet (median 9), stays empty (10 of 10
with ground). Why: a strict column grid, one inset and one margin give a copy away ("every module butts edge to
edge").

**Things stack.** A card or panel lies across another panel's edge and over the giant or the picture on every sheet
with panels or bands, half-pale B too (two or more places on three originals), and a block turns to read up the
sheet (5 of 11). The hard shadow falls only on a light surface (one original's card, on its white giant: `.it-offset`,
or a `.it-shade` panel 10 px right and down before a cut card); on a dark panel a card casts none. Why: "nothing
overlaps, nothing is rotated" was every critic's tell on the first round's copies, and a black slab under a card on
dark read as "a heavy black offset" to two.

**The giant** is the code (step 1) in Chakra Petch Bold capitals (octagonal 0, 45° cut corners), `.it-giant`,
cap 18 to 22% W (median 20.6; the set's extremes 9.8 and 42; font-size = cap / 0.705), letters 8 to 13% of the cap
apart (-0.02 em), on 9 of 11. Why: the code is the picture.

- **Its letters:** it holds a letter the face cuts at 45° (0 2 3 5 6 8 9 B C D G O P Q R S U), as all 9 do. A code of
  straight strokes only reads as a plain grotesk (two critics each, on two copies).
- **Its tone:** the largest giant white, or the ink on orange or pale (7 of 9), the hero the phone copy reads first;
  mid grey (#818183, #454545) only turned, or as a smaller second half beside a white first; a ghost (0.05 to 0.2 L
  off its ground, `.ghost`, or `.outline`) only behind a white giant or under the drawing crossing it. Why: a grey
  giant and a ghost giant as heroes "make no move" ("pick one hero").
- **What breaks it** into shapes (8 of 9), by how it stands. Upright, it stays whole on the sheet (5 of 5): a card
  covers part of two letters, leaving each letter's telling stroke; a drawing's lines or type cross it; a hatch band
  lies behind it (step 5); its second half a grey step down. Only a turned giant (`.it-turn`) runs off the trim or
  under a seam mid-letter (3 of 11), and a ghost lies behind a white giant. Why: three upright giants cut by the trim
  or a panel's side read to every critic as "cut off ... like an accident", and one under a band as nonsense.

Then a second giant numeral on a card, or a ghost behind, when the layout wants one.

### 4. The mono

**Three tiers and nothing between:** the giant; a title of 2 or 3 short lines; then small mono lines stepping down to
codes at cap 0.27 to 0.8% W (9 of 11) that read as texture on a phone. No type between 7.5 and 12.5% W but a second
giant (9 of 11); 5 to 12 sizes (median 9). Why: labels made big enough to read, and middle sizes, are the critic's
first tells.

- **The title:** JetBrains Mono capitals, `.it-title` at 700 (three originals) or `.light` 500 (two), cap 2.3 to 4.8% W
  (median 3.7), or Chakra Petch at a top corner (`.wide`, 2 of 11: cap 4.5 to 6.5% W). Its place, by the layout: A
  over the giant, at the foot or the left edge's middle; B turned up a band or in the right half; C a top corner in
  the wide face or turned up the spine; D the left edge (step 2). It hangs on one left edge 10 to 18.5% W in (9 of
  11). **Never the mono title, or any mono block of 2 or more lines, in the top-left corner:** every copy of the first
  round put it there, and every critic read it as the copies' template ("a mid-weight headline, loosely leaded").
- **Every small line** in JetBrains Mono capitals with their dotted zero (10 of 11), at the font's own advance, flush
  left, set tight: a block's lines 1.14 to 1.65 caps apart (median 1.34), a list's 2.1. `.it-list` (700, `.on` for
  the active item, `.it-num` after each word), `.it-small` (500), `.it-code` (500, cap 0.27 to 0.8% W). The list,
  labels and small blocks hang on 1 to 3 more edges, a panel's or a band's (one only on a render sheet), each block
  inset its own way. Why: a proportional sans, lowercase, loose tracking or loose leading reads as a copy.

This look's codes sit under words-sets-checks.md's furniture floor, as the set's do: its numbers win here, and the
kit's "smallest type ... under 1.2% of the width" PROBLEM is this look's own size. Nothing a viewer needs is a code.

### 5. Pattern and marks

**Pattern is the only texture** (10 of 11 carry one or both):

- **A fine 45° hatch** a step off its block (10 of 11): `.it-hatch`, 2.2 px apart, 1.1 px lines, #2A2A2A on the
  ground, white or a paler orange on orange, white over a render. A hatch band that meets type lies behind it, the
  letters whole in front (4 of 4), its lines lighter than what's under them, from inside the first letter to 1 to 3%
  W past the last, a quarter of the cap tall; it comes before the type in the page. Why: a band over a giant turns
  its letters to stripes.
- **A field of 1 to 2 px square dots 6 to 10 px apart** (8 of 11), `.it-dots`, lying under something (a giant, the
  drawing, a card, type), never a bare rectangle of dots with only squares or plus marks on it. Why: four critics on
  two copies: "an empty dotted rectangle doing nothing".
- **Hazard stripes** (4 of 11), `.it-stripes`, white and #161616 at 45°, equal widths: a block about a quarter of W
  wide at an edge, or a strip.

**Interface marks as ornament, each one true,** three kinds or more a sheet (10 of 11; a render sheet one or two):

- a progress bar whose orange fill is a real share (9 of 11): `<it-bar>`, `.up` upright, `.white` a white lead before
  the orange;
- small line icons 9 to 18 px, white or grey (7 of the 8 dark sheets with panels): `<it-icon kind>` (circle-arrow,
  cube, diamond, globe, x);
- a menu of one word an item, counting them in a tiny grey superscript after each (cap 0.4 to 0.73% W; 4 of 11), its
  active item orange with a dash, turned up the sheet or at code size, upright at list size only beside a cluster,
  **never a parts list beside the title:** all five copies of the first round carried one, and every critic named it;
- a chevron button (`<it-btn>`); plus marks (`<it-plus>`) on a block, a cell, a hatch or a letter, never loose;
- a header along the top: a 2 px hairline (`<it-rule>`) or a bar of grey segments carrying a bar, codes, an icon or a
  white square (3 of 11); a page count ("2/5").

**Tiny codes** are the subject's designations (step 1), set like the set's (letters and digits joined by a dot or a dash),
often after a 5 to 10 px square orange bullet (`<it-sq class="org">`, its code 18 px right of the bullet's left edge;
7 of 11), hung on a rule, a header or a panel's top or foot: never a value with its unit, never in three corners (2
at most). **Tiny white squares** (`<it-sq>`, 3 to 6 px, alone on the ground) mark the grid's points, a panel's
corners or edge, a rule's end, beside a code: 2 to 13 a sheet (median 6) on all 8 dark sheets with panels, within 20
px of a panel, rule or type, none over 120 px away, never a pair floating in open ground. Why: the sheet is a printed
operating screen; without its chrome it reads as a template ("no header rule, logo tile, icon or page counter").

**The orange's main block,** one a sheet, as its subject needs: an empty tab on the trim (2 of 11), a card holding a
second giant numeral or a code (2), a panel holding the title (1), a square holding an icon or a code (3): 6 to 66%
of it ink. Never a stat with its unit, an empty square standing free, or a band from side to side ("an empty block
that does nothing", "a full-width stripe that just cuts across", three critics each).

**The palette:** the ground #161616 (8 of 11); panels stepping up through neutral greys #1D1D1D, #262626, #2D2D2D,
#353533, #3D3D3C, #444442 (chroma 0 to 0.017, 11 of 11); mid #818183; label grey #7C7C7C; a pale warm panel
#DEDBD6; white only for type and small marks; the ink #161616 on orange and pale. Orange #FF973E, oklch(0.771 0.159
57), is the only hue (11 of 11), 1.6 to 4.9% of the sheet (median 2.8), one block of it holding 53 to 94% (10 of 10
with plain ground), the rest a few marks (an active item, a bullet, a bar's fill, a plus). The grade: darkest 5% at L
0.20, the ground (a render's shadows 0.15), lightest 5% 0.67 to 1.0, pure black under 1.2% of the sheet, pure white
0 to 12% (median 3). Why: an orange too red or too dark, or scattered evenly, is a copy's tell.

**Dead flat, crisp and opaque** (11 of 11): every ground, panel and block a flat digital fill, every letter
vector-crisp (edges rising 1.2 to 1.9 px), nothing see-through; corners square or cut at 45° (`.it-cut`), one hard
offset shadow at most; a render clean.

### 6. Render, check, look

```bash
node <kit>/print.mjs render <dir> > <dir>/work/render.txt 2>&1
python3 -I <style>/check.py <dir>/out/piece.png
```

1. Fix every `PROBLEM` line in both, except kit lines this look answers otherwise: the smallest type under 1.2%,
   more than five sizes, "text runs off its canvas" for a giant cut by the trim, "two pieces of type overlap" for
   small type over a ghost or outline giant, "display type at the face's default spacing" for the mono title, a near
   miss at a menu's active item (its dash moves the word), and the dictionary line for real codes. check.py stores
   the piece as a blind set does, then measures the grade, the orange, the greys, flat, grain, halo, edges, bleed,
   the empty rectangle, the giant's cut and tone, the title's place, the marks and the codes.
2. Walk words-sets-checks.md, "Render and check". In its three-second test on `out/piece-phone.png`, the answers
   are: the giant reads first, then the orange block, then the title; the codes only up close.
3. Save the kit's `out/piece.png`, its 2x render, as the piece.

## A set

Write words-sets-checks.md's table first; its second column here is the layout, the light and the picture's kind
(none, a drawing, a render). No two pieces share a layout, and vary the giant's tone and what breaks it, the orange
block's kind and the mix of marks: a menu on one, a header on another. One giant code on every sheet is this look's,
so words-sets-checks.md's "one giant number in a set" gives way here. What holds the set together is the palette, the
two type voices, the hatch and the flat opaque panels: keep those identical. Why: copies sharing one kit of marks (a
menu, a bar, the same stripes, the same orange tile) were grouped as one template.

## Never

- **Never the source's marks and words:** a project's codes, logo, maker's name, headings, swatch names or its
  printed hex. Never a reference piece, or any crop of one, given to the image model.
- **Never the X-ray poster's moves:** an X-ray, a grotesk name fitted margin to margin, safety orange #FF5512, a
  lit joint with a glow, grain. **Never tech spec's:** see-through accent panels, parts colliding, a grainy
  photograph cropped hard into a window, a drawn stencil face, several accents (check.py prints each).
- **Never rounded sci-fi faces; neon, blue or hard rim light on a render; white, thick or glowing wireframes, or a
  drawing in perspective** (the set's are axonometric, thin grey lines, one part orange).
- **Never a centred layout, even padding all round, a sheet filled edge to edge, pure black, pure-white panels,
  greys so far apart the panels read as separate boxes, or a dashboard of stat cards** (one fact with its unit to a
  box).
- **Never grain, paper, gradient, glow, bloom, bevel, blur, a soft shadow or a rounded corner;** never #000, a white
  panel, a second hue, #E5701B or safety orange.
- Never polka dots, naive drawing, cross-stitch, airbrush or Y2K chrome.

## Deliver

What words-sets-checks.md lists, with the code and the idea in one line ("TBM: the tunnel boring machine as its own
operating screen, spine layout, half pale, the cutterhead drawn"), check.py's last lines, and the picture's record
from `pic/sources.json`, a generated one named as generated.
