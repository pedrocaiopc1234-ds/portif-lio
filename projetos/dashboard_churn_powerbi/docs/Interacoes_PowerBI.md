# Especificação de páginas e interações

Este documento orienta a montagem de um relatório Power BI com navegação e filtros consistentes. As telas são cortes da mesma fotografia estática; não há calendário ou série temporal nesta base.

## Modelo e segmentadores sincronizados

Sincronize os segmentadores abaixo nas páginas 1 e 2:

- Contrato (`DimContrato[contrato]`)
- Permanência (`DimPermanencia[faixa_permanencia]`)
- Pagamento (`DimPagamento[forma_pagamento]`)
- Internet (`DimInternet[servico_internet]`)
- Perfil: gênero, idosos, parceiro e dependentes (campos da fato)
- Serviços: telefone, segurança online e suporte técnico (campos da fato)

Mantenha um botão **Limpar filtros** em todas as páginas. A faixa superior deve mostrar `Medidas[Título do contexto]` e o número de clientes no recorte. Use o painel lateral de filtros para dimensões de perfil/serviços menos comuns, evitando muitos slicers no canvas.

## Página 1 — Visão executiva

**Objetivo:** entender tamanho do recorte, taxa observada e volume de churners.

- Cartões: Clientes, Churners observados, Taxa de churn observada e Diferença para taxa geral (p.p.).
- Gráfico de barras: churners observados por contrato; tooltip mostra clientes, taxa e participação de churners no recorte.
- Gráfico de barras: taxa de churn por permanência; tooltip mostra clientes e churners (denominador visível).
- Gráfico de barras: taxa e volume por pagamento; usar uma métrica no eixo e o restante no tooltip.
- Texto de contexto com `Título do contexto` e `Aviso sobre amostra`.

**Interações:** clique em uma barra para filtrar os outros visuais. Em **Formatar → Editar interações**, configure os cartões para recalcular sob seleção e os visuais complementares para filtrar, sem realçar números incompatíveis. Use a tabela `Medidas[Aviso sobre amostra]` em um cartão com visibilidade condicional ou em tooltip.

## Página 2 — Explorador de segmentos

**Objetivo:** comparar segmentos mantendo volume e taxa juntos.

- Matriz com contrato nas linhas e faixa de permanência nas colunas. Valores: Clientes, Churners observados, Taxa de churn e Diferença para taxa geral (p.p.). Use taxa como cor de fundo e preserve o volume como texto.
- Dispersão por segmento: eixo X = mensalidade média, eixo Y = taxa de churn, tamanho = clientes, legenda = contrato e detalhes = forma de pagamento. Mostra outliers e grupos pequenos sem ocultar tamanho.
- Barras horizontais por serviço de internet e suporte técnico; volume e taxa no tooltip.
- Parâmetro de campos para alternar a métrica principal entre **Clientes**, **Churners observados**, **Taxa de churn observada** e **Mensalidade média**. Crie em **Modelagem → Novo parâmetro → Campos** e use o parâmetro em eixos/valores compatíveis.

**Interações:** seleção na matriz filtra a dispersão e barras; seleção na dispersão destaca a linha correspondente na matriz. Deixe um botão de retorno/limpeza visível. A cor sempre representa taxa; o tamanho/volume fica disponível para contexto.

## Página 3 — Detalhe do segmento (drill-through)

**Objetivo:** examinar a composição de um segmento selecionado, sem expor uma lista de clientes por padrão.

Configure drill-through para Contrato, Faixa de permanência, Pagamento e Internet. Inclua cartões de volume/taxa, uma tabela de composição por serviço (suporte, segurança, backup e proteção) e a mensalidade média de churners e de clientes sem churn observado. Adicione botão **Voltar**. Não interprete a diferença entre médias como causa.

## Tooltips e medidas

Crie uma página tooltip compacta com Clientes, Churners, taxa, diferença em p.p., participação no recorte e mensalidade média. Aplique aos gráficos de segmentos. As medidas usadas estão em [`../dax/Medidas.dax`](../dax/Medidas.dax).

`Taxa geral no recorte` remove filtros das quatro dimensões principais (contrato, pagamento, internet e permanência), mantendo filtros de perfil/serviço na fato. Portanto, a diferença em p.p. compara uma célula de segmento com o universo do filtro demográfico/serviço atual. Explique essa referência no tooltip.

## Limites de interpretação

- “Taxa de churn” significa proporção de rótulos `Yes` observados nesta amostra.
- Não crie eixos de mês, evolução, previsão futura ou taxa mensal por falta de datas.
- Uma taxa alta com poucos clientes deve ser lida junto com o volume e o aviso de amostra.
- Diferenças entre grupos são descritivas, sem ajuste causal ou teste experimental.
- Nenhum valor de cobrança deve ser apresentado com moeda sem confirmar a unidade da fonte.
