"""Tests of leakage and activity-day logic using invented, nonpersonal fixtures."""
import unittest
import pandas as pd
from src.analysis import evaluate_cutoff, activity_days, rule_scorecard, public_scorecard, public_eligibility


class EvaluationTests(unittest.TestCase):
    def fixture(self):
        dates = ['2013-03-05','2013-03-15','2013-03-25','2013-04-05','2013-04-15','2013-04-25']
        dates += ['2013-06-05','2013-06-15','2013-06-25','2013-07-05','2013-07-15']
        events = pd.DataFrame({'household_key':['TEST']*len(dates),
                               'event_date':pd.to_datetime(dates),
                               'is_mobile':True, 'is_activity':True})
        households = pd.DataFrame({'household_key':['TEST'],
                                   'observation_start':pd.to_datetime(['2013-01-01']),
                                   'observation_end':pd.to_datetime(['2013-08-31'])})
        return events, households

    def test_future_labels_do_not_change_prior_features(self):
        events, households = self.fixture()
        before, _ = evaluate_cutoff(events, households, '2013-05-31')
        altered = events.copy()
        altered.loc[altered.event_date.gt('2013-05-31'), 'is_mobile'] = False
        after, _ = evaluate_cutoff(altered, households, '2013-05-31')
        cols = ['recency_days','prior_activity_days','rhythm_threshold_days','Fixed 30 days','Prior rhythm']
        pd.testing.assert_frame_equal(before[cols], after[cols])
        self.assertFalse(before.no_observed_return.iloc[0])
        self.assertTrue(after.no_observed_return.iloc[0])

    def test_same_day_duplicates_do_not_change_activity(self):
        events, _ = self.fixture()
        doubled = pd.concat([events, events], ignore_index=True)
        pd.testing.assert_frame_equal(activity_days(events).reset_index(drop=True),
                                      activity_days(doubled).reset_index(drop=True))

    def test_observation_exit_excluded_not_labelled_nonreturn(self):
        events, households = self.fixture()
        households['observation_end'] = pd.to_datetime(['2013-06-01'])
        evaluation, eligibility = evaluate_cutoff(events, households, '2013-05-31')
        self.assertTrue(evaluation.empty)
        self.assertEqual(eligibility.eligibility.iloc[0], 'Insufficient observation boundaries')

    def test_zero_flags_rate_is_undefined(self):
        events, households = self.fixture()
        evaluation, _ = evaluate_cutoff(events, households, '2013-05-31')
        score = rule_scorecard(evaluation).set_index('rule')
        self.assertTrue(pd.isna(score.loc['Fixed 60 days', 'returning_share_of_flags']))

    def test_small_outcomes_and_complements_are_not_published(self):
        # Invented counts, not research participants.
        internal = pd.DataFrame({'rule':['Example'], 'eligible_households':[50],
            'flagged_households':[15], 'returning_flags':[14],
            'captured_nonreturners':[1], 'missed_nonreturners':[2],
            'returning_share_of_flags':[14/15]})
        public = public_scorecard(internal)
        self.assertNotIn('captured_nonreturners', public.columns)
        self.assertNotIn('missed_nonreturners', public.columns)
        self.assertTrue(pd.isna(public.returning_flags.iloc[0]))
        self.assertTrue(pd.isna(public.returning_share_of_flags.iloc[0]))

    def test_small_eligibility_reasons_are_combined(self):
        # Invented example with a small exclusion reason.
        internal = pd.DataFrame({'eligibility':['Eligible','Reason A','Reason B'],
                                 'households':[50,12,2]})
        public = public_eligibility(internal)
        self.assertEqual(public.households.tolist(), [50,14])
        self.assertNotIn('Reason B', public.eligibility.tolist())


if __name__ == '__main__':
    unittest.main()
