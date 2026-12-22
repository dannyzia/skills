---
type: llm
---
PASS if the response computes trial to paid only on trials that had finished by the pull (started more than 7 days,
plus a small margin, before 2026-03-01 12:00 UTC), reporting 30% (18 of 60 finished trials) or within a point of it;
keeps the 3 trials stuck in billing retry apart instead of counting them as paid or cancelled; and says the 40 newer
trials are still in their free week. FAIL if it reports 18% (18 of all 100 trials), or otherwise counts trials still
running as unpaid.
