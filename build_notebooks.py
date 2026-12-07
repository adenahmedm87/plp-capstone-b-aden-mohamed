"""Create readable notebook sources; run_notebooks.py executes fresh kernels."""
from pathlib import Path
import textwrap
import nbformat as nbf

ROOT = Path(__file__).resolve().parent


def md(text):
    return nbf.v4.new_markdown_cell(textwrap.dedent(text).strip())


def code(text):
    return nbf.v4.new_code_cell(textwrap.dedent(text).strip())


def save(name, cells):
    # Make linked source files visible even to reviewers reading notebooks only.
    if name == '01_cleaning.ipynb':
        cells.append(md('## Appendix: reusable cleaning module\n\n'
                        'Canonical file: [src/cleaning.py](../src/cleaning.py). '
                        'This is a readable copy of the module used above.\n\n'
                        '```python\n' + (ROOT / 'src/cleaning.py').read_text() + '\n```'))
        cells.append(md('## Appendix: dependencies\n\n'
                        'Canonical file: [requirements.txt](../requirements.txt).\n\n'
                        '```text\n' + (ROOT / 'requirements.txt').read_text() + '\n```'))
    if name == '03_analysis.ipynb':
        cells.append(md('## Appendix: all seven SQL queries\n\n'
                        'Canonical file: [sql/queries.sql](../sql/queries.sql). '
                        'Every statement is executed through pd.read_sql above.\n\n'
                        '```sql\n' + (ROOT / 'sql/queries.sql').read_text() + '\n```'))
    nb = nbf.v4.new_notebook(cells=cells)
    nb.metadata.kernelspec = {'display_name': 'Python 3', 'language': 'python', 'name': 'python3'}
    nbf.write(nb, ROOT / 'notebooks' / name)


SETUP = '''
from pathlib import Path
import sys, os, json, sqlite3
import numpy as np
import pandas as pd
from IPython.display import display, Markdown, Image
ROOT = Path.cwd() if (Path.cwd() / 'src').exists() else Path.cwd().parent
sys.path.insert(0, str(ROOT))
PRIVATE = ROOT / 'data' / 'processed'
PRIVATE.mkdir(parents=True, exist_ok=True)
for folder in ['figures', 'reports']:
    (ROOT / folder).mkdir(exist_ok=True)
pd.set_option('display.max_columns', 12)
pd.set_option('display.max_rows', 30)
'''

PLOTS = '''
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import seaborn as sns
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 11,
                     'axes.spines.top': False, 'axes.spines.right': False,
                     'axes.titleweight': 'bold', 'axes.titlepad': 14,
                     'figure.facecolor': '#F8FAFC', 'axes.facecolor': '#F8FAFC',
                     'text.color': '#142D3C', 'axes.labelcolor': '#142D3C'})
TEAL, ORANGE, GREY = '#087F8C', '#C65D2B', '#A7B4BC'
SOURCE = 'Source: FSD Kenya, Kenya Financial Diaries 2012–2013, V2.0. Historical diary observations.'
def finish(fig, filename):
    fig.text(.01, .012, SOURCE, fontsize=8, color='#536675')
    fig.tight_layout(rect=[0, .045, 1, 1])
    fig.savefig(ROOT / 'figures' / filename, dpi=180, bbox_inches='tight')
    display(Image(filename=str(ROOT / 'figures' / filename)))
    plt.close(fig)
'''

save('01_cleaning.ipynb', [
md('''
# PesaPulse: Cleaning and observation coverage
ADEN AHMED MOHAMED | 1M DEVIS | Track B

We prepare 483,949 real diary entries from 298 households. The reusable pipeline
keeps ambiguous repeated records flagged and measures activity using distinct
household/date pairs. This notebook publishes aggregates only.
'''),
code(SETUP),
md('''
## Source and research ethics
Download the approved V2.0 CSV as described in [data/README.md](../data/README.md).
The custom FSD licence permits research and aggregate findings but does not permit
us to redistribute the source data. Source identifiers and private histories stay
local. `household_key` is a local pseudonym, not an anonymity guarantee.
'''),
code('''
from src.cleaning import load_source, clean_diaries, quality_audit
raw_path = Path(os.environ.get('PESAPULSE_RAW', str(ROOT / 'data/raw/diaries_transactions_all.csv')))
raw = load_source(raw_path)
print(f'Version checksum verified. Source: {len(raw):,} rows, {raw.shape[1]} columns.')
print(f'Observed households: {raw.hh_ids.nunique():,}')
'''),
md('''
## Six-dimension data-quality audit
Completeness, uniqueness, validity, consistency, accuracy and timeliness each
need a different check. Missing mode/direction labels can be structural. We do
not invent amounts or externally verify diary self-report. Historical data is
suitable for this research question, not for a current market KPI.
'''),
code('''
audit = quality_audit(raw)
display(audit)
audit.to_csv(ROOT / 'reports/quality_audit.csv', index=False)
'''),
md('''
## Reusable cleaning function and log
`clean_diaries(raw)` returns clean related tables and a log. Explicit date parsing
quarantines invalid keys/dates. Opening/closing balances and research gifts stay
in the local table but cannot count as mobile activity. Repeated source IDs
receive distinct surrogate row keys. Negative or missing values are retained
with flags, not treated as spending or imputed with a fabricated median.
'''),
code('''
tables, cleaning_log = clean_diaries(raw)
events, households = tables['events'], tables['households']
display(cleaning_log)
cleaning_log.to_csv(ROOT / 'reports/cleaning_log.csv', index=False)
print(f'Clean local events: {len(events):,}; households: {len(households):,}.')
print('No raw identifiers are exported in public outputs.')
'''),
md('''
## Related tables and SQLite
`households.household_key` is the primary key and `events.household_key` its foreign
key. `event_key` is a unique source-row surrogate. The third table `mobile_days`
has a unique composite household/date key. SQLite constraints protect the join.
The ignored database contains private pseudonymous records and is never committed.
'''),
code('''
from src.analysis import activity_days, dashboard_groups
mobile = activity_days(events)
conn = sqlite3.connect(PRIVATE / 'pesapulse.db')
conn.execute('PRAGMA foreign_keys = ON')
for table in ['mobile_days', 'events', 'households']:
    conn.execute(f'DROP TABLE IF EXISTS {table}')
conn.execute('CREATE TABLE households (household_key TEXT PRIMARY KEY, observation_start TEXT, observation_end TEXT)')
households.to_sql('households', conn, if_exists='append', index=False)
# Create inferred types in a staging table, then add an actual foreign-key constraint.
events.to_sql('event_stage', conn, if_exists='replace', index=False)
cols = conn.execute('PRAGMA table_info(event_stage)').fetchall()
definitions = [f'"{c[1]}" {c[2]}' + (' PRIMARY KEY' if c[1] == 'event_key' else '') for c in cols]
definitions += ['FOREIGN KEY(household_key) REFERENCES households(household_key)']
conn.execute('CREATE TABLE events (' + ', '.join(definitions) + ')')
conn.execute('INSERT INTO events SELECT * FROM event_stage')
conn.execute('DROP TABLE event_stage')
conn.execute('CREATE TABLE mobile_days (household_key TEXT REFERENCES households(household_key), event_date TEXT, PRIMARY KEY(household_key,event_date))')
mobile.to_sql('mobile_days', conn, if_exists='append', index=False)
dashboard_groups(events).to_sql('published_activity', conn, if_exists='replace', index=False)
conn.execute('CREATE INDEX IF NOT EXISTS events_date_idx ON events(event_date)')
conn.commit()
checks = pd.read_sql('SELECT COUNT(*) AS events, COUNT(DISTINCT event_key) AS unique_row_keys FROM events', conn)
display(checks)
assert checks.iloc[0,0] == checks.iloc[0,1] == len(raw)
assert not conn.execute('PRAGMA foreign_key_check').fetchall()
print(f'Mobile-related rows: {events.is_mobile.sum():,}; distinct mobile-activity days: {len(mobile):,}.')
conn.close()
'''),
md('''
## Duplicate sensitivity and validation limits
Removing exact duplicate candidates must not change the set of activity days.
This is a robustness check, not evidence that all duplicated diary rows are errors.
We retain long source identifiers as strings to avoid additional precision loss.
Opening and closing dates do not prove uninterrupted observation, so the analysis
also requires four distinct diary weeks in its follow-up window.
'''),
code('''
without_candidates = activity_days(events.loc[~events.exact_duplicate_candidate])
assert set(map(tuple, mobile.to_numpy())) == set(map(tuple, without_candidates.to_numpy()))
assert not events.household_key.isna().any()
assert not events.event_date.isna().any()
print('Validated: unique keys, valid dates, foreign keys and duplicate-day sensitivity.')
'''),
])

save('02_eda.ipynb', [
md('''
# PesaPulse: Exploratory analysis
ADEN AHMED MOHAMED | 1M DEVIS

**Question:** How irregular is observed mobile use? We examine frequency, spacing
and first-observed-use cohorts before evaluating inactivity rules. Individual
households, source identifiers and trajectories are never printed.
'''), code(SETUP), code(PLOTS),
code('''
conn = sqlite3.connect(PRIVATE / 'pesapulse.db')
events = pd.read_sql('SELECT * FROM events', conn, parse_dates=['event_date'])
households = pd.read_sql('SELECT * FROM households', conn, parse_dates=['observation_start', 'observation_end'])
for col in ['is_mobile', 'is_activity']:
    events[col] = events[col].astype(bool)
conn.close()
from src.analysis import activity_days, monthly_summary, cohort_retention
days = activity_days(events)
monthly = monthly_summary(events)
monthly.to_csv(ROOT / 'reports/monthly_summary.csv', index=False)
'''),
md('''
## Univariate analysis
The unit is a household mobile-activity day. Multiple entries on one day count
once. Medians and quartiles describe skewed spacing better than a mean alone.
The count of events is not the number of unique payments.
'''),
code('''
gaps = days.groupby('household_key').event_date.diff().dt.days.dropna()
household_days = days.groupby('household_key').size()
display(pd.DataFrame({'inter_activity_gap_days': gaps.describe(),
                      'activity_days_per_household': household_days.describe()}))
gap_counts = pd.cut(gaps, [0, 7, 30, 60, np.inf], labels=['1–7', '8–30', '31–60', '61+']).value_counts(sort=False)
fig, ax = plt.subplots(figsize=(8, 4.6))
ax.bar(gap_counts.index.astype(str), gap_counts.values, color=[TEAL, GREY, GREY, ORANGE])
ax.set(title=f'{(gaps > 30).mean():.1%} of recorded gaps exceed 30 days',
       xlabel='Days between consecutive mobile-activity dates', ylabel='Recorded intervals')
for i, v in enumerate(gap_counts):
    ax.text(i, v, f'{v:,}', ha='center', va='bottom')
ax.margins(y=.15)
finish(fig, 'gap_distribution.png')
'''),
md('''
The interval distribution weights frequent users more heavily because they
contribute more intervals. It describes observed gaps, not the probability that
a randomly selected customer will churn. Figure: `gap_distribution.png`.
'''),
md('''
## Bivariate analysis: participation versus intensity
Count active households alongside activity days per active household. Survey
entry and exit affect both totals. A shrinking observed sample cannot establish
that the mobile-money market shrank.
Monthly totals cover the published frequency groups only, so subtraction cannot
reveal withheld small groups. This publication scope also applies to SQL Q2/Q7.
'''),
code('''
display(monthly.round(2))
fig, axes = plt.subplots(2, 1, figsize=(9, 6.8), sharex=True)
axes[0].plot(monthly.month, monthly.active_households, color=TEAL, marker='o')
axes[0].set(title='Observation coverage changes across the diary period', ylabel='Active households')
axes[0].set_ylim(bottom=0)
axes[1].plot(monthly.month, monthly.days_per_active_household, color=ORANGE, marker='o')
axes[1].set(ylabel='Activity days per active household', xlabel='Calendar month')
axes[1].set_ylim(bottom=0)
axes[1].xaxis.set_major_formatter(mdates.DateFormatter('%b %Y'))
fig.autofmt_xdate()
finish(fig, 'participation_and_intensity.png')
'''),
md('''
## Segmentation: monthly activity frequency
Each household/month belongs to exactly one frequency band. We publish a
month/band aggregate only when at least ten households contribute. Counts are
**household-months**, so summing across months does not give unique households.
This aggregate powers the public dashboard.
'''),
code('''
hm = days.assign(month=days.event_date.dt.to_period('M').dt.to_timestamp()).groupby(['household_key','month']).size().rename('activity_days').reset_index()
hm['activity_band'] = pd.cut(hm.activity_days, [0,1,4,np.inf], labels=['1 day', '2–4 days', '5+ days'])
dashboard = hm.groupby(['month','activity_band'], observed=True).agg(household_months=('household_key','nunique'), mobile_activity_days=('activity_days','sum')).reset_index()
suppressed = dashboard.loc[dashboard.household_months.lt(10)]
dashboard = dashboard.loc[dashboard.household_months.ge(10)].copy()
dashboard['quarter'] = dashboard.month.dt.to_period('Q').astype(str)
dashboard['year'] = dashboard.month.dt.year
dashboard['month'] = dashboard.month.dt.strftime('%Y-%m-%d')
dashboard.to_csv(ROOT / 'reports/dashboard_data.csv', index=False)
segments = dashboard.groupby('activity_band', observed=True)[['household_months','mobile_activity_days']].sum()
display(segments)
print(f'{len(suppressed)} month/band groups withheld; dashboard totals cover published groups only.')
fig, ax = plt.subplots(figsize=(8, 4.6))
segments.household_months.plot.barh(ax=ax, color=TEAL)
ax.set(title='Separate occasional and frequent observed use', xlabel='Published household-months', ylabel='Mobile activity days in month')
for i, v in enumerate(segments.household_months):
    ax.text(v, i, f' {v:,}', va='center')
ax.set_xlim(0, segments.household_months.max()*1.2)
finish(fig, 'activity_segments.png')
'''),
md('''
## First-observed-use cohort retention
This is **not signup retention**. A cohort starts at the first mobile-activity
month visible in this dataset and can be left-censored. A denominator includes
only households with the entire target month inside their observation boundaries.
Future months are incomplete; small eligible or returning groups are suppressed.
Changing denominators can change apparent retention. Blank cells never mean zero.
'''),
code('''
cohorts = cohort_retention(events, households)
cohorts.to_csv(ROOT / 'reports/cohort_retention.csv', index=False)
display(cohorts.pivot(index='cohort', columns='month_since_first_observed', values='retention_pct').round(1))
display(cohorts.groupby('status').size().rename('cells').to_frame())
matrix = cohorts.pivot(index='cohort', columns='month_since_first_observed', values='retention_pct')
fig, ax = plt.subplots(figsize=(9, max(4, len(matrix)*.5)))
sns.heatmap(matrix, annot=True, fmt='.0f', cmap='YlGnBu', vmin=0, vmax=100,
            cbar_kws={'label':'Active among eligible households (%)'}, ax=ax)
ax.set(title='Interpret cohort activity within observed months only',
       xlabel='Months after first observed mobile use', ylabel='First observed mobile month')
finish(fig, 'cohort_retention.png')
'''),
md('''
## Findings and limitations
The spacing analysis motivates testing inactivity cutoffs rather than labelling
every pause as churn. Household-month segmentation separates low-frequency use
from frequent use without ranking individual households publicly. Cohort cells
measure observed re-use within survey coverage, not provider loyalty.

The source is historical and not nationally representative. Reporting gaps,
cash flows across providers and multiple people within a household all limit
customer-level interpretations. Notebook 03 performs the later-period comparison
and contains the quantified findings and decision recommendation.
'''),
])

save('03_analysis.ipynb', [
md('''
# PesaPulse: Inactivity flags and a later-period test
ADEN AHMED MOHAMED | 1M DEVIS | Track B

## Executive finding
On 31 May 2013, the fixed 30-day rule flags **40 of 176 eligible households**.
All **40** have observed mobile-related activity during the next **60 days**.
The prior-rhythm rule flags **59**, all of whom also return. The evidence supports
improving measurement and validating with provider data before an outreach pilot.
It does not support deploying the more complex rule.
'''), code(SETUP), code(PLOTS),
code('''
conn = sqlite3.connect(PRIVATE / 'pesapulse.db')
events = pd.read_sql('SELECT * FROM events', conn, parse_dates=['event_date'])
households = pd.read_sql('SELECT * FROM households', conn, parse_dates=['observation_start','observation_end'])
for col in ['is_mobile','is_activity']:
    events[col] = events[col].astype(bool)
from src.analysis import CUTOFFS, evaluate_cutoff, rule_scorecard, paired_comparison, public_scorecard, public_eligibility
'''),
md('''
## SQL questions and reconciliation
Every query in `sql/queries.sql` runs through `pd.read_sql`. Queries include a
validated household JOIN, GROUP BY/HAVING suppression, CASE bands and LAG window
functions. Tables describe diary records, activity days and observation coverage.
'''),
code('''
queries = [q.strip() for q in (ROOT / 'sql/queries.sql').read_text().split(';') if q.strip()]
sql_results = []
for number, query in enumerate(queries, 1):
    answer = pd.read_sql(query, conn)
    sql_results.append(answer)
    display(Markdown(f'### SQL question {number}'))
    display(answer.round(3))
    answer.to_csv(ROOT / f'reports/sql_q{number}.csv', index=False)
from src.analysis import activity_days, monthly_summary
assert sql_results[0].iloc[0].retained_records == len(events)
assert sql_results[0].iloc[0].mobile_activity_days == len(activity_days(events))
py_monthly = monthly_summary(events)
assert sql_results[1].active_households.tolist() == py_monthly.active_households.tolist()
assert sql_results[1].mobile_activity_days.tolist() == py_monthly.mobile_activity_days.tolist()
class_check = events.loc[events.is_mobile].assign(reporting_class=np.where(events.loc[events.is_mobile, 'class_code'].eq('findev'), 'Financial devices', 'Other diary classes combined')).groupby('reporting_class').agg(records=('event_key','size'), households=('household_key','nunique'))
class_check = class_check.loc[class_check.households.ge(10)]
assert sql_results[2].mobile_related_records.sum() == int(class_check.records.sum())
print('SQL record, activity-day, class and monthly totals reconcile with pandas.')
conn.close()
'''),
md('''
## Evaluation protocol
Calibration cutoff: **28 February 2013**. Holdout cutoff: **31 May 2013**.
We use only the prior **90 days** to calculate rules, then observe the next
**60 days** for return. These settings were fixed after source-coverage review,
without tuning on holdout labels. This retrospective exercise was not preregistered.

Eligibility requires three prior mobile-activity days, observation boundaries
covering both windows and at least four diary weeks in follow-up. The last check
uses future observation for label quality only. It cannot be used as a predictor
when deploying a real-time system. Excluded infrequent or long-inactive households
may have different outcomes, so this is not a general churn sample.

Rules flag recency **greater than** 14/30/60 days. Prior rhythm uses the previous
gap 90th percentile bounded at 14–60 days. Fewer than five gaps uses a 30-day
fallback. Target: **no observed mobile-related return**, not verified provider churn.
'''),
code('''
evaluations, scorecards = {}, []
for period, cutoff in CUTOFFS.items():
    evaluation, eligibility = evaluate_cutoff(events, households, cutoff)
    evaluations[period] = evaluation
    score = rule_scorecard(evaluation)
    score.insert(0, 'period', period)
    scorecards.append(score)
    display(Markdown(f'### {period}: {cutoff}'))
    eligibility = public_eligibility(eligibility)
    display(eligibility)
    display(public_scorecard(score).round(3))
    eligibility.to_csv(ROOT / f'reports/eligibility_{period.lower()}.csv', index=False)
scores = pd.concat(scorecards, ignore_index=True)
public_scorecard(scores).to_csv(ROOT / 'reports/rule_comparison.csv', index=False)
holdout = evaluations['Holdout']
stats_result = paired_comparison(holdout)
(ROOT / 'reports/statistical_results.json').write_text(json.dumps(stats_result, indent=2))
'''),
md('''
## KPI scorecard and metric dictionary
The unit and denominator are part of each definition. Activity days are robust
to repeated same-day entries. An outreach flag is not evidence of customer loss.
The false-alarm wording below means a flag followed by observed return without
an intervention in these diaries. It does not establish that contact is harmful
or has no benefit.
'''),
code('''
fixed = scores.loc[scores.period.eq('Holdout') & scores.rule.eq('Fixed 30 days')].iloc[0]
rhythm = scores.loc[scores.period.eq('Holdout') & scores.rule.eq('Prior rhythm')].iloc[0]
dictionary = pd.DataFrame([
 ('Observed households', 'Distinct households in retained source', 'COUNT(DISTINCT household_key)', len(households), 'households'),
 ('Mobile activity days', 'Distinct household/date with mobile-related activity; all source dates', 'COUNT(*) FROM mobile_days', len(activity_days(events)), 'household-days'),
 ('Eligible holdout households', 'All observation and prior-use criteria at 31 May 2013', 'len(holdout)', len(holdout), 'households'),
 ('30-day flag rate', 'Eligible households with recency >30 / eligible households', 'flagged_households / eligible_households', fixed.flagged_households/len(holdout), 'fraction'),
 ('Return among 30-day flags', 'Flagged households with mobile activity in next 60 days / flags', 'returning_flags / flagged_households', fixed.returning_share_of_flags, 'fraction'),
 ('Rhythm excess flags', 'Rhythm flags minus 30-day flags on same eligible households', 'rhythm_flagged - fixed_flagged', rhythm.flagged_households-fixed.flagged_households, 'households'),
 ('Error difference', 'Rhythm classification error minus fixed-30 error; equal error costs', 'mean(rhythm_wrong - fixed_wrong) * 100', stats_result['error_difference_pp'], 'percentage points'),
], columns=['metric','definition','calculation','value','unit'])
display(dictionary)
dictionary.to_csv(ROOT / 'reports/metric_dictionary.csv', index=False)
'''),
md('''
## Statistical test and confidence interval
**H₀:** the two rules have equal paired probabilities of classification error.
**H₁:** those probabilities differ. We use an exact McNemar test (a two-sided
binomial test of discordant household outcomes), not a chi-square test on
individual transaction rows. One household contributes one holdout comparison.
α = 0.05. A 10,000-resample household bootstrap gives a 95% percentile interval
for rhythm error minus fixed-30 error, with seed 2026.
'''),
code("""
from scipy import stats
display(pd.DataFrame([stats_result]).round(6))
flagged = int(fixed.flagged_households)
returned = int(fixed.returning_flags)
return_ci = stats.binomtest(returned, flagged).proportion_ci(confidence_level=.95, method='exact')
display(Markdown(f'''Rhythm increases classification error by **{stats_result['error_difference_pp']:.1f} percentage points**
in this holdout (bootstrap 95% interval **{stats_result['bootstrap_low_pp']:.1f}–{stats_result['bootstrap_high_pp']:.1f} points**).
Exact paired p = **{stats_result['mcnemar_exact_p']:.8f}**.
Of the discordant cases, **{stats_result['rhythm_only_wrong']}** favour fixed-30 and
**{stats_result['fixed_only_wrong']}** favour rhythm. Reject equal paired error at α=0.05 in this sample.
The exact 95% binomial interval for observed return among the **{flagged}** fixed-30 flags
is **{return_ci.low:.1%}–{return_ci.high:.1%}**. This interval assumes independent sampled households;
it does not correct the diaries' sampling design or establish population representativeness.'''))
"""),
md('''
### Interpretation and imbalance
There are too few observed non-return cases to estimate detection sensitivity reliably.
Small outcome cells and complementary return counts are withheld from public tables. A 60-day rule flags
nobody and therefore has high apparent accuracy by predicting return for everyone.
That does not make it a useful churn detector. Error comparisons use equal costs
for missed cases and returning flags; the business has not supplied these costs.
The statistical result concerns this selected diary sample and this outcome only.
It neither proves why households pause nor validates a deployable retention model.
'''),
code('''
fig, ax = plt.subplots(figsize=(9, 4.8))
plot = scores.loc[scores.period.eq('Holdout') & scores.rule.isin(['Fixed 30 days','Prior rhythm'])].copy()
ax.barh(plot.rule, plot.returning_flags, color=[TEAL, ORANGE])
ax.set(title='Every fixed-30 and rhythm flag is followed by observed return',
       xlabel='Flagged households returning within 60 days', ylabel='Rule')
for i, row in enumerate(plot.itertuples()):
    ax.text(row.returning_flags + 1, i, f'{row.returning_flags} of {row.flagged_households} flags', va='center')
ax.set_xlim(0, 120)
finish(fig, 'holdout_rule_comparison.png')
'''),
md('''
## Sensitivity checks
Exact duplicate candidates cannot change household/date activity. We also repeat
holdout evaluation using the narrower mobile-account family only, instead of
the union with mobile transfer mode. This tests definition sensitivity, not an
alternative selected to improve the headline.
'''),
code('''
narrow = events.copy()
narrow['is_mobile'] = narrow.is_mobile & narrow.family_code.eq('MOBMNY')
narrow_eval, _ = evaluate_cutoff(narrow, households, CUTOFFS['Holdout'])
narrow_scores = rule_scorecard(narrow_eval)
display(public_scorecard(narrow_scores).round(3))
public_scorecard(narrow_scores).to_csv(ROOT / 'reports/sensitivity_mobile_family.csv', index=False)
base_days = activity_days(events)
dedup_days = activity_days(events.loc[~events.exact_duplicate_candidate.astype(bool)])
assert set(map(tuple, base_days.to_numpy())) == set(map(tuple, dedup_days.to_numpy()))
'''),
md('''
## Findings
1. The export contains **483,949 records**, **298 households** and **3,060 exact
   duplicate candidates**. Repeated IDs make naïve transaction counts unreliable.
2. At the holdout cutoff, **176 households** meet the prior-use and coverage rules.
   This selected group excludes many infrequent users.
3. All **40 fixed-30 flags** return within **60 days**. A pause does not reliably
   identify durable absence in this selected sample.
4. The rhythm rule produces **59 flags**, **19 more** than fixed-30. It does not improve this comparison.
5. Rhythm classification error is **10.8 percentage points higher**, with a
   household-bootstrap 95% interval of **6.3–15.3 points**. Complexity does not
   improve this comparison.

## Recommendations and business impact
Do not deploy the rhythm rule from this study. Retain an inactivity flag as a
descriptive measure and record observed return separately. Validate the definition
with recent provider records and enough non-return cases before comparing outreach
policies. Keep the holdout and eligibility logic separate from prediction features.

As an **illustrative cost assumption**, KES 10 per contact makes the 19 extra
rhythm flags cost KES 190 per evaluation batch. That is a scenario, not measured
savings, revenue or causal campaign impact. No campaign was run. A later randomised
pilot should compare incremental return and net contribution against a no-contact
group, and monitor opt-outs and complaints.

## Limitations
These 2012–2013 diaries are historical, self-reported and nonrepresentative.
Households combine people and providers. Survey silence can look like service
silence. Boundary and diary-week checks reduce this risk but cannot remove it.
Eligibility selects households with prior use and future coverage, which excludes
some of the users a real retention team would most want to study. Rare non-return outcomes make sensitivity unstable; small outcome counts are withheld. The calibration and holdout include many
of the same households, so they are not independent replications. The time split
is retrospective, not a prospectively registered test. Sampling clusters, repeated
periods and unobserved circumstances limit the confidence intervals' generality.
No association or test here establishes a cause or a financial intervention benefit.
'''),
])

print('Created three notebook sources.')
