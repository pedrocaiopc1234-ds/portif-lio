-- Resumo numérico por classe de churn
WITH numeric_data AS (
    SELECT TRIM(Churn) AS churn,
           CAST(NULLIF(TRIM(tenure), '') AS REAL) AS tenure_months,
           CAST(NULLIF(TRIM(MonthlyCharges), '') AS REAL) AS monthly_charges,
           CAST(NULLIF(TRIM(TotalCharges), '') AS REAL) AS total_charges
    FROM raw_telco
)
SELECT churn, COUNT(*) AS customers,
       ROUND(AVG(tenure_months), 2) AS mean_tenure_months,
       ROUND(AVG(monthly_charges), 2) AS mean_monthly_charges,
       ROUND(AVG(total_charges), 2) AS mean_total_charges,
       ROUND(MIN(tenure_months), 2) AS min_tenure,
       ROUND(MAX(tenure_months), 2) AS max_tenure
FROM numeric_data
GROUP BY churn
ORDER BY churn;

-- Correlação de Pearson entre o alvo binário e variáveis numéricas,
-- além das relações entre tenure, mensalidade e cobrança acumulada.
-- A codificação Yes=1/No=0 torna a correlação alvo-numérica equivalente
-- à correlação ponto-bisserial. Correlação não indica causalidade.
WITH parsed AS (
    SELECT CASE WHEN TRIM(Churn) = 'Yes' THEN 1.0 ELSE 0.0 END AS churn_flag,
           CAST(NULLIF(TRIM(tenure), '') AS REAL) AS tenure_months,
           CAST(NULLIF(TRIM(MonthlyCharges), '') AS REAL) AS monthly_charges,
           CAST(NULLIF(TRIM(TotalCharges), '') AS REAL) AS total_charges
    FROM raw_telco
), pairs AS (
    SELECT 'Churn x tenure' AS comparison, churn_flag AS x, tenure_months AS y FROM parsed WHERE tenure_months IS NOT NULL
    UNION ALL SELECT 'Churn x monthly charges', churn_flag, monthly_charges FROM parsed WHERE monthly_charges IS NOT NULL
    UNION ALL SELECT 'Churn x total charges', churn_flag, total_charges FROM parsed WHERE total_charges IS NOT NULL
    UNION ALL SELECT 'Tenure x monthly charges', tenure_months, monthly_charges FROM parsed WHERE tenure_months IS NOT NULL AND monthly_charges IS NOT NULL
    UNION ALL SELECT 'Tenure x total charges', tenure_months, total_charges FROM parsed WHERE tenure_months IS NOT NULL AND total_charges IS NOT NULL
    UNION ALL SELECT 'Monthly x total charges', monthly_charges, total_charges FROM parsed WHERE monthly_charges IS NOT NULL AND total_charges IS NOT NULL
), sums AS (
    SELECT comparison, COUNT(*) AS n,
           SUM(x) AS sum_x, SUM(y) AS sum_y,
           SUM(x * y) AS sum_xy, SUM(x * x) AS sum_x2, SUM(y * y) AS sum_y2
    FROM pairs GROUP BY comparison
)
SELECT comparison, n,
       ROUND((n * sum_xy - sum_x * sum_y) /
           SQRT((n * sum_x2 - sum_x * sum_x) * (n * sum_y2 - sum_y * sum_y)), 3) AS pearson_r
FROM sums
ORDER BY comparison;

-- Churn por faixas de cobrança mensal; faixas simples para leitura inicial.
WITH charge_data AS (
    SELECT CAST(NULLIF(TRIM(MonthlyCharges), '') AS REAL) AS monthly_charges,
           TRIM(Churn) AS churn
    FROM raw_telco
), binned AS (
    SELECT CASE
        WHEN monthly_charges < 35 THEN 'Menos de 35'
        WHEN monthly_charges < 70 THEN '35 a 69,99'
        WHEN monthly_charges < 100 THEN '70 a 99,99'
        ELSE '100 ou mais'
    END AS charge_band, churn
    FROM charge_data
    WHERE monthly_charges IS NOT NULL
)
SELECT charge_band, COUNT(*) AS customers,
       SUM(CASE WHEN churn = 'Yes' THEN 1 ELSE 0 END) AS churned,
       ROUND(100.0 * SUM(CASE WHEN churn = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 2) AS churn_rate_pct
FROM binned
GROUP BY charge_band
ORDER BY charge_band;

-- Comparação de médias é exploratória; diferenças podem refletir outras variáveis.
