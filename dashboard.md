# PesaPulse live dashboard

[Open the dashboard](https://datastudio.google.com/reporting/d45d6602-ef3d-4dfe-bd41-ebe472421a1f/page/ut4EG)

Verified on 7 December 2026. The sharing dialog is set to **Unlisted: anyone
on the internet with the link can view**, with the Viewer role. This is a
permission-setting verification; a separate signed-out session was not tested.

## Contents and definitions

The source is [reports/dashboard_data.csv](reports/dashboard_data.csv), a
suppressed aggregate of FSD Kenya Financial Diaries 2012–2013 V2.0. It contains
no household identifiers or transaction-level records. Each row represents a
published month/activity-frequency group with at least ten households.

Three scorecards show the number of published groups, the sum of household-months,
and mobile activity days. Household-months are repeated observations, not unique
people. A monthly trend shows mobile activity days; the two sorted bar charts
break activity days down by frequency band and quarter. The Activity frequency
drop-down filters all three scorecards and all three charts. Chart captions
marked “full sample” refer to the default view. The static headline refers to
the separate May 2013 rule evaluation, not the filtered monthly data.

The chart-level Calendar month field uses
`PARSE_DATE("%Y-%m-%d", month)`, with Year Month date granularity. Counts and
activity days use SUM; the group count uses Record Count. No date-range
control is claimed: the frequency drop-down supplies the required filter.

## Verified filter reconciliation

| View | Published groups | Household-months | Mobile activity days |
|---|---:|---:|---:|
| Default: all published bands | 41 | 2,478 | 6,763 |
| Activity frequency: 2–4 days only | 14 | 1,333 | 3,463 |

Both rows match independent pandas aggregation of the exported CSV. Selecting
only 2–4 days updated every scorecard, the trend and both breakdowns. Reset
restored the default totals. The published dashboard was left in its default view.

### Default view

![Dashboard default view](reports/dashboard_default.jpg)

### Filtered view

![Dashboard filtered to 2–4 days](reports/dashboard_filtered.jpg)

## Interpretation and privacy

These are historical household diary observations, not current provider customer
logs, company revenue or confirmed churn. The published totals omit small
month/band groups; they cannot be reconciled to unrestricted totals by treating
withheld groups as zero. Observation coverage varies by month, so the trend is
not a causal growth estimate. Outcome and complementary-cell suppression are
documented in the notebooks and data README.
