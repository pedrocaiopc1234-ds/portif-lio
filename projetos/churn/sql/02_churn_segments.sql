-- Churn por contrato, serviços, cobrança e perfil demográfico.
-- Taxas são descritivas; categorias de serviço podem ser condicionadas
-- à disponibilidade de internet/telefone.
WITH segment_rows AS (
    SELECT 'Contract' AS dimension, TRIM(Contract) AS segment, TRIM(Churn) AS churn FROM raw_telco
    UNION ALL SELECT 'InternetService', TRIM(InternetService), TRIM(Churn) FROM raw_telco
    UNION ALL SELECT 'PaymentMethod', TRIM(PaymentMethod), TRIM(Churn) FROM raw_telco
    UNION ALL SELECT 'PaperlessBilling', TRIM(PaperlessBilling), TRIM(Churn) FROM raw_telco
    UNION ALL SELECT 'TechSupport', TRIM(TechSupport), TRIM(Churn) FROM raw_telco
    UNION ALL SELECT 'OnlineSecurity', TRIM(OnlineSecurity), TRIM(Churn) FROM raw_telco
    UNION ALL SELECT 'SeniorCitizen', TRIM(SeniorCitizen), TRIM(Churn) FROM raw_telco
    UNION ALL SELECT 'Dependents', TRIM(Dependents), TRIM(Churn) FROM raw_telco
)
SELECT dimension, segment,
       COUNT(*) AS customers,
       SUM(CASE WHEN churn = 'Yes' THEN 1 ELSE 0 END) AS churned,
       ROUND(100.0 * SUM(CASE WHEN churn = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 2) AS churn_rate_pct
FROM segment_rows
GROUP BY dimension, segment
ORDER BY dimension, churn_rate_pct DESC;

-- Taxa de churn por faixa de permanência: útil para detectar padrões não lineares.
WITH tenure_data AS (
    SELECT CAST(NULLIF(TRIM(tenure), '') AS INTEGER) AS tenure_months,
           TRIM(Churn) AS churn
    FROM raw_telco
), binned AS (
    SELECT CASE
        WHEN tenure_months BETWEEN 0 AND 6 THEN '00-06 meses'
        WHEN tenure_months BETWEEN 7 AND 12 THEN '07-12 meses'
        WHEN tenure_months BETWEEN 13 AND 24 THEN '13-24 meses'
        WHEN tenure_months BETWEEN 25 AND 48 THEN '25-48 meses'
        ELSE '49+ meses'
    END AS tenure_band, churn
    FROM tenure_data
    WHERE tenure_months IS NOT NULL
)
SELECT tenure_band, COUNT(*) AS customers,
       SUM(CASE WHEN churn = 'Yes' THEN 1 ELSE 0 END) AS churned,
       ROUND(100.0 * SUM(CASE WHEN churn = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 2) AS churn_rate_pct
FROM binned
GROUP BY tenure_band
ORDER BY tenure_band;
