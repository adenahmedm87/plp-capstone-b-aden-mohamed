# PesaPulse: Is Silence Really Churn?

**Author:** ADEN AHMED MOHAMED, 1M DEVIS. **Track B:** Fintech and Mobile Money.

## Stakeholder and decision

A hypothetical fintech retention manager must decide whether to commission an
outreach pilot based on inactivity flags, and whether a more complex flag adds
useful information. The project evaluates measurement using real historical
diaries. It does not represent a commissioned engagement with FSD Kenya.

## Business question

When observed mobile use pauses, how often does it resume, and does a rule based
on prior transaction rhythm improve on a fixed 30-day inactivity threshold?

## Analytical questions

1. What data-quality issues would distort a count of mobile activity?
2. How do monthly participation and the spacing of mobile-activity days vary?
3. How does first-observed-use cohort retention change within covered months?
4. How many households do 14-, 30-, 60-day and rhythm rules flag, and how many
   flagged households return within 60 days?
5. Does the rhythm rule reduce household classification errors on a later period,
   and what does the comparison imply for a research pilot?

## Book-inspired hypothesis

The publisher's account of *Portfolios of the Poor* (Collins, Morduch, Rutherford
and Ruthven, Princeton University Press, 2009) describes how financial diaries
reveal the management of irregular cash flows. This motivates testing whether
activity rhythm matters. The book does not supply or validate our classifier.
The prior-gap rule is this project's transparent operational hypothesis, not an
invention of a new statistical method or a proven claim about Kenyan users.

Reference: https://press.princeton.edu/books/ebook/9781400829965/portfolios-of-the-poor-pdf.

## Protocol and success criteria

Both dates and all rule settings are fixed in source code. Calibration cutoff:
28 February 2013. Later holdout cutoff: 31 May 2013. Each uses the preceding
90 days and the following 60 days. At least three prior mobile-activity days,
complete observation boundaries and four observed diary weeks in follow-up are
required. These dates were chosen after checking source coverage; this is a
retrospective, non-preregistered study. No parameter was tuned to holdout labels.

Fixed rules flag recency **greater than** 14, 30 or 60 days. The rhythm rule
uses the 90th percentile of previous inter-activity gaps, bounded between 14 and
60 days. Fewer than five prior gaps triggers a 30-day fallback. Outcome: no
observed mobile-related activity in the following 60 days. Observation eligibility
uses future coverage to evaluate labels, not as a predictive feature.

Success means reproducible results with verified source version, reconciled SQL
and Python, all required analyses present in executed notebooks, and an honest
comparison against the simpler rule. A negative result is a valid result.
Deploying a rule would require provider-level validation, adequate non-return
cases, an agreed cost of missed cases versus outreach, and a randomised pilot.

**Instructor dataset/scope sign-off:** pending. Share this brief with the
instructor; no approval or real stakeholder agreement is claimed.
