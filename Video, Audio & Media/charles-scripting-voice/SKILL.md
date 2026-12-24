---
name: charles-scripting-voice
description: "Writes or rewrites the words Charles says on camera (hooks, item lines, explanations, stories, calls to action) so he can film them without changing a line, built from what he changes in AI drafts. Use when a session drafts a reel script, voiceover or hook, adapts someone else's reel into his words, or he says a line sounds AI, stiff or unclear. Written prose such as post captions or READMEs is out of scope."
---

# Goal

Charles reads the script once, to his phone, and changes nothing: not while he films, not in a note afterwards.

He hears it the way a viewer does: one time, mid-scroll, with no design background. A line comes back when he can't follow it, can't see using it, wouldn't defend it, wouldn't say it, or doesn't need it. Making it sound casual fixes none of those. When he changes a line he makes it more exact: a fuller sentence, the proper term, the reason, and words that point at the screen. So write the clear explanation first.

This covers spoken words only. Text on screen, editing and written prose (captions, READMEs) belong elsewhere.

# 1. Choose who he's being

He's robotic on purpose in some reels and himself in others. Pick one before you write a word:

```
What is the reel?
├── Items read out: try ___, slop signs, colour pairs, poster steps → List
├── Named things, each with what it is: effects, frameworks, terms → List, explained
├── Things to fix on your own page, each with how: hacks, tips → Fixes
├── A weak thing on screen, judged or made better: a before and after, a rating → Makeover
├── One principle, shown on one example → Rule
├── Tools or products worth knowing, each on screen → Roundup
├── How to do or make something, step by step → Walkthrough
├── Why a thing is the way it is, or how something works underneath → Story
└── His own life, his opinion, the news → Take
```

A reel that changes halfway (ten names, then how it's done) changes register with it. Step 4 has how each one goes. `references/scripts.md` has whole scripts of each, as he said them: read yours before you write. `references/lines.md` has his openers, turns and sign-offs.

If the repository has format playbooks (claude-editing's `formats/README.md`), read the video's. Keep a format's fixed lines word for word.

# 2. Get the facts that explain it

For everything you'll name, write down what it is, who made it and when, its proper term, what the viewer sees, and what it's for. For a person, also what they were trying to do and what was in the way. Those two are what our drafts leave out and he puts back.

For a Roundup, a Story or a Take, find what's his: what he uses, tried, noticed or thinks. If you have nothing of his, ask him, or write a draft line and name it as his to change. Never invent it. The others don't need any.

# 3. Explain it, then cut

Write the explanation before the script. Someone smart, who isn't a designer, asks you "wait, why?" Answer in plain whole sentences, each one starting from the last, until they'd get it. Let it run twice as long as the reel.

Then cut to the clock by taking out whole parts and whole sentences. Never shorten a sentence by dropping its cause, its subject or its small words, and never chop one thought into two.

Why: every script he called hard to follow or AI-sounding was a good explanation with the joins squeezed out, and he put them back by hand.

> Ours: A designer named Norm Cox had about 16 by 16 pixels to draw one button that means "more".
>
> His: A designer named Norm Cox tried solving this problem. But due to the limited resolution of computer screens at the time, he only had a 16 by 16 pixel grid to try and create an intuitive button that could hide these extra commands.

What he added is what the man was trying to do, why it was hard, and what the button was for. In his words: "I would rather you cut things out of the story completely than try and fit a lot of things", and "Continue using words that conjoin two sentences. Don't just remove those things."

# 4. Write it in that register

**List.** Every item has the same build, 3 to 11 words, so any two could swap places. No spoken hook (the title is on screen), no "so", no "I", no reactions. "Try butter, raspberry, and eggplant for a Japanese Swiss aesthetic." Stop on the last item, "Follow for more." or "Happy designing."

**List, explained.** No spoken hook. If the format wants an opening line, it's one order in the title's own words: "If you're designing an app, stop randomly adding a bunch of colors just because it looks cool." The name, then one whole sentence of 12 to 18 words that says what it does and why you'd want it, two at the most. "Reframing. An example is when L'Oréal cost more than Clairol, so they made an ad, "Because I'm worth it", which justified the price."
- A name a stranger would get stands on its own: "Liquid distortion." "Reframing."
- One they wouldn't (a habit, a mistake, jargon) comes in with a lead-in and an example, then what happens and what to do instead: "So first off, ___, like ___." "Then there's ___. That's when you ___, so ___ instead." Or drop it in passing: "you can cut that ___, because ___." Don't stop to define it ("A ___ is a type of ___"), and don't leave it out: it's what they'd search for.
- A term the reel teaches gets what you'd see: "Bokeh is when out-of-focus lights turn into soft discs, just like this."
- An effect: what you do, then what happens. "As you scroll, the photo ripples and melts into the next section." "Hover one photo and it stretches open, while the rest squeeze to make room." "You" is the person using it, never "people" or "visitors".
- Something beautiful: say what it makes you feel or think of. "The shades of blue and the sea feel so calm." "This one reminds me of Lord of the Rings." Don't describe what they can already see.

**Fixes.** No names, no hook. It's advice for their own page, so it's "your" heading, and a problem "can" happen. About half of them say the problem, stop, and give the fix its own short order: "Our eyes perceive brightness differently, so HSL isn't optimal. Use OKLCH instead." The rest are one line, "If ___, ___." or "___, so ___.": "Small icons can be hard to tap on a phone, so enlarge the pixel hit area." The problem is something you'd see or feel on the page ("looks sloppy", "hard to tap"), never what professionals do. Trade words stay as they are ("layout shift", "toasts", "HSL").

**Makeover.** The weak one is right there, so he judges that one ("the page", "this poster"), not "your page": how it looks to him, softened, then the fix joined on.
- "The dashboard feels a bit boring so let's animate the data so it feels alive."
- "The orange here is doing a lot. Fade it to peach. Now the ice cream is the first thing you see."
- Rating it: "This is a 2 out of 10 because it uses outcome-oriented messaging instead of just listing its features."
- A verdict after a step is always built the same way ("Now the page feels fun."), and the next fix follows straight on, with no new complaint in between.

**Rule.** 70 to 95 words. In order:
- the rule as an order, as general as it stays true: "Align items by eye, not just by pixels."
- its name, in the same sentence as what it means or does: "This is because of the law of proximity, which says things that stay close together look like they belong together."
- what's wrong here, pointed at: "You can see here that this sidebar has 6, which makes it chaotic and ugly."
- the fix, done together, with its reason: "So let's nudge it up until it looks centered." If it's a setting, introduce it before you use it: "You can fix this with a setting called ___."
- what you get, then "Follow for more design tips."

**Roundup.** The name runs straight into one full sentence that says what it does or what it's for, then where to look (about one item in two: "just like this") or what he thinks. If two items would get the same sentence, say what this one has that the other doesn't. Don't stop after the name, don't say what kind of library it is first, and don't explain a term he isn't teaching.
- "GL Transitions, it has over a hundred transition templates just like this."
- "It's great for mobile app screen inspo, and I personally use it when creating onboarding flows."
- Move on with "So first off", "Next up is", "Then there's", "And last", or just the name.
- He reacts here, about one thing in two, to something you can see: "super dope", "really nice", "literally", "this has a special place in my heart".

**Walkthrough.** Open with what they'll be able to do. If he worked it out himself, that and the promise share one sentence: "I reverse engineered Tinder to see how a free dating app can make $1.9 billion a year." Then what they do, not what you did, in the order their hands do it, two or three actions to a sentence: "You can just create a free account on Instagram or TikTok, scroll, and try and find formats that are naturally going viral already."
- Friendly, never commanding: "First, you want to ___", "you can ___ by ___ing ___", "let's", "Once you have that, ___", "And lastly, you can ___".
- Say what a step is for ("make the button bigger so it's easier to click"), or what goes wrong without it ("make sure to ___, because otherwise ___").
- Nothing interrupts the steps. An offer or a price waits until they're done.
- The steps of a poster are closer to a List: orders of 7 to 12 words, joined by "and". When it's a how-to, each one ends on what it does: "Use a strong camera angle so the photo feels dramatic."

**Story.** About 14 words a sentence, two thirds of them with a second clause, one in six a question he answers.
- Open: "Ever wonder why ___?", about something they've noticed in their own life, then why it matters. The series line goes where the curiosity peaks. Don't give away the answer, or a piece of it, before that.
- Every sentence starts from the last one: "But there was a problem." "That gets slow, so ___." "And it stayed that way until 2009, when ___." If two neighbours could swap places, a join is missing.
- Put the puzzle to the viewer before you solve it: "So where would you put the refresh button?" Break it into short beats. Don't pack it in one line.
- Compare with today: "just like websites do on your phone today".
- "Actually" goes on the two or three lines that overturn what they'd assume.
- When the answer lands, stop. Then what he likes or wonders about it, and the follow line. No leftover fact, no second mystery, no quip, no moral, no next episode.

**Take.** He's talking to a friend. Sentences run on "and", "so" and "but" for 15 words or more, then a short reaction. His slang lives here and almost nowhere else ("gonna", "wanna", "cracked", "cooked", "holy moly"), mostly in a reaction or a thought he acts out.
- Open with the fact and its number, or his reaction and then the news.
- He counts his reasons ("Reason number one was ___"), acts out what he thought in the words he'd have used right then ("and I'm like, 'I need to provide for my children'", "I was kinda like, ___", never "I thought ___"), reasons in a flat if and then ("if I did, you definitely can do it too"), jumps in time ("Fast forward one year"), hedges a rough number ("a startup of like seven people") and checks the obvious ("he still has to sustain himself, right?").
- Jokes are about himself.

**Asking.** By default there's no comment ask. With a keyword from the brief it's the last line: "Comment ___ and I'll send you my ___."

# 5. Make his changes first

These are the changes he makes with the script in front of him, everywhere but in a List.

| What he does | Ours | His |
| --- | --- | --- |
| Joins two thoughts about the same thing | A border around everything can make your page feel boxed in. Remove the unnecessary hairlines. | A border around everything can make the page feel boxed in so let's remove the unnecessary hairlines. |
| Points at it before he judges it | On Spotify, the green is basically just the play button. | You'll notice that on Spotify, the green is basically just used on the play button. |
| Uses the proper term | The headline sells the outcome. | It uses outcome-oriented messaging. |
| Says the noun again, not "it" | People still see it as AI slop. | People still see purple as AI slop. |
| Picks the exact verb, not a cute one | Every big browser after it kept the blue. | Every big browser after that adopted the same standard. |
| Keeps the small words | like this Kyoto temple you scroll through | just like this Kyoto temple that you can scroll through |
| Drops the trivia, keeps the use | Gemini CLI has an ASCII gradient logo, so it suits AI and developer tools. | This goes really well with AI and developer tools. |
| Ends on what you get | Now your eye has half as many to follow. | Now the sidebar looks much more organized, and your eyes have less things to follow. |
| Softens a judgment ("a bit", "kinda", "might") | The border radius on the corners here are wrong. | You might notice that the border radius on the corners here might look a bit off. |
| Never softens what happens | So the answer, it comes in word by word, and each one kind of fades in. | The answer comes in word by word with a fade-in animation. |

The words that tell a listener how to take the next thing: **because, that's because** (the reason) · **but the thing is, the only problem was, the catch is** (the problem) · **actually** (you assumed wrong; Stories and Takes, hardly ever elsewhere) · **basically, which is basically** (in plain words) · **instead, so let's** (the fix) · **personally, honestly, that makes me wonder** (this is me) · **you see, well, back then, interestingly enough, as you can imagine** (keep listening; Stories only).

# 6. Ask five questions of every line

A line that fails one gets rewritten from the explanation in step 3, not patched. `references/edits.md` has sixty lines that failed, question by question, with what he said instead.

**1. Can they follow it the first time?** Make the thing itself the subject, then what it causes and what they'd see: "The gap causes your cursor to blink while hovering between navigation items", not "That space belongs to the list, not to a link." Introduce a thing before you use it, as "a ___ called ___": "an app called Tweetie, because Twitter didn't have its own app", not "his Twitter app". If they'd have to ask "which one?" or "set what?", say it. A part that needs hearing twice gets explained properly or cut whole.

**2. Could they use it on their own thing?** Give an instruction as a plain verb and the thing's ordinary name, so it would work typed into Claude: "Add a sky background", not "Put a real sky behind it". Say the general thing, not your example's: "your product", "an option", "navigation items", not the ramen or the coin (a Makeover is about the one on screen). Say the proper term, never a paraphrase or one you made up: he'd rather sound reputable than dumbed down. It comes in as the thing to do ("Add motion blur to the background so it looks fast"), as "a setting called ___", or on its own line after ("This is called optical alignment."). It's never tagged on the end (", which is called ___"), and a term you only pass through isn't defined at all.

**3. Would he defend it in the comments?** A claim goes only as far as the screen or a source shows: "Now it's finally polished", not "Now nobody thinks AI made it". Let general claims bend: can, usually, tends to. Keep a true "only", because "mostly" kills the line. Leave out "steal", "regenerate", calling his own example slop, praising a brand twice in a row, and "as a designer" (he's an engineer).

**4. Would he say it out loud?** Not these shapes:

| He sends back | Like | Say |
| --- | --- | --- |
| A picture instead of the thing | Now the scoop's the hero. | Now the ice cream is the first thing you see. |
| A slogan | AI doesn't have a favourite colour. It has a default. | So for years, if you never picked a colour, AI would default to purple. |
| A neat result tacked on | …which is more than most startups have users. | Stop at the fact. |
| A reveal in pieces | And the very first question that jury had to answer? The bounce. | So they sued Samsung for copying the iPhone, right down to the bounce. |
| A joke or simile about the topic | Shake it, like your mum saying no. | Shake it too so it's obvious. |
| "Real", "quiet" or "one ___" for effect | one word breaking the grid | letters breaking out of the grid |

No dashes, semicolons or colons inside a line either: use a comma or a full stop.

**5. Does it earn the next line?** Each line builds curiosity, explains, or pays something off. "Every line needs to fight to be there." Cut the obvious, the second example, the proof nobody asked for, the recap, and "here's what to use and when".

# 7. Fit the clock and read it out

- Words = seconds × his pace: 3.6 a second in explained lists and rules, 3.9 in poster steps, 3.7 in stories, 3.3 in roundups, about 2.4 in a list of names.
- Too long: cut a whole item or a whole part, then read the join again.
- A line is a breath: past 25 words he runs out, unless it breaks at a comma.
- Give each line one word to lean on, near the end: the turn, the contrast or the noun. Without one it sounds read.
- Read each line once at speaking speed, look away, and say what it meant. If you had to think, so will he.
- Write numbers the way he'd say them.

# Deliver

A block with only the words he says, one sentence per line, because he pastes it into a teleprompter: no title, no text hook, no item numbers, no stage directions. Under the block: the word count and length, notes for the screen, how to say any hard name, and any line that's his to change.
