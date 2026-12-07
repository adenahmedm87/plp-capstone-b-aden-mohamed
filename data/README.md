# Data provenance and access

**Source:** FSD Kenya, Digital Divide Data and Bankable Frontier Associates,
*Kenya Financial Diaries 2012–2013: All Transactions*, V2.0.
Dataset DOI: https://doi.org/10.7910/DVN/JF8YST.
CSV DOI: https://doi.org/10.7910/DVN/JF8YST/YPSO51.
Accessed **6 December 2026**. The downloaded CSV has **483,949 rows and 58 columns**,
covering 298 households. Its recorded dates span 1 August 2012–31 December 2013.

## Licence and download instructions

This dataset has **custom FSD Kenya research-use terms**, not a CC0 or open
redistribution licence. Follow the terms displayed on Harvard Dataverse. They
permit research/statistical use and aggregated findings, prohibit identifying
participants, and prohibit redistribution of the underlying materials without
prior written permission. The source remains the authority on the full terms.

1. Open https://dataverse.harvard.edu/dataset.xhtml?persistentId=doi:10.7910/DVN/JF8YST&version=2.0.
2. Read the dataset terms and user guide. Request/download the CSV through the
   website, supplying the research-purpose form and accepting the terms yourself.
3. Save `diaries_transactions_all.csv` in `data/raw/`. The 242 MB CSV exceeds the
   assignment's 50 MB threshold, so this repository supplies download instructions.
4. Run the notebooks in order. The loader verifies MD5
   `ba9f8fc7dbc1806f0828d3c8e57199f2` before analysis. This verifies the version,
   not the truth of the original diary reports.

No raw file, source user guide, cleaned microdata, identifier mapping or SQLite
database is redistributed here. Local files stay under ignored directories.

## Grain, fields and related tables

The source grain is a **recorded diary entry**: purchases, income, financial
device flows and some opening/closing balances. It is not a unique provider
payment, customer account or nationally representative survey weight.

| Clean local table | Grain and keys | Fields used |
| --- | --- | --- |
| households | One observed household; PK `household_key` | observation_start, observation_end |
| events | One retained source row; PK `event_key`; FK household_key | event_date, amount_kes, class_code, family_code, mode, direction and cleaning flags |

Original `trx_id` values repeat and must not be treated as unique keys. We retain
exact duplicate candidates with a flag because identical recurring transactions
may be genuine. The central activity analysis uses unique household/date pairs,
so repeated same-day rows cannot inflate activity days.

Mobile-related activity means `trx_family_code == "MOBMNY"` **or**
`trx_mode_code == 4`, excluding opening/closing balances and research gifts.
This definition covers diary-observed mobile-related flows across providers.
`amount_kes` can include in-kind values. Positive gross recorded value is neither
revenue, profit nor deduplicated platform transaction volume.

## Ethics and Privacy Statement

Household, member, account and transaction identifiers link financial behaviour
and are personal/pseudonymous fields. Transaction dates, amounts and activity
patterns can be identifying in combination. Financial histories are private
even when names are absent. The export also contains free-text purpose fields
that we do not retain or publish. We make no external identifying joins.

The local cleaning function replaces household identifiers with deterministic
research keys and removes all original household, account, member and transaction
identifiers from the analytical tables. These keys are **pseudonyms, not proof
of anonymity**. Do not publish the resulting event or household tables.

Public outputs contain only aggregates and statistical comparisons. Monthly
dashboard groups require at least ten contributing households, and public cohort
rates require at least ten eligible and ten active households, and either zero
or at least ten inactive households. Small positive outcome counts and their
complementary return counts/rates are withheld. Eligibility reasons are combined
into eligible/excluded totals. Suppressed cells are unavailable, not zero.
Monthly totals use only the published frequency groups, so subtraction cannot
reveal the withheld groups. Exact counts of rare non-return outcomes are not published.
No individual trajectories, household examples, exact locations or contact
information appear in public notebooks or exports.

Use the work to evaluate measurement and design an opt-in outreach research pilot.
Do not use it to set credit limits, deny services, infer personal hardship or
contact research participants. Protect the local download and remove it when
research use is complete, following the source terms and institutional policy.

## Interpretation limits

Observation boundaries do not guarantee continuous reporting. Household activity
is not individual customer activity. First observed mobile use is not signup.
These historical, purposively sampled diaries do not estimate current Kenyan
churn rates or prove that any outreach intervention causes retention.
