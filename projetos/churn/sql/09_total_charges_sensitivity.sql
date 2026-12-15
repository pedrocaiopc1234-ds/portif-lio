-- Sensibilidade à decisão de preencher vazios de TotalCharges com zero.
-- O cenário de exclusão mostra como muda a prevalência se os 11 registros forem removidos.
SELECT 'Base completa (vazios tratados como zero)' AS scenario,
       COUNT(*) AS customers,
       SUM(churn_flag) AS observed_churners,
       ROUND(100.0 * AVG(churn_flag), 2) AS churn_rate_pct,
       SUM(CASE WHEN total_charges = 0 THEN 1 ELSE 0 END) AS zero_total_charges
FROM clean_telco
UNION ALL
SELECT 'Excluindo registros com TotalCharges originalmente vazio',
       COUNT(*), SUM(churn_flag), ROUND(100.0 * AVG(churn_flag), 2),
       SUM(CASE WHEN total_charges = 0 THEN 1 ELSE 0 END)
FROM clean_telco
WHERE customer_id NOT IN (
    SELECT TRIM(customerID) FROM raw_telco WHERE TRIM(TotalCharges) = ''
);

SELECT 'Registros com TotalCharges originalmente vazio' AS group_name,
       COUNT(*) AS customers,
       SUM(c.churn_flag) AS observed_churners,
       ROUND(100.0 * AVG(c.churn_flag), 2) AS churn_rate_pct,
       MIN(c.tenure_months) AS min_tenure_months,
       MAX(c.tenure_months) AS max_tenure_months
FROM clean_telco c
JOIN raw_telco r ON TRIM(r.customerID) = c.customer_id
WHERE TRIM(r.TotalCharges) = '';
