# Sources

Contents: What each one gives · Cosmos · Pinterest · Named aesthetics (CARI) · Open collections · Are.na · By hand ·
Without Aside

## What each one gives

Good pieces per sheet of 40, scored blind on six looks (posters, branding, record sleeves). Good means a 2 or a 3.

| Job | Good per sheet | Sheets with none | Reach for it when |
|---|---|---|---|
| `cari:` | 3.8 | 38% | the look is on CARI's list |
| `pin:` | 1.9 | 19% | always, when Pinterest is on |
| `like:` | 1.2 | 35% | you have a find with type, layout and a picture |
| `photo:` | 1.0 | 33% | the person gave photos and is happy to upload one |
| `cosmos:`, one piece described | 0.9 | 52% | always. Half come back empty, which is why a round has five |
| `web:`, found by hand | 0.9 | 70% | they want historical originals. 4 to 12 times the cost |
| `boards:` | 0.5 | 70% | the look has a name people use for boards |
| `cosmos:`, makers' names | 0.4 | 71% | a caption has just given you the name |

`open:` came after these tests. Almost everything in it is dated, credited and made by a person, and it gave a full set of
16 for 1930s park posters on its own.

## Cosmos

- A signed-in search shows about 100 results. The tool draws the first 40 new ones, so the same job run again gives the
  next 40.
- Captions name makers in about a third of finds. The sheet's `names:` line lists them: that's where to get a designer's
  name for round two.
- Its AI flag caught 5 of 39 pictures whose own credit said they were AI. Trust your eyes on the shortlist over it.
- A person can hide AI pictures for good, which helps every later search: Settings, Content filtering, AI content, Hide.
  Suggest it once. Never change it for them.

## Pinterest

On once the person has allowed it, and then the best single source: 11 or 12 good pieces of 12 on every look tested, where Cosmos
ranged from 5 to 12. How to word a `pin:` search is in SKILL.md, step 2. A pin's `like:` follows its shape: from a
bare gradient it brought phone wallpapers.

It's the person's own account, so the tool opens one page at a time and only ever looks. A captcha or a warning about the
account turns Pinterest off: don't open it again, and tell the person what it showed. Read it only with this tool, in Aside:
another route has none of that.

## Named aesthetics (CARI)

The Consumer Aesthetics Research Institute names and dates about 90 looks of consumer design, 1950s to now: Memphis-Milano,
Gen X Soft Club, Frutiger Aero, Metalheart. `cari:<slug>` prints the definition and its nearest neighbours,
and draws its gallery, 40 a page (`@2`, `@3` for more). Each piece has a year and often its designer. Files are often only
600 px, fine to look at. Its images are for research and credit, not reuse.

A request rarely uses the name. "Blue-green photos of city life, trip-hop sleeves, early phone ads" is Gen X Soft Club:
read the list for the dates first, then the name.

## Open collections

`open:` asks the Library of Congress, Wikimedia Commons and the Art Institute of Chicago together. `save` writes each
piece's licence into `refs.json`: Commons and the Art Institute give one per file, and for the Library of Congress it's the
rights line from the item's page. "No known restrictions on publication" is the line to look for. Tell the person about any
piece without a clear one, and about colour bars or scan edges to crop. One of the three failing now and then is normal:
run the job again once.

## Are.na

`arena:<channel slug>` reads a public channel. Its search needs an account, so find channels with a web search
(`site:are.na <look> channel`). The slug is the last part of the channel's address.

## By hand

Collect picture addresses in a JSON list and lay them out with `web:<list.json>`. At most six sheets and 15 web calls, a
batch in one command counting as one.

**Websites.** Typewolf (typewolf.com, with a page for each typeface, so pick the face the look wears) and Klikkentheke
(klikkentheke.com, by style tag). They gave 7 of 16 in one run, and both link to the live site. Put the site's own address
in `page`.

**App screens.** Old School UI on Mastodon, for iPhone apps from about 2008 to 2013 with their maker and year (8 of 16 in
one run), and the round-ups design blogs ran at the time, like Smashing Magazine's and MacStories'. Screens from before the
iPhone 4 are 320 x 480, so pass `--min 300`.

**Historical originals and museum pieces** outside `open:`:

- typographicposters.com: posters by designer, year and country
- MoMA's collection data on GitHub: its CSV has a picture address for each work shown online
- Gurafiku on Tumblr: Japanese graphic design by decade and designer
- design press case studies, for branding
- Cover Art Archive, for clean record sleeves

Behance, Dribbble, eMuseum, Cooper Hewitt and Web Design Museum turn scripts away. Go elsewhere and don't retry.

## Without Aside

Any browser tool that can run a script in a page works, in the browser the person is signed in to:

1. Open the site's page: a Cosmos search is `https://www.cosmos.so/search/elements/<words>`, and a piece with more like it
   is `https://www.cosmos.so/e/<id>`. Scroll to the bottom twice.
2. Run what `R script cosmos` prints, and save the text it returns to `DIR/work/rows-1.json`.
3. `R go --run DIR "page:DIR/work/rows-1.json"` draws the sheet. Everything after that is the same.

With no browser tool, `cosmos:` searches still run signed out through Google Chrome.
