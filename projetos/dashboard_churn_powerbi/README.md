# Dashboard de churn em Power BI

Projeto independente de BI para explorar a base Telco Customer Churn. O foco é transformar a EDA SQL do projeto de churn em uma visão executiva e interativa para acompanhar volume, taxa observada e perfis de clientes. A pasta contém o modelo de dados em CSV, medidas DAX, tema visual, instruções e um preview do layout.

> **Estado do artefato:** o Power BI Desktop não está instalado neste computador. Por isso, ainda não existe um arquivo `.pbix` salvo. Os dados e os componentes para montar o relatório estão prontos; o preview é uma referência visual, não uma captura do Power BI.

![Preview de referência do dashboard](docs/dashboard_preview.png)

![Preview do explorador de segmentos](docs/segment_explorer_preview.png)

## Pergunta de negócio

Quais segmentos concentram mais clientes e churn observado, e quais devem ser investigados primeiro pela equipe de retenção?

O dashboard não prova causas do cancelamento e não estima receita recuperável. Ele ajuda a localizar segmentos para investigação e para desenho de experimentos de retenção.

## Indicadores

- **Clientes:** contagem distinta de clientes no filtro atual.
- **Churners observados:** contagem distinta de clientes com `churn_flag = 1`.
- **Taxa de churn observada:** churners observados divididos por clientes.
- **Mensalidade média:** média da cobrança mensal no recorte, na unidade original da base (a moeda não está especificada).
- **Mensalidade associada a churn observado:** soma descritiva das mensalidades nos registros com churn; não é perda líquida nem receita recuperável.
- **Participação dos churners no recorte:** fração dos churners pertencente ao segmento, preservando filtros de perfil e serviço.
- **Diferença para taxa geral (p.p.):** distância da taxa do segmento para o recorte demográfico/serviço atual.

As medidas estão em [`dax/Medidas.dax`](dax/Medidas.dax). Formate taxa e participação como percentual e cobranças com duas casas, sem atribuir símbolo de moeda enquanto a fonte não especificar a unidade.

## Navegação e interações

O relatório está especificado em três páginas, com filtros sincronizados, títulos dinâmicos, seleção cruzada entre visuais, tooltip de segmento, parâmetro de campos para alternar indicadores, drill-through e botão para limpar filtros. Consulte [`docs/Interacoes_PowerBI.md`](docs/Interacoes_PowerBI.md) para o roteiro de configuração.

1. **Visão executiva:** cartões de contexto e gráficos para volume e taxa observada.
2. **Explorador de segmentos:** matriz contrato × permanência, dispersão com tamanho de grupo e taxa, e alternância entre volume/taxa/mensalidade.
3. **Detalhe do segmento:** drill-through para composição de serviços, permanência e cobranças do recorte.

Os segmentadores de contrato, permanência, pagamento e internet devem sincronizar entre as páginas principais. Clique em uma barra ou célula para filtrar os outros visuais; use drill-through para abrir o segmento selecionado. Filtros para perfil e serviço ficam em um painel lateral para manter a tela limpa.

## Modelo de dados

A granularidade de `FatoClientes` é **uma linha por cliente** desta fotografia. Carregue os cinco CSVs de `data/model/` e crie relacionamentos um-para-muitos, com filtro em uma direção, das dimensões para a fato:

```mermaid
flowchart LR
  C[DimContrato] -->|contrato_id| F[FatoClientes]
  P[DimPagamento] -->|pagamento_id| F
  I[DimInternet] -->|internet_id| F
  T[DimPermanencia] -->|permanencia_faixa_id| F
```

Na `DimPermanencia`, selecione a coluna `faixa_permanencia` e use **Classificar por coluna** → `ordem`. Marque `cliente_id` como não resumir. Crie uma tabela vazia chamada `Medidas` e copie as fórmulas de `dax/Medidas.dax` como medidas individuais. Para alternar métricas num mesmo gráfico, crie um **parâmetro de campos** em Modelagem e selecione Clientes, Churners observados, Taxa de churn observada e Mensalidade média.

## Como montar no Power BI Desktop

1. Instale/abra o Power BI Desktop e crie um relatório em branco.
2. Em **Obter dados → Texto/CSV**, importe `FatoClientes.csv`, `DimContrato.csv`, `DimPagamento.csv`, `DimInternet.csv` e `DimPermanencia.csv` da pasta `data/model/`.
3. Confira tipos: IDs e flags como número inteiro, cobranças como número decimal e `cliente_id` como texto.
4. Na vista Modelo, crie os quatro relacionamentos descritos acima (dimensão no lado 1, fato no lado *).
5. Importe [`theme/tema_churn.json`](theme/tema_churn.json) em **Exibir → Temas → Procurar temas**.
6. Crie as medidas DAX, monte as páginas seguindo o layout e salve como `dashboard_churn.pbix` nesta pasta.

Para regenerar os CSVs depois de baixar ou substituir o arquivo original:

```powershell
python scripts/prepare_data.py
```

## Dados e limitações

Fonte: [Telco Customer Churn no Kaggle](https://www.kaggle.com/datasets/blastchar/telco-customer-churn), base de exemplo da IBM. O arquivo descreve 7.043 clientes e o rótulo `Churn` (`Yes`/`No`). O Kaggle identifica os arquivos como pertencentes aos autores originais, sem apresentar uma licença clara de redistribuição; por isso, o CSV bruto e os CSVs de nível cliente gerados pelo script são ignorados pelo Git. Baixe a base e salve em `data/raw/WA_Fn-UseC_-Telco-Customer-Churn.csv`; rode o preparo para gerar as tabelas localmente.

- Não há data de observação, histórico longitudinal ou janela de previsão. Não chame o indicador de “churn mensal” e não exiba tendência temporal.
- Taxas por segmento são associações descritivas. Contrato, permanência, serviços e preço podem estar relacionados; não se infere causalidade.
- `TotalCharges` vazio foi convertido para zero quando `tenure = 0`, conforme a hipótese documentada no projeto EDA. Os 11 registros não têm churn observado; a taxa global muda de 26,54% para 26,58% se forem excluídos.
- Mensalidade dos churners não representa receita salva, perda econômica ou impacto de campanha. Para isso, seriam necessários margem, custos, ofertas e resultados de experimento.

## Estrutura

```text
dashboard_churn_powerbi/
├── data/
│   ├── raw/                 # CSV original local, ignorado no Git
│   └── model/               # CSVs gerados localmente, ignorados no Git
├── dax/Medidas.dax
├── docs/
│   ├── dashboard_preview.png
│   └── Interacoes_PowerBI.md
├── scripts/prepare_data.py
├── theme/tema_churn.json
├── .gitignore
└── README.md
```
