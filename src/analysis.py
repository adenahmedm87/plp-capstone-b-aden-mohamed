"""Temporal evaluation and privacy-aware aggregate outputs."""
import numpy as np
import pandas as pd
from scipy import stats

LOOKBACK_DAYS = 90
FOLLOWUP_DAYS = 60
MIN_HISTORY_DAYS = 3
MIN_GAPS = 5
MIN_PUBLIC_HOUSEHOLDS = 10
CUTOFFS = {'Calibration': '2013-02-28', 'Holdout': '2013-05-31'}


def activity_days(events):
    """Return one local row per household and mobile-activity date."""
    return (events.loc[events.is_mobile, ['household_key', 'event_date']]
            .drop_duplicates().sort_values(['household_key', 'event_date']))


def evaluate_cutoff(events, households, cutoff):
    """Use only the preceding 90 days for rules, then observe 60-day return.

    Eligibility uses survey follow-up only to assess labels, never as a predictor.
    At least four distinct diary weeks in follow-up reduce (but cannot eliminate)
    the possibility that survey absence is confused with mobile inactivity.
    Rhythm threshold = prior-gap 90th percentile, clipped to [14, 60] days;
    fallback = 30 days if fewer than five gaps. No holdout tuning.
    """
    cutoff = pd.Timestamp(cutoff)
    start, end = cutoff - pd.Timedelta(days=LOOKBACK_DAYS), cutoff + pd.Timedelta(days=FOLLOWUP_DAYS)
    mobile = activity_days(events)
    all_days = events.loc[events.is_activity, ['household_key', 'event_date']].drop_duplicates()
    future = all_days.loc[all_days.event_date.gt(cutoff) & all_days.event_date.le(end)].copy()
    future['followup_week'] = ((future.event_date - cutoff).dt.days - 1) // 7
    weeks = future.groupby('household_key').followup_week.nunique()
    boundaries = households.set_index('household_key')
    rows, eligibility = [], []
    for household, boundary in boundaries.iterrows():
        history = mobile.loc[mobile.household_key.eq(household) & mobile.event_date.between(start, cutoff), 'event_date']
        if boundary.observation_start > start or boundary.observation_end < end:
            reason = 'Insufficient observation boundaries'
        elif weeks.get(household, 0) < 4:
            reason = 'Fewer than four observed follow-up weeks'
        elif len(history) < MIN_HISTORY_DAYS:
            reason = 'Fewer than three prior mobile-activity days'
        else:
            reason = 'Eligible'
        eligibility.append(reason)
        if reason != 'Eligible':
            continue
        gaps = history.sort_values().diff().dt.days.dropna()
        fallback = len(gaps) < MIN_GAPS
        threshold = 30.0 if fallback else float(np.clip(gaps.quantile(.9), 14, 60))
        recency = int((cutoff - history.max()).days)
        returned = mobile.loc[mobile.household_key.eq(household) & mobile.event_date.gt(cutoff) & mobile.event_date.le(end)].shape[0] > 0
        rows.append({'household_key': household, 'recency_days': recency,
                     'prior_activity_days': len(history), 'rhythm_threshold_days': threshold,
                     'used_fallback': fallback, 'no_observed_return': not returned,
                     'Fixed 14 days': recency > 14, 'Fixed 30 days': recency > 30,
                     'Fixed 60 days': recency > 60, 'Prior rhythm': recency > threshold})
    return pd.DataFrame(rows), pd.Series(eligibility).value_counts().rename_axis('eligibility').reset_index(name='households')


def rule_scorecard(evaluation):
    """Count outreach flags, returning flags and missed non-returners by rule."""
    rows = []
    y = evaluation.no_observed_return
    for rule in ['Fixed 14 days', 'Fixed 30 days', 'Fixed 60 days', 'Prior rhythm']:
        pred = evaluation[rule]
        flags, returns = int(pred.sum()), int((pred & ~y).sum())
        rows.append({'rule': rule, 'eligible_households': len(evaluation),
                     'flagged_households': flags, 'returning_flags': returns,
                     'missed_nonreturners': int((~pred & y).sum()),
                     'captured_nonreturners': int((pred & y).sum()),
                     'returning_share_of_flags': returns / flags if flags else np.nan})
    return pd.DataFrame(rows)


def paired_comparison(evaluation):
    """Exact paired McNemar test plus household bootstrap of error difference."""
    truth = evaluation.no_observed_return
    fixed_error = evaluation['Fixed 30 days'].ne(truth).to_numpy()
    rhythm_error = evaluation['Prior rhythm'].ne(truth).to_numpy()
    fixed_only_wrong = int((fixed_error & ~rhythm_error).sum())
    rhythm_only_wrong = int((~fixed_error & rhythm_error).sum())
    discordant = fixed_only_wrong + rhythm_only_wrong
    p = stats.binomtest(rhythm_only_wrong, discordant, .5).pvalue if discordant else 1.0
    differences = rhythm_error.astype(int) - fixed_error.astype(int)
    rng = np.random.default_rng(2026)
    boot = differences[rng.integers(0, len(differences), (10000, len(differences)))].mean(axis=1)
    low, high = np.quantile(boot, [.025, .975])
    return {'n': len(evaluation), 'fixed_only_wrong': fixed_only_wrong,
            'rhythm_only_wrong': rhythm_only_wrong, 'mcnemar_exact_p': float(p),
            'error_difference_pp': float(differences.mean() * 100),
            'bootstrap_low_pp': float(low * 100), 'bootstrap_high_pp': float(high * 100)}


def monthly_summary(events):
    """Use published groups only so totals cannot reveal suppressed small bands."""
    groups = dashboard_groups(events)
    result = groups.groupby('month').agg(active_households=('household_months','sum'),
                                         mobile_activity_days=('mobile_activity_days','sum')).reset_index()
    result['month'] = pd.to_datetime(result.month)
    result['days_per_active_household'] = result.mobile_activity_days / result.active_households
    return result.loc[result.active_households.ge(MIN_PUBLIC_HOUSEHOLDS)].copy()


def dashboard_groups(events):
    """Publish month/frequency groups with at least ten households; no subtotals
    of the unrestricted data are published for these months, to prevent subtraction.
    """
    days = activity_days(events)
    hm = days.assign(month=days.event_date.dt.to_period('M').dt.to_timestamp()).groupby(
        ['household_key','month']).size().rename('activity_days').reset_index()
    hm['activity_band'] = pd.cut(hm.activity_days, [0,1,4,np.inf], labels=['1 day','2–4 days','5+ days'])
    grouped = hm.groupby(['month','activity_band'], observed=True).agg(
        household_months=('household_key','nunique'), mobile_activity_days=('activity_days','sum')).reset_index()
    grouped = grouped.loc[grouped.household_months.ge(MIN_PUBLIC_HOUSEHOLDS)].copy()
    grouped['quarter'] = grouped.month.dt.to_period('Q').astype(str)
    grouped['year'] = grouped.month.dt.year
    grouped['month'] = grouped.month.dt.strftime('%Y-%m-%d')
    grouped['activity_band'] = grouped.activity_band.astype(str)
    return grouped


def public_scorecard(score):
    """Remove small outcome cells and suppress their complementary return count.

    Zero is safe to publish. A positive outcome count below ten is not. Drop
    missed/captured outcome columns entirely and withhold the return numerator
    and rate when flags minus returns would reveal a small complementary cell.
    """
    result = score.drop(columns=['missed_nonreturners','captured_nonreturners']).copy()
    complement = score.flagged_households - score.returning_flags
    hide = (score.returning_flags.between(1,9) | complement.between(1,9))
    result.loc[hide, ['returning_flags','returning_share_of_flags']] = np.nan
    result['publication_note'] = np.where(hide, 'Withheld: small complementary outcome cell', 'Published')
    return result


def public_eligibility(eligibility):
    """Publish eligible/excluded totals only, without small reason categories."""
    eligible = int(eligibility.loc[eligibility.eligibility.eq('Eligible'),'households'].sum())
    return pd.DataFrame({'eligibility':['Eligible','Excluded (all reasons combined)'],
                         'households':[eligible, int(eligibility.households.sum())-eligible]})


def cohort_retention(events, households):
    """First-observed-mobile cohorts, not signup cohorts; eligible follow-up only.

    A month is eligible only if entirely inside observation boundaries. At least
    ten eligible and ten returning households are required for a public rate.
    Thus suppressed cells are not zero; incomplete cells are explicitly marked.
    """
    days = activity_days(events).copy()
    days['month'] = days.event_date.dt.to_period('M')
    first = days.groupby('household_key').month.min()
    boundaries = households.set_index('household_key')
    cells = []
    last_source_month = events.event_date.max().to_period('M')
    for cohort, members in first.groupby(first):
        members = members.index
        if len(members) < MIN_PUBLIC_HOUSEHOLDS:
            continue
        for age in range(7):
            target = cohort + age
            if target > last_source_month:
                cells.append((str(cohort), age, np.nan, 'Incomplete', np.nan, np.nan))
                continue
            b = boundaries.loc[members]
            observed = b.index[(b.observation_start <= target.start_time) & (b.observation_end >= target.end_time.normalize())]
            active = days.loc[days.household_key.isin(observed) & days.month.eq(target), 'household_key'].nunique()
            n = len(observed)
            if n < MIN_PUBLIC_HOUSEHOLDS or active < MIN_PUBLIC_HOUSEHOLDS or 0 < n-active < MIN_PUBLIC_HOUSEHOLDS:
                cells.append((str(cohort), age, np.nan, 'Suppressed or insufficient coverage', np.nan, np.nan))
            else:
                cells.append((str(cohort), age, active / n * 100, 'Observed', n, active))
    return pd.DataFrame(cells, columns=['cohort', 'month_since_first_observed', 'retention_pct',
                                        'status', 'eligible_households', 'active_households'])
