# Modelagem de churn — comparação, ajuste e avaliação

> Classificação retrospectiva do rótulo `Churn` desta fotografia estática. A base não permite afirmar previsão temporal de churn futuro.

## Protocolo

- Divisão estratificada: treino 64%, validação 16% e teste final 20% da base; `random_state=42`.
- Comparação e ajuste: 5-fold `StratifiedKFold` somente no treino; validação separada para escolher o limiar; nenhum dado do teste foi usado na seleção do modelo, hiperparâmetros ou limiar.
- Pipeline: imputação, escalonamento numérico e one-hot encoding ajustados dentro de cada fold; `customer_id` excluído.
- Alvo de comparação inicial: F2 em probabilidades OOF para dar peso maior ao recall; hiperparâmetros otimizados por average precision. O limiar final foi escolhido apenas na validação separada.
- Desbalanceamento tratado com `class_weight` nos modelos compatíveis; sem oversampling. A prevalência natural foi mantida no teste.
- O teste separado foi avaliado uma única vez após congelar modelo e limiar.

## Comparação inicial em validação cruzada

| model | cv_average_precision | cv_threshold | cv_recall | cv_precision | cv_f1 | cv_f2 |
| --- | --- | --- | --- | --- | --- | --- |
| LogisticRegression | 0.655 | 0.360 | 0.904 | 0.450 | 0.601 | 0.752 |
| HistGradientBoosting | 0.621 | 0.115 | 0.905 | 0.414 | 0.568 | 0.731 |
| RandomForest | 0.609 | 0.140 | 0.893 | 0.422 | 0.573 | 0.730 |
| DecisionTree | 0.376 | 0.050 | 0.503 | 0.487 | 0.495 | 0.500 |

![Comparação de modelos em validação cruzada](figures/model_cv_comparison.png)

## Ajuste de hiperparâmetros

- Modelo selecionado antes do ajuste: **LogisticRegression**.
- `RandomizedSearchCV`: 14 amostragens aleatórias, 5 folds estratificados, objetivo `average_precision`.
- Melhor average precision média do search: **0.659**.
- Parâmetros escolhidos: `{"classifier__C": 2.897705266717829, "classifier__class_weight": null}`.
- Average precision em CV antes do ajuste: **0.655**; média de CV do search após ajuste: **0.659**.
- Limiar de decisão definido na validação para maximizar F2: **0.165** (F2=0.742, recall=0.893, precision=0.444).

![Trade-off de limiar calculado na validação](figures/threshold_tradeoff_validation.png)

## Avaliação final no conjunto de teste

Modelo: **LogisticRegression**; limiar congelado: **0.165**.

| precision | recall | f1 | f2 | balanced_accuracy | average_precision | roc_auc | tn | fp | fn | tp |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0.447 | 0.898 | 0.597 | 0.747 | 0.748 | 0.630 | 0.842 | 619.000 | 416.000 | 38.000 | 336.000 |

### Intervalos bootstrap de 95% das métricas no teste

ICs percentis com reamostragem estratificada por classe (1.000 réplicas), mantendo a prevalência do conjunto de teste.

| metric | lower_95 | upper_95 |
| --- | --- | --- |
| precision | 0.426 | 0.468 |
| recall | 0.866 | 0.928 |
| f1 | 0.575 | 0.619 |
| f2 | 0.723 | 0.771 |
| average_precision | 0.585 | 0.682 |
| brier_score | 0.129 | 0.147 |

![Matriz de confusão do teste final](figures/final_test_confusion_matrix.png)

Brier score no teste: **0.138** (menor é melhor; mede erro quadrático das probabilidades).

![Curva de calibração das probabilidades no teste final](figures/final_test_calibration.png)

## Interpretação e limites

Recall mede a fração dos churners observados que o classificador identificou; precision mede a fração dos alertas que corresponde a churners observados. F2 prioriza recall sobre precision (beta=2), mas não representa custo financeiro real sem custos de contato, oferta, falso alarme e cliente perdido.

O limiar escolhido na validação é uma decisão analítica, não uma política de retenção comprovada. Para operação, seria necessário definir capacidade de contato ou custos econômicos e selecionar o limiar correspondente.

Como não há timestamp, histórico nem definição de janela futura, nem a divisão estratificada nem as métricas finais demonstram performance em clientes futuros ou em outro período. A avaliação mede generalização para registros semelhantes da mesma base estática. Uma implantação exigiria dados point-in-time e validação temporal.

Os ICs bootstrap descrevem incerteza de amostragem condicional ao holdout e não corrigem viés de seleção, limitações da amostra ou ausência de validação temporal.
