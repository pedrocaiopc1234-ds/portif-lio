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
    print(f"Preview salvo em {OUTPUT}")


if __name__ == "__main__":
    main()
