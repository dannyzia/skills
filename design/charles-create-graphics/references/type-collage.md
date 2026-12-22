# Brutalist typography

The brutalist typography look: a field manual for one phrase. The phrase's words are built into the sheet like
walls, in a heavy compressed grotesk that fills each block, a black-and-white photograph does what the words say, a
heavy kanji gloss and the fine print of a freight label say it twice more, and one grainy print runs through all of
it. Read it whole before making one.

**Contents:** Goal · 1. The phrase and the move · 2. Layout, ground and ink · 3. The pictures · 4. The blocks and
the giant words · 5. The Japanese and the label cell · 6. The stock · 7. Render, check, look · A set · Never ·
Deliver

## Goal

A sheet that reads from across a room as two or three giant words and one photograph doing what they say, and up
close as a printed object: grain in the letters, worn edges, a ruled cell of small mono capitals with a series
number and a diagram. Hard rectangles butt with no margin, one saturated spot ink marks a block, a bar or the one
coloured thing in a photograph, and nothing floats. It is judged on a phone beside the posters it was studied from.

This page is the guide one blind round tested best, the fourth of five. In it, a critic told that some sheets were
copies caught none of ours in any of three judgings, and a critic judging craft placed ours ahead of the originals
(mean place 4.56 against 6.17 of eleven); one of ours still came last, for its one thing cut half off by the trim
and a diagram of two page icons, which the steps below now answer. No round passed. Critics picked out the copies
in these ways, which the steps answer:

- **One even digital noise.** A cloudy mottle "like a render-clouds filter", sparse deep specks "sprinkled across
  ... on top of everything instead of the ink sinking into the paper", a flat unmottled black (step 6).
- **Vector-sharp small print.** "Pixel-sharp monospace and rules", "a clean vector icon", a grotesk label ("a
  geometric sans that matches nothing else") (step 5).
- **The series number.** "03 / 04" on a sheet of a series of ten, or the same number an original carries (step 5).
- **A picture of the trade.** Pictures of the letterpress shop were "generic", "assembled from a kit", "wrong in the
  real trade"; a picture of something outside the trade doing the same thing was "smart" (step 1).
- **Crops that lose the thing.** A mallet with its head cut off ("an unreadable crop"), a lone bus cut half off by
  the trim ("accidental"), dark slivers on a photograph's edge ("masking leftovers"), the same scene again closer as
  a second picture ("muddy filler") (step 3).
- **Effects.** A fade dissolving in hard specks ("a spray-noise gradient"), a field paling behind a cut-out ("an
  airbrushed gradient"), one photograph split into offset halves on a seam (steps 3 and 6).

Still caught in the round after the tested one, which no step answers yet: the label cell read as one template
filled on every piece ("the same label kit"); a photograph of many same things in an even pattern filling half the
sheet with no focal point ("saying nothing"); a dense kanji squeezed until its inner strokes read as dashes; a
cut-out that repeats what the main photograph already shows; diagrams whose parts are too small to read on a phone.

`<kit>` is the skill's `kit/` folder (`<kit>/README.md` lists every command and component). This look's own parts are
in the skill's `style/type-collage/` folder (`<style>` below): `type-collage.css` (the palette, the stocks, the
blocks, rules and type voices), `type-collage.js` (fits each giant word and the Japanese to its box and wears every
edge), `fonts/` (TC Display, nine widths of Roboto Flex at weight 900, OFL), `template/poster.html` (a box of parts,
not a layout), `stock.py` (the print grain), `photo.py` (prepares each photograph for its block) and `check.py`
(measures the render as the set was measured). Each explains itself in its first lines. The pictures have their own
page, [type-collage-pictures.md](type-collage-pictures.md). What every poster in the newer looks shares is in
[words-sets-checks.md](words-sets-checks.md); this page points at it where it applies, and where both give a number
for the same thing, this page's wins.

Every size below is a share of the sheet's width (W), and px are CSS px on the template's canvas: on another sheet,
scale them by the ratio of the widths. Counts are of the ten originals the look was studied from.

## Steps

### 1. The phrase and the move

```bash
node <kit>/print.mjs new <dir> --format poster
cp <style>/type-collage.css <style>/type-collage.js <dir>/
cp -R <style>/fonts <dir>/fonts
cp <style>/template/poster.html <dir>/piece.html
```

Answer "Whose facts" in words-sets-checks.md first. Then write in `<dir>/work/notes.md`:

- **The phrase:** 1 to 3 words of 2 to 10 letters from the subject's own field, in that field's own words, that hold
  a literal picture (a term of the trade, a thing it names, a state it reaches). A word that runs the full width at
  the aim's cap (25 to 32% W) needs 5 to 7 letters: the giant face's cuts set 0.5 to 0.8 caps a letter, narrowest to
  widest (a four-letter word 2.21 caps wide in the narrowest cut, 3.26 in the widest). Four letters reach the full
  width only in the widest cuts at a cap of 30% W or more, so a word of 4 letters or fewer takes a corner box or the
  turned column (step 2), and a longer one a smaller cap.
- **The move:** what the photograph does to act the phrase out, literally and by one move: one unit pulled out of a
  grid, one thing peeling away from a row of the same, one thing bursting out of its neat stack and across a word
  (10 of 10). It happens in a world outside the phrase's own trade, with a thing from there: the set's design terms
  happen on a housing block, a rail yard, a crane, loudspeakers, an animal, a relay, a wrestling bout (7 of 10; the
  other three on the studio's own painting, paper and drafting table), never on type, a type case, a press or a
  printer's tool (0 of 10). Why: a handsome sheet about nothing is the copy a capable maker makes; two pieces that
  pictured the letterpress shop were "generic" and "assembled from a kit", where two wagon buffers a finger apart
  were "a smart 'tight, not touching' image" for a phrase about kerning.
- **The one thing the move happens to,** named, which stays whole on the sheet (step 3).
- **The Japanese gloss:** 2 to 4 kanji, a real word you can translate back: a translation (4 of 10) or the idea (6);
  kana only where the field's own word is written in kana (1 of 10).
- **The tagline:** 2 to 5 words that say the phrase a third way, plainly, in the field's own terms ("ONE UNIT OUT OF
  LINE" under a phrase about a grid). Never a twist or a slogan (words-sets-checks.md, "Words").
- **The label:** the subject's own things and quantities, as its world writes them (a tray and a paper weight, a
  clock time): never invented specifications.
- **The folio,** NN / 10: the phrase's place in a run of ten phrases from the same field that it belongs to. List all
  ten in notes.md, ordered so the phrase falls on the place its layout takes: A 04, B 05, C 07, a second piece of one
  layout 09. Never 01, 02, 03, 06, 08 or 10, which the originals hold: a critic reads a repeated number as a copy (it
  was held against ours in three rounds; check.py prints a repeat). A brief that is its own series of N takes NN / N,
  with `<print-canvas data-series="N">`.
- **The diagram:** what it draws (step 5).

A piece for someone's event or product keeps its facts (words-sets-checks.md): the phrase is the subject's own term,
and a line the viewer must act on (a date, a place) goes in the label cell at the small tier's top, cap 2.5 to 2.6% W
(untested: no round carried one).

### 2. Layout, ground and ink

Each piece in a set takes a different layout; the phrase and the photograph place the blocks inside it. Never
rebuild an original's arrangement block for block.

- **A, head and foot** (6 of 10): one giant word across the head and one across the foot, both full width, or the
  head word in a top corner and the foot word in the opposite foot corner; the pictures in the band between. The
  Japanese and the label cell go where the photograph leaves room, and differ piece to piece: down one side, low on
  one side, along the top above the pictures, in a band across the middle. A corner title with the ink block in the
  other top corner and the label cell in the free foot corner is one original's own sheet: a copy laid on it block
  for block was caught.
- **B, side and foot** (2 of 10): one word turned up the right-hand column, 18 to 23% W wide, reading bottom to top
  and filling half to two thirds of it, the other word across the foot. The rest of the column holds the Japanese or
  an ink block; the label cell sits at the top opposite the column or above the foot word; the main picture fills the
  rest from the top trim. The originals turn their word up the left, so that side is theirs.
- **C, one stacked block** (2 of 10): the whole phrase stacked flush in one corner, its lines at one cap of 19 to 25%
  W and 1.4 to 5% of the cap apart, so its words run within a letter of each other; the Japanese in the diagonal
  corner, the label cell beside the stack or under the Japanese; the pictures take the rest. Stack top left or foot
  right: top right and foot left are the originals'.
- **D, a column of butted cells** (4 of 10), inside A, B or C: a column 19 to 41% W wide of same-width cells with no
  gaps: a second picture, a halftone square, an ink block, the Japanese, the label cell.

**The ground,** decided by the subject's light (night, interiors and engines take black):

| Ground | Set it | In the set |
| --- | --- | --- |
| Cream stock | `ground="#F8EFE2"` (`--cream`, prints as #EAE2D6) | 4 of 10 |
| Black | `ground="#0C0B0A"` (`--black-stock`, prints as #141312); letters and blocks on it take `--black` | 4 of 10 |
| One ink as the ground, or a field behind the picture | the ink's value in `ground`, and `--spot` the same ink | 2 of 10 |

**The ink,** one a sheet (8 of 10), chosen by the one object that is coloured in life (a vehicle, a signal, a tool, a
light) or the phrase's temperature, set as `<print-canvas style="--spot: var(--orange)">`:

| Ink | CSS | Prints as | In the set |
| --- | --- | --- | --- |
| Orange | `--orange` | #F3520B, oklch(0.65 0.21 39) | 4 |
| Cobalt | `--cobalt` | #1030D8, oklch(0.43 0.27 266) | 3 |
| Red | `--red` | #D42318 | 2 |
| Yellow | `--yellow` | #F6C20D | 1 |
| Pink | `--pink` | #EE5FA2 | 1 |
| Lime | `--lime` | #C3F30C | 1 |

- **Its share:** 7.5 to 19% of the sheet on a cream or black ground (check.py's ink_share, which counts a block under
  black type, or a halftone's dots, at about half its area); an ink ground or a field behind the picture 21 to 39%.
  The set's extremes are 2.5 and 39%.
- **Where it goes:** blocks, bars, marks, the diagram, and on 4 of 10 the one hard-edged thing inside a photograph
  (a train, a container, a baton, a lit window), which otherwise stays grey.
- **Never two inks, a tint, a smear, a glow or a haze.** Why: one loud colour beside grey photographs is the palette,
  and each of those gave a copy away. Never #000 or #fff: pure black under 2.5% of the sheet, pure white under 4.5%.

### 3. The pictures

Make and prepare them with [type-collage-pictures.md](type-collage-pictures.md): one main photograph, 40 to 52% of
the sheet, and one or two smaller ones of another thing from the subject's world, or one named part as a coarse
halftone cell. Never the main scene again, closer. Why: second crops of the main scene were "muddy filler" that
"repeat the main photo".

- **Black-and-white, neutral grey, cut hard** (10 of 10): rectangles and silhouettes that butt one another and the
  type blocks along straight edges. Two or more pictures (9 of 10). Something runs off the trim on every sheet, and
  plain stock with nothing on it is 0 to 3% of the sheet (9 of 10).
- **Pushed to a hard print's contrast:** darkest 1% at L 0 to 0.15, darkest 5% 0.10 to 0.21, lightest 5% 0.67 to
  0.98; 13 to 45% of a photograph's greys in the middle (L 0.35 to 0.65, median 16), where a plain stretch keeps 40
  to 50%. `photo.py` does it. Why: soft greys read as a generated picture ("smooth grey plus noise").
- **The move's one thing stays whole in its block,** never cut by a block's edge or the trim, as on the originals; a
  thing that runs on past the frame, a train, keeps its head.
  Why: a lone bus cut half off by the top trim was called "accidental" and "no focal point" by every critic judging
  craft, and came last of eleven (this line is the climb after the tested round; in the round after it, no critic
  named a cut thing).
- **The move the picture makes,** chosen by what the phrase says happens, each on 3 to 6 of 10: a cut-out crossing a
  cell edge or in front of a giant word (5); a stepped crop whose edge turns at right angles round a block (6); a
  coarse halftone cell of one part you can name (5); the ink recolouring one hard-edged object (4); a white hairline
  along a straight cut where two different pictures meet, as long as that cut and no longer (4: `.tc-stroke` or
  `.tc-stroke-t/-r/-b/-l` on the block, never round a silhouette, never on past the pictures); a word turned up the
  side (2).
- **A photograph stays in register:** blocks and cells cut into it, but no part of it moves. Prepare it once at the
  size of all its blocks together and cut them from it. Why: a leaper split into a high and a low half on a hairline
  showed "two photo halves meet at a visible seam", where "the designer would run one continuous photo cut by panels".
- **Never a shadow, tear, tape, tilt, rounded corner, paper edge, or a light rim round a cut-out,** which sits
  straight on its ground (3 of the 4 sheets with one). Only type turns, by 90 degrees. Why: the straight cut is the
  collage; a torn or shadowed edge is another look.
- **Never giant type laid on a photograph.** It sits on its own block or bare ground (6 of 10), or meets a picture
  only where a cut-out passes in front of it.
- **The word painted on the subject's own surface** (1 of 10) stays out: no round tested it.

### 4. The blocks and the giant words

Set the blocks first, in px, edge to edge, at least two off the trims: each a `.tc-block` with left, top, width and
height, filled `.tc-cream`, `.tc-black` or `.tc-spot`, or holding a picture (`<img class="tc-pic">`). Then the
words.

```html
<div class="tc-block tc-black" style="left:296px;top:1073px;width:784px;height:367px"></div>
<span class="tc-word" style="color:var(--black)" data-x="8" data-y="9" data-w="600" data-h="300">HEAD</span>
<span class="tc-word" style="color:var(--spot)" data-turn="up" data-x="826" data-y="230" data-w="245" data-h="840">SIDE</span>
```

- **One heavy compressed grotesk, black or cream** (8 of 10; the ink on 2), every word set wall to wall in its own
  rectangle: `type-collage.js` fits the word's ink to the box, choosing the width of TC Display (25 to 100) whose
  capitals come nearest the box's height, then stretching taller by at most `data-stretch` (1.06 by default; up to
  1.5 where the box needs it, as 2 of 10 are). `data-face` fixes the width; `data-turn="up"` turns the word to read up
  its box. Size each box from its word: the narrowest cut sets four capitals about 2.2 caps wide, and a narrower box
  leaves height empty.
- **Letters nearly touching, never touching** (gaps 0.4 to 5.5% of the cap, 10 of 10); stacked lines 1.4 to 5% of the
  cap apart. `type-collage.js`'s default track is 0; check.py prints a word whose letters touch, as two did at
  -0.01 em. Why: loose or default spacing reads as a template, and letters that touch read as a slip.
- **The largest word's cap 19 to 45% W** (median 27; aim 25 to 32). Each giant word stops within 1.5% W of a trim or
  is cut by it (9 of 10), and the phrase is split between two places, head and foot or side and foot (8 of 10).
  Why: the title is the sheet's structure; type floating in air, or a whole title stacked at the top, is the first
  tell.
- **Every edge lines up or stands clear:** each edge of the gloss, the small type and the cells either lines up with
  another block's or word's edge or stands 16 px or more from it. The kit flags 2 to 16 px as a near miss.

### 5. The Japanese and the label cell

Three tiers of size and nothing between (10 of 10): the giant words; the Japanese gloss, 8.5 to 29% W tall (aim 12 to
22); then small capitals and figures at cap 1.3 to 2.6% W, the folio up to 3.7% W. Largest to smallest 9.5 : 1 to
35 : 1 (median 13.5), 4 to 6 sizes. Why: a middle size (a subhead, a paragraph, a caption at 3 to 8% W) reads as a
template, and a thin gloss gave a copy away.

```html
<span class="tc-jp" style="color:var(--black)" data-x="766" data-y="22" data-w="290" data-h="136">整列</span>
<span class="tc-jp" data-v="1" data-x="960" data-y="40" data-w="110" data-h="236">見出</span>
```

- **The gloss** is Noto Sans JP Black (`.tc-jp`), stroked 0.03 em heavier to the set's weight, counters nearly shut,
  in kanji (9 of 10). It fills its box's height and is squeezed, never widened, to its width, down to 0.7
  (`data-squeeze`; the set's narrowest is 0.68, and 4 of 10 squeeze to 0.68 to 0.81). `data-v="1"` stacks it
  vertically, every character squeezed to one width. On a spot-ink block, a cream cell or open ground; never a
  lighter face, never kana-heavy, never small.
- **The label cell** holds every small line (10 of 10): a cell, tab or block edged by 1.5 to 3 px rules
  (`.tc-rule-t`, `-b`, `-l`, `-r`, 2.5 px) or by the block itself. In it: the folio between rules (`.tc-mono
  .tc-num`, the mono's 800 with slashed zeros; never an inline `font-variant-numeric`, which undoes them), the
  tagline, the label and the diagram, all in JetBrains Mono 600 capitals (`.tc-mono`, font-size = cap / 0.73,
  tracked 0 to 0.25 em). The mono is the only small face (7 of 10): never a grotesk label. Why: a grotesk "320" gave
  one copy away, and a grotesk "BY EYE" was "a geometric sans that matches nothing else" to three critics.
- **The cell is a block of the sheet:** against a trim, or in the corner where two blocks meet with two of its sides
  on their edges, as on all ten; never adrift in the middle of a block or a ground. Why: a cell "floating mid-sheet
  on no grid line" was named by two critics.
- **The diagram** draws the move again, in line work 2 to 3 px in the ink or the black (an inline svg, which
  `type-collage.js` wears with the small tier): a ramp of bars, a tick scale, a branching line, arrows, a grid of
  cells with one out of line, numbered lanes. It draws the move in the photograph's world, or as a scale, never a
  page (lines of text as bars, a box with an X, a page icon): the set's ten draw none. Its drawing spans about 16 to
  34% W (median about 22), in a few big parts that read at phone size. Why: icons at 4 and 14% W were "unreadable" at
  phone size; two page icons were "empty box icons", "clip-art filler", and an X box "a cliché", to every critic
  judging craft (the page line is the climb after the tested round; in the round after it, no diagram drew a page).

### 6. The stock

One printed stock through every surface, the letters included (10 of 10), like a scanned sheet. `stock.py` makes it:
three overlays, last on the sheet, over everything, already in the template.

```bash
python3 -I <style>/stock.py <dir>/pic --seed <a new number> [--w <canvas width> --h <canvas height>]
```

- **Use `stock.py` as it stands,** a new seed a piece; never a speck, dust or noise layer of your own. What it
  prints, as check.py measures it: flat cream noise 4.7 to 6.7, black 3.9 to 5.1, inks 4.2 to 9.0, each giant letter
  the grain of its own colour, the photographs grainier still (their own grain, from `photo.py`). Every flat is
  mottled, the inks too, and the mottle is fine and falls off with size: a cloud never forms (check.py's
  mottle_scale). The marks are where the ink broke up: specks and short marks, never hairs, crowding some places and
  leaving others clean, many and mostly faint (check.py's speck_deep_*). Why: a "blotchy, cloudy fill, like a
  render-clouds filter" gave every one of ours away in one round, and sparse deep specks read as "an even digital
  noise with black specks sprinkled across" in the next.
- **The black is a deep ink:** black letters and blocks print luma 8 to 16 (`--black`); only a black sheet's ground
  is lighter (`--black-stock`, 15 to 19). Why: "flat, unmottled black" gave the first copy away.
- **Edges crisp but worn:** `type-collage.js` wears every giant word, gloss character and empty block (an edge
  wobbles 0.07 to 0.15 px), and gives the small tier, the rules and the diagram a finer wear and a hair of ink spread.
  Keep its values, and never set small type or rules outside its classes. Why: "pixel-sharp monospace and rules"
  were caught on all three of ours, then "crisp mono with no ink spread" on the next three, until the wear was
  measured on the originals' label cells.
- **The fade** (4 of 10, inside a small block only): the ink pales toward a light tint or cream across one block of 8%
  of the sheet or less, or darkens into black at one end of a small block, on an even ramp the stock's grain breaks,
  laid under the overlays (`<print-gradient>` with its stops spread over the run and grain 0). An ink ground or a
  field behind a picture prints flat, varied only by the mottle. Never a speckled or sprayed dissolve, a whole
  column, or a fade across a ground or behind a cut-out. Why: a column dissolving into black in hard specks was "a
  spray-noise gradient" to every critic told to find copies; a field paling behind a cut-out was "an airbrushed
  gradient field rather than a flat printed slab" to two of three.

### 7. Render, check, look

```bash
node <kit>/print.mjs render <dir> > <dir>/work/render.txt 2>&1
python3 -I <style>/check.py <dir>/out/piece.png
```

1. Fix every `PROBLEM` line in both, except the kit's three this look answers otherwise:
   - "covers N% of the sheet" for a cut-out, a small cell or a grain overlay (it prints for `stock-dark.png` on every
     piece, `data-bleed` or not: leave it);
   - "text runs off its canvas" for a giant word cut by a trim or turned up a side (for a Japanese gloss flush with a
     trim, `data-track="0"` clears it; a vertical one, which takes no track, moves 4 px in from the trim);
   - "two pieces of type overlap" for a turned word beside a cell (the kit reads the font's box; check.py reads the
     ink).
2. check.py measures the piece as a critic sees it, against the originals' ranges: the grade, the inks and their
   share, flat ground, the grain on each surface and inside the letters, the black, the sizes and tiers, the folio
   and the small faces, a rim round a cut-out, touching letters, the marks and the mottle.
3. Walk words-sets-checks.md, "Render and check". In its three-second test on `out/piece-phone.png`, the answers
   are: the phrase, what the photograph does, the ink; the small tier reads only up close. Then look at the
   photograph's move at phone size: the one thing named and whole, and every cell's picture a part you can name.

## A set

Write words-sets-checks.md's table first; its second column here is three things: the layout (A, B or C), the ground
and the picture's move. No two sheets share a layout or a move, a dark sheet and a pale one at least, and each takes
its own folio place (A 04, B 05, C 07, a second of one layout 09) in one run of ten. What holds the set together is
the stock, the giant face, the kanji, the mono label cell and the one-ink palette: keep those identical, and vary
what each cell holds and where it sits. Why: in the round after the tested one, the label cell, built the same way on
every piece, was "the same label kit" to one critic, who called all three of ours templated.

## Never

- **Never clean or unworn letters, one even noise, dust or hairs spread evenly, sparse deep specks over everything,
  a flat ink, a flat or grey black, a cloudy mottle, or vector-sharp small type or rules.**
- **Never a white rim round a cut-out, no folio, a dotted zero, a small word in a grotesk, a label cell adrift, a
  small icon or a page for the diagram.**
- **Never letters that touch, and never a picture of type, a type case, a press or a printer's tool.**
- **Never an even margin, standard gutters, loose or default letter spacing, or the title stacked or centred at the
  top.**
- **Never a middle size, or the Japanese thin, kana-heavy or small.**
- **Never several accents, a clean flat fill, a gradient left clean of the grain or sprayed in specks, a fade across
  a ground, a colour cast, or colour as a smear.**
- **Never soft even light, haze, mid-grey shadows or a smooth full grey range in a photograph; never a whole object
  centred with air round it, or the move's one thing cut by an edge.**
- **Never anything tilted, torn, taped or shadowed.**
- **Never a brand, venue, website, barcode, year to come or credit line in the label cell, a count in the folio's
  place, or a lone grotesk figure.**
- **Never a reference poster's phrase, picture or arrangement, its maker's name, handle or series title,** and never
  polka dots, naive drawing, cross-stitch, airbrush or Y2K chrome.
- Next to editorial brutalism: never white paper, clean flat type with no Japanese, labels or ink. Next to neo-Swiss:
  never one photograph with air round one headline.

## Deliver

What words-sets-checks.md lists, with the phrase and its move in one line ("PULL / QUOTE: two fingers pull one slat
of an office blind out of line, layout B on black, orange"), the folio's run of ten from notes.md, check.py's last
lines, and every picture's record from `pic/sources.json`, a generated one named as generated.
