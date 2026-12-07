# PesaPulse: Is Silence Really Churn?

**ADEN AHMED MOHAMED — PLP Data Analytics, 1M DEVIS**  
**Track B: Fintech and Mobile Money**

## Required submission files: direct access

All links below point to files committed on this repository's `main` branch.
The executive summary is available in both accepted Markdown and PDF formats.

| Required component | File and evidence |
|---|---|
| Reusable cleaning module | [src/cleaning.py](src/cleaning.py): `clean_diaries(raw)` returns related clean tables and a cleaning log |
| SQL queries | [sql/queries.sql](sql/queries.sql): seven commented queries; JOIN in Q3, GROUP BY/HAVING in Q2-Q7, LAG window functions in Q4/Q7 |
| Dependencies | [requirements.txt](requirements.txt): Python libraries used by the notebooks, runners and report builders |
| Cleaning and SQLite | [01_cleaning.ipynb](notebooks/01_cleaning.ipynb): audit, log, keys and database; full cleaning source in its appendix |
| Structured EDA | [02_eda.ipynb](notebooks/02_eda.ipynb): univariate, bivariate, segmentation and cohort charts |
| SQL, KPIs and statistics | [03_analysis.ipynb](notebooks/03_analysis.ipynb): executed SQL, definitions, paired test and full SQL appendix |
| Executive summary | [PDF](reports/executive_summary.pdf) and [Markdown](reports/executive_summary.md) |
| One-page visual report | [reports/visual_report.pdf](reports/visual_report.pdf) and [PNG](reports/visual_report.png) |
| Stakeholder Excel file | [reports/stakeholder_summary.xlsx](reports/stakeholder_summary.xlsx): Rules, Monthly and Cohorts filterable tables |
| Full presentation | [reports/slides.pdf](reports/slides.pdf): eight slides, plus [readable slide companion](reports/slides.md) |
| Reproduction verification | [reports/submission_check.md](reports/submission_check.md) and `python verify_submission.py` |

For a complete local download, use GitHub **Code > Download ZIP**, or clone the
repository. Raw licensed household records and the private SQLite database are
intentionally excluded; obtain the source using [data/README.md](data/README.md).

A book-inspired investigation of an everyday analytics assumption: does a pause
in mobile-money use mean that a customer has left? Using real Kenya Financial
Diaries, this project compares fixed inactivity cutoffs with a transparent rule
based on prior transaction rhythm. The original hypothesis is tested rather than
assumed to be true.

## Business problem and decision

A hypothetical fintech retention manager needs to decide whether inactivity is
a useful basis for an outreach pilot and whether a more complex rule adds value.
The stakeholder, five analytical questions, protocol and success criteria are in
[the project brief](reports/project_brief.md). Instructor scope sign-off remains
pending; this repository does not claim a real client engagement or approval.

## Key findings

1. The source contains **483,949 diary entries from 298 households**, with **3,060
   exact duplicate candidates**. Activity analysis therefore counts distinct
   household/date pairs, yielding **6,788 mobile-activity days**.
2. At 31 May 2013, **176 households** meet the prior-use and follow-up criteria.
   The fixed 30-day rule flags **40 (22.7%)**. All **40 return within 60 days**.
3. The prior-rhythm rule flags **59 households**, all of whom return. It adds
   **19 flags** without improving the comparison.
4. Rhythm has **10.8 percentage points more equal-cost classification error**
   than fixed-30, with a household-bootstrap 95% interval of **6.3–15.3 points**.
   The exact paired McNemar p-value is **0.00000381**.
5. At an **assumed KES 10/contact**, those 19 extra flags cost **KES 190 per batch**.
   This is a scenario, not an observed campaign cost or saving.

**Recommendation:** do not deploy the rhythm rule from this study. Define
inactivity and observed return separately, validate with recent provider records,
then test any outreach policy against a randomised no-contact group. These
historical household diaries do not establish provider churn or a causal campaign effect.

## Report, slides and dashboard

![PesaPulse one-page report](reports/visual_report.png)

- [One-page visual report (PDF)](reports/visual_report.pdf)
- [Executive summary](reports/executive_summary.md)
- [Eight-slide presentation](reports/slides.pdf)
- [Filterable Excel stakeholder summary](reports/stakeholder_summary.xlsx)
- [Presentation cues and code walk-through](reports/presentation_notes.md)

**[Open the live dashboard](https://datastudio.google.com/reporting/d45d6602-ef3d-4dfe-bd41-ebe472421a1f/page/ut4EG).**
Sharing is set to anyone with the link can view. Three scorecards, a monthly
trend and two breakdowns respond to the activity-frequency filter. See
[dashboard evidence and reconciliation](dashboard.md) for screenshots and
tested totals. The published aggregate input is
[dashboard_data.csv](reports/dashboard_data.csv).

## Data and privacy

**Source:** FSD Kenya, Digital Divide Data and Bankable Frontier Associates,
*Kenya Financial Diaries 2012–2013: All Transactions*, V2.0.
https://doi.org/10.7910/DVN/JF8YST. Accessed **6 December 2026**.

The source CSV has **58 columns** and dates from **1 August 2012 to 31 December
2013**. The data meets the capstone's row, date and related-table requirements.
It is historical and not nationally representative. Its custom research-use
licence restricts redistribution. Read [data/README.md](data/README.md) for the
licence, exact download instructions, table grains and **Ethics and Privacy Statement**.
Raw data, local pseudonymous histories, mappings and the database are never committed.

The source mixes financial flows and balances and has repeated transaction IDs.
It cannot establish unique provider payment volume or revenue. Public dashboard
groups have at least ten contributing households. Totals cover published groups
only: **2,478 household-months and 6,763 activity days**, not unique people and
not the unrestricted 6,788 activity-day total. See the notebook for suppression.
Small positive outcome cells and the complementary counts/rates that could reveal
them are withheld. Eligibility reasons are combined into eligible/excluded totals.

## Research motivation

The publisher's account of *Portfolios of the Poor* (Collins, Morduch, Rutherford
and Ruthven, Princeton University Press, 2009) motivates examining irregular
financial rhythms. It does not prescribe our classifier. The contribution here
is the decision question, reproducible evaluation and an honest negative result,
not a claim to have invented a new statistical method.
[Publisher reference](https://press.princeton.edu/books/ebook/9781400829965/portfolios-of-the-poor-pdf).

## Repository structure

```text
data/README.md                 Source, licence, download and privacy
src/cleaning.py                Reusable clean-data and log function
src/analysis.py                Prior-history rules, cohorts and paired test
notebooks/01_cleaning.ipynb     Six dimensions, log and constrained SQLite tables
notebooks/02_eda.ipynb          Univariate, bivariate, segmentation and cohorts
notebooks/03_analysis.ipynb     Seven SQL queries, KPI dictionary, test and findings
sql/queries.sql                JOIN, GROUP BY/HAVING, CASE and LAG
figures/                       Saved aggregate EDA and comparison charts
reports/                       Summary, visual report, slides, Excel and aggregates
tests/test_analysis.py         Leakage, duplicate-day, coverage and zero-flag checks
run_notebooks.py               Fresh execution in notebook order
build_report.py                Regenerate the visual report from aggregate results
requirements.txt              Python dependencies
```

## Tools and how to run

Python, NumPy, pandas, SQLite (`sqlite3`), SciPy, Matplotlib, seaborn and Jupyter
support the analysis. Excel tables support filtering. The presentation and Excel
files are saved stakeholder deliverables; their source results are CSV aggregates
recomputed by the notebooks. No paid API or account is needed to run the analysis
after obtaining the source under its terms.

```bash
git clone https://github.com/adenahmedm87/plp-capstone-b-aden-mohamed.git
cd plp-capstone-b-aden-mohamed
python -m pip install -r requirements.txt
```

Download the V2.0 CSV yourself following `data/README.md` and put it at
`data/raw/diaries_transactions_all.csv`. Then:

```bash
python run_notebooks.py
python build_report.py
python build_executive_summary.py
python verify_submission.py
python -m unittest discover -s tests -v
```

Alternatively, open Jupyter and restart/run each notebook from top to bottom in
the order 01, 02, 03. The loader checks the published source MD5. The first
notebook creates the ignored `data/processed/pesapulse.db`; later notebooks use it.
Set `PESAPULSE_RAW` if your approved local CSV is stored elsewhere.

The committed notebooks were executed in **fresh IPython processes**, one per
notebook, because this build host prohibits Jupyter kernel sockets. Outputs are
real execution outputs and every cell succeeds. `python run_notebooks.py
--inprocess` reproduces that explicit fallback; normal environments can use the
standard Jupyter/nbclient path. Execution metadata records the method accurately.

## Metric and statistical definitions

[The metric dictionary](reports/metric_dictionary.csv) defines each numerator,
denominator, unit and calculation. Eligibility uses 90 days of history, three
prior activity days, observation boundaries and four follow-up diary weeks.
Future coverage checks assess labels only. The target is **no observed mobile
return in 60 days**, not confirmed provider churn. The holdout contains
few non-return outcomes, so apparent accuracy and sensitivity require particular care.
The 60-day rule flags nobody and cannot be recommended on accuracy alone.

The exact McNemar test uses paired household outcomes. A seed-2026 bootstrap
resamples households 10,000 times. Intervals and p-values depend on assumptions
that do not account for sampling clusters or establish national representativeness.
The same households may appear in calibration and holdout; this is a later-period
comparison, not independent replication. See notebook 03 for H₀/H₁, results,
sensitivity checks, recommendations and limitations directly in the notebook.

## Author and presentation

**ADEN AHMED MOHAMED**, cohort **1M DEVIS**.  
GitHub: https://github.com/adenahmedm87.

The slide deck and walk-through guide support the required seven-minute story
and three-minute code demonstration. The author must still rehearse and deliver
the presentation and obtain any required instructor sign-off. No recording,
peer review, stakeholder approval or completed Demo Day is claimed here.
