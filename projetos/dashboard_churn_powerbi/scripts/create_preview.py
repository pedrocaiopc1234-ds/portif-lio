"""Render a static layout reference for the future Power BI report."""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
MODEL = ROOT / "data" / "model"
OUTPUT = ROOT / "docs" / "dashboard_preview.png"


def main():
    fact = pd.read_csv(MODEL / "FatoClientes.csv")
    contracts = pd.read_csv(MODEL / "DimContrato.csv").merge(
        fact.groupby("contrato_id").agg(
            clientes=("cliente_id", "nunique"), churners=("churn_flag", "sum"),
        ), on="contrato_id",
    )
    contracts["taxa"] = contracts["churners"] / contracts["clientes"]
    tenure = pd.read_csv(MODEL / "DimPermanencia.csv").merge(
        fact.groupby("permanencia_faixa_id").agg(
            clientes=("cliente_id", "nunique"), churners=("churn_flag", "sum"),
        ), left_on="permanencia_faixa_id", right_index=True,
    )
    tenure["taxa"] = tenure["churners"] / tenure["clientes"]
    payment = pd.read_csv(MODEL / "DimPagamento.csv").merge(
        fact.groupby("pagamento_id").agg(
            clientes=("cliente_id", "nunique"), churners=("churn_flag", "sum"),
        ), left_on="pagamento_id", right_index=True,
    )
    payment["taxa"] = payment["churners"] / payment["clientes"]

    plt.rcParams.update({"font.family": "DejaVu Sans", "axes.facecolor": "white"})
    fig = plt.figure(figsize=(16, 9), facecolor="#F4F7FA")
    fig.text(0.045, 0.94, "CHURN | VISÃO EXECUTIVA", fontsize=20, weight="bold", color="#17324D")
    fig.text(0.045, 0.905, "Telco Customer Churn  •  Snapshot estático  •  Taxas descritivas", fontsize=10, color="#65758B")
    fig.text(0.86, 0.94, "FILTROS  ▾", fontsize=10, weight="bold", color="#176B87")

    cards = [
        ("CLIENTES", f"{fact['cliente_id'].nunique():,}"),
        ("CHURNERS OBSERVADOS", f"{int(fact['churn_flag'].sum()):,}"),
        ("TAXA OBSERVADA", f"{fact['churn_flag'].mean():.1%}"),
        ("MENSALIDADE MÉDIA (U.M.)", f"{fact['mensalidade'].mean():.2f}".replace(".", ",")),
    ]
    for idx, (label, value) in enumerate(cards):
        x = 0.045 + idx * 0.235
        fig.patches.append(plt.Rectangle((x, 0.765), 0.215, 0.105, transform=fig.transFigure,
                                         facecolor="white", edgecolor="#E1E8EF", linewidth=1,
                                         clip_on=False, zorder=-1))
        fig.text(x + 0.015, 0.835, label, fontsize=9, weight="bold", color="#65758B")
        fig.text(x + 0.015, 0.785, value, fontsize=22, weight="bold", color="#17324D")

    ax1 = fig.add_axes([0.075, 0.43, 0.39, 0.27])
    ax1.barh(contracts["contrato"], contracts["churners"], color=["#E76F51", "#F4A261", "#176B87"])
    ax1.invert_yaxis()
    ax1.set_title("Churners observados por contrato", loc="left", weight="bold", color="#17324D", pad=14)
    ax1.set_xlabel("Clientes com churn observado")
    ax1.grid(axis="x", alpha=0.15)
    ax1.set_axisbelow(True)
    for i, row in contracts.reset_index(drop=True).iterrows():
        ax1.text(row["churners"] + 12, i, f"{int(row['churners']):,}  |  {row['taxa']:.1%} taxa", va="center", fontsize=9)
    ax1.spines[["top", "right", "left"]].set_visible(False)

    ax2 = fig.add_axes([0.55, 0.43, 0.38, 0.27])
    tenure = tenure.sort_values("ordem")
    ax2.bar(tenure["faixa_permanencia"], tenure["taxa"], color="#2A9D8F")
    ax2.set_title("Taxa observada por permanência", loc="left", weight="bold", color="#17324D", pad=14)
    ax2.set_ylabel("Taxa de churn")
    ax2.set_ylim(0, 0.65)
    ax2.tick_params(axis="x", rotation=12, labelsize=8)
    ax2.yaxis.set_major_formatter(plt.FuncFormatter(lambda value, _: f"{value:.0%}"))
    ax2.grid(axis="y", alpha=0.15)
    ax2.set_axisbelow(True)
    for index, row in tenure.reset_index(drop=True).iterrows():
        ax2.text(index, row["taxa"] + 0.015, f"{row['taxa']:.0%}\nn={int(row['clientes']):,}", ha="center", fontsize=8)
    ax2.spines[["top", "right"]].set_visible(False)

    ax3 = fig.add_axes([0.075, 0.12, 0.39, 0.22])
    payment = payment.sort_values("taxa", ascending=True)
    ax3.barh(payment["forma_pagamento"], payment["taxa"], color="#F4A261")
    ax3.set_xlim(0, 0.55)
    ax3.set_title("Taxa por forma de pagamento", loc="left", weight="bold", color="#17324D", pad=12)
    ax3.xaxis.set_major_formatter(plt.FuncFormatter(lambda value, _: f"{value:.0%}"))
    ax3.grid(axis="x", alpha=0.15)
    ax3.set_axisbelow(True)
    ax3.spines[["top", "right", "left"]].set_visible(False)

    fig.text(0.55, 0.31, "LEITURA PARA INVESTIGAÇÃO", fontsize=10, weight="bold", color="#176B87")
    fig.text(0.55, 0.265, "Contrato mensal concentra 55% dos churners observados.", fontsize=12, color="#17324D")
    fig.text(0.55, 0.225, "Permanência de até 6 meses tem taxa mais alta (52,9%).", fontsize=12, color="#17324D")
    fig.text(0.55, 0.185, "Investigar onboarding e testar ações; associação não prova causa.", fontsize=10, color="#65758B")
    fig.text(0.045, 0.045, "Fonte: Telco Customer Churn (IBM/Kaggle). Snapshot sem data de referência ou janela futura.", fontsize=9, color="#65758B")
    fig.savefig(OUTPUT, dpi=160, facecolor=fig.get_facecolor(), bbox_inches="tight")
    plt.close(fig)

    segment_fact = fact.merge(
        pd.read_csv(MODEL / "DimContrato.csv"), on="contrato_id",
    ).merge(pd.read_csv(MODEL / "DimPermanencia.csv"), on="permanencia_faixa_id")
    matrix = segment_fact.pivot_table(
        index="contrato", columns="faixa_permanencia", values="churn_flag",
        aggfunc="mean", observed=False,
    )
    counts = segment_fact.pivot_table(
        index="contrato", columns="faixa_permanencia", values="cliente_id",
        aggfunc="nunique", observed=False,
    )
    scatter = segment_fact.groupby(
        ["contrato", "faixa_permanencia"], observed=False,
    ).agg(
        clientes=("cliente_id", "nunique"),
        taxa=("churn_flag", "mean"),
        mensalidade=("mensalidade", "mean"),
    ).reset_index()
    page = plt.figure(figsize=(16, 9), facecolor="#F4F7FA")
    page.text(0.045, 0.94, "CHURN | EXPLORADOR DE SEGMENTOS", fontsize=19, weight="bold", color="#17324D")
    page.text(0.045, 0.905, "Cruze contrato, permanência e perfil mantendo taxa e volume visíveis", fontsize=10, color="#65758B")
    page.text(0.68, 0.94, "VISÃO GERAL   |   SEGMENTOS   |   DETALHE", fontsize=9, weight="bold", color="#176B87")
    page.text(0.045, 0.85, "Filtros sincronizados: Contrato ▾   Permanência ▾   Pagamento ▾   Internet ▾   Perfil ▾", fontsize=10, color="#176B87")

    axm = page.add_axes([0.08, 0.40, 0.45, 0.37])
    image = axm.imshow(matrix.to_numpy(dtype=float), cmap="RdYlGn_r", vmin=0, vmax=0.65, aspect="auto")
    axm.set_xticks(range(len(matrix.columns)), matrix.columns.astype(str), rotation=10, ha="right")
    axm.set_yticks(range(len(matrix.index)), matrix.index.astype(str))
    axm.set_title("Taxa por contrato × permanência", loc="left", weight="bold", color="#17324D", pad=14)
    for row in range(matrix.shape[0]):
        for col in range(matrix.shape[1]):
            rate = matrix.iloc[row, col]
            count = counts.iloc[row, col]
            if pd.notna(rate) and pd.notna(count):
                axm.text(col, row, f"{rate:.0%}\nn={int(count)}", ha="center", va="center", fontsize=8,
                         color="#263238" if rate < 0.48 else "white", weight="bold")
    page.colorbar(image, ax=axm, fraction=0.045, pad=0.03, format=plt.FuncFormatter(lambda value, _: f"{value:.0%}"))

    axs = page.add_axes([0.61, 0.40, 0.33, 0.37])
    color_map = {"Mensal": "#E76F51", "Anual": "#F4A261", "Bienal": "#176B87"}
    for contract, group in scatter.groupby("contrato", observed=False):
        axs.scatter(group["mensalidade"], group["taxa"], s=group["clientes"] * 0.42,
                    color=color_map.get(contract, "#2A9D8F"), alpha=0.78,
                    edgecolors="white", linewidths=0.8, label=contract)
        for _, row in group.iterrows():
            axs.annotate(f"n={int(row['clientes'])}", (row["mensalidade"], row["taxa"]),
                         xytext=(3, 4), textcoords="offset points", fontsize=7)
    axs.set_title("Taxa × mensalidade média", loc="left", weight="bold", color="#17324D", pad=14)
    axs.set_xlabel("Mensalidade média (unidade original)")
    axs.set_ylabel("Taxa de churn observada")
    axs.set_ylim(0, 0.7)
    axs.yaxis.set_major_formatter(plt.FuncFormatter(lambda value, _: f"{value:.0%}"))
    axs.grid(alpha=0.15)
    axs.set_axisbelow(True)
    axs.legend(title="Contrato", frameon=False, loc="upper right")

    page.text(0.08, 0.30, "MÉTRICA DO VISUAL", fontsize=9, weight="bold", color="#65758B")
    page.text(0.08, 0.26, "Clientes   Churners   Taxa   Mensalidade média", fontsize=12, weight="bold", color="#176B87")
    page.text(0.08, 0.20, "Parâmetro de campos para alternar a métrica; slicers sincronizados entre páginas.", fontsize=10, color="#17324D")
    page.text(0.08, 0.15, "Clique numa célula para filtrar os visuais. Use drill-through para abrir o detalhe do segmento.", fontsize=10, color="#17324D")
    page.text(0.045, 0.045, "A taxa é descritiva. Células com baixo volume precisam de cautela; a base não possui datas.", fontsize=9, color="#65758B")
    page.savefig(ROOT / "docs" / "segment_explorer_preview.png", dpi=160,
                 facecolor=page.get_facecolor(), bbox_inches="tight")
    plt.close(page)
    print(f"Preview salvo em {OUTPUT}")


if __name__ == "__main__":
    main()
