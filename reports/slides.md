# PesaPulse: readable companion to the eight-slide presentation

**ADEN AHMED MOHAMED | 1M DEVIS | Track B**

The complete visual deck is [slides.pdf](slides.pdf), containing eight slides.
This companion makes its story and numerical evidence readable without a PDF
renderer. Rehearsal timings and the three-minute code demonstration are in
[presentation_notes.md](presentation_notes.md).

## Slide 1 - Is silence really churn?

A hypothetical retention manager must decide whether a pause in mobile-money
activity justifies outreach. The publisher's account of *Portfolios of the Poor*
motivates testing irregular financial rhythms. It does not prescribe our method.
The question is whether a prior-rhythm rule improves on a fixed 30-day cutoff.

## Slide 2 - A 30-day pause does not establish churn

At 31 May 2013, 176 households meet the evaluation criteria. The fixed 30-day
rule flags 40 households, and all 40 have observed mobile-related activity in
the following 60 days. This is a selected historical diary sample, not a current
provider customer base or an estimate of national churn.

## Slide 3 - Audit before interpreting activity

The source contains 483,949 diary entries from 298 households, with 3,060 exact
duplicate candidates. Entries include balances and research gifts. Repeated
source identifiers cannot serve as primary keys. The cleaning pipeline retains
ambiguity flags, creates surrogate keys and counts distinct household/date pairs,
producing 6,788 mobile-activity days across the source period.

## Slide 4 - Keep prior history separate from future outcomes

Use 90 days of prior history to calculate recency and rhythm; observe return in
the next 60 days. Compare a calibration cutoff of 28 February 2013 with a later
cutoff of 31 May 2013. Rhythm uses the prior-gap 90th percentile, bounded at
14-60 days, with a 30-day fallback when fewer than five gaps exist. Observation
boundaries and at least four follow-up diary weeks assess label coverage only.
The protocol is retrospective, not preregistered, and households can appear in
both periods.

## Slide 5 - The more complex rule adds 19 returning flags

The rhythm rule flags 59 households in the later-period evaluation, all of whom
return. The fixed 30-day rule flags 40, all of whom return. The additional 19
flags do not improve this comparison. Other small outcome cells and their
complementary counts/rates are withheld from public outputs.

## Slide 6 - Compare errors on the same households

Rhythm increases equal-cost classification error by 10.8 percentage points.
A 10,000-resample household bootstrap gives a 95% interval of 6.3-15.3 points.
The two-sided exact paired McNemar p-value is 0.00000381. Reject equal paired
error probabilities under the test assumptions; this does not establish causation,
deployment usefulness or national representativeness. Rare non-return outcomes
limit detection-sensitivity assessment.

## Slide 7 - Validate before spending on outreach

Do not deploy the rhythm rule from this study. Separate inactivity from observed
return, validate with recent provider records and sufficient non-return cases,
then consider a randomised outreach-versus-no-contact pilot. At an assumed
KES 10 per contact, 19 extra flags would cost KES 190 per evaluation batch.
That is an illustrative scenario, not actual campaign cost, savings or uplift.

## Slide 8 - Limits and next evidence

Historical self-reported household diaries can combine multiple people and
providers. Gaps in reporting can resemble inactivity; eligibility selects prior
users with follow-up coverage. First observed use is not signup. Validate on
recent, appropriately governed provider data before recommending targeting.
Public results suppress small groups and contain no household histories.

**Source for all slides:** FSD Kenya, Digital Divide Data and Bankable Frontier
Associates, *Kenya Financial Diaries 2012-2013: All Transactions*, V2.0,
https://doi.org/10.7910/DVN/JF8YST, accessed 6 December 2026. Research-use terms
apply. The book motivation is based on its publisher's account.
