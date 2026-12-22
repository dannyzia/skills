#!/usr/bin/env node
// Writes SKILL.md's two look tables (step 2, "Look", and step 4, "Read, then make") from looks.json, between their
// marker comments (<!-- looks:step2 --> ... <!-- /looks:step2 -->, and the same for step4). Change a look in
// looks.json, never in the tables, then run this. In the charles-skills repo it also writes this skill's row in the
// catalogs (README.md and the shelf's README.md) from "catalog", naming every look, so a new or renamed look reaches
// them too.
//
//   node scripts/looks.mjs           rewrite both tables and the catalog rows (the first run adds the markers)
//   node scripts/looks.mjs --check   exit 1 if the tables or catalog rows differ from looks.json, a page they name
//                                    isn't in references/, two looks share a word a person would type, or the
//                                    hand-written text drifts: README.md's table of looks and its count, or a name
//                                    in the description that isn't a look's (scripts/check.mjs runs this)
//
// looks.json → "catalog": the catalog cell, with {looks} where the looks' names go.
// looks.json → "looks": one entry per look, in step 2's order (a look not in step 2 has no "says"):
//   id                 the look's id: its reference page and style folder are named after it
//   name               the look's name as it reads mid-sentence ("neo-Swiss"); the tables capitalise its first letter
//   says, subject      step 2's first two columns: the words a person uses, each item as written (quoted when it is a
//                      name people type), and the subjects that route to it (null: "none: by their words only")
//   look               step 2's third column, the look in one line
//   page               the look's reference page, step 2's "Read"
//   poster             step 4's pages for a poster, in order, the look's page first; words-sets-checks.md is a flag:
//   words_sets_checks  true when the row ends in words-sets-checks.md
//   pictures           {page, steps}: the pictures page and the steps of the look's page that send you to it, or
//                      null when step 4 names none
//   poster_lead        what is read before the look's page ("soft-focus.md's opening tree, then ")
//   stamp              step 4's pages for a stamp; a pictures page adds "and its pictures page" after the first
//   poster_text,       the cells as written, for the two rows that route without a look ("Two looks", "No look")
//   stamp_text
// "step4": the step 4 table's rows in order: an id, or a list of ids that share one row.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const SKILL = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const data = JSON.parse(fs.readFileSync(path.join(SKILL, 'looks.json'), 'utf8'));
const skillFile = path.join(SKILL, 'SKILL.md');
const check = process.argv.includes('--check');
const problems = [];

const byId = new Map(data.looks.map((l) => [l.id, l]));
const cap = (s) => s[0].toUpperCase() + s.slice(1);
const and = (xs) => (xs.length < 2 ? xs.join('') : `${xs.slice(0, -1).join(', ')} and ${xs.at(-1)}`);
const steps = (n) => (n.length === 1 ? `step ${n[0]}` : `steps ${and(n)}`);

function step2Row(l) {
  return `| ${l.says.join(', ')} | ${l.subject ?? 'none: by their words only'} | ${l.look} | [${l.page}](references/${l.page}) |`;
}

function posterCell(l) {
  if (l.poster_text) return l.poster_text;
  const [first, ...rest] = l.poster;
  const lead = l.poster_lead ?? '';
  if (l.pictures) {
    const tail = [...rest, ...(l.words_sets_checks ? ['words-sets-checks.md'] : [])];
    return `${lead}${first}, which sends you to ${l.pictures.page} at ${steps(l.pictures.steps)}${tail.length ? `, and ${tail.join(', ')}` : ''}`;
  }
  return `${lead}${l.poster.join(', ')}${l.words_sets_checks ? ' and words-sets-checks.md' : ''}`;
}

function stampCell(l) {
  if (l.stamp_text) return l.stamp_text;
  const [first, ...rest] = l.stamp;
  return [l.pictures ? `${first} and its pictures page` : first, ...rest].join(', ');
}

// Looks that share a row read only their own page (and words-sets-checks.md), so the row names "the look's page".
function sharedRow(ids) {
  const ls = ids.map((id) => byId.get(id));
  const names = ls.map((l) => l.name);
  const label = cap(`${names.slice(0, -1).join(', ')} or ${names.at(-1)}`);
  for (const l of ls) {
    if (l.poster.length !== 1 || l.poster_lead) problems.push(`${l.id} shares a step 4 row, so it can read no page for a poster but its own and words-sets-checks.md`);
    if (JSON.stringify(l.stamp.slice(1)) !== JSON.stringify(ls[0].stamp.slice(1))) problems.push(`${l.id} shares a step 4 row, so its stamp pages must match ${ls[0].id}'s`);
  }
  const wsc = ls.every((l) => l.words_sets_checks);
  if (!wsc && ls.some((l) => l.words_sets_checks)) problems.push(`${ids.join(', ')} share a step 4 row, so all or none of them end in words-sets-checks.md`);
  const pics = ls.filter((l) => l.pictures);
  const poster = `the look's page${wsc ? ' and words-sets-checks.md' : ''}${pics.length ? `. The look's page sends you to its pictures page at the step that needs one (${pics.map((l) => l.name).join(', ')})` : ''}`;
  const stamp = [`the look's page${pics.length ? ' (and its pictures page, where it has one)' : ''}`, ...ls[0].stamp.slice(1)].join(', ');
  return `| ${label} | ${poster} | ${stamp} |`;
}

const step2 = ['| They say | Or the subject is | Look | Read |', '| --- | --- | --- | --- |',
  ...data.looks.filter((l) => l.says).map(step2Row)].join('\n');
const step4 = ['| Look | Poster | Stamp |', '| --- | --- | --- |',
  ...data.step4.map((row) => (Array.isArray(row) ? sharedRow(row) : `| ${cap(byId.get(row).name)} | ${posterCell(byId.get(row))} | ${stampCell(byId.get(row))} |`))].join('\n');

// Every look sits in step 4 once, and every id step 4 names is a look.
const seen = new Map();
for (const id of data.step4.flat()) {
  if (!byId.has(id)) problems.push(`step4 names ${id}, which isn't in looks`);
  seen.set(id, (seen.get(id) ?? 0) + 1);
}
for (const l of data.looks) {
  if (seen.get(l.id) !== 1) problems.push(`${l.id} is in step4 ${seen.get(l.id) ?? 0} times, not once`);
  if (data.looks.filter((x) => x.id === l.id).length > 1) problems.push(`two looks have the id ${l.id}`);
  if (l.says && !(l.look && l.page)) problems.push(`${l.id} is in step 2, so it needs look and page`);
  if (!l.poster_text && !(l.poster?.length && l.stamp?.length)) problems.push(`${l.id} needs poster and stamp pages, or poster_text and stamp_text`);
  if (l.pictures && !l.pictures.steps && !data.step4.some((r) => Array.isArray(r) && r.includes(l.id))) problems.push(`${l.id}'s pictures page needs the steps that send you to it`);
}

// Every page the tables name is in references/.
for (const page of new Set(`${step2}\n${step4}`.match(/[a-z0-9-]+\.md/g))) {
  if (!fs.existsSync(path.join(SKILL, 'references', page))) problems.push(`the tables name ${page}, which isn't in references/`);
}
for (const l of data.looks) {
  for (const p of [l.pictures?.page].filter(Boolean)) {
    if (!fs.existsSync(path.join(SKILL, 'references', p))) problems.push(`${l.id} names ${p}, which isn't in references/`);
  }
}

// No two looks share a word a person would type: an item of "says", or a look's name.
const norm = (s) => s.toLowerCase().replace(/["“”]/g, '').replace(/\s+/g, ' ').trim();
const owner = new Map();
for (const l of data.looks) {
  for (const w of new Set([...(l.says ?? []), ...(l.says ? [l.name] : [])].map(norm))) {
    if (owner.has(w) && owner.get(w) !== l.id) problems.push(`"${w}" routes to both ${owner.get(w)} and ${l.id}: narrow one look's words`);
    else owner.set(w, l.id);
  }
}

// The tables in SKILL.md.
const text = fs.readFileSync(skillFile, 'utf8');
const HEADS = { step2: '| They say | Or the subject is | Look | Read |', step4: '| Look | Poster | Stamp |' };
let out = text;
for (const [key, table] of Object.entries({ step2, step4 })) {
  const open = `<!-- looks:${key} -->`;
  const close = `<!-- /looks:${key} -->`;
  const block = `${open}\n\n${table}\n\n${close}`;
  const a = out.indexOf(open);
  const b = out.indexOf(close);
  if (a >= 0 && b > a) {
    if (out.slice(a, b + close.length) !== block) {
      if (check) problems.push(`SKILL.md's ${key} table differs from looks.json: run node scripts/looks.mjs`);
      out = out.slice(0, a) + block + out.slice(b + close.length);
    }
    continue;
  }
  if (check) { problems.push(`SKILL.md has no ${open} ... ${close} markers: run node scripts/looks.mjs`); continue; }
  const lines = out.split('\n');
  const start = lines.findIndex((line) => line === HEADS[key]);
  if (start < 0) { problems.push(`SKILL.md has no ${key} table to replace (its header: ${HEADS[key]})`); continue; }
  let end = start;
  while (end + 1 < lines.length && lines[end + 1].startsWith('|')) end++;
  lines.splice(start, end - start + 1, block);
  out = lines.join('\n');
}

// Everywhere else a look is named stays one-to-one with step 2's rows, the looks a person can ask for.
const named = data.looks.filter((l) => l.says);
const names = named.map((l) => l.name);
const or = (xs) => (xs.length < 2 ? xs.join('') : `${xs.slice(0, -1).join(', ')} or ${xs.at(-1)}`);

// The catalog rows: written here, and only inside the charles-skills repo (an installed copy has no catalogs).
const REPO = path.resolve(SKILL, '..', '..', '..');
const catalogs = fs.existsSync(path.join(REPO, '.claude-plugin', 'marketplace.json'))
  ? ['README.md', path.join('skills', path.basename(path.dirname(SKILL)), 'README.md')] : [];
const catalogOut = new Map();
if (catalogs.length && !data.catalog?.includes('{looks}')) problems.push('looks.json needs "catalog", the catalog cell with {looks} where the names go');
else for (const rel of catalogs) {
  const file = path.join(REPO, rel);
  const lines = fs.readFileSync(file, 'utf8').split('\n');
  const i = lines.findIndex((line) => line.startsWith(`| [${path.basename(SKILL)}](`));
  if (i < 0) { problems.push(`${rel} has no row for ${path.basename(SKILL)}`); continue; }
  const row = `${lines[i].split(' | ')[0]} | ${data.catalog.replace('{looks}', or(names))} |`;
  if (lines[i] === row) continue;
  if (check) problems.push(`${rel}'s row for ${path.basename(SKILL)} differs from looks.json: run node scripts/looks.mjs`);
  lines[i] = row;
  catalogOut.set(file, lines.join('\n'));
}

// The hand-written text that names the looks: this script can't write it, so it says what drifted. The README's
// table of looks names every look once, and its count ("twenty-six looks", "the twenty-six below") is theirs.
const drift = [];
const readmeFile = path.join(SKILL, 'README.md');
if (fs.existsSync(readmeFile)) {
  const readme = fs.readFileSync(readmeFile, 'utf8');
  const section = readme.split('\n## The looks\n')[1]?.split('\n## ')[0];
  if (!section) drift.push('README.md has no "## The looks" table');
  else {
    const rows = section.split('\n').filter((line) => line.startsWith('| ') && !/^\| (Look|---) /.test(line)).map((line) => line.split('|')[1].trim());
    for (const n of names.map(cap)) if (!rows.includes(n)) drift.push(`README.md's table of looks has no row for ${n}`);
    for (const n of rows) if (!names.map(cap).includes(n)) drift.push(`README.md's table of looks has a row for ${n}, which isn't a look in looks.json`);
  }
  const ONES = ['', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine'];
  const TEENS = ['ten', 'eleven', 'twelve', 'thirteen', 'fourteen', 'fifteen', 'sixteen', 'seventeen', 'eighteen', 'nineteen'];
  const TENS = ['twenty', 'thirty', 'forty', 'fifty', 'sixty', 'seventy', 'eighty', 'ninety'];
  const n = names.length;
  const word = n < 10 ? ONES[n] : n < 20 ? TEENS[n - 10] : `${TENS[Math.floor(n / 10) - 2]}${n % 10 ? `-${ONES[n % 10]}` : ''}`;
  const count = new RegExp(`\\b((?:${TENS.join('|')})(?:-(?:${ONES.slice(1).join('|')}))?|${TEENS.join('|')})(?= (?:looks|below)\\b)`, 'gi');
  for (const m of readme.matchAll(count)) if (m[1].toLowerCase() !== word) drift.push(`README.md says "${m[1]}" looks, and looks.json has ${word}`);
}
// The description names a few looks ("in one look: a, b and c among others"): each must be a look's name today.
const desc = text.match(/^description:\s*"?(.*?)"?\s*$/m)?.[1] ?? '';
const listed = desc.match(/in one look: (.*?) among others/)?.[1];
if (listed === undefined) drift.push('the description has no "in one look: ... among others" list to check against looks.json');
else {
  const isName = (s) => names.some((x) => x.toLowerCase() === s.trim().toLowerCase());
  for (const piece of listed.split(', ')) {
    if (isName(piece)) continue;
    const at = [...piece.matchAll(/ and /g)].map((m) => m.index).find((k) => isName(piece.slice(0, k)) && isName(piece.slice(k + 5)));
    if (at === undefined) drift.push(`the description names "${piece}", which isn't a look's name in looks.json`);
  }
}

for (const p of problems) console.log(`problem  ${p}`);
for (const p of drift) console.log(`drift    ${p}`);
if (check) {
  const all = problems.length + drift.length;
  console.log(all ? `\nlooks.json: ${all} problems` : `looks.json: ${data.looks.length} entries; tables, catalog rows, README.md and the description match`);
  process.exit(all ? 1 : 0);
}
if (problems.length) process.exit(1);
if (out !== text) { fs.writeFileSync(skillFile, out); console.log('SKILL.md: tables written from looks.json'); }
else console.log('SKILL.md: tables already match looks.json');
for (const [file, t] of catalogOut) { fs.writeFileSync(file, t); console.log(`${path.relative(REPO, file)}: catalog row written from looks.json`); }
if (drift.length) console.log('\nFix the drift above by hand: --check (and scripts/check.mjs) fail until it is gone.');
