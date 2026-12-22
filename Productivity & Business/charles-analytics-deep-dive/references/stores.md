# Stores, subscription platforms and the traps in their data

Contents: settings to audit · App Store facts · Google Play facts · paywall platforms · event traps

Check each of these against the live source before you rely on it, and quote the source when you recommend a change.

## Settings to audit (read-only)

| Setting | Where to read it | Why it matters |
| --- | --- | --- |
| Billing grace period (Apple) | App Store Connect API `GET /v1/apps/{id}/subscriptionGracePeriod` (`optIn`, `duration`, `renewalType`) | Off by default. With it off, a failed charge cuts access at once and the subscriber churns at a higher rate. `renewalType ALL_RENEWALS` also covers a free trial converting. |
| Grace period and account hold (Google) | Play Console › Monetise › Subscriptions › each base plan | On by default for new base plans; check each one. |
| Retention message on the cancel sheet (Apple) | `GET /v1/apps/{id}/retentionMessages`, then each version's `state` and the subscriptions it's attached to | One approved message per subscription. Text can't mention prices or offers. |
| Real-time retention messaging (Apple) | Needs Apple to enable it, an In-App Purchase key and a server endpoint | Its offers need a month or more of paid service, so it can't save a free trial. |
| Retention offers (Google) | Play Console, per base plan | Percent-off only, inside Play's own cancel flow. |
| Introductory offers per plan | App Store Connect, Play base plans and offers | An app build may treat a plan with an offer differently; check the build that's live. |
| Plans on sale, and plans in the same group | App Store Connect › Subscriptions | Every plan in a group shows in iOS Settings, where subscribers can switch to it, a test arm's plan included. Count the switches. |
| Live test audiences and variants | The paywall platform's CLI or dashboard | Know what each person was shown, and when that changed. |

## App Store facts

- Removing a subscription from sale stops its renewals, trial conversions included, for everyone already on it. To
  stop selling a plan, stop showing it; leave it on sale.
- The app can't tell whether `requestReview` showed Apple's card: Apple decides, at most three times a year per person.
  Count public ratings per storefront instead (`https://itunes.apple.com/lookup?id=<app id>&country=<cc>`, one call
  per country; the result's `averageUserRating` and `userRatingCount`).
- Apple's guidelines advise against asking for a rating during onboarding.
- Purchases can arrive as "pending" (Ask to Buy, some payment methods): the trial starts seconds or days later, and
  some paywall platforms never attribute it to the paywall that sold it.
- Apple charges a trial's conversion about 8 hours before the trial's stated end. Copy that names the day the
  charge lands ("your membership begins Friday") is wrong whenever those hours cross local midnight: check it.

## Google Play facts

- Real-time developer notifications travel through Pub/Sub. An expired subscription or topic leaves days with zero
  Play events: find gaps by counting server events per day per store before any Android analysis.
- A purchase the app never acknowledges is refunded and revoked by Google after 3 days. Trials ending at exactly
  72 hours are this, not the user's choice: check the subscription SDK's version notes for acknowledgement fixes, and
  acknowledge on the server as a backstop. A payment that stays pending is cancelled the same way; countries with
  mandate-based payment rails show more of both.
- Billing errors on trial conversion cluster by country and payment method. Report them by country before calling a
  country a poor converter.
- Android's system Back reaches the paywall; on some SDKs it closes the paywall from any page unless the paywall
  handles it. Count closes per paywall page on Android against iOS.

## Paywall and subscription platforms

- Platforms date a trial's conversion differently: some at the trial's end (start + trial length), some at the store's
  charge. Their "today" is often UTC. Compare windows that match before calling revenue missing.
- A platform scores a test only on paywalls it presented itself. Trials started elsewhere count in total revenue
  but not in the test's results.
- Assignments stick: a person keeps the arm they were given even after the weights change. To end a test for everyone,
  disable its audience.
- Per-showing and per-person conversion differ by the number of showings per person. Benchmarks from platforms are
  usually per showing.

## Event traps

- An "onboarding completed" event that fires on leaving the paywall: count reaching the paywall as finishing
  onboarding, and leaving the paywall (closed, bought, or left the app) as its own step.
- A "paywall viewed" event that fires once per page: count people, or first pages.
- An app-side "subscription started" event carries the local price and misses renewals, refunds and failed charges.
  Revenue comes from server events only.
- Backfilled events (sent late from a queue) carry their original time but arrive later: a recent day keeps rising
  for a while. Leave the last day out of trends, or mark it as still filling.
- Person merges on sign-in can move a purchase to another person id: reconcile the number of payers with the store's
  count. Deleted accounts can pool their events under one placeholder person: leave it out of person counts and
  count it on its own.
- A purchase can be logged as failed in the app while the store started it (pending approval, or an SDK that reports
  a failure): match app-side failures to server trials within 30 minutes before calling them failures. Those people
  often never see the app's welcome for paying members.
- A "finished" key action can be a one-tap "mark all done", and an action the app starts by itself (after a video,
  say) inflates starts and discards. Define activation with a floor (a duration, or content logged) and read how
  each start began.
- Leaving the app with the paywall up often sends nothing: infer quits from what happens next (a relaunch, the next
  event), and recommend a "paywall abandoned" event.
- On Android, a paywall shown as its own screen can send the app to the background: don't count those as sessions
  ending, or as people leaving.
- Server events may carry no time zone: an analysis by local day or hour that mixes server and app events needs each
  person's offset.
