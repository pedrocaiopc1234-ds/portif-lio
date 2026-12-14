# Resultados da EDA em SQL

Arquivo analisado: `WA_Fn-UseC_-Telco-Customer-Churn.csv`

## 01_quality_and_target.sql

| rows_total | unique_customers | duplicate_id_rows |
| --- | --- | --- |
| 7043 | 7043 | 0 |

| churn_label | customers | pct |
| --- | --- | --- |
| No | 5174 | 73.46 |
| Yes | 1869 | 26.54 |

| missing_customer_id | missing_churn | missing_tenure | missing_monthly_charges | blank_total_charges |
| --- | --- | --- | --- | --- |
| 0 | 0 | 0 | 0 | 11 |

| field | unexpected_value | n |
| --- | --- | --- |

| tenure_months | customers | blank_total_charges |
| --- | --- | --- |
| 0 | 11 | 11 |

## 02_churn_segments.sql

| dimension | segment | customers | churned | churn_rate_pct |
| --- | --- | --- | --- | --- |
| Contract | Month-to-month | 3875 | 1655 | 42.71 |
| Contract | One year | 1473 | 166 | 11.27 |
| Contract | Two year | 1695 | 48 | 2.83 |
| Dependents | No | 4933 | 1543 | 31.28 |
| Dependents | Yes | 2110 | 326 | 15.45 |
| InternetService | Fiber optic | 3096 | 1297 | 41.89 |
| InternetService | DSL | 2421 | 459 | 18.96 |
| InternetService | No | 1526 | 113 | 7.4 |
| OnlineSecurity | No | 3498 | 1461 | 41.77 |
| OnlineSecurity | Yes | 2019 | 295 | 14.61 |
| OnlineSecurity | No internet service | 1526 | 113 | 7.4 |
| PaperlessBilling | Yes | 4171 | 1400 | 33.57 |
| PaperlessBilling | No | 2872 | 469 | 16.33 |
| PaymentMethod | Electronic check | 2365 | 1071 | 45.29 |
| PaymentMethod | Mailed check | 1612 | 308 | 19.11 |
| PaymentMethod | Bank transfer (automatic) | 1544 | 258 | 16.71 |
| PaymentMethod | Credit card (automatic) | 1522 | 232 | 15.24 |
| SeniorCitizen | 1 | 1142 | 476 | 41.68 |
| SeniorCitizen | 0 | 5901 | 1393 | 23.61 |
| TechSupport | No | 3473 | 1446 | 41.64 |
| TechSupport | Yes | 2044 | 310 | 15.17 |
| TechSupport | No internet service | 1526 | 113 | 7.4 |

| tenure_band | customers | churned | churn_rate_pct |
| --- | --- | --- | --- |
| 00-06 meses | 1481 | 784 | 52.94 |
| 07-12 meses | 705 | 253 | 35.89 |
| 13-24 meses | 1024 | 294 | 28.71 |
| 25-48 meses | 1594 | 325 | 20.39 |
| 49+ meses | 2239 | 213 | 9.51 |

## 03_numeric_relationships.sql

| churn | customers | mean_tenure_months | mean_monthly_charges | mean_total_charges | min_tenure | max_tenure |
| --- | --- | --- | --- | --- | --- | --- |
| No | 5174 | 37.57 | 61.27 | 2555.34 | 0.0 | 72.0 |
| Yes | 1869 | 17.98 | 74.44 | 1531.8 | 1.0 | 72.0 |

| comparison | n | pearson_r |
| --- | --- | --- |
| Churn x monthly charges | 7043 | 0.193 |
| Churn x tenure | 7043 | -0.352 |
| Churn x total charges | 7032 | -0.199 |
| Monthly x total charges | 7032 | 0.651 |
| Tenure x monthly charges | 7043 | 0.248 |
| Tenure x total charges | 7032 | 0.826 |

| charge_band | customers | churned | churn_rate_pct |
| --- | --- | --- | --- |
| 100 ou mais | 908 | 257 | 28.3 |
| 35 a 69,99 | 1721 | 407 | 23.65 |
| 70 a 99,99 | 2683 | 1017 | 37.91 |
| Menos de 35 | 1731 | 188 | 10.86 |

## 04_redundancy_checks.sql

| rows_with_all_values | mean_total_minus_product | mean_abs_difference |
| --- | --- | --- |
| 7032 | 0.15 | 45.09 |

| internet_service | online_security | customers |
| --- | --- | --- |
| DSL | No | 1241 |
| DSL | Yes | 1180 |
| Fiber optic | No | 2257 |
| Fiber optic | Yes | 839 |
| No | No internet service | 1526 |

| exact_duplicate_groups |
| --- |
| 0 |

## 05_preprocessing.sql

| rows_clean | churned | null_tenure | null_monthly_charges | null_total_charges | zero_tenure_zero_total |
| --- | --- | --- | --- | --- | --- |
| 7043 | 1869 | 0 | 0 | 0 | 11 |

