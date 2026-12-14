-- Relação de TotalCharges com tenure * MonthlyCharges.
-- TotalCharges é acumulado e não precisa ser exatamente igual ao produto,
-- mas alta associação indicaria informação parcialmente sobreposta.
WITH parsed AS (
    SELECT CAST(NULLIF(TRIM(tenure), '') AS REAL) AS tenure_months,
           CAST(NULLIF(TRIM(MonthlyCharges), '') AS REAL) AS monthly_charges,
           CAST(NULLIF(TRIM(TotalCharges), '') AS REAL) AS total_charges
    FROM raw_telco
)
SELECT COUNT(*) AS rows_with_all_values,
       ROUND(AVG(total_charges - tenure_months * monthly_charges), 2) AS mean_total_minus_product,
       ROUND(AVG(ABS(total_charges - tenure_months * monthly_charges)), 2) AS mean_abs_difference
FROM parsed
WHERE tenure_months IS NOT NULL
  AND monthly_charges IS NOT NULL
  AND total_charges IS NOT NULL;

-- Serviços complementares e os estados "No internet service".
-- A consulta evidencia a dependência estrutural com InternetService.
SELECT TRIM(InternetService) AS internet_service,
       TRIM(OnlineSecurity) AS online_security,
       COUNT(*) AS customers
FROM raw_telco
GROUP BY TRIM(InternetService), TRIM(OnlineSecurity)
ORDER BY internet_service, online_security;

-- customerID é identificador, não uma característica comportamental.
-- Verificação de duplicidade pelo conteúdo completo (pode revelar linhas repetidas).
SELECT COUNT(*) AS exact_duplicate_groups
FROM (
    SELECT customerID, gender, SeniorCitizen, Partner, Dependents, tenure,
           PhoneService, MultipleLines, InternetService, OnlineSecurity,
           OnlineBackup, DeviceProtection, TechSupport, StreamingTV,
           StreamingMovies, Contract, PaperlessBilling, PaymentMethod,
           MonthlyCharges, TotalCharges, Churn
    FROM raw_telco
    GROUP BY customerID, gender, SeniorCitizen, Partner, Dependents, tenure,
             PhoneService, MultipleLines, InternetService, OnlineSecurity,
             OnlineBackup, DeviceProtection, TechSupport, StreamingTV,
             StreamingMovies, Contract, PaperlessBilling, PaymentMethod,
             MonthlyCharges, TotalCharges, Churn
    HAVING COUNT(*) > 1
);
