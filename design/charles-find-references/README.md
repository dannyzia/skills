# charles-find-references

![Twelve screen-printed American park and travel posters from the 1930s on one numbered sheet, from Lassen Volcanic to Puerto Rico](examples/park-posters.jpg)

Give it an aesthetic, in words or photos, and it finds real work in that look, made by people: a wall of 12 to 16
pieces, each with its link and credit, and a page on what they share.

```bash
npx skills add LemonFace0309/charles-skills --skill charles-find-references
```

Add `-g` to install it for every project, or copy this folder into `~/.claude/skills/` (Claude Code) or
`~/.agents/skills/` (Codex).

## What it does

- Works out what your look is, and what people call it when it has a name. Blue-green CD covers and early phone ads
  turned out to be Gen X Soft Club.
- Searches twice. The second round uses the words that worked in the first, and follows the best finds to more like them.
- Drops AI pictures. A script removes the ones that admit it or come in ChatGPT's exact sizes, and the rest get caught by
  eye.
- Scores every piece, keeps only what belongs, and never pads the set.
- Writes down what the pieces share, with counts ("one hue plus black: 14 of 16"), so you know which part is the look.

It isn't only for posters. It has also found app screens from 2010, websites that read like a magazine, and photographs
of quiet rooms for a film moodboard.

The wall up there came from "1930s American park posters, and I need ones I'm allowed to publish". Most of what it finds
is other people's work, for you to look at, so it stays on your computer.

## Try it

```text
/charles-find-references that cool hazy late-90s look, trip-hop CD covers and early phone ads. I don't know what it's called
/charles-find-references more like these three posters
/charles-find-references websites that feel like a printed magazine. real sites, not templates
```

## Needs

Python 3 with Pillow. It's at its best with [Aside](https://aside.com), a browser your agent can drive from the command
line, signed in to [Cosmos](https://www.cosmos.so). Any browser tool that can run a script in a page works too. With
neither, it still searches Cosmos signed out through Chrome, but it can't follow a piece to more like it.

Cosmos and Pinterest both limit automated tools in their terms, so it asks before it uses your account, opens at most 16
pages a run, and leaves Pinterest off unless you turn it on. Pinterest finds the most, but its terms forbid automated
searching, so it could cost you the account. That's your call. Turned on, it's read in Aside, one page at a time, and it
stops if Pinterest shows a captcha or a warning.

A run takes 10 to 30 minutes. It costs nothing beyond your agent.

## Pairs with

- **charles-extract-aesthetic** takes the folder this makes and learns the look well enough to make new pieces in it.
- **charles-create-graphics** makes the poster, when your look is one it already has.

## Credits

The names and dates of consumer aesthetics come from the
[Consumer Aesthetics Research Institute](https://cari.institute). The posters above are by the WPA Federal Art Project and
the National Park Service, 1936 to 1941, from the [Library of Congress](https://www.loc.gov/collections/works-progress-administration-posters/),
which knows of no restrictions on publishing them. The rest is my own ideas.
