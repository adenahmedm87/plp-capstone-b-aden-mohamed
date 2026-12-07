-- Q1. How many diary records, households and mobile-activity days are available?
SELECT COUNT(*) AS retained_records,
       COUNT(DISTINCT household_key) AS observed_households,
       SUM(is_mobile) AS mobile_related_records,
       (SELECT COUNT(*) FROM mobile_days) AS mobile_activity_days
FROM events;

-- Q2. How does observed monthly mobile participation vary? This is not market growth.
SELECT substr(month,1,7) AS month,
       SUM(household_months) AS active_households,
       SUM(mobile_activity_days) AS mobile_activity_days
FROM published_activity
GROUP BY month
HAVING SUM(household_months) >= 10
ORDER BY month;

-- Q3. Which diary-entry classes contain mobile-related activity? Join checks coverage.
SELECT CASE WHEN e.class_code = 'findev' THEN 'Financial devices'
            ELSE 'Other diary classes combined' END AS reporting_class,
       COUNT(*) AS mobile_related_records
FROM events AS e
JOIN households AS h ON e.household_key = h.household_key
WHERE e.is_mobile = 1
  AND date(e.event_date) BETWEEN date(h.observation_start) AND date(h.observation_end)
GROUP BY reporting_class
HAVING COUNT(DISTINCT e.household_key) >= 10
ORDER BY mobile_related_records DESC;

-- Q4. How long are gaps between consecutive activity days? LAG avoids duplicate-day gaps.
WITH ordered_days AS (
    SELECT household_key, event_date,
           LAG(event_date) OVER (PARTITION BY household_key ORDER BY event_date) AS prior_date
    FROM mobile_days
), gaps AS (
    SELECT household_key, julianday(event_date) - julianday(prior_date) AS gap_days
    FROM ordered_days WHERE prior_date IS NOT NULL
)
SELECT CASE WHEN gap_days <= 7 THEN '1: 1–7 days'
            WHEN gap_days <= 30 THEN '2: 8–30 days'
            WHEN gap_days <= 60 THEN '3: 31–60 days'
            ELSE '4: More than 60 days' END AS gap_band,
       COUNT(*) AS intervals
FROM gaps
GROUP BY gap_band
HAVING COUNT(DISTINCT household_key) >= 10
ORDER BY gap_band;

-- Q5. What is the direction mix of positive gross recorded mobile-related value?
-- Diary entries can represent both sides of financial flows. This is not unique TPV or revenue.
SELECT direction, COUNT(*) AS positive_value_records,
       ROUND(SUM(amount_kes), 0) AS positive_gross_recorded_kes,
       ROUND(AVG(amount_kes), 2) AS average_recorded_kes
FROM events
WHERE is_mobile = 1 AND amount_kes > 0
GROUP BY direction
HAVING COUNT(DISTINCT household_key) >= 10
ORDER BY positive_gross_recorded_kes DESC;

-- Q6. How does observation coverage change across calendar quarters?
SELECT strftime('%Y', event_date) || '-Q' ||
       CAST((CAST(strftime('%m', event_date) AS INTEGER) + 2) / 3 AS INTEGER) AS quarter,
       COUNT(*) AS nonbalance_nongift_records
FROM events
WHERE is_activity = 1
GROUP BY quarter
HAVING COUNT(DISTINCT household_key) >= 10
ORDER BY quarter;

-- Q7. Do activity days and participating households move together month to month?
WITH monthly AS (
    SELECT substr(month,1,7) AS month,
           SUM(mobile_activity_days) AS activity_days,
           SUM(household_months) AS active_households
    FROM published_activity
    GROUP BY month
    HAVING SUM(household_months) >= 10
), intensity AS (
    SELECT *, 1.0 * activity_days / active_households AS days_per_active_household
    FROM monthly
)
SELECT *, LAG(active_households) OVER (ORDER BY month) AS prior_active_households,
       ROUND(days_per_active_household -
             LAG(days_per_active_household) OVER (ORDER BY month), 3) AS intensity_change_days
FROM intensity
ORDER BY month;
