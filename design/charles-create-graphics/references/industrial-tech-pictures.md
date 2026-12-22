# Industrial sci-fi: the picture

The image model makes this look's picture.

A technical line drawing of one of the subject's parts, or a clean render of the machine or its place; on 4 of the
11 originals there is none, and the code and the patterns are the picture. Read this at step 2 of
[industrial-tech.md](industrial-tech.md). The model makes the plain picture from the requests below; `<style>` is
the skill's `style/industrial-tech/` folder, whose `render.py` and `lines.py` make every treatment (python3 with
Pillow and NumPy; their first lines explain every option).

This page is as one blind round tested it, every picture generated from words alone. No round passed; in that round
a tunnel boring machine's cutterhead drawn from the line-drawing request stood on the sheet the critics judging craft
placed highest of ours (third once, ahead of four originals), and a blast furnace's hall from the render request on
the sheet they placed last.

**Contents:** Where it comes from · Who makes what · A render · A line drawing · The fallback

## Where it comes from

The person's own picture of the subject comes first (generated-pictures.md, "When"): their render or CAD screenshot
goes through `render.py`, their line drawing through `lines.py`, exactly as a generated take does, and is recorded as
theirs. Otherwise the image model makes it from the request below, with reference images only as
generated-pictures.md's "How it is asked for" says, and the fallback at the end of this page is the last resort.

## Who makes what

- **The model, from words: the plain picture.** The object, its materials, the camera, the light, the backdrop.
  Nothing else: never type, numbers, callouts, a border or a title block.
- **`render.py`, in code:** brings a render's painted orange to the set's hue and lightness (models paint a redder,
  darker safety orange: hue 47 and L 0.58 in the first test, against the set's 52.6 to 60.4), lifts a dull orange to
  the set's chroma, and holds every other colour under chroma 0.025.
- **`lines.py`, in code:** redraws a drawing's every line at one weight, makes its orange part a flat fill (or an
  orange outline), and checks that its edges stay parallel and that it holds enough line.
- **The page, in code:** a drawing's callouts (`<it-ring>`, 1 to 3, on a part, filled with the ground; never numbered
  callouts with labels, an explainer's) and its dashed axis (`<it-axis>`, `angle` along the drawing).
- Nothing else is laid over the picture: no grain, blur, grade, glow or tint. The set's renders are clean and its
  drawings flat.

## A render

Two of the 11 originals are a full-bleed render, and one holds a render in a card. Measured on them: photoreal and
clean, lit like an overcast studio. Whites held to L 0.70 to 0.82 with specular points under 1% of the area; shadows
near black (L 0.07 to 0.12) under the body and in vents and gaps, a tenth of the frame under L 0.21, but pure black
under 1.5%; everything in focus. Materials: matte white panels, black anodised metal, brushed steel, clear glass or
plastic, hex screws and seams; orange only as many small painted parts or a warm glowing strip, never one big part
(one original's orange sits on 22 clips, clamps, arm ends and a stripe, the largest 27% of it, 1.7% of the frame; a
take with one orange cap holding 87% was named by a critic). No neon, no blue or coloured light, no rim light. Parts
the model draws crisply: chamfered plates, straight hard-edged struts, hex bolts in even rows; never railings,
ladders, cables, chains or a fine lattice, which it melts or fades ("support arms melt into soft, folded plates with
blobby bolt heads, the railings fade out").

Two set-ups, chosen by the subject and the place on the sheet:

- **The object,** only full bleed, the sheet's whole picture: a high three-quarter view looking down about 45
  degrees, a normal lens, close; the object enters from one side and two edges of the frame cut it, its base never
  whole; a seamless warm-grey backdrop (L 0.53 to 0.63, chroma 0.009 to 0.013) with a soft pool of light behind it; a
  soft key from the upper left.
- **The place,** and any card or panel holds this one: from the floor looking up, frontal, a wide lens, the machine
  filling a concrete hall or shaft and cut by both sides, lit by cool daylight from an opening above (L 0.91) and
  small warm wall lamps; soft open shadows; the hall not mirrored (a cabinet at one side, the lamps at the other).
  Why: an arm on a grey sweep in a card read as "a stock product shot dropped in a rectangle" to every critic.
- **Always indoors, under a roof:** a quay crane under an overcast sky read to all three critics told to find copies
  as "flat overcast daylight, an outdoor documentary photograph", and to two as generated. A machine that stands
  outdoors (a crane, a rig, a dam, a pad) gets a drawing, or the object set-up of one of its parts (a trolley, a
  hoist drum).

The request (fill each <...> from the subject). It made the first test renders clean with no text, and spread the
orange over 21 parts (the largest 22%). Its shadows: "deep near-black shadow" gave too much pure black (2.6%), "dark
charcoal ... never pure black" too few darks; naming one large plain part "painted matte black, in deep shade, the
darkest thing in the picture" landed inside the set:

> A clean photoreal 3D render of <the machine or part, named plainly, with 3 or 4 of its real parts>: <its parts> in
> matte white and black anodised metal, brushed steel <bolts / rims / seams>, and many small parts painted a light
> carrot orange: <clips, clamps, bracket or arm ends, a stripe on one panel>, none of them large. Hard-surface
> modelling: chamfered plates, straight hard-edged struts, hex bolts in even rows; no railings, ladders, cables,
> chains or fine lattice. <SET-UP>. Soft key light from the upper left; open soft shadows; <one large plain part: its
> base, a housing, a wall> painted matte black, in deep shade, the darkest thing in the picture; the orange parts
> lit; whites held a little below pure white, with tiny specular points; everything in focus. Clean, smooth
> surfaces: no grain, no film noise, no dust, no lens flare, no bloom, no haze, no neon, no blue or coloured light,
> no rim light. No text, numbers, logos or labels anywhere.

<SET-UP>, the object: "A close, high three-quarter view looking down about 45 degrees, normal lens; the object
enters from the <right> and is cut by the <right> and bottom edges of the frame, so its base never shows whole. A
seamless warm grey studio backdrop with a soft pool of light behind the object, a little darker toward the corners."

The place: "A worm's-eye view from the floor, tilted up about 20 degrees, with a wide lens: the underside of the
<machine>'s top shows, it looms, frontal, and both sides of the frame cut it, and <the hall's opening> curves
overhead. Soft cool daylight falls from <an opening> above onto its top; the floor and the base stay darker. Two small
warm wall lamps on one side and <a console / a door> on the other." (The set's hall has its top half at median L 0.70
and its bottom half at 0.41: never a bright floor.) When the machine is narrower than the frame, say it is wider than
the picture and that both sides of the frame cut through it: the set-up's words alone left one take whole in the
frame.

Ask the sheet's shape at twice the canvas's size for a full-bleed render (the kit renders at 2x and calls a picture
the canvas's width soft), and a card at twice its box. Look at each take at 4x where parts join (struts, bolts,
rims): a part that melts, blobs, fades or reads as a digit is a retake.

Then:

```bash
python3 -I <style>/render.py <take.png> --out <dir>/pic/<name>.png
```

`--lift` raises the orange's lightness; check.py's floor for a render sheet's orange may need more than the default
(one take needed 0.11). Place it full bleed or in a panel whose edge cuts it (`.it-pic` inside an `.it-panel`). Type
sits on it untouched: no scrim, shadow or blend; a full-bleed sheet's title on its plain wall, its giant and block
over the darker base and floor.

## A line drawing

Five of the 11 originals carry one. **The part:** few large forms (a cylinder, stacked blocks, a dish and its probe),
never a row of small repeats (gear teeth, fins, coil turns, a chain), which the model draws uneven: a ring gear's
teeth wobbled, and five critics named it ("lumpy"). For a toothed or finned machine, draw its housing or drum. But
every form is drawn with its thickness: a wall's inner line, a bore, rims, flanges, a plate's edge, nested outlines,
a dish's ribs, 3.0 to 4.2 px of line per 100 px of box. A gearbox drawn as hollow single-outline boxes and a plain
cylinder, at 1.4, read as "crude primitive boxes" to all three critics told to find copies (`lines.py` prints the
density). A take whose repeats differ, or under 2.0, is a retake.

Measured on the set: parallel (axonometric) projection seen from about 30 degrees above, nothing converging (long
edges parallel within 0.75 degrees); one weight of thin line, 1.1 to 2.2 px; edges only, hidden lines removed, no
shading or hatching; one part filled flat orange (2 of 5) or traced in orange (2 of 5: `--trace`). Grey lines
(#8A8A8A to #656361) on the dark, the ink on the pale panel. At a band's or a panel's edge a drawing stops dead,
crosses with its line colour changing exactly there, or crosses two dark halves unchanged.

The request. A first wording ("in isometric (axonometric) projection ... with nothing converging") made one test
part parallel, but two takes of a long cylinder came out in perspective, their longest edges 5.5 and 8 degrees
apart, and a critic named it ("the magnet recedes in perspective"). This wording made both takes of the same part
parallel (0.5 and 1.0 degrees):

> A technical line drawing of <the part or machine, plainly> in true isometric projection, drawn like a patent
> drawing or an engineering assembly drawing: every edge that is parallel on the object stays exactly parallel on the
> page, the far end is drawn the same size as the near end, and nothing shrinks or converges toward the back (no
> perspective, no vanishing point). Seen from about 30 degrees above, its long axis running along one isometric axis,
> rising 30 degrees to the right (a ring or a disc: lying flat, its circles drawn as wide ellipses). Every part shows
> its wall thickness, inner bores, rims, flanges and bolt circles as their own edges. Thin black lines of one even
> weight on a plain white ground. Only the edges are drawn: no shading, no hatching, no grey fills, no shadow, no
> texture. The <one part> is filled flat orange, with no lines inside it; everything else is white with black
> outlines. The whole <part> sits inside the frame with a wide white margin. No text, numbers, dimension lines,
> arrows, border or title block.

At a size that suits the part's own shape, not the sheet's. Then:

```bash
python3 -I <style>/lines.py <take.png> --out <dir>/pic/<name> --box <css px> --trim
```

`--trace` for an orange outline; `--orange off --fill x,y` when the model drew lines inside the orange part, filling
one face; a take under 2048 px is traced at 4x, smoothed, so its lines stay smooth. It prints the box to give both
masks, takes lines drawn inside the orange part into its fill, and prints a PROBLEM when two of the drawing's longest
edges meet: that take is a retake. The density falls as the box grows, so size the box from it: the largest box at
which the drawing still reads 3.0. Add the callouts and the axis in the page, never in the picture. A drawing is cut
by a panel's edge or the trim, as three of the set's five are.

## The fallback

With no image model, no credit, or a request refused 3 times: the line drawing from a public-domain technical or
patent drawing of the part (`node <kit>/print.mjs source search commons "<part> patent drawing"`, then `source get`;
loc and nasa too), through `lines.py` with `--fill x,y` inside the part to fill. Its numbers and leader lines are
painted out first (`node <kit>/print.mjs erase`). With none that fits, no picture: 4 of the 11 have none. Never a
photograph in place of a render.
