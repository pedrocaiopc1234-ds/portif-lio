-- Camada tratada para análise e etapas futuras de modelagem.
-- A tabela raw_telco não é alterada: preservamos a origem para auditoria.
DROP VIEW IF EXISTS clean_telco;

CREATE VIEW clean_telco AS
SELECT
    TRIM(customerID) AS customer_id,
    TRIM(gender) AS gender,
    CAST(NULLIF(TRIM(SeniorCitizen), '') AS INTEGER) AS senior_citizen,
    TRIM(Partner) AS partner,
    TRIM(Dependents) AS dependents,
    CAST(NULLIF(TRIM(tenure), '') AS INTEGER) AS tenure_months,
    TRIM(PhoneService) AS phone_service,
    TRIM(MultipleLines) AS multiple_lines,
    TRIM(InternetService) AS internet_service,
    TRIM(OnlineSecurity) AS online_security,
    TRIM(OnlineBackup) AS online_backup,
    TRIM(DeviceProtection) AS device_protection,
    TRIM(TechSupport) AS tech_support,
    TRIM(StreamingTV) AS streaming_tv,
    TRIM(StreamingMovies) AS streaming_movies,
    TRIM(Contract) AS contract,
    TRIM(PaperlessBilling) AS paperless_billing,
    TRIM(PaymentMethod) AS payment_method,
    CAST(NULLIF(TRIM(MonthlyCharges), '') AS REAL) AS monthly_charges,
    CASE
        WHEN TRIM(TotalCharges) = '' AND CAST(NULLIF(TRIM(tenure), '') AS INTEGER) = 0 THEN 0.0
        WHEN TRIM(TotalCharges) = '' THEN NULL
        ELSE CAST(TRIM(TotalCharges) AS REAL)
    END AS total_charges,
    TRIM(Churn) AS churn,
    CASE WHEN TRIM(Churn) = 'Yes' THEN 1 ELSE 0 END AS churn_flag
FROM raw_telco;

-- Verificações da camada tratada: contagem, alvo e campos numéricos nulos.
SELECT COUNT(*) AS rows_clean,
       SUM(CASE WHEN churn_flag = 1 THEN 1 ELSE 0 END) AS churned,
       SUM(CASE WHEN tenure_months IS NULL THEN 1 ELSE 0 END) AS null_tenure,
       SUM(CASE WHEN monthly_charges IS NULL THEN 1 ELSE 0 END) AS null_monthly_charges,
       SUM(CASE WHEN total_charges IS NULL THEN 1 ELSE 0 END) AS null_total_charges,
       SUM(CASE WHEN tenure_months = 0 AND total_charges = 0 THEN 1 ELSE 0 END) AS zero_tenure_zero_total
FROM clean_telco;
