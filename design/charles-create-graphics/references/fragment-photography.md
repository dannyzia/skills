# Fragmented photography

The fragmented photography look: one calm, sunlit photograph of one thing alone under a plain sky, its subject
quietly coming apart into small upright rectangles that thin out into its own sky, like a memory being put back
together, with a small catalogue label beside it. Read it whole before making one.

**Contents:** Goal · 1. The subject and the words · 2. The picture · 3. The cut · 4. The type · 5. Render, check,
look · A set · Never · Deliver

## Goal

A sheet that reads from across a room as one plain daylight photograph whose subject is breaking up, and up close
as a decision, not damage: the subject still reads whole, its pieces shifted, enlarged or swapped at nearly every
seam, a cloud of pieces, glass panes and slivers thinning sideways into an untouched sky, and a quiet museum label
at the left (a two-word didone title, small tracked geometric capitals). Nothing is tinted, framed, shadowed or
grained beyond a generated file's own fine noise. It is judged on a phone beside the posters it was studied from.

This page is the guide one blind round tested best, the second of four. No round passed: in it, a critic told that
some sheets were copies caught all three of ours in every judging, and a critic judging craft placed ours behind the
originals (mean place 6.89 against 2.92 of nine); its tower on legs placed fourth in every judging, its low stone
bridge with the black title last. Critics picked out the copies in these ways, which the steps answer:

- **A seam round every piece over a subject left whole.** "Opaque white seams laid over an intact tree like window
  mullions", with no piece out of register (step 3: most pieces move, and only half their sides open a gap).
- **Opaque panes.** Flat grey-blue panes read as "colour chips", "failed loads", where the originals' panes are
  glassy, with the sky shifted behind them (step 3).
- **A clean photograph.** "Crisp", "stock-like", "a digital gradient sky" (step 2: fit's softness and noise).
- **A pasted copy.** A second lantern beside the lighthouse's own was "an obvious pasted duplicate" (step 3).
- **Shared words.** Three sheets grouped by the same stock vocabulary (step 1).

Still caught in the tested round, which no step answers yet: panes of empty sky alone in the open sky ("UI blocks",
"flat swatches"), and one rimmed on all four sides ("a hand-drawn white outline rectangle"); fringe pieces that only
ever carry the subject, where the originals fling grass and other parts of the scene; a crisp, clinical,
stock-photo finish; foot lines on busy grass unreadable at phone size (every critic judging craft); a corner column
of short words, one a line. In the two rounds after it, on later climbs, critics kept naming a subject that "stays
intact" under straight pale gutters "like mortar lines", seams that wobble like painted strokes, and small type lost
on grass. A black title on a pale sky placed last of ours in every round.

`<kit>` is the skill's `kit/` folder (`<kit>/README.md` lists every command and component). This look's own parts are
in the skill's `style/fragment-photography/` folder (`<style>` below): `fragment-photography.css` (the inks, the two
voices, the short rule and the title's softness), `fonts/` (Noto Serif Display and Outfit, OFL), `template/poster.html`
(the picture layer and the type blocks, unplaced), `frag.py` (fits the model's photograph to the sheet and cuts its
subject into fragments) and `check.py` (measures the render as the set was measured). Each explains itself in its
first lines. The picture has its own page, [fragment-photography-pictures.md](fragment-photography-pictures.md). What
every poster in the newer looks shares is in [words-sets-checks.md](words-sets-checks.md); this page points at it
where it applies, and where both give a number for the same thing, this page's wins.

Every size below is a share of the sheet's width (W) or height (H), and px are CSS px on the template's canvas: on
another sheet, scale them by the ratio of the widths, and give the canvas's size to every `frag.py` command as
`--sheet WxH`. Counts are of the four originals the look was studied from.

## Steps

### 1. The subject and the words

```bash
node <kit>/print.mjs new <dir> --format poster
cp <style>/fragment-photography.css <dir>/
cp -R <style>/fonts <dir>/fonts
cp <style>/template/poster.html <dir>/piece.html
```

Answer "Whose facts" in words-sets-checks.md first. Then write in `<dir>/notes.md`:

- **The subject:** one solid mass standing alone in open country or open sky (a building, a tree with a dense crown,
  a tower, a monument, a figure), with at most one small companion beside it, made of two or three materials of
  clearly different colour and value (a dark crown and a white wall, red boards and white trim, blue glass and warm
  concrete) (4 of 4). Why: a subject all of one stone gave pieces a critic called "all stone", and a thin, open one
  (lattice sails, a wire fence, bare branches) loses its drawing to the cut.
- **The idea:** the pieces are the idea, a memory of the thing put back. Its mass decides how it cuts: tall for a
  tower or a standing figure, broad for a crown or a house (step 3).
- **The title:** two plain words that name the subject or what it is to someone (a noun and a noun, an adjective and
  a noun), one word a line.
- **The subtitle:** a short phrase about its kind, its place in the world or its light, broken after every word or
  two into three lines ("NATURE / IN / FRAGMENTS" is the shape; "SAME SKY / DIFFERENT / STORIES." another). Never a
  sentence: one read as a sentence gave a copy away.
- **The lists:** the picture's own things, one a line (a roof, the boards, the trim, the grass).
- **The catalogue lines:** labels, never a sentence or a caption: a two-word label for the kind of study (an
  adjective and a noun, as a catalogue files it) and a keyword line of two or three abstract nouns joined by slashes
  (4 of 4), all in your own words, naming this picture's own light, material and use.
- **No date, place name, person, brand or number** on a piece that is nobody's: the set carries none but its series
  number, and an invented one (a museum, a series place, a year) gives a copy away.
- **Never the stock words** that grouped three of ours: RECORD, SURVEY, SERIES, LANDMARK, REGATHERED, STILLNESS,
  RETURN (check.py prints them). **Never the originals' template:** ART STUDY, a series number such as NO.001,
  PHOTOGRAPHIC FRAGMENTS, VISUAL RECONSTRUCTION, RECONSTRUCT A FAMILIAR ..., FORM / SPACE / MEMORY, "... IN
  FRAGMENTS", or MEMORY as a stock word. They are the source's, not the look's.

A piece for someone's event or place keeps its facts (words-sets-checks.md): the title names the thing, and a line
the viewer must act on (a date, a place) takes the foot's keyword line, at the subtitle's size or larger (untested:
no round carried one).

### 2. The picture

Make it with [fragment-photography-pictures.md](fragment-photography-pictures.md): the model makes only the plain
photograph, and `frag.py fit` puts it on the sheet and pulls its colour into the set's, printing each number below
against the set's. Take another picture, rather than fixing one, when the subject is thin and open, all one material,
cut by the frame, or shares the sky with clouds or a second thing.

**One plain daylight photograph, graded, never treated** (4 of 4). In its own muted colour: mean chroma 0.045 to
0.085, the darkest 1% at L 0.11 to 0.25, median L 0.57 to 0.71, the lights stopping at L 0.81 to 0.84 and near
neutral (chroma 0.015 to 0.034). Graded with real shade: the darkest 5% at L 0.21 to 0.40, the lightest 5% less the
darkest 0.43 to 0.61. Why: early tries read "neutral" and "flat, even and ungraded", and a lone oak's lights at L
0.88 "crisp, stock-like".

- **The sky** leans cyan: hue 228 to 245 at its top (only a pale pastel sky, L 0.75 up, to 260), darker at the top
  (L 0.49 to 0.78) than at the horizon (0.79 to 0.83), and under white type still blue at the horizon (0.44 to 0.72 of
  the top's chroma). Why: a hue-255 sky fading to grey read "a cool slate sky washes to grey".
- **The ground,** when there is one, is green to olive (hue 98 to 122), never straw. Why: straw grass read as
  documentary and swallowed the white foot lines.
- **A generated file's own surface:** its fine noise in the sky (0.36 to 0.48 grey levels on the template's canvas;
  a take has 0.24) and its softness (fine detail 0.53 to 0.74 of the mid), and the subject keeps its colour to its
  foot (chroma p95 0.08 to 0.21). Why: noiseless skies read "a clean digital gradient", and a crisp take as a real
  photograph.
- **One warm accent from the subject** (a roof, a door, sunlit stone or wood), 1.0 to 4.1% of the sheet, repeated in
  a few pieces (4 of 4).
- **No glow, vignette, flare, tint or print-grain.**

**What changes per piece:** the ground, a low horizon at 0.75 to 0.87 H under the subject (2 of 4) or none, the
subject floating in sky (1); the light, hard low sun from the left or front-left (3 of 4) or soft daylight (1); and
the sky behind the title and subtitle, which decides the ink (step 4).

### 3. The cut

Render once with `--layers` (the picture layer may still be the fitted photograph), print the type's boxes, then cut:

```bash
node <kit>/print.mjs render <dir> --layers
python3 -I <style>/frag.py keep <dir>
python3 -I <style>/frag.py cut <dir>/pic/photo.png --out <dir>/pic/fragments.png --keep "<boxes>" \
  --seed <new> --tall <0.4 to 0.8> --reach <left,right,up,down> [--floor <the horizon, a hair above the grass>]
```

`--tall` is 0.7 to 0.8 for a tower or a standing figure, 0.4 to 0.5 for a crown or a house; leave every other
setting at its default, which sits in the set's numbers. Keep `pic/fragments.json` beside the layer: check.py reads
it. `cut` prints a PROBLEM for any count outside the set's; a new seed gives a new cut, and a cut changes with any
refit of the photograph, so screen seeds after the last fit.

**Only the subject is cut, and it still reads whole** (4 of 4):

- 25 to 35 upright rectangles over it, of mixed sizes (the largest 0.06 to 0.16 W long), never in columns or rows
  (no line of their sides past 0.38 W), their seams crossing its features, never along its own lines (eaves, sills,
  floors, a window's edge: at most 15% of them). None is turned, tilted or shadowed.
- **Most (85%) visibly move:** their own crop shifted 6 to 16 px or enlarged 1.15 to 1.5 times, or swapped for a crop
  from near it that holds an edge of the subject and some sky, so the outline jogs and the inside re-crops at nearly
  every seam (the set's jumps 3 to 24 px); the rest stay in register.
- **About half the pieces' sides open a narrow gap** (1.5 to 6 px), the sky with its own noise a shade paler; the rest
  butt on their neighbour, a plain step where the crops part (2 of 4).
- No edge runs straight past 0.13 W (95 to 140 px), and every edge wanders a hair (0.10 to 0.35 px off a line).
- **No copy of the subject's landmark** (its lantern, spire, door or trunk) whole beside itself or in the fringe:
  frag.py keeps swaps and fringe crops off the subject's top and foot; cut again if one still shows.

Why: pieces in register in columns read as "the same grid with nothing moved"; seams along a signal box's eave and
sills as cuts that "trace the building's own window rows"; a gap on every side round small slides as "opaque white
seams laid over an intact tree like window mullions" (all three critics, all three of ours).

**It breaks up at its outline and thins into the sky** (4 of 4):

- 24 to 35 pieces lie wholly past the outline, mostly to the left and right (5 to 14% W out), one flank fuller,
  gathered round a height or two, little above (0 to 6% W) and almost none below, fewer with distance.
- They are pieces of the subject, from specks (0.3 to 0.9% W) to blocks (8.7 to 13.8% W), a median 1.6 to 2.7% W
  wide, often taller than wide.
- A few panes of sky from higher up, 13 to 25 grey levels darker than the sky beside them, with its noise; a pane
  over the subject is glass, the subject showing through. None over 0.07 W long, and any over 0.04 W edged by a light
  hairline on two or three sides. Why: opaque panes read as "flat matte filler squares", "failed loads", and a bare
  0.098 W pane as "a large blank sky-blue box".
- Upright slivers 1 to 8 px wide and 1 to 16% W long, each a slice of the subject: half paled to a light line that
  still carries it (its grey varying 1.5 to 4.6 levels along it, never a flat white bar), half dark with a light lip.
- On 2 to 47% of the isolated pieces' sides a 1 px line a shade lighter than the sky catches light.
- The sky beyond the cloud and the ground stay whole. Why: the thinning cloud is the motion; a hard edge reads as a
  mosaic, an even scatter as confetti.

**The cloud sits at or a little right of centre, and the type sits apart:** the cloud's centre (the middle of the
pieces' box, which `--reach` moves) at x 0.49 to 0.55, and every piece 2.2 to 3.5% W short of any letter. Nothing in
the picture crosses, cuts or hides type: the left third is the label's. Plain sky and ground with nothing on them
(check.py's flat) fill 21 to 62% of the sheet.

Never ask the image model for the fragments: it draws an even confetti of small squares and a regular grid of seams
over a subject it leaves whole, the two things the set never does.

### 4. The type

Set the canvas's ink class, then place each block by the layout's ranges in cqw. Break the small type's lines with
`<br>`, as the template does (with span lines the kit reads the subtitle as inside the title's descender box).

**The ink,** one flat ink for all the type (4 of 4), chosen by the sky behind the title and subtitle (check.py
measures it):

| Ink | Canvas class | When | Inks |
| --- | --- | --- | --- |
| White | `on-deep` | the sky behind the type at L 0.40 to 0.71, or a busy ground (3 of 4) | title #F7FBFA, oklch(0.99 0.004 180); subtitle #EDF3F3; lists #EDF3F3 at 86% |
| Black | `on-pale` | a pale hazy sky at L 0.70 to 0.73 (1 of 4) | title #05090C, oklch(0.12 0.01 240); subtitle slate #1B3C49; lists #466D7F |

`frag.py fit --deepen` 0.04 to 0.14 deepens the sky for white type (layout B's type sits lower, where a generated
sky is paler), and -0.03 to -0.06 pales it for the black title. Size and lightness are the only ranking: lists
dimmer than the subtitle, never a hue. Small type on the ground needs it at L 0.55 or darker under white (the set's
fields at 0.49 and 0.51), lighter under black (0.62): a greener, deeper field (`fit --depth`) or the lines moved.
Why: white foot lines on straw grass at L 0.60 "disappear into that grass".

**The title: two words in high-contrast didone capitals,** one word a line, cap 5.3 to 7.9% W (`--cap`), lines 1.11
to 1.28 caps apart (`--pitch`), letters nearly touching, flush left 3.9 to 5.0% W in, inside the left third (to 0.36
W). Noto Serif Display, weight 430 at font-stretch 82% (`.title`, 3 of 4), or weight 300 at 62.5% (`.title.cond`, the
condensed light voice, 1 of 4), which a word of seven letters or more takes, or a smaller `--cap`. Why: the one loud
voice is classical and quiet, a museum's, not a poster's.

**Small type: wide geometric capitals, tracked open, in two sizes** (Outfit: the subtitle at 500, lists and
catalogue lines at 400, 0.25 em):

- The subtitle's three lines, its longest 32 to 44% of the title's widest, cap 0.74 to 1.02% W; a short rule under it
  (`.rule`, 1.4 to 3.2% W long, 0.19 to 0.28% W thick).
- Lists and catalogue lines at cap 0.56 to 0.83% W.
- Letter gaps 0.38 to 0.64 of the cap; one or two words a line (only a keyword line of nouns joined by slashes runs
  longer); lines 1.6 to 2.4 caps apart; all flush left. The title's cap is 7.1 to 11.9 times the smallest.

This look's small type sits under words-sets-checks.md's floors, as the set's does: its numbers win here, and the
kit's "smallest type ... under 1.2% of the width" PROBLEM is this look's own size.

**Softened like a drawn letter:** the title's edges rise 1.5 to 2.05 px, the small type's 0.8 to 1.5 (the set's
letters were drawn by a model and passed through a JPEG). The CSS softens both; keep its blur. Why: pixel-sharp type
over this soft photograph is a copy's first tell.

**The layout,** one of two:

- **A, title top left** (2 of 4): the title's cap top 3.4 to 3.8% W down; the subtitle's top 1.8 to 2.3% W below the
  title's baseline, the rule 1.3 to 1.6% W below that, then a list of the picture's own nouns, four lines, its top
  1.4 to 1.8% W under the rule, ending by about 0.47 H. A flush-left column of catalogue lines near the top right (its
  left edge at 0.86 to 0.88 W, its top 3.4 to 5% W down): the two-word label a word a line, a short rule, then a
  phrase of four to six words a word a line, each line short enough for the column. Two foot lines at the bottom
  left on the ground, 3.6 to 4.3% W up: the slashed keyword line, then a second two-word label.
- **B, title above the middle** (2 of 4): the title's top 16.5 to 17.4% W down; the subtitle 1.8 to 2.0% W under its
  baseline and the rule 1.3 to 1.6% W under that, as in A; at the foot, two or three catalogue lines at the left, the
  last 4.9 to 8% W up, and a keyword stack (three nouns, one a line) at the lower right, its left edge about 0.81 W and
  its last line about 9.5% W up, or ending the left column. The subject a little right of centre.
- **Margins:** every block 3.3 to 5.0% W from the edges it meets (B's foot lines 4.9 to 8% W up), each side its own
  value (one original: 3.9 left, 3.8 top, 4.7 right, 3.6 bottom). check.py prints a PROBLEM when three sides share one.

### 5. Render, check, look

```bash
node <kit>/print.mjs render <dir> --layers > <dir>/work/render.txt 2>&1
python3 -I <style>/check.py <dir>
```

1. Fix every `PROBLEM` line in both (move type, cut again with another seed, refit the picture), except the kit's
   "smallest type ... under 1.2% of the width", which is this look's size. check.py stores the piece as a blind set
   does (shrunk and saved once as a JPEG), then measures the grade, the sky, the ground, flat, grain, the title and the
   small type, the inks against the sky, the cut's record (the pieces, their moves, the panes, the slivers, the
   longest straight edge) and the stock words.
2. Walk words-sets-checks.md, "Render and check". In its three-second test on `out/piece-phone.png`, the answers
   are: one thing in daylight breaking into rectangles, the title, and that it still reads whole. Then read every foot
   line at phone size: a line lost on the grass is a line moved or a ground deepened.
3. At full size, look at the subject once for a copy of its landmark in the fringe and for a part the cut erased (a
   leg, a roof's apex): no number catches either.

## A set

Write words-sets-checks.md's table first; its second column here is the layout, the ink and the ground (a horizon or
none). No two pieces take the same layout with the same ink; vary the subject's mass (tall or broad) and the light.
What holds the set together is the label's two voices, the inks, the sky's cyan and the way the subject breaks: keep
those identical, and let every word be the piece's own. Never two pieces with the same catalogue label or keyword
line: shared words grouped three of ours.

## Never

- **Never an even grid of seams, a confetti of equal squares, or a pale gap round every piece over a subject that
  stays whole:** frag.py cuts at random places, from 0.16 W down to specks, and moves most pieces.
- **Never pieces turned, tilted, shadowed, given depth or a white border, or pushed far out of place;** drift only at
  the outline.
- **Never a cut sky or ground, a vignette, glow, flare, print-grain or heavy grade:** only the subject changes.
- **Never panes lighter than the sky, or big and bare; a flat white sliver; pieces past the outline all one size;
  pieces in columns, most in register, or seams along the subject's own lines.**
- **Never a crisp, pale or neutral photograph, a slate sky or a straw ground.**
- **Never a bold, sans or centred title, loose title leading, coloured type, small type set large, lowercase or at
  normal spacing; type over the pieces, margins under 3.3% W, or one value for every margin.**
- **Never a sentence for a subtitle or a caption for a catalogue line, and never the originals' template words, an
  invented series number, place or year.**
- **Never ask the image model for fragments, panes, glass, tiles or a mosaic, or give it a picture to fragment.**
- Next to magazine cover: never a studio portrait, frames, tabs, a hue on the marks or a title crossing the picture.
  Next to torn paper poster: never torn paper, a tear's grey core or a shadow.
- Never polka dots, naive drawing, cross-stitch, airbrush or Y2K chrome.

## Deliver

What words-sets-checks.md lists, with the subject and the cut in one line ("WATER / TOWER: an old water tower on its
legs floating in a clear sky, breaking up sideways, layout B in white"), check.py's last lines, and the picture's
record from `pic/sources.json`, a generated one named as generated.
