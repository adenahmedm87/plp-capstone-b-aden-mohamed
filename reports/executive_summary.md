# PesaPulse: Is Silence Really Churn?

**ADEN AHMED MOHAMED | 1M DEVIS | Track B**

## Big Idea

Validate what an inactivity flag means before using it to target a retention
campaign. In this historical diary sample, all 40 households flagged by a 30-day
rule returned to observed mobile-related activity within the next 60 days.
A rule based on prior transaction rhythm flagged 59 households and did not
improve the comparison. The original hypothesis did not survive the later-period test.

## Key findings

We analysed FSD Kenya's Kenya Financial Diaries 2012–2013 export: **483,949
records from 298 households**, using mobile-account entries or mobile-transfer
mode and excluding balances and research gifts. The export contains **3,060
exact duplicate candidates** and nonunique transaction IDs. Distinct household
activity dates protect the main analysis against repeated same-day rows.

At **31 May 2013**, **176 households** met the prior-use and observation-coverage
criteria. The fixed 30-day rule flagged **40 households (22.7%)**. All 40 returned
within 60 days. The exact 95% binomial interval for this return share is
**91.2%–100%**, conditional on an independence model that does not account for
the sampling design.

The prior-rhythm rule flagged **59 households**, all of whom returned. It generated
**19 additional flags**. Small outcome counts are withheld from the public tables. Rhythm's equal-cost classification error was **10.8 percentage points
higher** than fixed-30, with a household-bootstrap 95% interval of **6.3–15.3
points**. An exact paired McNemar test gives **p = 0.00000381**. The result
compares these two rules on this selected sample; it does not validate either
rule for detecting customer churn.

## Recommendations

**Do not deploy the rhythm rule from this study.** Keep inactivity and subsequent
observed return as separate metrics. Treat inactivity as a reason to investigate,
not as confirmed abandonment. The 60-day rule flags nobody, illustrating how a
high apparent accuracy can conceal an unhelpful detector when non-return is rare.

The next step is a provider-data validation study using recent, consented or
appropriately governed records. Include infrequent and long-inactive users,
establish observation coverage and accumulate enough non-return cases to assess
missed cases reliably. Agree the relative costs of contact and missed need before
selecting a rule. If targeting then looks useful, run a randomised outreach pilot
against a no-contact group and measure incremental return, net contribution and
opt-outs. No outreach effect has been estimated here.

## Business impact

At an **assumed KES 10 per contact**, the rhythm rule's 19 additional flags would
cost **KES 190 more per evaluation batch** than fixed-30. This is an illustrative
budget scenario, not actual savings or observed revenue. The decision value of
this project is avoiding an unsupported increase in complexity and setting a
clearer validation question before committing campaign spend.

## Limitations

Diaries observe households and may span multiple people and providers. First
observed use is not signup, and absent entries are not proof of service abandonment.
The data is historical, self-reported and nonrepresentative. Observation boundaries
and diary-week checks cannot guarantee complete reporting. Eligibility requires
prior use and follow-up coverage and excludes many households, limiting generality.
Rare non-return outcomes make sensitivity unstable. Exact small outcome counts are withheld. Many households appear
in both evaluation periods, so the calibration and holdout are not independent
replications. The time split is retrospective and not preregistered. Neither
causation, individual hardship nor current national market behaviour can be inferred.

**Source:** FSD Kenya, Digital Divide Data and Bankable Frontier Associates,
*Kenya Financial Diaries 2012–2013: All Transactions*, V2.0,
https://doi.org/10.7910/DVN/JF8YST. Accessed 6 December 2026. Research-use terms
apply; only aggregated results are published. The book-inspired motivation comes
from the publisher's account of *Portfolios of the Poor* (2009), not a claim
that the book prescribes this classifier.
