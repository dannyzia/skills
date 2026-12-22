# The deep angles, and the brief each subagent gets

Contents: the brief template · 1 activation · 2 paywall, pricing, countries · 3 trials, cancels, billing, forecast ·
4 acquisition, content, voice of the customer · 5 trends and data quality · 6 benchmarks and competitors

Each angle ends in the same report shape, so the synthesis can rank findings from all six on one scale.

## The brief template

Send every subagent this, filled in, word for word. It knows only its brief.

```
You are one of six analysts doing a deep, read-only analysis of <app>'s analytics, to find second- and
third-order insights beyond a first pass. Your angle: <ANGLE>.

Context: <what the app is, its plans and prices, trial length, paywall placements, launch date, traffic now>.
Read first: <FINDINGS.md path> (the first pass). Don't redo it; go deeper.
Data cut: everything as of <cut UTC>. Extracts <paths> are at that cut. New queries bound events with
occurred_at < '<cut>'. A trial is finished once trial length + 2 h has passed before the cut.
Access: run SQL only through <read-only wrapper>. Exclude <the project's exclusion rule>. Event meanings:
<tracking plan path>; read the code that sends an event before trusting it. Other sources (read-only
commands only): <platform CLI>, <store API>.
Files: write only under <deep/<angle>/>, which git ignores. Person ids only; never names, emails or quotes
that identify anyone.
Rigour: n and 95% intervals (Wilson for proportions); n under 30 is directional; compare within platform
and period (breaks: <list>); adjust for mix and cohort age; separate correlation from causation and name
the experiment that would settle it, with its sample size.
Never change data, settings, code or anything outside your folder. Don't commit, contact anyone or publish.
Final message = your report, also saved as REPORT.md in your folder: the 5–12 findings that matter most,
ranked by money, each with the number, n, interval, how it was computed (file), the second- and
third-order implications, confidence, and a recommendation or experiment with its expected effect and
$/month at today's traffic. Then dead ends (checked, nothing there) and data gaps, each with its fix.
Plain words, no shorthand.
```

## 1. Activation and engagement

- What predicts the key action in the trial (and for free users): onboarding answers, notification permission, the
  trial's local start hour and weekday against the days they said they'd use it, the first session (what they
  opened, watched, skipped), opening the core feature and leaving without finishing (how far they got).
- Dose and threshold: 0, 1, 2, 3+ actions in the trial → paid, within plan and platform. Does the second matter more
  than the first?
- Where they quit inside the core action (step, minute, item), and what's at that spot.
- Payers who never activated: how many, what they do, and their risk at the first renewal or as a refund.
- Retention curves (day 1, 3, 7, 14) by plan status: free, trial, cancelled trial, payer.
- Turn it into a first-72-hours plan: which moment, which message, to whom (only those who haven't activated), the
  expected lift and what 10 more points of activated trial users are worth a month.

## 2. The paywall step by step, pricing and countries

- Each page's drop-off by segment (country, age, experience, source, device, test arm), time on each page, which
  questions and reviews people open, the plan picked and what it predicts.
- The store sheet: back-outs by plan, country and local price; what people do after backing out.
- Re-entry: of those who leave the first paywall, how many come back, through which placement, how soon, and how many
  convert; the share of revenue from second or later views; the size of a second paywall moment after activation.
- Countries: conversion, trial → paid and money per viewer for the top 15, per platform; payment failures by country;
  what regional prices or no trial in a country would do, with the evidence and the risk.
- A price test as a mix effect: did a cheaper arm change who buys, the plan mix, sheet back-outs, early cancels?
- Platform gap: split the difference between platforms into page drop-offs, country mix and store-sheet behaviour
  (shift-share), so you know how much is fixable in the paywall.

## 3. Trials, cancellations, billing and the forecast

- Cancellation hazard by hour and day, by plan, platform, country, reminder setting and activation; what people did
  in the app before a first-hour cancel.
- Cancelled but still using it: how many, how active, whether they come back; size a win-back for them within what
  each store allows.
- Billing: failed charges by country, store and plan; recovery so far; what grace periods recover (benchmarks); store
  cancellations of payments that never completed.
- Refunds and early paid cancels; the first monthly renewal: when it lands and what to expect.
- Revenue: daily gross and proceeds, a 30 / 60 / 90-day forecast with scenarios (traffic falling, flat, spiking;
  conversion as now and improved; tests ended), run-rate, and lifetime value per install by platform and country with
  intervals.
- The lever-value table ([metrics.md](metrics.md)), with its assumptions stated. The synthesis ranks by it.

## 4. Acquisition, content and the voice of the customer

- Installs and payers over time against each content post or campaign: which brought installs, which brought payers,
  the lag from post to install (judge a post at 48 hours), and the organic baseline under the spikes. Saturation: are
  the same plays bringing fewer installs over time?
- What kind of post works per play: the product on screen early, length, format, caption call to action. Hour-level
  matching can't separate posts that go up together; a link per post can.
- Saturation: installs per 1,000 plays of posts that mention the product, by week, and the installs no post explains.
  Falling while plays hold means the existing audience is used up, and growth has to come from people who don't
  follow yet (collabs, formats shown to non-followers, search and long-form).
- Self-reported source against attribution and timing: how often people name the wrong channel, and which channels
  the question is missing.
- Source × segment, mix-adjusted: is a channel's value its audience or its intent?
- Referral programs and partner codes: do the links survive install and first launch?
- Store listings: impressions → product page → install by source and search terms where the console's reports can be
  read; ratings pace per store and country; where each store's ask sits.
- The voice of the customer: store reviews (low stars first), feedback forms, cancel reasons and notes, questions to
  support or an in-app assistant, paywall questions opened. Rank the top 10 themes by how many people and by money.

## 5. Trends, cohorts and data quality

- Every funnel step daily and by install cohort, per platform, with breaks marked: what moved once mix is held
  constant, and where the trajectory points for the next 30 days.
- Each app version's effect on the funnel and on errors; people stuck on old versions.
- Day-of-week and hour-of-day effects on installs, trials, early cancels and activation, in local time.
- Data quality, each with evidence and its effect on the first pass's numbers: events that mean something other than
  their name, duplicates, split or wrongly merged people, server against app counts, your database against the
  paywall platform's, gaps in store notifications, test traffic leaking in, missing properties, time zones.
- What isn't measured and should be, ranked by decision value, with the exact event and properties to add.

## 6. Benchmarks and competitors (web)

- Re-verify the benchmarks the first pass used against primary sources, then widen: install → trial, paywall → trial
  by placement, trial → paid by trial length, price and platform, day-0 cancel share, plan mix, hard versus soft
  paywalls, published price tests, regional pricing results, refund rates, grace-period and retry recovery, cancel
  saves, win-back take-up, month-2 retention, rating prompt response.
- Competitors in the same niche: prices (yearly, monthly, lifetime), trial length, paywall shape, ratings and counts on
  both stores, positioning, growth tactics. Public data only; never sign up or buy.
- Output: a benchmark table with the app's number beside each and a verdict, the competitor table, where the app's
  price sits, and ten ideas worth testing, each with its source.
