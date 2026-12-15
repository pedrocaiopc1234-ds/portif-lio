-- Visão para priorização: combina taxa de churn, volume do segmento e cobrança observada.
-- A cobrança de clientes que cancelaram é descritiva; não representa receita recuperável.
WITH segments AS (
    SELECT 'Contrato' AS dimension, contract AS segment,
           COUNT(*) AS customers,
           SUM(churn_flag) AS observed_churners,
           AVG(churn_flag) AS churn_rate,
           AVG(monthly_charges) AS avg_monthly_charge,
           SUM(CASE WHEN churn_flag = 1 THEN monthly_charges ELSE 0 END) AS monthly_charges_of_churners
    FROM clean_telco GROUP BY contract
    UNION ALL
    SELECT 'Pagamento', payment_method, COUNT(*), SUM(churn_flag), AVG(churn_flag),
           AVG(monthly_charges),
           SUM(CASE WHEN churn_flag = 1 THEN monthly_charges ELSE 0 END)
    FROM clean_telco GROUP BY payment_method
    UNION ALL
    SELECT 'Permanência',
           CASE WHEN tenure_months <= 6 THEN '00-06 meses'
                WHEN tenure_months <= 12 THEN '07-12 meses'
                WHEN tenure_months <= 24 THEN '13-24 meses'
                WHEN tenure_months <= 48 THEN '25-48 meses'
                ELSE '49+ meses' END,
           COUNT(*), SUM(churn_flag), AVG(churn_flag), AVG(monthly_charges),
           SUM(CASE WHEN churn_flag = 1 THEN monthly_charges ELSE 0 END)
    FROM clean_telco
    GROUP BY CASE WHEN tenure_months <= 6 THEN '00-06 meses'
                  WHEN tenure_months <= 12 THEN '07-12 meses'
                  WHEN tenure_months <= 24 THEN '13-24 meses'
                  WHEN tenure_months <= 48 THEN '25-48 meses'
                  ELSE '49+ meses' END
)
SELECT dimension, segment, customers, observed_churners,
       ROUND(100.0 * churn_rate, 2) AS churn_rate_pct,
       ROUND(avg_monthly_charge, 2) AS avg_monthly_charge,
       ROUND(monthly_charges_of_churners, 2) AS monthly_charges_of_observed_churners,
       ROUND(100.0 * customers / SUM(customers) OVER (PARTITION BY dimension), 2) AS segment_share_pct
FROM segments
ORDER BY dimension, observed_churners DESC, churn_rate_pct DESC;
