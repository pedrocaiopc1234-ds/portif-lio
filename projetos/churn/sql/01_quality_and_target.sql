-- Tamanho e unicidade de clientes
SELECT COUNT(*) AS rows_total,
       COUNT(DISTINCT customerID) AS unique_customers,
       COUNT(*) - COUNT(DISTINCT customerID) AS duplicate_id_rows
FROM raw_telco;

-- Valores do alvo e possíveis rótulos inesperados
SELECT TRIM(Churn) AS churn_label, COUNT(*) AS customers,
       ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM raw_telco), 2) AS pct
FROM raw_telco
GROUP BY TRIM(Churn)
ORDER BY customers DESC;

-- Valores ausentes ou em branco nos campos relevantes
SELECT
    SUM(CASE WHEN customerID IS NULL OR TRIM(customerID) = '' THEN 1 ELSE 0 END) AS missing_customer_id,
    SUM(CASE WHEN Churn IS NULL OR TRIM(Churn) = '' THEN 1 ELSE 0 END) AS missing_churn,
    SUM(CASE WHEN tenure IS NULL OR TRIM(tenure) = '' THEN 1 ELSE 0 END) AS missing_tenure,
    SUM(CASE WHEN MonthlyCharges IS NULL OR TRIM(MonthlyCharges) = '' THEN 1 ELSE 0 END) AS missing_monthly_charges,
    SUM(CASE WHEN TotalCharges IS NULL OR TRIM(TotalCharges) = '' THEN 1 ELSE 0 END) AS blank_total_charges
FROM raw_telco;

-- Verificar campos com categorias fora dos valores esperados
SELECT 'Contract' AS field, TRIM(Contract) AS unexpected_value, COUNT(*) AS n
FROM raw_telco WHERE TRIM(Contract) NOT IN ('Month-to-month', 'One year', 'Two year')
GROUP BY TRIM(Contract)
UNION ALL
SELECT 'Churn', TRIM(Churn), COUNT(*)
FROM raw_telco WHERE TRIM(Churn) NOT IN ('Yes', 'No')
GROUP BY TRIM(Churn);

-- A base conhecida tem clientes novos sem TotalCharges preenchido.
-- Confirmar a relação com tenure antes de decidir como tratar esses registros.
SELECT CAST(NULLIF(TRIM(tenure), '') AS INTEGER) AS tenure_months,
       COUNT(*) AS customers,
       SUM(CASE WHEN TotalCharges IS NULL OR TRIM(TotalCharges) = '' THEN 1 ELSE 0 END) AS blank_total_charges
FROM raw_telco
GROUP BY CAST(NULLIF(TRIM(tenure), '') AS INTEGER)
HAVING blank_total_charges > 0
ORDER BY tenure_months;
