# Brutalist typography: the pictures

The image model makes this look's picture.

Every photograph on a brutalist typography sheet: the main one (40 to 52% of the sheet), which acts the phrase out,
and the one or two smaller ones, another thing from the subject's world or one named part for a halftone cell. Read
this at step 3 of [type-collage.md](type-collage.md). The model makes each plain photograph from the request below;
`<style>` is the skill's `style/type-collage/` folder, whose `photo.py` makes every treatment (python3 with Pillow
and NumPy; its first lines explain every option).

This page is as one blind round tested it, every picture generated from words alone, with one line from the climb
after it, marked. In that round no critic told to find copies caught one of ours.

**Contents:** Where it comes from · Who makes what · The request · Make it · The fallback

## Where it comes from

The person's own photograph of the subject comes first (generated-pictures.md, "When"): it goes through `photo.py`
exactly as a generated take does, and is recorded as theirs. Otherwise the image model makes it from the request
below, with reference images only as generated-pictures.md's "How it is asked for" says, and an open archive is the
fallback (the end of this page).

## Who makes what

- **The model, from words: the plain photograph.** What the frame holds and what it does, the camera, the light, the
  crop; the one object in colour when the ink enters the photograph (4 of 10: one solid thing coloured in life, or a
  lit window); for a cut-out, the object alone on a plain ground.
- **`photo.py`, in code, every treatment:** the grade (neutral grey, the darkest 1% to `--dark`, the lightest to
  `--light`, the middle greys thinned by `--contrast` to a hard print's: the set keeps 13 to 45% of a photograph's
  greys at L 0.35 to 0.65, median 16, where a plain stretch keeps 40 to 50% and a critic saw "smooth grey plus
  noise"), the film grain (`--grain 12`), the ink in its exact colour on the model's coloured object (`--keep`), a
  coarse halftone cell (`--halftone`), the cut-out's matte (`--cut`, never `--stroke`: the set's cut-outs sit straight
  on their ground, and a critic called the white ring "a 2-3 px white sticker halo"). `stock.py`'s grain goes over the
  whole sheet afterwards.
- Why the split: in the guide's four tries, the model's takes came back neutral (chroma 0.001 to 0.002) with the
  shadows where the set's are (darkest 1% at L 0.13 to 0.18), but the lights dull (L 0.79 to 0.80 at the 99th
  percentile on 3 of 4, against the set's 0.92 to 0.98) and almost no grain (noise 2 to 4 against the set's 8.6 to
  19.7): `photo.py`'s levels, contrast and grain fix them, and can be tuned. The coloured object came back where asked
  and nowhere else (an umbrella, 4% of the take), so `--keep` finds it by its colour and prints it in the ink.
- **Never from the model:** type, letters, numbers, signs, logos, a poster, a collage, a frame or border, a halftone
  or a tint.

## The request

Fill each `<slot>` from the piece's phrase and move (type-collage.md, step 1), never with the look's name, a
designer, a series or the word "poster". Keep the sentences as they are; the model follows them as written. Never
ask for "identical" things or a perfect row: the model's repeats read as generated ("the row of identical suitcases
looks generated"). Name the real place a row stands in, each thing worn and set its own way.

> A black-and-white documentary photograph, printed on matte paper: `<what the frame holds, doing what the phrase
> says, in one sentence: "a stacked wall of worn folding chairs in an empty hall, one of them knocked over on its
> side">`. `<CAMERA>`. `<LIGHT>`. The crop is hard: the frame's edges cut through `<the row, the stack or the ground
> round it>` on every side, while `<the move's one thing>` is whole and well inside the frame, and there is no empty
> sky or blank margin round it. Deep focus, everything frozen. Neutral grey tones with no colour cast and no colour
> anywhere, shadows falling to near black, highlights to light grey, visible fine film grain. No text, letters,
> numbers, signs or logos anywhere in the frame.

The crop's sentence is the climb after the tested round: the tested request said "the frame's edges cut through the
subject, nothing is shown whole", and the move's one thing came back cut (a lone bus cut half off, "accidental", to
every critic judging craft). In the round after it, no critic named a cut thing.

- **CAMERA**, one, from the move (the set's four):
  - "Shot frontal on a long lens from far back, so parallel lines stay parallel and nothing converges": for grids,
    stacks, façades, rows.
  - "Shot from high above looking steeply down on a long lens": for routes, crossings, tables, anything laid out.
  - "Shot from low looking up, close, on a wide lens, so it looms": for anything lifted, loud or towering.
  - "Shot close at the subject's own height, side-on or in profile, on a medium-long lens": for bodies, animals,
    hands, a collision.
- **LIGHT**, one (5 of 10 hard, 5 soft; on all ten the shadows reach near black):
  - "One hard light from one side, throwing black shadows with sharp edges".
  - "At night, lit only by a source inside the frame, hard light with black shadows".
  - "Flat overcast daylight, soft shadows, but the deepest shadows still black".
- **The ink in the photograph** (4 of 10): replace "and no colour anywhere," with "and no colour anywhere, except
  `<the one object>`, which is `<its colour in plain words: bright orange>`: the only colour in the frame,". The
  object is one solid thing with hard edges (a train, a container, a baton, a lit window): never paint, ink, liquid,
  a smear, a glow or a haze, which comes back brushy (wet ink came back as "a brush-tool shape with dry-brush
  edges").
- **A cut-out** (5 of 10): replace the crop's sentence with "`<The object>` alone and whole, against a plain flat
  `<background>` background with nothing else, its outline clean, with no shadow on the background. Everything frozen
  and sharp." The background is the tone farthest from the object's own edges: "pale off-white" for a dark or
  mid-grey object (skin, metal, fur), "deep black" for a pale one. A light grey came back mid grey with a lighter halo
  round a pair of arms, and the matte left a pale rim on their lit side that two critics saw ("a cut-out pair of arms
  with a torn-paper edge", "a white cut-out halo"). If the matte leaves a pale or ragged rim anywhere at 2x, make
  another take; never paint, feather or clean the edge by hand. On a deep black ground give `--cut-tol 0.075` (at the
  default 0.06 the ground stays as speckle; 0.10 eats the object's shadows). The cut-out's block stays smaller than
  the main photograph's, which check.py's photo_mid finds as the largest picture.
- **A detail for a cell:** the same request, its frame "a close-up of `<one part of the subject you can name: a chain,
  a horn, a thumb, a crumpled sheet>` filling the frame" (5 of 10), for `--halftone`, with the camera that shows the
  part's familiar outline (frontal for a face or a horn's mouth, in profile for a tool). Never a texture or a heap of
  small loose things, which a coarse screen turns abstract ("an abstract halftone filler"). The part's telling end
  stays whole in the cell (a horn's mouth, a thumb's tip), cut by the cell's edges only where it joins the rest of
  the thing: a mallet with its head cut off by the cell's top edge was "an unreadable crop", "a fragment" and
  "ambiguous" to all three critics judging craft.
- **A second photograph:** its own request for another thing from the subject's world (a chain beside a crane's
  load, a lit tower beside a desk lamp, an animal's spotted fur), never the main scene again from closer or another
  take of it: those were "muddy filler" that "repeat the main photo" on two of ours.
- **One photograph across two blocks:** prepare it once at the size of both together and cut the blocks from it in
  register, never shifted against each other (type-collage.md, step 3).

## Make it

1. Write the requests in `<dir>/work/takes/specs.json` (`{"main": {"prompt": "<the request>", "width": 1536,
   "height": 1024}, ...}`), each take's shape nearest its block's (1536 x 1024, 1024 x 1536 or 1024 x 1024), and send
   them with this session's image model (GPT Image 2.6 at high quality: $0.25 a take, about a minute on Sunburst; the
   tested round made every take on Sunburst). Keep its record (generated-pictures.md, "Record it").
2. Look at each take 600 px wide. Drop one with words or signs in it, a second colour, a soft or hazy grey with no
   black, the subject whole and centred with air round it (a cut-out's object aside), a studio look on anything but a
   cut-out, or a face turned to the camera smiling. At most three takes a picture and six a piece ($1.50): if none
   passes, keep the one with the fewest faults and name them when you deliver. Then generated-pictures.md's "Count
   before you keep".
3. Prepare each kept take for its block, at the block's size in CSS px:
   `python3 -I <style>/photo.py <take> --size <W>x<H> --focus <x>,<y> --zoom <z> --seed <n> --out <dir>/pic/<name>.png`
   with `--keep '<the ink's CSS value>'` (`--keep-chroma 0.035` when its shaded side stays grey; it prints the
   object's lit side at the ink's own lightness, so never pull `--light` down for a light ink), `--cut` or
   `--halftone 3.6 [--ink '<CSS value>'] --dark 0.42 --contrast 8 --light 0.97 --grain 6` as the move needs.
   - A halftone cell prints black dots on cream, or the ink's dots on cream when the cell is the piece's ink; never
     black dots on a dark ink, which comes out a texture. Pitch 3.6 for a cell under 300 px wide, 4.2 for a wider one.
     The named part fills the cell as one big shape with a clear outline (a glove's fingers, a horn's mouth, one link
     of a chain); a mesh, a heap or a part smaller than half the cell turns to mush. Look at the cell in the phone
     copy: if you can't name the part, use a plain photograph in that cell instead. Why: at a pitch of 4.2 and
     `--dark` 0.24, a chain net and a glove turned abstract, and critics in all three judgings called the two cells
     "mush", "muddy" and "illegible at any size".
   - `--contrast` is 12 by default (0 for a halftone unless given, so give it the 8 above); give 16 to a take that is
     mostly a middle grey (a wall, an overcast street).
   - Crop hard: raise `--zoom` until the block's edges cut through the row or ground round the move's one thing,
     which stays whole. Leave no sliver of anything else on an edge: a dark bracket, wedge or slab the edge cuts down
     to a shape you can't name reads as a masking leftover (to all three critics judging craft, on one of ours); move
     `--focus` until each thing an edge cuts is still nameable.
   - Look at it beside its block at 2x: a cut-out's edge clean all round, the kept object alone in colour.
4. Record in `<dir>/pic/sources.json`: each take's file, `"generated": true`, the model and its settings, the
   request, the day, and the `photo.py` line that prepared it. Say when you deliver that the photographs are
   generated.

## The fallback

With no image model, no credit, or a request refused on 3 tries: a real photograph of the same frame, public domain
or CC0, through the kit: `node <kit>/print.mjs source thumbs <commons | loc | nasa | met | ia> "<two or three plain
words>" --out <dir>/work/find-1`, then `source get` (its credit goes in `pic/sources.json`), then `photo.py` exactly
as above (it greys, levels and grains a found photograph the same way). A cut-out from a found photograph needs a
plain ground round the object; otherwise use a hard rectangle (5 of 10 use none). The found photograph is untested:
every round made its pictures with the model.
