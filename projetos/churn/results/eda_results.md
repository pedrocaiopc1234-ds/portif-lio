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

## 06_visualization_queries.sql

| churn | customers |
| --- | --- |
| No | 5174 |
| Yes | 1869 |

| contract | customers | churned | churn_rate |
| --- | --- | --- | --- |
| Month-to-month | 3875 | 1655 | 0.4270967741935484 |
| One year | 1473 | 166 | 0.11269517990495587 |
| Two year | 1695 | 48 | 0.02831858407079646 |

| tenure_band | customers | churned | churn_rate |
| --- | --- | --- | --- |
| 00-06 meses | 1481 | 784 | 0.5293720459149224 |
| 07-12 meses | 705 | 253 | 0.3588652482269504 |
| 13-24 meses | 1024 | 294 | 0.287109375 |
| 25-48 meses | 1594 | 325 | 0.2038895859473024 |
| 49+ meses | 2239 | 213 | 0.09513175524787852 |

| payment_method | customers | churned | churn_rate |
| --- | --- | --- | --- |
| Electronic check | 2365 | 1071 | 0.4528541226215645 |
| Mailed check | 1612 | 308 | 0.19106699751861042 |
| Bank transfer (automatic) | 1544 | 258 | 0.16709844559585493 |
| Credit card (automatic) | 1522 | 232 | 0.15243101182654403 |

| churn | customers | mean_tenure_months | mean_monthly_charges | mean_total_charges |
| --- | --- | --- | --- | --- |
| No | 5174 | 37.56996521066873 | 61.26512369540008 | 2549.911441824507 |
| Yes | 1869 | 17.979133226324237 | 74.44133226324237 | 1531.7960941680042 |

| charge_band | churn | customers | churned | churn_rate |
| --- | --- | --- | --- | --- |
| Menos de 35 | No | 1543 | 0 | 0.0 |
| Menos de 35 | Yes | 188 | 188 | 1.0 |
| 35 a 69,99 | No | 1314 | 0 | 0.0 |
| 35 a 69,99 | Yes | 407 | 407 | 1.0 |
| 70 a 99,99 | No | 1666 | 0 | 0.0 |
| 70 a 99,99 | Yes | 1017 | 1017 | 1.0 |
| 100 ou mais | No | 651 | 0 | 0.0 |
| 100 ou mais | Yes | 257 | 257 | 1.0 |

## 07_uncertainty_and_interactions.sql

| contract | customers | churned | churn_rate_pct | wilson_95_lower_pct | wilson_95_upper_pct |
| --- | --- | --- | --- | --- | --- |
| Month-to-month | 3875 | 1655 | 42.71 | 41.16 | 44.27 |
| One year | 1473 | 166 | 11.27 | 9.75 | 12.99 |
| Two year | 1695 | 48 | 2.83 | 2.14 | 3.73 |

| n_monthly | n_two_year | risk_difference_pp | approx_95_lower_pp | approx_95_upper_pp |
| --- | --- | --- | --- | --- |
| 3875 | 1695 | 39.88 | 38.13 | 41.62 |

| contract | tenure_band | customers | churned | churn_rate_pct | sample_note |
| --- | --- | --- | --- | --- | --- |
| Month-to-month | 00-06 meses | 1413 | 780 | 55.2 | n >= 30 |
| Month-to-month | 07-12 meses | 581 | 244 | 42.0 | n >= 30 |
| Month-to-month | 13-24 meses | 737 | 278 | 37.72 | n >= 30 |
| Month-to-month | 25-48 meses | 802 | 264 | 32.92 | n >= 30 |
| Month-to-month | 49+ meses | 342 | 89 | 26.02 | n >= 30 |
| One year | 00-06 meses | 39 | 4 | 10.26 | n >= 30 |
| One year | 07-12 meses | 85 | 9 | 10.59 | n >= 30 |
| One year | 13-24 meses | 197 | 16 | 8.12 | n >= 30 |
| One year | 25-48 meses | 518 | 55 | 10.62 | n >= 30 |
| One year | 49+ meses | 634 | 82 | 12.93 | n >= 30 |
| Two year | 00-06 meses | 29 | 0 | 0.0 | small sample: interpret cautiously |
| Two year | 07-12 meses | 39 | 0 | 0.0 | n >= 30 |
| Two year | 13-24 meses | 90 | 0 | 0.0 | n >= 30 |
| Two year | 25-48 meses | 274 | 6 | 2.19 | n >= 30 |
| Two year | 49+ meses | 1263 | 42 | 3.33 | n >= 30 |

| internet_service | tech_support | customers | churned | churn_rate_pct | sample_note |
| --- | --- | --- | --- | --- | --- |
| DSL | No | 1243 | 345 | 27.76 | n >= 30 |
| DSL | Yes | 1178 | 114 | 9.68 | n >= 30 |
| Fiber optic | No | 2230 | 1101 | 49.37 | n >= 30 |
| Fiber optic | Yes | 866 | 196 | 22.63 | n >= 30 |
| No | No internet service | 1526 | 113 | 7.4 | n >= 30 |

## 08_business_segments.sql

| dimension | segment | customers | observed_churners | churn_rate_pct | avg_monthly_charge | monthly_charges_of_observed_churners | segment_share_pct |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Contrato | Month-to-month | 3875 | 1655 | 42.71 | 66.4 | 120847.1 | 55.02 |
| Contrato | One year | 1473 | 166 | 11.27 | 65.05 | 14118.45 | 20.91 |
| Contrato | Two year | 1695 | 48 | 2.83 | 60.77 | 4165.3 | 24.07 |
| Pagamento | Electronic check | 2365 | 1071 | 45.29 | 76.26 | 84288.75 | 33.58 |
| Pagamento | Mailed check | 1612 | 308 | 19.11 | 43.92 | 16803.6 | 22.89 |
| Pagamento | Bank transfer (automatic) | 1544 | 258 | 16.71 | 67.19 | 20091.9 | 21.92 |
| Pagamento | Credit card (automatic) | 1522 | 232 | 15.24 | 66.51 | 17946.6 | 21.61 |
| Permanência | 00-06 meses | 1481 | 784 | 52.94 | 54.74 | 49896.1 | 21.03 |
| Permanência | 25-48 meses | 1594 | 325 | 20.39 | 65.93 | 27462.5 | 22.63 |
| Permanência | 13-24 meses | 1024 | 294 | 28.71 | 61.36 | 23081.65 | 14.54 |
| Permanência | 07-12 meses | 705 | 253 | 35.89 | 58.95 | 19058.15 | 10.01 |
| Permanência | 49+ meses | 2239 | 213 | 9.51 | 73.95 | 19632.45 | 31.79 |

## 09_total_charges_sensitivity.sql

| scenario | customers | observed_churners | churn_rate_pct | zero_total_charges |
| --- | --- | --- | --- | --- |
| Base completa (vazios tratados como zero) | 7043 | 1869 | 26.54 | 11 |
| Excluindo registros com TotalCharges originalmente vazio | 7032 | 1869 | 26.58 | 0 |

| group_name | customers | observed_churners | churn_rate_pct | min_tenure_months | max_tenure_months |
| --- | --- | --- | --- | --- | --- |
| Registros com TotalCharges originalmente vazio | 11 | 0 | 0.0 | 0 | 0 |

