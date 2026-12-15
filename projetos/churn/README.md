# Análise de churn de clientes de telecomunicações

Projeto de portfólio com EDA em **SQL (SQLite)**, pré-tratamento, visualização, comparação de classificadores, ajuste de hiperparâmetros e avaliação de churn. Python importa o CSV, executa as consultas SQL e conduz os pipelines de machine learning; os gráficos exploratórios representam agregações calculadas em SQL.

![Painel da análise exploratória de churn](results/figures/eda_overview.png)

## Objetivo de negócio

Investigar quais características estão associadas ao rótulo de churn desta base, construir uma avaliação reproduzível de classificadores e priorizar a identificação dos registros com churn observado.

As perguntas do projeto são:

- Qual é a proporção de clientes que cancelaram?
- Como as taxas de churn variam por contrato, permanência, forma de pagamento e serviços contratados?
- Como tempo de permanência, cobranças mensais e cobranças acumuladas se relacionam com churn?
- Há variáveis redundantes, valores ausentes, categorias inconsistentes ou dependências estruturais entre campos?
- Como preparar uma camada tratada sem sobrescrever os dados originais?

## Principais resultados

A análise foi executada sobre **7.043 clientes**. O alvo está moderadamente desbalanceado: 1.869 registros com churn e 5.174 sem churn.

| Achado descritivo | Resultado |
|---|---:|
| Proporção geral de churn | 26,54% |
| Contrato mensal | 42,71% de churn (1.655 de 3.875) |
| Contrato anual | 11,27% (166 de 1.473) |
| Contrato de dois anos | 2,83% (48 de 1.695) |
| Permanência de 0 a 6 meses | 52,94% (784 de 1.481) |
| Permanência de 49 meses ou mais | 9,51% (213 de 2.239) |
| Pagamento por cheque eletrônico | 45,29% (1.071 de 2.365) |
| Permanência média: churn vs. sem churn | 17,98 vs. 37,57 meses |
| Cobrança mensal média: churn vs. sem churn | 74,44 vs. 61,27 unidades originais |

As diferenças são associações observadas nesta amostra. Por exemplo, clientes com contrato mensal apresentam uma taxa maior de churn, mas os dados não provam que o tipo de contrato, isoladamente, cause cancelamentos. Contrato, permanência, preço e serviços podem estar relacionados entre si.

## Leitura para decisão de negócio

A consulta [`sql/08_business_segments.sql`](sql/08_business_segments.sql) cria uma tabela agregada que pode alimentar Power BI ou outra ferramenta de BI. Ela combina quantidade de clientes, churners observados, taxa de churn, cobrança mensal média e cobrança mensal associada aos churners por contrato, forma de pagamento e faixa de permanência. A tabela permite comparar **volume e taxa em conjunto**: um segmento pequeno com taxa alta pode ter menor alcance do que um segmento grande com taxa intermediária.

Na base, clientes com contrato mensal somam 1.655 churners observados, 55,02% de todos os churners. A faixa de permanência de até seis meses tem a maior taxa observada (52,94%) e 784 churners. Esses achados sugerem investigar onboarding e experiência inicial e avaliar uma ação para contratos mensais. São hipóteses para priorização e teste, não efeitos causais demonstrados. A soma de cobranças mensais de quem cancelou é apenas descritiva; não equivale à receita recuperável nem ao valor que uma campanha salvaria.

### Indicadores recomendados para um dashboard

| Indicador | Definição proposta | Uso |
|---|---|---|
| Clientes | Contagem distinta de `customer_id` | Contexto do recorte selecionado |
| Churners observados | Contagem de `churn_flag = 1` | Volume de cancelamentos no arquivo |
| Taxa de churn observada | Churners / clientes | Comparação de segmentos; tendência só com dados datados |
| Churn por segmento | Taxa e volume por contrato, pagamento e permanência | Evita priorizar só pela taxa ou pelo tamanho |
| Mensalidade média | Média de `monthly_charges` | Contexto do valor contratual; não é margem |
| Alertas do modelo | Contagem de registros acima do limiar | Dimensionar esforço, após validação operacional |
| Precision e recall | TP/(TP+FP) e TP/(TP+FN) | Acompanhar qualidade dos alertas e cobertura |

Os dados atuais não têm período; portanto, não apresente a taxa como série temporal nem como KPI mensal operacional. A saída SQL pode ser carregada no Power BI como tabela agregada. Documente filtros e denominadores e implemente medidas DAX para os KPIs, sem somar taxas pré-calculadas.

### Sensibilidade aos valores vazios de `TotalCharges`

A consulta [`sql/09_total_charges_sensitivity.sql`](sql/09_total_charges_sensitivity.sql) compara manter os 11 vazios como zero com excluir os registros. Todos pertencem a clientes com permanência zero e nenhum tem churn observado. A taxa geral passa de 26,54% para 26,58% ao excluir esses registros; o número de churners permanece 1.869. A decisão tem impacto pequeno sobre a prevalência geral, mas isso não substitui sensibilidade das métricas do modelo. O tratamento continua sendo uma hipótese explícita.

## Correlações e redundância

As correlações de Pearson foram calculadas em SQL. Ao comparar o alvo binário (Yes = 1, No = 0) com variáveis numéricas, o coeficiente corresponde à associação ponto-bisserial.

| Variáveis | Pearson r | Leitura exploratória |
|---|---:|---|
| Churn e permanência | -0,352 | Associação negativa: clientes com maior permanência tendem a apresentar menos churn nesta base. |
| Churn e cobrança mensal | 0,193 | Associação positiva, de menor magnitude. |
| Churn e cobrança acumulada | -0,199 | Associação negativa, influenciada também pela permanência. |
| Permanência e cobrança acumulada | 0,826 | Forte sobreposição de informação; clientes antigos tendem a acumular mais cobranças. |
| Cobrança mensal e acumulada | 0,651 | Associação positiva entre os valores. |

`TotalCharges` é parcialmente redundante com `tenure` e `MonthlyCharges`: sua diferença média absoluta em relação ao produto `tenure × MonthlyCharges` é 45,09 unidades monetárias. A diferença pode refletir variações de cobrança ou outros detalhes não descritos no conjunto. Essa redundância será considerada na modelagem.

## Incerteza e interações

As taxas por contrato usam intervalos de Wilson de 95%, calculados em SQL. A diferença bruta entre a taxa de churn dos contratos mensais e de dois anos é **39,88 pontos percentuais** (IC aproximado de 95%: **38,13 a 41,62 p.p.**). Esse contraste não ajusta por outras características e não deve ser interpretado como efeito causal.

| Segmento | Taxa de churn | IC Wilson 95% |
|---|---:|---:|
| Mensal | 42,71% | 41,16%–44,27% |
| Um ano | 11,27% | 9,75%–12,99% |
| Dois anos | 2,83% | 2,14%–3,73% |

A análise de **contrato × permanência** mostra churn de 55,20% entre clientes mensais com até seis meses e 26,02% entre os mensais com 49 meses ou mais. Os contratos de dois anos têm poucos registros nos primeiros meses (n=29 na faixa de 0–6), então a taxa observada de 0% nessa célula é incerta. Na combinação **internet × suporte técnico**, a taxa é 49,37% em fibra sem suporte e 22,63% em fibra com suporte. A base observacional não permite concluir que contratar suporte cause redução de churn.

![Intervalos de confiança e taxas de churn por interação](results/figures/eda_uncertainty_interactions.png)

## Visualizações

O painel apresenta seis visões:

1. **Composição do churn:** quantidade e participação de cada classe.
2. **Churn por contrato:** taxa e tamanho de cada grupo.
3. **Churn por permanência:** taxas por faixa de tempo como cliente, com o volume de cada faixa.
4. **Churn por forma de pagamento:** comparação descritiva das taxas entre métodos.
5. **Clientes por faixa de cobrança mensal:** distribuição de clientes por classe de churn.
6. **Médias por situação de churn:** permanência e cobrança mensal, cada uma em seu próprio eixo por terem unidades diferentes.

As taxas e faixas são calculadas em `sql/06_visualization_queries.sql` e `sql/07_uncertainty_and_interactions.sql`; o script de gráficos representa resultados SQL.

## Classificação e protocolo de validação

### Limite de previsão temporal

O Kaggle descreve `Churn` como clientes que saíram no último mês, mas o arquivo não tem data de referência, histórico mensal ou janela explícita futura. Por isso, esta etapa classifica o **rótulo de churn registrado nesta fotografia**, e não demonstra uma previsão operacional de quem cancelará no mês seguinte. Também não é possível provar, para cada campo, que seu valor foi coletado antes do evento. Uma validação temporal real exige dados point-in-time, snapshots históricos e definição explícita de `t0` e da janela do alvo.

### Preditores e tratamento

Foram usados 19 campos candidatos da view `clean_telco`: quatro numéricos (`senior_citizen`, `tenure_months`, `monthly_charges`, `total_charges`) e 15 categóricos sobre perfil, serviços, contrato e pagamento. `customer_id` foi excluído. A imputação, o escalonamento numérico e o one-hot encoding são ajustados dentro do pipeline em cada fold, evitando que estatísticas do conjunto de validação vazem para o treino. Pesos de classe foram usados onde o classificador permite; não foi usado oversampling.

### Divisões

1. **Treino: 64%** da base, usado para comparar classificadores e ajustar hiperparâmetros com 5-fold `StratifiedKFold`.
2. **Validação: 16%**, mantida separada do search para escolher o limiar com maior F2.
3. **Teste final: 20%**, preservado até modelo e limiar estarem definidos; usado uma única vez para a avaliação final.

Todas as divisões preservam a proporção do alvo com `stratify`; `random_state=42` torna a execução reproduzível. A validação e o teste têm prevalência natural de churn. O limiar reduzido foi escolhido para dar prioridade a recall, sem declarar um custo comercial ótimo.

### Comparação inicial

| Modelo | PR-AUC (average precision, OOF) | Recall | Precision | F2 |
|---|---:|---:|---:|---:|
| Regressão logística | 0,655 | 0,904 | 0,450 | 0,752 |
| HistGradientBoosting | 0,621 | 0,905 | 0,414 | 0,731 |
| Random Forest | 0,609 | 0,893 | 0,422 | 0,730 |
| Árvore de decisão | 0,376 | 0,503 | 0,487 | 0,500 |

As métricas de recall, precision e F2 da tabela usam limiares selecionados a partir das probabilidades out-of-fold do treino. A regressão logística foi selecionada para tuning pelo melhor F2; PR-AUC também foi acompanhada para avaliar a ordenação das probabilidades.

![Comparação dos modelos no treino por validação cruzada](results/figures/model_cv_comparison.png)

### Ajuste do limiar e hiperparâmetros

O `RandomizedSearchCV` testou 14 configurações da regressão logística em 5 folds, maximizando average precision. O melhor `C` foi **2,898** e o search retirou o peso balanceado para a regressão logística. A average precision média subiu de **0,655 para 0,659** no CV — melhora pequena, não evidência de ganho operacional amplo.

Na partição de validação, o limiar **0,165** maximizou F2: recall **0,893**, precision **0,444** e F2 **0,742**. Com o limiar padrão 0,5, o recall de validação do modelo ajustado foi 0,548; esse contraste ilustra o efeito da escolha do limiar. O limiar foi congelado antes de acessar o teste.

![Trade-off entre recall, precision e F2 na validação](results/figures/threshold_tradeoff_validation.png)

### Avaliação final no teste

| Métrica | Resultado no teste | IC bootstrap 95% |
|---|---:|---:|
| Recall de churn | **0,898** | 0,866–0,928 |
| Precision de churn | 0,447 | 0,426–0,468 |
| F1 | 0,597 | 0,575–0,619 |
| F2 | 0,747 | 0,723–0,771 |
| PR-AUC (average precision) | 0,630 | 0,585–0,682 |
| ROC-AUC | 0,842 | — |
| Balanced accuracy | 0,748 | — |
| Brier score (menor é melhor) | 0,138 | 0,129–0,147 |

O relatório reproduzível também inclui Brier score e curva de calibração para avaliar as probabilidades. Isso complementa as métricas de ordenação e classificação, mas não torna os resultados válidos para períodos futuros: a avaliação continua baseada em uma divisão aleatória da fotografia estática.

Na matriz de confusão, o teste contém **336 verdadeiros positivos**, **38 falsos negativos**, **416 falsos positivos** e **619 verdadeiros negativos**. Assim, o classificador encontra cerca de 90% dos churners observados, porém menos da metade dos alertas corresponde a churners. O volume de falsos positivos pode tornar uma campanha de retenção cara; é necessário conhecer o orçamento e os custos de cada tipo de erro para escolher uma política.

![Matriz de confusão da avaliação final no teste](results/figures/final_test_confusion_matrix.png)

Os intervalos de métricas foram estimados com 1.000 reamostragens bootstrap estratificadas por classe no teste. Eles resumem variação amostral condicionada a este holdout e não compensam a falta de validação temporal ou possíveis vieses da base.

Os resultados detalhados, incluindo parâmetros escolhidos, tabelas de comparação e intervalos, estão em [`results/model_evaluation.md`](results/model_evaluation.md).

## Dados

A base utilizada é **Telco Customer Churn**, publicada por [Blastchar no Kaggle](https://www.kaggle.com/datasets/blastchar/telco-customer-churn) e originada de dados de exemplo da IBM. Cada linha representa um cliente e inclui dados demográficos, serviços, contrato, método de pagamento, permanência, cobranças e o rótulo `Churn` (`Yes`/`No`).

O CSV não é versionado neste repositório. Baixe `WA_Fn-UseC_-Telco-Customer-Churn.csv` da página do Kaggle e salve em `data/raw/`. O banco SQLite gerado também fica fora do controle de versão. Assim, o projeto contém as consultas, os resultados tabulares e os gráficos, sem redistribuir o arquivo de dados.

## Pré-tratamento em SQL

O arquivo `sql/05_preprocessing.sql` cria a view `clean_telco` a partir de `raw_telco`:

- remove espaços excedentes com `TRIM`;
- converte campos numéricos para `INTEGER` e `REAL`;
- preserva as categorias textuais;
- mantém `customer_id` para rastreabilidade, mas ele não deve ser usado como preditor;
- cria `churn_flag` com `Yes = 1` e `No = 0`;
- interpreta os 11 valores vazios de `TotalCharges` como zero acumulado porque todos pertencem a registros com `tenure = 0`.

A tabela bruta permanece intacta. O tratamento de `TotalCharges` é uma hipótese explícita, não um fato fornecido pela base. O benchmark atual usa zero acumulado para os 11 registros; uma análise de sensibilidade comparando zero, imputação e exclusão desses registros continua necessária antes de qualquer uso além deste portfólio.

## Qualidade e limitações dos dados

- 7.043 linhas e 7.043 identificadores únicos; nenhum ID duplicado.
- Nenhum rótulo inesperado em `Churn` ou `Contract` foi encontrado.
- 11 valores vazios em `TotalCharges`, todos para clientes com permanência zero; nenhum outro campo numérico analisado ficou nulo após o pré-tratamento.
- As categorias `No internet service` e `No phone service` expressam ausência de serviço e dependem de outras variáveis; não são simplesmente respostas independentes.
- A base é uma fotografia estática e não fornece data de observação, histórico mensal nem janela explícita de previsão. Portanto, as métricas de teste não demonstram desempenho em churn futuro ou em períodos posteriores.
- Foram calculados ICs de Wilson para taxas por segmento e ICs bootstrap para métricas do teste; não foram feitos testes de significância nem inferência causal.

## Estrutura do projeto

```text
.
├── data/raw/                         # CSV baixado localmente; não versionado
├── results/
│   ├── eda_results.md                # resultados EDA tabulares do SQL
│   ├── model_evaluation.md            # comparação, tuning, teste e limitações
│   ├── *.csv                          # métricas, intervalos e matrizes geradas
│   └── figures/                       # painéis EDA e modelo
├── scripts/
│   ├── run_eda.py                    # importação do CSV e execução dos SQLs
│   ├── run_visuals.py                # renderização dos resultados SQL
│   └── run_models.py                 # comparação, tuning e validação final
├── sql/
│   ├── 00_schema.sql
│   ├── 01_quality_and_target.sql
│   ├── 02_churn_segments.sql
│   ├── 03_numeric_relationships.sql
│   ├── 04_redundancy_checks.sql
│   ├── 05_preprocessing.sql
│   ├── 06_visualization_queries.sql
│   ├── 07_uncertainty_and_interactions.sql
│   ├── 08_business_segments.sql
│   └── 09_total_charges_sensitivity.sql
├── requirements.txt
├── .gitignore
└── README.md
```

## Como reproduzir

Requisitos: Python 3.10 ou superior. As dependências de gráficos e modelagem estão em `requirements.txt`.

1. Clone ou baixe este repositório.
2. Baixe o CSV do [Kaggle](https://www.kaggle.com/datasets/blastchar/telco-customer-churn) e coloque-o em `data/raw/WA_Fn-UseC_-Telco-Customer-Churn.csv`.
3. Instale a dependência de gráficos:

   ```bash
   python -m pip install -r requirements.txt
   ```

4. Execute a importação, o pré-tratamento e a EDA em SQL:

   ```bash
   python scripts/run_eda.py
   ```

5. Gere os gráficos a partir das consultas SQL:

   ```bash
   python scripts/run_visuals.py
   ```

6. Compare e ajuste os modelos, depois valide o modelo congelado no teste final:

   ```bash
   python scripts/run_models.py
   ```

O primeiro comando cria `churn.db` e atualiza `results/eda_results.md`. O segundo gera os dois gráficos exploratórios. O terceiro grava comparação de CV, tuning, métricas finais, ICs bootstrap e matriz de confusão em `results/`. O modelo salvo em `models/` e o banco ficam ignorados pelo Git. Execute a modelagem somente depois de rodar a EDA, pois ela cria a view `clean_telco` usada pelo pipeline.

## Etapas concluídas

- EDA em SQL ampliada com ICs de taxas, análises de interação, segmentos para BI e sensibilidade aos valores vazios.
- Limite temporal documentado: classificação retrospectiva do rótulo, sem alegar previsão operacional futura.
- Divisão estratificada em treino/validação/teste e comparação entre regressão logística, árvore, Random Forest e HistGradientBoosting.
- Recall priorizado via F2 e ajuste do limiar na validação separada; precision, F1, PR-AUC, ROC-AUC, balanced accuracy, Brier score, calibração e ICs também reportados.
- Tuning por CV restrito ao treino e uso único do teste final para a avaliação congelada.

**Status:** projeto ampliado com artefatos para análise de negócio e avaliação de calibração. A sensibilidade executada compara apenas o efeito dos 11 registros sobre a prevalência; ainda falta comparar a performance do modelo sob tratamentos alternativos. As limitações point-in-time e a ausência de custos/limite de capacidade impedem interpretar este benchmark como previsão futura ou política pronta para produção.
