# Metrics: the person table, definitions and formulas

Contents: the person table · definitions · maturity rules · per-viewer money · price tests · lever value · SQL shape

## The person table

One row per person, pulled once at the cut. Columns, with what each must mean:

| Column | Meaning |
| --- | --- |
| `person_id` | The stitched person (after sign-in merges). Never a device id when a person id exists. |
| `platform`, `country` | From the first app event that has them. Country from the store event wins for money. |
| `first_seen`, `installed_at` | First app event; the install event. They differ for reinstalls and backfilled events. |
| `onb_start`, `onb_max_step`, `paywall_first`, `paywall_first_placement` | The first time each happened. |
| `price_page_at`, `store_sheet_at` | Reached the page with the price; opened the store's purchase sheet. |
| `variant` | The test arm from the paywall platform's own event properties, never a guess from sign-up time. |
| `trial_at`, `trial_product`, `trial_store`, `purchase_at` | From server-side store events only. |
| `cancel_at`, `cancel_reason`, `uncancel_at` | Cancel means auto-renew turned off; the trial or period still runs. |
| `converted_at`, `billing_issue_at`, `expired_at`, `expiration_reason`, `refunded_at` | Server-side. |
| `gross_usd`, `proceeds_usd` | Sums of money events: purchases, conversions, renewals, product changes, refunds (negative). |
| `activation_at`, `activations` | The product's key action (a first workout, lesson, export) and how many. |
| answers (`goal`, `experience`, `age_band`, `source`, …) | Onboarding answers, one column each. |
| `notif_answer`, `rating_asked`, `rating_answer`, `active_days`, `last_seen` | For the drivers and retention. |

Exclude staff, test, sandbox and reviewer accounts with the project's own rule, inside the query, so no extract holds
them.

## Definitions

| Metric | Numerator / denominator | Notes |
| --- | --- | --- |
| Install → paywall | People who saw the first paywall / installs | Per platform. |
| Paywall → trial or purchase | People who started a trial or bought within 1 h of their first paywall view / people who saw it | Per viewer. Also per placement (onboarding, a later gate, settings): later placements convert differently. |
| Per showing | The platform's conversions / its paywall showings | Label it. Benchmarks from paywall platforms are usually per showing. |
| Store-sheet back-out | Opened the store sheet without a trial or purchase in 10 min / opened it | Per plan. Then: what did they do next (other plan, retry, nothing)? |
| Trial → paid | Converted / finished trials | See maturity. Billing retry reported separately. |
| First-hour cancel | Cancelled within 60 min of the trial start / trial starts | The share of all cancels that are first-hour is a different number: say which. |
| Paid per install, money per install | Payers or gross / installs, mature cohorts only | Gross and after fees. |
| Money per paywall viewer | Gross or proceeds / viewers, mature cohorts | The decision metric for paywall and price tests. |
| Ratings per 100 installs | Public rating count / installs over the same span | Per store. |

Fees: proceeds are what the store pays out. Apple and Google take 15% under their small-business programs and from
the second year of a subscription, 30% otherwise; prefer the proceeds the store reports over a computed fee.

## Maturity rules

- A trial is finished once `trial_at < cut − (trial length + 2 h)`. The 2 hours cover stores charging a few hours
  early or late.
- Money per install and per viewer: cohorts whose install is older than trial length + 2 days.
- Monthly retention: a cohort is mature for month 2 once its first renewal date + 3 days has passed (billing retry
  resolves in days).
- Never compare a young cohort's rates with an old one's without saying the young one is still moving.

## Money per viewer for an arm

```
money per viewer = Σ over plans [ trials_per_viewer(plan) × trial→paid(plan) × value(plan) ]
                 + purchases_without_trial_per_viewer × value
value(yearly)    = proceeds of one year
value(monthly)   = monthly proceeds × months kept (unknown early: show 1, 3 and 6)
```

Unfinished trials take the arm's own observed trial → paid for that plan. Show the answer with that rate ± its
interval.

## Price tests

- Balance first (platform, country, top segments). Then money per viewer per arm, with
  `scripts/stats.py pricetest` (Beta posteriors per rate, resampled; reports the ratio, its interval and
  P(challenger > control)).
- Tie point: solve for the challenger's yearly trial → paid that makes money per viewer equal. Compare with its
  observed interval.
- The cheaper arm's real effect is usually a mix shift (monthly buyers moving to a cheaper yearly plan), not new
  buyers: compare total payers per viewer and the yearly / monthly mix per arm.
- Sample size for a rate difference: `scripts/stats.py samplesize p1 p2` (two-sided, α 0.05, power 0.8).

## Lever value

For each lever, dollars a month from one more percentage point at today's traffic:

```
$/month = (people reaching the lever per month) × 0.01 × (downstream conversion to paid) × (value per payer)
```

- People per month: from the last 7 days × 30, not the launch average.
- Downstream conversion: the observed rates after the lever (e.g. trial → paid for a paywall lever).
- Value per payer: blended first-year proceeds by plan mix; say if renewals are excluded.
- Run `scripts/stats.py lever --json levers.json`. Rank by $/month × how likely a realistic change is.

## SQL shape

One query, aggregated per person with `min(...) filter (where ...)`, inside a read-only session:

```sql
set session characteristics as transaction read only;
\copy (
  with base as (
    select * from events
    where occurred_at < '<cut>'
      and environment = 'production'
      and person_id not in (<excluded people>)
  )
  select person_id,
         min(occurred_at) filter (where event = 'App Installed')                      as installed_at,
         min(occurred_at) filter (where event = '<paywall viewed>')                   as paywall_first,
         min(occurred_at) filter (where source = 'server' and event = 'Trial Started') as trial_at,
         sum(price_usd)   filter (where source = 'server' and event in (<money events>)) as gross_usd
         -- one line per column above
  from base group by person_id
) to '<extract folder>/people.csv' with csv header
```

`filter` keeps it one pass over the events. Write answers to a second extract with the same `person_id`.
