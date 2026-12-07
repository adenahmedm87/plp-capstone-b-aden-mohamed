# Submission inventory and reproduction check

Verified on **7 December 2026**. This checklist records file locations and
execution evidence so the complete project can be assessed from the repository.

## Required components

| Component | Committed file | Content checked |
|---|---|---|
| Cleaning module | [src/cleaning.py](../src/cleaning.py) | `clean_diaries(raw)` with a docstring; returns clean related tables and cleaning log |
| SQL file | [sql/queries.sql](../sql/queries.sql) | Seven business-question comments and queries; JOIN Q3, GROUP BY/HAVING Q2-Q7, LAG Q4/Q7 |
| Libraries | [requirements.txt](../requirements.txt) | NumPy, pandas, SciPy, Matplotlib, seaborn, Jupyter/nbformat/nbclient/ipykernel/IPython, ReportLab and pypdf |
| Cleaning notebook | [01_cleaning.ipynb](../notebooks/01_cleaning.ipynb) | Six quality dimensions, cleaning log, related SQLite tables and constraints; readable full module/dependency appendices |
| EDA notebook | [02_eda.ipynb](../notebooks/02_eda.ipynb) | Univariate, bivariate, segmentation and first-observed-use cohorts |
| Analysis notebook | [03_analysis.ipynb](../notebooks/03_analysis.ipynb) | All seven queries through pd.read_sql, metric dictionary, paired test, interpretation and full SQL appendix |
| Executive summary | [PDF](executive_summary.pdf) / [Markdown](executive_summary.md) | Two-page PDF; Big Idea, findings, recommendations, impact and limitations |
| Visual report | [visual_report.pdf](visual_report.pdf) | One page; four charts and KPI headlines |
| Presentation | [slides.pdf](slides.pdf) / [readable companion](slides.md) | Eight visual slides; textual companion and separate rehearsal/code notes |
| Stakeholder spreadsheet | [stakeholder_summary.xlsx](stakeholder_summary.xlsx) | Three filterable tables: Rules, Monthly and Cohorts; editable cost assumption |
| Dashboard | [dashboard evidence](../dashboard.md) | Live link, two screenshots and filter reconciliation |

The cleaning module, SQL, dependencies, visual report, Excel workbook and full
slide PDF were already in commit `797c1f23bdd8409c8f080b6bab149fbb40f8ce7d`.
This revision adds direct navigation, a PDF version of the accepted Markdown
executive summary, readable notebook source appendices and a slide companion.
It does not replace absent results with new unsupported figures.

## Reproduction evidence

A separate directory was populated only with public project files. No existing
database or processed household table was copied. The previously approved source
CSV was supplied privately with `PESAPULSE_RAW`; its published version checksum
was checked by `load_source`. Source records are not redistributed.

The notebook builder was run, then the notebooks were executed in order using:

```bash
python build_notebooks.py
python run_notebooks.py --inprocess
python -m unittest discover -s tests -v
```

Results:

- Notebook 01: 6 executed code cells, no errors; new SQLite database created.
- Notebook 02: 7 executed code cells, no errors.
- Notebook 03: 9 executed code cells, no errors; all seven SQL queries executed.
- Every published CSV aggregate reproduced byte-for-byte.
- All six tests passed: future-label leakage, observation exit, duplicate days,
  eligibility aggregation, complementary-outcome suppression and zero-flag rates.
- The verification script confirmed all required files, seven SQL questions,
  two executive-summary pages, one visual-report page, eight slides and three
  Excel tables. [File sizes and SHA-256 hashes](submission_manifest.json) provide
  a machine-readable inventory of the main deliverables.

Execution used a fresh IPython process per notebook because this build host
prohibits Jupyter kernel sockets. That limitation and fallback are recorded in
the notebook metadata and README. A normal reviewer environment should install
`requirements.txt` and use `python run_notebooks.py` for the standard Jupyter path.
This check does not claim a fresh virtual-environment installation or completion
of the live presentation.

## Reviewer download and run

Use **Code > Download ZIP** or clone the repository, install the requirements,
and obtain the licensed source by following [data/README.md](../data/README.md).
Run notebooks 01, 02 and 03 in order, then:

```bash
python build_report.py
python build_executive_summary.py
python verify_submission.py
```

Raw data and the private SQLite database are intentionally ignored. Public
reports contain aggregates with small-cell and complementary-cell suppression;
they are not substitutes for the licensed source when rerunning the analysis.
