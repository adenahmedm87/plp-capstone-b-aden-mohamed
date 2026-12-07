# Ten-minute presentation and code walk-through

Use the eight-slide deck for seven minutes, then switch to the executed notebooks
for three minutes. The following cues are preparation material, not a claim that
a live or recorded presentation has already happened.

1. **0:00–0:40 — Question.** Explain the title in one sentence: a retention team
   needs to know whether silence means a customer has gone. The book inspired
   us to test prior financial rhythms rather than assume every pause is loss.
2. **0:40–1:35 — Main result.** In our later window, 40 households had no mobile
   activity for more than 30 days, yet all returned within 60 days. Name the
   denominator: 176 eligible households. These are historical diary observations.
3. **1:35–2:25 — Data quality.** Explain balances, duplicate candidates and
   nonunique IDs. A recorded entry is not a unique payment. Activity days count
   a household once per date and protect our main analysis from same-day repeats.
4. **2:25–3:25 — Research design.** Show the prior 90-day window and future 60-day
   window. Explain that prior gaps determine the threshold and future dates
   determine only the outcome. The holdout is later in time, not new households.
5. **3:25–4:35 — Rule comparison.** Explain 14/30/60-day rules and the bounded
   90th-percentile rule. Rhythm flags 59, including 19 extra returning households.
   Small outcome counts are withheld. State the negative result plainly.
6. **4:35–5:25 — Statistical meaning.** Compare errors on the same households.
   Exact McNemar is appropriate because outcomes are paired. The error gap is
   10.8 points. A low p-value does not establish usefulness or a causal mechanism.
7. **5:25–6:20 — Decision and impact.** Recommend provider validation, then a
   randomised pilot if justified. KES 190 extra is an illustrative contact-cost
   scenario. There is no measured campaign saving or uplift in this project.
8. **6:20–7:00 — Limits and next evidence.** Historical diaries, selected prior
   users, possible reporting gaps and rare non-return outcomes limit deployment claims.

## Live code: 7:00–10:00

- Open `src/cleaning.py`, `clean_diaries`: explain returned dictionary/log, surrogate
  keys, explicit date parsing and exclusion flags. Show aggregate cleaning output
  in notebook 01. Do not open private raw records on screen.
- Open `sql/queries.sql`, Q4: explain `LAG` inside household partitions and why
  `mobile_days` removes same-day duplication. Show its aggregate result in notebook 03.
- Open `src/analysis.py`, `evaluate_cutoff`: point to prior-history selection,
  threshold calculation and separate future outcome. Show the holdout scorecard
  and explain one denominator. This demonstrates the main logic without rerunning
  a long pipeline during the presentation.

## Likely panel questions

**Why real diaries rather than synthetic PesaPap?** They let us examine a
substantive hypothesis on observed financial behaviour. Access restrictions and
historical sampling limits require more careful publication and interpretation.

**Did you invent a new algorithm?** No. The original contribution is a documented
decision question, a transparent comparison and an honest negative result.

**Why not remove all duplicate IDs?** IDs repeat across nonidentical entries.
Dropping them would lose information. Distinct activity dates answer our question
without pretending to reconstruct unique provider payments.

**What does p = 0.00000381 mean?** Under equal paired error probabilities, seeing
discordance this imbalanced would be very unlikely under the test assumptions.
It does not mean that the rhythm method has a 0.000381% chance of being useful.

**Why not deploy the 60-day rule?** It flags nobody here. Accuracy is dominated
by returners, and non-return outcomes are rare. Deployment needs enough
cases to assess sensitivity and business costs.

**What extra data matters most?** Recent provider observation coverage, verified
account activity, enough non-return outcomes and randomised outreach assignment
to estimate incremental campaign benefit.
