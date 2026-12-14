# Análise de churn de clientes de telecomunicações

Projeto de portfólio com análise exploratória, pré-tratamento e visualização de dados de churn. A EDA, as métricas e as agregações são feitas em **SQL (SQLite)**. Python é usado somente para importar o CSV, executar as consultas e renderizar os gráficos a partir dos resultados agregados pelo SQL.

![Painel da análise exploratória de churn](results/figures/eda_overview.png)

## Objetivo de negócio

Investigar quais características dos clientes estão associadas ao cancelamento do serviço e preparar uma base reproduzível para, em uma próxima etapa, comparar modelos de classificação de churn.

As perguntas desta etapa são:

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

## Visualizações

O painel apresenta seis visões:

1. **Composição do churn:** quantidade e participação de cada classe.
2. **Churn por contrato:** taxa e tamanho de cada grupo.
3. **Churn por permanência:** taxas por faixa de tempo como cliente, com o volume de cada faixa.
4. **Churn por forma de pagamento:** comparação descritiva das taxas entre métodos.
5. **Clientes por faixa de cobrança mensal:** distribuição de clientes por classe de churn.
6. **Médias por situação de churn:** permanência e cobrança mensal, cada uma em seu próprio eixo por terem unidades diferentes.

As taxas são calculadas em `sql/06_visualization_queries.sql`; o script de gráficos não calcula métricas de negócio, apenas representa os resultados das consultas.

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

A tabela bruta permanece intacta. O tratamento de `TotalCharges` é uma hipótese explícita, não um fato fornecido pela base. Antes de treinar modelos, a sensibilidade dos resultados a essa decisão deverá ser verificada.

## Qualidade e limitações dos dados

- 7.043 linhas e 7.043 identificadores únicos; nenhum ID duplicado.
- Nenhum rótulo inesperado em `Churn` ou `Contract` foi encontrado.
- 11 valores vazios em `TotalCharges`, todos para clientes com permanência zero; nenhum outro campo numérico analisado ficou nulo após o pré-tratamento.
- As categorias `No internet service` e `No phone service` expressam ausência de serviço e dependem de outras variáveis; não são simplesmente respostas independentes.
- A base é uma fotografia estática e não fornece data de observação, histórico mensal nem uma janela explícita de previsão. Portanto, os resultados não comprovam causas e não permitem simular perfeitamente uma previsão operacional de churn futuro.
- Os resultados são descritivos e não incluem testes de significância nem inferência causal.

## Estrutura do projeto

```text
.
├── data/raw/                         # CSV baixado localmente; não versionado
├── results/
│   ├── eda_results.md                # resultados tabulares gerados pelas consultas
│   └── figures/eda_overview.png       # painel da EDA
├── scripts/
│   ├── run_eda.py                    # importação do CSV e execução dos SQLs
│   └── run_visuals.py                # renderização dos resultados SQL
├── sql/
│   ├── 00_schema.sql
│   ├── 01_quality_and_target.sql
│   ├── 02_churn_segments.sql
│   ├── 03_numeric_relationships.sql
│   ├── 04_redundancy_checks.sql
│   ├── 05_preprocessing.sql
│   └── 06_visualization_queries.sql
├── .gitignore
└── README.md
```

## Como reproduzir

Requisitos: Python 3.10 ou superior e Matplotlib.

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

O primeiro comando cria `churn.db` e atualiza `results/eda_results.md`. O segundo cria `results/figures/eda_overview.png`. Ambos podem ser executados novamente após substituir o CSV pela mesma versão da base.

## Próximas etapas

1. Concluir a EDA com análise de incerteza e explorar possíveis interações entre contrato, serviços e cobranças.
2. Definir formalmente o momento de previsão e separar preditores disponíveis antes do churn de qualquer informação posterior ao evento.
3. Criar uma divisão treino/teste estratificada e comparar uma baseline com modelos interpretáveis e modelos de ensemble.
4. Priorizar recall para reduzir churners não identificados, acompanhando precision, F1, PR-AUC, matriz de confusão e o impacto de diferentes limiares.
5. Ajustar hiperparâmetros somente dentro do treino/validação e usar o teste uma única vez para a avaliação final.

**Status:** EDA em SQL, pré-tratamento inicial e painel gráfico concluídos. A classificação e a validação de modelos ainda não foram implementadas.
