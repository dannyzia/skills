# charles-cinematic-grade

![A woman reading by a sunny café window, before and after: after, a soft rainbow runs from the window down past the cup, the window glows, fine grain covers the photo, and the shadows are deeper and a little blue](examples/before-after.jpg)

Gives any photo the look of a still from a film, in five moves you can see one at a time.

```bash
npx skills add LemonFace0309/charles-skills --skill charles-cinematic-grade
```

Add `-g` to install it for every project, or copy this folder into `~/.claude/skills/` (Claude Code) or
`~/.agents/skills/` (Codex).

## What it does

It looks at your photo first, so the rainbow goes on the side the light comes from and stays off faces. Then it makes
five moves, in this order, each on top of the last:

1. **Prism**: the light splits into a rainbow edge, as if a glass prism were held against the lens
2. **Grain**: the tiny specks you see on film, sized for the screen the photo will be seen on, so they don't vanish
   on a phone
3. **Halation and bloom**: a warm glow round anything bright, like light bouncing back through film
4. **Exposure**: more light, with the highlights rolling off softly instead of blowing out
5. **Shadows**: darker and a little blue, while skin stays warm

It tells you every move's settings, so you can push or soften any one of them, and hands back the finished photo, a
before and after, and each step.

## Examples

![The café photo six times: as shot, then with the prism's rainbow, then grain, then the warm glow round the window, then a little more exposure, then deeper, bluer shadows](examples/steps.jpg)

The café photo at the top, one move at a time. The skill put the prism on the right, where the window is, so the
rainbow starts by the window and fades as it crosses the table. These are the settings it reported:

| Move | Settings |
| --- | --- |
| Prism | right edge, rainbow along 33 to 93% of it, strength 0.7 |
| Grain | strength 1, sized for a photo shown 600 px wide, the size it shows on this page |
| Halation and bloom | glow from brightness 0.90 up, 13% of the frame |
| Exposure | +0.15 stops, held back from +0.41 so the window keeps its detail |
| Shadows | up to 16 levels darker and 10 levels bluer |

## Try it

```text
/charles-cinematic-grade make this photo look cinematic: photos/window.jpg
/charles-cinematic-grade give my poster photo a film look, with the rainbow coming from the lamp on the left
/charles-cinematic-grade grade every photo in ./trip like stills from the same film, for Instagram
```

## Needs

Python 3 with numpy, Pillow and SciPy. With [uv](https://docs.astral.sh/uv/) there's nothing to install: the skill
runs them through `uv run`. A 12-megapixel photo takes about 6 seconds on a Mac. Nothing to pay for. iPhone HEIC
photos need pillow-heif as well, and RAW files need exporting to JPEG first.

It works best on a photo with a light in it, like a window, a lamp or a low sun: that's what the prism splits and what
glows. On a flat, overcast photo the grain, exposure and shadows still work, and the skill tells you the rainbow and
the glow stay small.

## Credits

Inspiration from prism photography and the halation of film, and my own ideas. The rainbow's colours come from Chris
Wyman, Peter-Pike Sloan and Peter Shirley's fit of the CIE 1931 colour matching functions (2013). The café photo is
by Alexander Solodukhin, released under CC0 ([Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Red_shirt_woman_in_a_cafe_%28Unsplash%29.jpg)).
