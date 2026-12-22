# Benchmarks: where to find them and how to use them

Contents: how to use a benchmark · sources · anchor numbers (re-verify) · published tests

## How to use a benchmark

- Match the segment: category, price tier, trial length, platform, region, and the paywall's placement. A Health &
  Fitness median says little about a premium-priced app's trials; a per-showing paywall rate says little about a
  per-person one.
- Cite the source, its year and its sample. Re-verify any number older than a year, and any you can't find in the
  primary source (a blog quoting a report is not the report): mark it "unverified" or drop it. Reports print
  the same metric two ways on different pages; quote the one with its definition next to it.
- Write the gap in dollars: "trial → paid 22% against 28% for high-priced apps: 6 points × <trials a month> ×
  <value per payer> = $<n> a month".
- A benchmark is a prior, not a target. A high step upstream lowers the next one (a paywall that starts more casual
  trials gets a lower trial → paid), so judge on money per viewer, not on one rate. When the app beats a benchmark,
  say what it does differently, so nobody "fixes" it.

## Sources, most useful first

| Source | What it's good for |
| --- | --- |
| [RevenueCat, State of Subscription Apps](https://www.revenuecat.com/state-of-subscription-apps) (yearly) | Install → trial, trial → paid by trial length, price, store and region; cancellation timing; refunds; renewals; money per install by day 14 and 60 |
| [RevenueCat, renewal rates by category](https://www.revenuecat.com/blog/growth/average-subscription-renewal-rates-by-app-category) | First monthly and yearly renewal medians and quartiles |
| [Adapty, State of In-App Subscriptions](https://adapty.io/blog/mobile-app-monetization-2026/), [Paywalls](https://adapty.io/state-of-paywalls/), [Onboarding](https://adapty.io/state-of-onboarding/) | Paywall view → trial by category and region, how many views it takes to buy, onboarding completion, which tests win |
| [Superwall, State of App Monetization](https://superwall.com/blog/state-of-app-monetization-2026) and its case studies | Paywall conversion per showing by paywall type, abandoned purchase sheets, abandon offers, published price tests |
| Apple's and Google's own docs and talks | What grace periods, retention messages, win-back offers and rating prompts do, and their rules |
| Competitors' store listings (`https://itunes.apple.com/lookup?id=<id>&country=us`, the Play listing) | Prices, trial lengths, rating counts, positioning: read them live |

## Anchor numbers (2025–2026 reports; re-verify before use)

| Metric | Benchmark | Source |
| --- | --- | --- |
| Trial → paid, Health & Fitness | median 37.7%, top quarter 51.4% | RevenueCat 2026 |
| Trial → paid, Health & Fitness, US | 33.3% | Adapty 2026 |
| Trial → paid, 5–9 day trials (all apps) | 37.4% | RevenueCat 2026 |
| Trial → paid, high-priced vs low-priced apps | 28.4% vs 47.8% | RevenueCat 2025 |
| Trial → paid, App Store vs Google Play | 32.6% vs 32.5% | RevenueCat 2026 |
| Trial → paid, North America vs India and Southeast Asia | 34.2% vs 15.2% | RevenueCat 2026 |
| Share of 7-day trial cancellations on day 0 | 39.8%; 64% by the end of day 1 | RevenueCat 2026 |
| Trials cancelled within 1 h / 24 h (all apps) | 32% / 44% | Adapty 2026 |
| Install → trial, Health & Fitness | 6.9%; North America 7.1%, top quarter 15% | RevenueCat 2026 |
| Install → paid, Health & Fitness | 2.9%, top quarter 6.2%; iOS 3.5%; hard paywalls 10.7% | RevenueCat 2026 |
| Money per install by day 14, Health & Fitness | $0.48; hard paywalls $2.32, top quarter $4.50 | RevenueCat 2026 |
| Android money per install against iOS, same app | about 38–40 cents per iOS dollar | RevenueCat 2026, Superwall 2026 |
| Onboarding paywall, trial or purchase per showing | multi-page 12.4%, single-page 9.1% | Superwall, May 2026 |
| Paywall view → trial, Health & Fitness, any placement | US 5.7%, Europe 2.9% | Adapty 2026 |
| Store purchase sheet opened then abandoned | about 7 in 10 (57% at top apps) | Superwall 2026 |
| Buyers who buy on their first paywall view | 60% of all apps; 40% in fitness | Adapty 2026 |
| Revenue from paywalls after the first | 38% | Adapty 2026 |
| Onboarding completion per start | median 79.4%, Health & Fitness 65.1%, 21+ screens 62.8% | Adapty 2026 |
| Yearly share of fitness subscriptions sold | 67–68% | RevenueCat 2025–2026 |
| Typical Health & Fitness prices | $39.94 a year, $9.99 a month | RevenueCat 2026 |
| First monthly renewal, Health & Fitness | median 57% (quartiles 46–68%); high-priced 51% | RevenueCat 2026 |
| First yearly renewal, Health & Fitness | median 25% (quartiles 16–37%); 35% of yearly cancellations come in month 1 | RevenueCat 2026 |
| Refunds, Health & Fitness | 4.7% (2024 data); high-priced apps 4.5% | RevenueCat 2025 |
| Billing recovery | 90% of Apple's recoveries within 28 days; grace period + account hold took Google's from 10% to 33% | Apple Tech Talk 2024; Android Developers Blog 2019 |
| Apple cancel-sheet retention message | median save 17%; offers taken 1.1%; no measurable drop in cancellation rates | RevenueCat, Oct 2026 |
| "Enjoying the app?" prompt, fitness | 75% yes; 95% answer | Apptentive (2020–21 data, old) |
| Ratings on Google Play, Health & Fitness | 1 per 123 installs (lifetime) | GetAppNiche, Aug 2026 |

## Published tests worth knowing

- Raising a yearly price by half: conversions fell 19% and proceeds per user rose 25% (Superwall, BuyBye case study).
- Higher prices start more trials and convert fewer of them, renew less and refund more, and still earn far more per
  payer (RevenueCat 2025–2026). Price tests raise conversion in 28% of tests but lifetime value in 46% (Adapty).
- Yearly first, monthly behind "See all plans": yearly share 60% → 75–80% at a creator fitness app (RevenueCat Sub
  Club, Sep 2026); +15–20% yearly take-up at Mojo.
- The other way round: showing every plan instead of yearly alone raised first conversions about 10%, cut yearly 30%
  and raised churn 57% (RevenueCat, Dark Noise). Judge such tests on money per viewer over 35+ days.
- Abandon offers (a one-time offer when the store sheet is closed): about 11% of attributed proceeds where used
  (Superwall 2026). Check the store's current review rules on a second purchase flow before building one.
- A cheaper arm breaks even only with roughly price-ratio more payers (half the price needs about twice the payers),
  before counting renewals.
