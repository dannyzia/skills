# charles-analytics-deep-dive

Turns your subscription app's analytics into a report you can act on: every number against a benchmark from apps
like yours, the leaks ranked by what they cost a month, and what to do first.

```bash
npx skills add LemonFace0309/charles-skills --skill charles-analytics-deep-dive
```

Add `-g` to install it for every project, or copy this folder into `~/.claude/skills/` (Claude Code) or
`~/.agents/skills/` (Codex).

## What it does

- Answers your questions first, in one table: paywall conversion, free trial to paid, when people cancel, revenue,
  ratings, and whether a price test has enough data to call
- Checks what every event really means before using it, freezes one data cut, and reads your store settings (billing
  grace period, retention messages, offers) without changing anything
- Splits the deep work into six angles (activation, the paywall and pricing, trials and billing, acquisition and what
  customers say, trends and data quality, benchmarks and competitors), in parallel when your agent can run subagents
- Puts every finding through a skeptic pass, follows each one to its second- and third-order effects, and ranks what
  to do by dollars a month

It's read-only: it recommends changes and makes them only when you ask afterwards. Give it hours if you want depth;
it plans its time to fit.

## Try it

```text
/charles-analytics-deep-dive go through our analytics and find where we're losing money
/charles-analytics-deep-dive is our $99 vs $199 yearly test ready to call, and what should we test next?
/charles-analytics-deep-dive compare our trial to paid and paywall conversion with apps like ours
```

## Needs

Read access to your event data: a SQL database or warehouse, or exports. It uses your subscription platform's CLI or
API (Superwall, RevenueCat, Adapty), App Store Connect and Google Play when they're connected, and web search for
benchmarks. Python 3 runs its maths (`scripts/stats.py`, standard library only).

## Pairs with

[charles-review-artifact](../charles-review-artifact/) when you want the changes it recommends checked on one page
after they're built.

## Credits

My own ideas.
