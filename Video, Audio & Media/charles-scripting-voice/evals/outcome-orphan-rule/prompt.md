---
runs: 3
max_turns: 10
allowed_tools: [Skill, Read, Glob, Grep]
---
Write what I say in the next reel of my series "Design rule in 30 seconds". I'm talking to camera beside an example web page that changes as I speak, for 20 to 30 seconds. The fixed first line is "Design rule in 30 seconds." and the rule comes straight after it. End on an ask to follow, with no comment keyword. Reply with just the script.

The rule: a line of text shouldn't hold just a single word.

Facts, in no particular order:
- `balance` is a value for headings. It evens out the line lengths.
- The term for the stray word is "orphan". Some typesetters say "widow".
- `pretty` is a value for body text. It stops the last line from holding a single word.
- The setting is `text-wrap` in CSS. Figma's type settings have the same two values.
- An orphan makes the block look uneven and not properly finished.
- On screen: a page with a heading and a paragraph, each with an orphan. Each gets its value, and both orphans disappear.
