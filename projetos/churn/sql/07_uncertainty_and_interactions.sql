-- Result set 1: Wilson 95% confidence intervals for churn rates by contract.
-- Intervals quantify sampling uncertainty under a binomial approximation;
-- they do not turn the convenience sample into a causal or population study.
WITH counts AS (
    SELECT contract, COUNT(*) AS n, SUM(churn_flag) AS churned
    FROM clean_telco
    GROUP BY contract
), rates AS (
    SELECT contract, n, churned, 1.0 * churned / n AS p,
           1.96 * 1.96 AS z2
    FROM counts
)
SELECT contract, n AS customers, churned,
       ROUND(100.0 * p, 2) AS churn_rate_pct,
       ROUND(100.0 * ((p + z2 / (2.0 * n)) / (1.0 + z2 / n)
           - 1.96 * SQRT(p * (1.0 - p) / n + z2 / (4.0 * n * n)) / (1.0 + z2 / n)), 2) AS wilson_95_lower_pct,
       ROUND(100.0 * ((p + z2 / (2.0 * n)) / (1.0 + z2 / n)
           + 1.96 * SQRT(p * (1.0 - p) / n + z2 / (4.0 * n * n)) / (1.0 + z2 / n)), 2) AS wilson_95_upper_pct
FROM rates
ORDER BY CASE contract WHEN 'Month-to-month' THEN 1 WHEN 'One year' THEN 2 ELSE 3 END;

-- Result set 2: approximate risk difference for monthly vs two-year contracts.
-- This is an unadjusted descriptive contrast, not a treatment effect.
WITH counts AS (
    SELECT contract, COUNT(*) AS n, SUM(churn_flag) AS churned,
           1.0 * SUM(churn_flag) / COUNT(*) AS p
    FROM clean_telco
    WHERE contract IN ('Month-to-month', 'Two year')
    GROUP BY contract
), comparison AS (
    SELECT a.n AS n_monthly, a.p AS p_monthly,
           b.n AS n_two_year, b.p AS p_two_year,
           a.p - b.p AS risk_difference
    FROM counts a CROSS JOIN counts b
    WHERE a.contract = 'Month-to-month' AND b.contract = 'Two year'
)
SELECT n_monthly, n_two_year,
       ROUND(100.0 * risk_difference, 2) AS risk_difference_pp,
       ROUND(100.0 * (risk_difference - 1.96 * SQRT(
           p_monthly * (1.0 - p_monthly) / n_monthly
           + p_two_year * (1.0 - p_two_year) / n_two_year)), 2) AS approx_95_lower_pp,
       ROUND(100.0 * (risk_difference + 1.96 * SQRT(
           p_monthly * (1.0 - p_monthly) / n_monthly
           + p_two_year * (1.0 - p_two_year) / n_two_year)), 2) AS approx_95_upper_pp
FROM comparison;

-- Result set 3: contract x tenure interaction table.
-- Small cells are flagged because their rate estimates are less stable.
WITH bands AS (
    SELECT contract,
           CASE
               WHEN tenure_months BETWEEN 0 AND 6 THEN '00-06 meses'
               WHEN tenure_months BETWEEN 7 AND 12 THEN '07-12 meses'
               WHEN tenure_months BETWEEN 13 AND 24 THEN '13-24 meses'
               WHEN tenure_months BETWEEN 25 AND 48 THEN '25-48 meses'
               ELSE '49+ meses'
           END AS tenure_band,
           CASE
               WHEN tenure_months BETWEEN 0 AND 6 THEN 1
               WHEN tenure_months BETWEEN 7 AND 12 THEN 2
               WHEN tenure_months BETWEEN 13 AND 24 THEN 3
               WHEN tenure_months BETWEEN 25 AND 48 THEN 4
               ELSE 5
           END AS band_order,
           churn_flag
    FROM clean_telco
)
SELECT contract, tenure_band, COUNT(*) AS customers,
       SUM(churn_flag) AS churned,
       ROUND(100.0 * AVG(churn_flag), 2) AS churn_rate_pct,
       CASE WHEN COUNT(*) < 30 THEN 'small sample: interpret cautiously' ELSE 'n >= 30' END AS sample_note
FROM bands
GROUP BY contract, tenure_band, band_order
ORDER BY CASE contract WHEN 'Month-to-month' THEN 1 WHEN 'One year' THEN 2 ELSE 3 END,
         band_order;

-- Result set 4: internet service x technical support interaction.
SELECT internet_service, tech_support, COUNT(*) AS customers,
       SUM(churn_flag) AS churned,
       ROUND(100.0 * AVG(churn_flag), 2) AS churn_rate_pct,
       CASE WHEN COUNT(*) < 30 THEN 'small sample: interpret cautiously' ELSE 'n >= 30' END AS sample_note
FROM clean_telco
GROUP BY internet_service, tech_support
ORDER BY internet_service, tech_support;
