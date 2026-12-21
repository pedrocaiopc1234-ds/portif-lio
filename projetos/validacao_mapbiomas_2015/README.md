# Avaliação de acurácia do MapBiomas · 2015

Projeto de ciência de dados geoespaciais e análise estatística baseado na iniciação científica de Pedro Caio Morais Borges, UFG/IME, 2022. Reproduz a avaliação de uma classificação de cobertura e uso da terra a partir de 84.900 pontos e revisa a interpretação das métricas.

## Principais resultados

| Indicador | Resultado |
| --- | ---: |
| Acurácia global amostral | 80,19% |
| Acertos | 68.082 de 84.900 |
| Acurácia sem marca de treinamento | 78,75% |
| Acurácia nos registros marcados como treinamento | 91,07% |

A comparação entre grupos é descritiva. A ausência da marca não comprova independência do treinamento. As estimativas são frequências amostrais sem ponderação pelo desenho amostral.

![Acurácia por classe](figuras/acuracia_classes.png)

## Exploração dos resultados

- [Relatório científico revisado](relatorio_revisado.md) com métodos, interpretação, correções e limitações.
- [Versão em PDF do relatório](relatorio_revisado.pdf).
- [Matriz de confusão](resultados/matriz_confusao.csv) com referência nas linhas e mapa nas colunas.
- [Métricas por classe](resultados/metricas_classes.csv) com suportes, acurácias, erros e F1.
- [Médias macro, ponderada e micro](resultados/medias_metricas.csv) de precision, recall e F1.
- [ROC com rótulos binários](figuras/roc_rotulos.png) e AUC por classe na tabela de métricas. A curva usa a classe final como indicador binário e possui um único ponto operacional intermediário.
- [Resultados por bioma](resultados/metricas_biomas.csv), [concordância dos intérpretes](resultados/metricas_concordancia.csv) e [sensibilidade à marca de treinamento](resultados/sensibilidade_treinamento.csv).
- [Matriz normalizada](figuras/matriz_normalizada.png) e [comparação entre biomas](figuras/acuracia_biomas.png).

## Como reproduzir

Requer Python 3.10 ou superior. O arquivo original deve ser obtido com o autor ou pela fonte autorizada. Os dados individuais e o relatório original não são redistribuídos neste repositório.

```bash
python -m venv .venv
# Windows PowerShell
.venv\Scripts\Activate.ps1
# Linux ou macOS
# source .venv/bin/activate
python -m pip install -r requirements.txt
python src/analisar.py --entrada "data/acc_mapbiomas_2015_ORIGINAL.xlsx"
python src/gerar_relatorio_pdf.py
```

Execute os comandos na pasta deste projeto. O script lê a primeira planilha do XLSX e grava tabelas e figuras nas pastas `resultados` e `figuras`. Também aceita CSV com as colunas `reference`, `classification`, `year`, `AMOSTRAS`, `BIOMA` e `COUNT`. Para preservar os resultados existentes, informe outra pasta com `--saida`.

## Escopo

O projeto avalia os rótulos de mapa fornecidos. Não há imagens espectrais nem código de treinamento do Random Forest no arquivo recebido. A validação de transições entre anos exige dados pareados de pelo menos dois anos. Consulte o relatório para as limitações do desenho amostral e da interpretação.

Precision corresponde à acurácia do usuário e recall à acurácia do produtor. A ROC com rótulos não substitui uma curva calculada com escores contínuos do classificador.

## Fontes

- MapBiomas, [Estratégias de Validação](https://brasil.mapbiomas.org/iniciativas-e-produtos/metodologia-mapbiomas/analise-de-acuracia/).
- MapBiomas, [Pontos de Validação](https://brasil.mapbiomas.org/downloads/pontos-de-validacao/).
- MapBiomas, [Códigos de legenda](https://mapbiomas.org/codigos-de-legenda?cama_set_language=pt-BR). Os nomes são descritivos e podem variar entre coleções.
- Relatório de iniciação científica do autor, UFG/IME, 2022, fornecido para esta revisão.
