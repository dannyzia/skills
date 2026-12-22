# Fragmented photography: the picture

The image model makes this look's picture.

The one plain daylight photograph of the subject, which `frag.py` then fits to the sheet and cuts. Read this at step
2 of [fragment-photography.md](fragment-photography.md). The model makes the plain photograph from the request
below; `<style>` is the skill's `style/fragment-photography/` folder, whose `frag.py` makes every fragment (python3
with Pillow and NumPy; its first lines explain every option).

This page is as one blind round tested it, every picture generated from words alone. No round passed; in that round
the critic judging craft placed a tower on legs from this request fourth of nine in every judging.

**Contents:** Where it comes from · Who makes what · The request · Make it · The fallback

## Where it comes from

The person's own photograph of the subject comes first (generated-pictures.md, "When"): one colour daylight
photograph of one subject against open sky goes through `frag.py fit` and `cut` exactly as a generated take does,
and is recorded as theirs. Otherwise the image model makes it from the request below, with reference images only as
generated-pictures.md's "How it is asked for" says, and an open archive is the fallback (the end of this page).

## Who makes what

- **The model, from words: the plain photograph.** The subject, the sky, the ground, the light, the colour. Nothing
  else.
- **`frag.py`, in code, on our own photograph:** `fit` crops it to the sheet and pulls its colour into the set's
  (the sky's hue and fade, the muted chroma, the shade, the softness, a generated file's fine noise); `cut` breaks the
  subject into pieces (in register, swapped, slid, enlarged, drifted), the seams, the panes, the slivers and the
  fringe.
- **Never from the model:** fragments, panes, glass, tiles, a mosaic, type, a border or a frame; and never give it a
  picture to fragment. Why: tested from words and as an edit of our own photograph, the model drew an even confetti
  of small squares and a regular grid of seams over a subject it left whole, the two things the set never does.
- Nothing else is laid over the photograph: no grain, no texture, no grade beyond fit's.

## The request

Ask for the sheet's shape at about 3 megapixels, in words only. Fill the brackets from this piece's subject and keep
every other word; never the look's name, a designer or the word "poster".

> A real daylight photograph, in true colour, of [the subject: ONE solid mass (a building, a tree with a dense
> crown, a monument, a vehicle, a figure), with at most one small companion beside it, made of two or three materials
> of clearly different colour and value (a dark crown and a white wall, red boards and white trim, blue glass and warm
> concrete, cloth and feathers)], standing alone [on a low grassy rise in open country / against open sky with no
> ground in the frame]; nothing else in the scene. Shot from a low camera [near the ground / looking up a little],
> frontal, on a normal 40 mm lens, verticals kept straight and parallel, everything sharp. The [subject] stands a
> little right of centre and whole in the frame, from about 35% to 75% of the frame's width and from about 10% to 85%
> of its height, with open sky on every side of it; the left third of the frame is open sky with nothing in it. [A
> low level horizon at about 80% of the height, with (a mown green field, green summer grass) below it. / No ground:
> the subject floats in the sky.] A clear cloudless sky, a soft azure leaning a little to cyan at the top (never
> violet, slate or grey), fading evenly to a paler clear blue that is still blue at the horizon, never a deep or
> saturated blue. [Hard late-afternoon sun from the front-left: crisp shadows / Soft bright daylight from the
> front-left: soft-edged shadows], and the subject's shaded side, its openings and its undersides fall to a deep dark
> shade, near black but not black. [One small warm colour on the subject: a red door, an orange roof, warm sunlit
> stone or wood] is the only strong colour. Muted natural daylight colour: the lights stop short of white and stay
> near neutral. A clean digital file: no grain, no noise, no vignette, no lens flare, no glow, no haze filter, no
> colour grade. No text, letters, border, frame, or people [unless the subject is a figure].

With no ground, the subject's bracket must also say it is seen whole down to its feet, with open sky under them and
nothing reaching the bottom edge: "floats in the sky" alone gave a tower whose legs ran off the frame on both first
takes.

Why each part, from the set's counts:

- **One solid subject alone, whole, with at most one companion** (4 of 4: a tree and cottage, a barn and cypress, a
  tower, a figure with hens). A thin, open subject loses its drawing to the cut.
- **Two or three materials of different colour and value** (4 of 4: foliage, white walls, an orange roof and rocks;
  red boards, white trim and a dark cypress; blue glass and warm-lit concrete; a jacket, white hens and pink
  flowers), so its pieces differ.
- **A low frontal camera on a normal lens,** the subject against open sky (low on 3 of 4; frontal and normal on 4).
- **A little right of centre with the left third open:** the cloud of pieces centres at x 0.49 to 0.55 and the title
  sits in the left third (4 of 4). The model drifts: fit's `--focus` and `--at` put the subject where it belongs.
- **A clear sky leaning cyan, darker at the top:** its top at hue 228 to 245 (only the figure's pale pastel sky, L
  0.77, at 260) and L 0.49 to 0.78, the horizon at L 0.79 to 0.83 and, under white type, still blue (0.44 to 0.72 of
  the top's chroma; the pale sky under the black title fades to a neutral haze, 0.20), 4 of 4. Asked for "blue", the
  model gives a deep saturated blue (chroma 0.14 at the top against the set's 0.06 to 0.12); asked for "a soft mid
  blue", hue 255 washing to grey, which a critic read as "a cool slate sky washes to grey": hence "soft", "leaning to
  cyan", "still blue", and fit's `--chroma`, `--hue` and `--fade` after.
- **A green ground** (the three with one: hue 98 to 122, L 0.47 to 0.63): dry straw grass (hue 81, L 0.60) read as
  documentary and swallowed the white foot lines.
- **Hard sun from the front-left with deep shade** (3 of 4; the darkest 1% of the sheet at L 0.11 to 0.25 on 4 of 4):
  a white subject with no deep shade misses it.
- **One warm accent from the subject,** 1.0 to 4.1% of the sheet (4 of 4: an orange roof, barn red, warm-lit
  concrete, pink).
- **No grain or treatment asked of the model:** fit adds a generated file's own fine noise after (the set's sky noise
  0.36 to 0.48; a take's 0.24, which critics read as "a clean digital gradient sky").

## Make it

1. **Fit it to the sheet:**

   ```bash
   python3 -I <style>/frag.py fit <take> --out <dir>/pic/photo.png --focus <x,y> --at <x,y> --chroma <0.6 to 0.8> \
     --subject-chroma <1 to 1.4> --depth <0.06 to 0.16> --hue <230 to 242> [--fade <0.45 to 0.65>] \
     [--deepen <-0.06 to 0.14>] [--zoom <0.8 to 1.2>]
   ```

   `--focus` is the subject's centre in the take, `--at` where it lands (x 0.52 to 0.58). `--hue` turns the sky's
   gradient to that hue at its top, and `--fade` keeps that share of the top's chroma at the horizon (give it under
   white type; a pale sky under the black title may fade). `--chroma` mutes the sky and the ground (under the
   horizon the subject's foot keeps its own colour), `--subject-chroma` keeps the subject's, `--soft` (0.45 by
   default) gives a generated picture's fine detail (a crisp take read as a real photograph), `--depth` grades the
   subject's and the ground's shade deeper (a pale chapel with its darkest 5% at L 0.46 read "flat, even and
   ungraded"), `--deepen` darkens the sky above white type and, under 0, pales it for the black title; `--lift` raises
   the blacks. Leave `--noise` and `--knee` at their defaults: `--noise` gives the sky the set's fine noise, `--knee`
   eases the lights toward L 0.84. fit prints the grade, the surface and the sky against the set's: bring the mean
   chroma to 0.045 to 0.085, the lights' chroma under 0.04, the darkest 5% to L 0.21 to 0.40, the spread to 0.43 to
   0.61, the sky's top hue to 228 to 245 and, under white type, its horizon to 0.44 to 0.72 of the top's chroma.
   In layout A the subject's box fits between the title's keep box and the corner column (about 0.30 to 0.84 W): a
   `--zoom` under 1 where the take's subject is wider; the cloud's centre then follows cut's `--reach` (more to the
   left than the right: 0.11,0.06 brings a subject at `--at` 0.56 to 0.49 to 0.55). Where the model put the subject
   off its place, move it with `--focus` and `--at`: fit carries the sky and the ground on, blended into the
   photograph's edge. A carry of more than about 0.06 W can copy a piece of the subject or its shadow into the new
   ground: look at the carried strip, and zoom in rather than carry far.
2. **See what will be cut:** `python3 -I <style>/frag.py mask <dir>/pic/photo.png --out <dir>/work/mask.png`, once.
   The subject is tinted; anything else tinted (a cloud, a distant tree, the horizon's edge) gets cut too: give
   `--floor` at the horizon, as a share of H a hair above the grass (0.795 for a horizon at 0.80), to mask and to cut,
   or take another picture.
3. **Cut it:** fragment-photography.md, step 3.

Take another picture, rather than fixing one, when the subject is cut by the frame's edge, the sky has clouds, a
second subject stands in it, or the ground is straw or bare earth (fit prints its hue: the set's 98 to 122).

## The fallback

With no image model, no credit, or a request refused on 3 tries: a real open-licence photograph of one subject
against open sky, through `node <kit>/print.mjs source search|thumbs|get` (commons, loc, nasa, met, aic, cma, rijks,
ia), which takes only public-domain or CC0 pictures and writes the credit to `pic/sources.json`; then fit and cut as
above. A colour photograph only, in daylight, with a clear sky behind the subject.
