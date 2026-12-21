# Análise de acurácia da classificação de uso e cobertura da terra

**Revisão do estudo de iniciação científica de Pedro Caio Morais Borges · UFG/IME · estudo original de 2022**

## Resumo

Este estudo compara classes de uso e cobertura da terra atribuídas ao mapa do MapBiomas com classes de referência em 84.900 pontos de 2015. Foram obtidos 68.082 acertos, correspondentes a 80,19% de acurácia global amostral. O desempenho varia entre classes e biomas. A presença de registros marcados como treinamento e a ausência de informações suficientes sobre os pesos do desenho amostral limitam a interpretação. O arquivo fornecido contém apenas 2015 e não permite validar transições para 2016.

## 1. Introdução e objetivo

Mapas de cobertura da terra apoiam estudos ambientais e o acompanhamento de mudanças territoriais. A avaliação de acurácia compara as classes do mapa com observações de referência e permite identificar confusões relevantes para o uso do produto.

O objetivo desta revisão é reproduzir as métricas de 2015, interpretar os erros por classe e examinar a relação entre a matriz de confusão e o teorema de Bayes. A análise também delimita os dados necessários para avaliar transições temporais.

## 2. Dados e preparação

O arquivo `acc_mapbiomas_2015_ORIGINAL.xlsx` contém 84.900 registros e 18 colunas. As variáveis centrais são `reference` (classe de referência), `classification` (classe do mapa) e `year` (ano). Foram verificadas a ausência de valores faltantes nessas três colunas, a presença exclusiva de 2015 e a unicidade de `system:index` e `TARGET_FID`. Não há linhas integralmente duplicadas.

A união dos códigos observados contém 19 classes. A classe 21 aparece no mapa, mas não na referência. Os nomes das classes são descritivos e devem ser conferidos com a legenda da coleção de origem, cuja versão não consta no arquivo.

`AMOSTRAS` contém a marca “treinamento” em 9.957 registros e está vazia nos demais. `COUNT` assume os valores 1, 2 e 3. A documentação do MapBiomas associa esse campo à concordância entre intérpretes nos arquivos de pontos de validação. A semântica exata deve ser confirmada para esta versão do arquivo.

## 3. Método

Foi construída uma matriz de confusão de contagens, com **referência nas linhas** e **mapa nas colunas**. Para uma classe i, sejam D(i) os acertos na diagonal, R(i) o total da linha, M(i) o total da coluna e N o total de registros.

| Medida | Cálculo | Interpretação |
| --- | --- | --- |
| Acurácia global | soma da diagonal / N | Fração de registros corretos |
| Acurácia do produtor | D(i) / R(i) | Fração da referência da classe recuperada pelo mapa |
| Acurácia do usuário | D(i) / M(i) | Fração dos registros mapeados como a classe confirmada pela referência |
| Erro de omissão | 1 − acurácia do produtor | Fração da referência omitida pelo mapa |
| Erro de comissão | 1 − acurácia do usuário | Fração dos registros mapeados para a classe que pertence a outra |
| F1 | 2D(i) / (R(i) + M(i)) | Média harmônica das duas acurácias quando definidas |

Na terminologia de classificação, **precision** equivale à acurácia do usuário e **recall** à acurácia do produtor. Para cada classe, os demais códigos são tratados como negativos na análise um contra os demais. O F1 combina precision e recall. A curva ROC relaciona a taxa de verdadeiros positivos (recall) à taxa de falsos positivos em diferentes limiares. O arquivo contém apenas a classe final do mapa, sem escores de cada classe. Por isso, a ROC apresentada usa o indicador binário da classe prevista e possui somente um ponto operacional intermediário. Sua AUC resume esse indicador e não mede a capacidade de ordenação dos escores do classificador.

Quando um denominador é zero, a métrica correspondente fica indefinida e é exportada em branco. Os resultados são calculados sem pesos. O MapBiomas descreve uma amostragem estratificada. As colunas de probabilidade e peso do arquivo não trazem documentação suficiente para reconstruir com segurança as probabilidades de inclusão e o estimador de área. Portanto, as proporções apresentadas descrevem os pontos analisados. Não são estimativas de área ou de acurácia populacional corrigidas pelo desenho.

## 4. Resultados

### 4.1 Acurácia global e classes

A acurácia global amostral foi de **80,19%**. A formação florestal apresentou 31.892 acertos em 34.132 registros de referência, com acurácia do produtor de 93,44% e do usuário de 89,48%. Para pastagem, os valores foram 74,54% e 86,42%, respectivamente.

A classe 25 apresentou 5 acertos em 194 registros de referência e 88 registros no mapa. A acurácia do produtor foi de 2,58% e a do usuário de 5,68%. Para mineração, houve apenas 26 registros de referência e um registro no mapa, corretamente classificado. A acurácia do usuário de 100% nesse caso tem suporte mínimo e exige cautela.

A classe 21 teve 2.286 registros no mapa e nenhum na referência. Sua acurácia do usuário é 0% e a do produtor é indefinida. A ausência na referência não demonstra ausência dessa classe no território.

![Acurácia por classe](figuras/acuracia_classes.png)

As maiores confusões em contagem incluem referência 15 mapeada como 4 (1.823 pontos), referência 15 mapeada como 3 (1.230) e referência 4 mapeada como 3 (1.207). Esses números descrevem discordâncias observadas. Sua causa requer inspeção das imagens e dos pontos.

![Matriz normalizada por referência](figuras/matriz_normalizada.png)

Cada linha da figura representa a distribuição das classes do mapa dentro da classe de referência. A linha da classe 21 não tem suporte de referência e aparece zerada apenas para visualização.

### 4.2 Precision, recall, F1 e ROC

As métricas abaixo foram recalculadas para todas as classes. A AUC ROC usa rótulos binários e ligação linear entre os pontos (0,0), (FPR, recall) e (1,1). Nesse caso, AUC = (1 + recall − FPR) / 2. A taxa FPR é a fração dos negativos de referência atribuída à classe pelo mapa. A classe 21 não tem positivos de referência e sua AUC e seu recall são indefinidos.

As médias macro dão o mesmo peso a cada classe com métrica definida. As médias ponderadas usam o suporte de referência. A média micro agrega as contagens antes do cálculo e, neste problema de uma classe por registro, coincide com a acurácia global.

| Classe | Ref. | Precision | Recall | F1 | AUC¹ |
| --- | ---: | ---: | ---: | ---: | ---: |
| 3 | 34132 | 89,48% | 93,44% | 91,42% | 0,930 |
| 4 | 10345 | 65,14% | 71,38% | 68,11% | 0,830 |
| 5 | 121 | 52,66% | 73,55% | 61,38% | 0,867 |
| 9 | 1380 | 85,46% | 62,61% | 72,27% | 0,812 |
| 11 | 373 | 68,14% | 61,93% | 64,89% | 0,809 |
| 12 | 4034 | 52,98% | 54,66% | 53,81% | 0,761 |
| 13 | 2497 | 85,76% | 62,72% | 72,45% | 0,812 |
| 15 | 23040 | 86,42% | 74,54% | 80,05% | 0,851 |
| 19 | 5339 | 78,25% | 77,84% | 78,05% | 0,882 |
| 20 | 1323 | 87,89% | 72,94% | 79,72% | 0,864 |
| 21 | 0 | 0,00% | — | 0,00% | — |
| 23 | 55 | 73,47% | 65,45% | 69,23% | 0,827 |
| 24 | 562 | 91,63% | 66,19% | 76,86% | 0,831 |
| 25 | 194 | 5,68% | 2,58% | 3,55% | 0,512 |
| 29 | 118 | 52,27% | 19,49% | 28,40% | 0,597 |
| 30 | 26 | 100,00% | 3,85% | 7,41% | 0,519 |
| 31 | 6 | 100,00% | 33,33% | 50,00% | 0,667 |
| 32 | 2 | 0,00% | 0,00% | 0,00% | 0,500 |
| 33 | 1353 | 89,42% | 82,48% | 85,81% | 0,912 |

¹ AUC calculada com rótulos binários. O traço indica valor indefinido.

| Métrica | Macro | Ponderada | Micro |
| --- | ---: | ---: | ---: |
| precision | 66,56% | 82,66% | 80,19% |
| recall | 54,39% | 80,19% | 80,19% |
| f1 | 54,92% | 81,13% | 80,19% |

![ROC de rótulos para classes selecionadas](figuras/roc_rotulos.png)

Para avaliar a ROC do classificador em vários limiares reais, seriam necessárias as probabilidades ou os escores por classe para cada ponto. As colunas de probabilidade amostral do arquivo não identificam esses escores.

### 4.3 Biomas e concordância

As acurácias amostrais variaram de 65,87% no Pantanal a 93,09% na Amazônia. A composição de classes e o tamanho da amostra diferem entre biomas. Uma comparação causal do desempenho exigiria controlar essas diferenças.

![Acurácia amostral por bioma](figuras/acuracia_biomas.png)

A acurácia foi de 40,68%, 58,32% e 89,32% nos grupos `COUNT` 1, 2 e 3. A associação é compatível com maior dificuldade nos pontos de menor concordância, mas não estabelece causalidade. A própria referência pode conter incerteza.

### 4.4 Sensibilidade à marca de treinamento

Os 9.957 pontos marcados como treinamento tiveram 9.068 acertos (91,07%). Nos 74.943 pontos sem a marca ocorreram 59.014 acertos (78,75%). A diferença alerta para possível sobreposição entre treinamento e avaliação. Não foi fornecido o conjunto efetivamente usado no ajuste do classificador, e a ausência da marca não garante independência. Os grupos também podem ter composições diferentes.

## 5. Revisões realizadas

- Corrigidas a identificação dos denominadores de produtor e usuário e a interpretação de omissão e comissão.
- Corrigido o exemplo numérico e a aritmética dos complementos.
- Padronizadas a orientação da matriz, a notação e a terminologia.
- Recalculadas as métricas a partir do arquivo fornecido e explicitados os casos sem suporte.
- Acrescentadas verificações de qualidade, análise por bioma e concordância e sensibilidade à marca de treinamento.
- Revisada a redação, a ortografia e a organização do texto.
- Limitada a conclusão sobre transições ao que os dados permitem demonstrar.

## 6. Conclusão

O mapa concorda com a referência em 80,19% dos pontos fornecidos. A avaliação por classe mostra erros relevantes que a média global oculta. Para uma avaliação inferencial do território, são necessários o desenho amostral e os pesos apropriados. Para validar transições, devem ser obtidos rótulos pareados de 2015 e 2016. Uma avaliação independente também requer confirmar a separação entre pontos de treinamento e validação.

## 7. Análise de transições de uso e cobertura da terra pelo teorema de Bayes

### 7.1 Relação entre Bayes e a matriz de confusão

Se R(i) denota o evento de a referência pertencer à classe i e M(i) o evento de o mapa atribuir essa classe, o teorema de Bayes estabelece

**P(R(i) | M(i)) = P(M(i) | R(i)) × P(R(i)) / P(M(i)).**

Na matriz amostral, P(R(i) | M(i)) corresponde à acurácia do usuário e P(M(i) | R(i)) à acurácia do produtor. As probabilidades aqui são proporções na amostra. A identidade é válida quando P(M(i)) é positiva.

No exemplo didático do relatório original, os valores são 810, 10, 90 e 90, com linhas do mapa e colunas da referência. A acurácia global é 90%. Para a classe A, a acurácia do produtor é 810/900 = 90% e a do usuário é 810/820 = 98,78%. Para B, os valores são 90/100 = 90% e 90/180 = 50%. O erro de comissão de A é 1,22%.

### 7.2 Probabilidade de uma transição real

Considere uma transição de formação florestal em 2015 para pastagem em 2016. Seja R(T) o evento de essa transição ocorrer na referência e M(T) o evento de ela ser indicada pelo mapa. A confiabilidade da transição mapeada é

**P(R(T) | M(T)) = P(M(T) | R(T)) × P(R(T)) / P(M(T)).**

Para estimar essa quantidade diretamente, é preciso comparar referência e mapa na mesma unidade em ambos os anos. O numerador da estimativa por contagem é o número de unidades em que a transição aparece na referência e no mapa. O denominador é o número de unidades em que ela aparece no mapa.

Como ilustração hipotética, suponha 1.000 unidades, das quais 100 apresentam a transição na referência. Se o mapa identifica 90 dessas 100 e indica a transição incorretamente em 90 das outras 900, ele sinaliza 180 unidades. A probabilidade condicional amostral é 90/180 = 50%, apesar da sensibilidade de 90%. Esses números ilustram a influência da frequência da transição e não são resultados observados para 2015–2016.

### 7.3 Limites da estimativa

Uma matriz de 2015 isolada não identifica a probabilidade de uma transição entre 2015 e 2016. Combinar matrizes anuais exigiria hipóteses adicionais sobre a dependência temporal dos erros e sobre a distribuição conjunta das classes. O procedimento preferível é construir uma tabela conjunta com os rótulos dos dois anos e aplicar o desenho amostral adequado à população de interesse.

## Referências

1. Borges, P. C. M. *Análise de acurácia na classificação de transições de uso e cobertura de solo*. UFG/IME, 2022. Relatório fornecido pelo autor.
2. MapBiomas. [Estratégias de Validação](https://brasil.mapbiomas.org/iniciativas-e-produtos/metodologia-mapbiomas/analise-de-acuracia/).
3. MapBiomas. [Pontos de Validação](https://brasil.mapbiomas.org/downloads/pontos-de-validacao/).
4. MapBiomas. [Códigos de legenda](https://mapbiomas.org/codigos-de-legenda?cama_set_language=pt-BR).
5. Stehman, S. V.; Foody, G. M. *Key issues in rigorous accuracy assessment of land cover products*. Remote Sensing of Environment, 231, 111199, 2019. [DOI](https://doi.org/10.1016/j.rse.2019.05.018).
