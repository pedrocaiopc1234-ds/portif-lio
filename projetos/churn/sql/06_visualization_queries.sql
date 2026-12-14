-- Result set 1: composição do alvo
SELECT churn, COUNT(*) AS customers
FROM clean_telco
GROUP BY churn
ORDER BY churn;

-- Result set 2: churn por tipo de contrato
SELECT contract, COUNT(*) AS customers,
       SUM(churn_flag) AS churned,
       AVG(churn_flag) AS churn_rate
FROM clean_telco
GROUP BY contract
ORDER BY CASE contract WHEN 'Month-to-month' THEN 1 WHEN 'One year' THEN 2 ELSE 3 END;

-- Result set 3: churn por tempo de permanência
WITH bands AS (
    SELECT CASE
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
SELECT tenure_band, COUNT(*) AS customers,
       SUM(churn_flag) AS churned,
       AVG(churn_flag) AS churn_rate
FROM bands
GROUP BY tenure_band, band_order
ORDER BY band_order;

-- Result set 4: churn por forma de pagamento
SELECT payment_method, COUNT(*) AS customers,
       SUM(churn_flag) AS churned,
       AVG(churn_flag) AS churn_rate
FROM clean_telco
GROUP BY payment_method
ORDER BY churn_rate DESC;

-- Result set 5: médias de variáveis numéricas por churn
SELECT churn, COUNT(*) AS customers,
       AVG(tenure_months) AS mean_tenure_months,
       AVG(monthly_charges) AS mean_monthly_charges,
       AVG(total_charges) AS mean_total_charges
FROM clean_telco
GROUP BY churn
ORDER BY churn;

-- Result set 6: distribuição de cobrança mensal em faixas, por classe
WITH bands AS (
    SELECT CASE
        WHEN monthly_charges < 35 THEN 'Menos de 35'
        WHEN monthly_charges < 70 THEN '35 a 69,99'
        WHEN monthly_charges < 100 THEN '70 a 99,99'
        ELSE '100 ou mais'
    END AS charge_band,
    CASE
        WHEN monthly_charges < 35 THEN 1
        WHEN monthly_charges < 70 THEN 2
        WHEN monthly_charges < 100 THEN 3
        ELSE 4
    END AS band_order,
    churn, churn_flag
    FROM clean_telco
)
SELECT charge_band, churn, COUNT(*) AS customers,
       SUM(churn_flag) AS churned,
       AVG(churn_flag) AS churn_rate
FROM bands
GROUP BY charge_band, band_order, churn
ORDER BY band_order, churn;
