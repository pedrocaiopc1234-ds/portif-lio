"""Render charts from result sets produced by SQL queries in SQLite."""

import sqlite3
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "churn.db"
SQL_FILE = ROOT / "sql" / "06_visualization_queries.sql"
FIGURES = ROOT / "results" / "figures"
BLUE = "#246B8E"
ORANGE = "#E67E50"
INK = "#263238"
MUTED = "#62727B"


def statements(sql_text):
    pending = ""
    for line in sql_text.splitlines(keepends=True):
        pending += line
        if sqlite3.complete_statement(pending):
            if pending.strip():
                yield pending
            pending = ""


def get_result_sets():
    if not DB.exists():
        raise FileNotFoundError("Banco não encontrado. Rode `python scripts/run_eda.py` primeiro.")
    with sqlite3.connect(DB) as connection:
        results = []
        for statement in statements(SQL_FILE.read_text(encoding="utf-8")):
            cursor = connection.execute(statement)
            if cursor.description:
                results.append(([item[0] for item in cursor.description], cursor.fetchall()))
        return results


def style_axis(ax, title, ylabel=None):
    ax.set_title(title, color=INK, fontsize=14, weight="bold", loc="left", pad=14)
    if ylabel:
        ax.set_ylabel(ylabel, color=MUTED)
    ax.tick_params(colors=MUTED)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.spines["bottom"].set_color("#D8E0E4")
    ax.grid(axis="y", color="#E9EEF0", linewidth=0.8)
    ax.set_axisbelow(True)


def percent_labels(ax, bars, values):
    for bar, value in zip(bars, values):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.012,
                f"{value:.1%}", ha="center", va="bottom", color=INK, fontsize=10)


def main():
    result_sets = get_result_sets()
    if len(result_sets) != 6:
        raise ValueError(f"Esperava 6 resultados SQL; recebi {len(result_sets)}.")
    FIGURES.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.family": "DejaVu Sans", "figure.facecolor": "white", "axes.facecolor": "white"})

    (target_cols, target_rows), (contract_cols, contract_rows), (tenure_cols, tenure_rows), \
        (payment_cols, payment_rows), (means_cols, means_rows), (charges_cols, charges_rows) = result_sets

    # Each plot receives SQL result values unchanged; Python is used for rendering only.
    fig, axes = plt.subplots(2, 3, figsize=(18, 10), constrained_layout=True)
    ax = axes[0, 0]
    labels = [row[target_cols.index("churn")] for row in target_rows]
    counts = [row[target_cols.index("customers")] for row in target_rows]
    colors = [BLUE if label == "No" else ORANGE for label in labels]
    wedges, _ = ax.pie(counts, startangle=90, colors=colors, wedgeprops={"width": 0.38, "edgecolor": "white"})
    total = sum(counts)
    ax.text(0, 0.08, f"{total:,}", ha="center", va="center", color=INK, fontsize=22, weight="bold")
    ax.text(0, -0.16, "clientes", ha="center", color=MUTED, fontsize=10)
    ax.legend(wedges, [f"{'Churn' if label == 'Yes' else 'Sem churn'}  ·  {count:,} ({count/total:.1%})"
                       for label, count in zip(labels, counts)], frameon=False, loc="lower center",
              bbox_to_anchor=(0.5, -0.13), ncol=1, fontsize=9)
    style_axis(ax, "Composição do churn")

    ax = axes[0, 1]
    contracts = [row[contract_cols.index("contract")] for row in contract_rows]
    rates = [row[contract_cols.index("churn_rate")] for row in contract_rows]
    sizes = [row[contract_cols.index("customers")] for row in contract_rows]
    bars = ax.bar(range(len(rates)), rates, color=[ORANGE, BLUE, BLUE], width=0.62)
    ax.set_xticks(range(len(contracts)), [f"{name}\n(n={size:,})" for name, size in zip(contracts, sizes)], fontsize=8)
    ax.set_ylim(0, max(rates) * 1.28)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda value, _: f"{value:.0%}"))
    percent_labels(ax, bars, rates)
    style_axis(ax, "Churn por tipo de contrato", "Taxa de churn")

    ax = axes[0, 2]
    bands = [row[tenure_cols.index("tenure_band")] for row in tenure_rows]
    rates = [row[tenure_cols.index("churn_rate")] for row in tenure_rows]
    sizes = [row[tenure_cols.index("customers")] for row in tenure_rows]
    ax.plot(range(len(bands)), rates, color=ORANGE, marker="o", markersize=8, linewidth=2.5)
    ax.fill_between(range(len(bands)), rates, color=ORANGE, alpha=0.10)
    ax.set_xticks(range(len(bands)), bands, rotation=20, ha="right", fontsize=8)
    ax.set_ylim(0, max(rates) * 1.28)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda value, _: f"{value:.0%}"))
    for i, (rate, size) in enumerate(zip(rates, sizes)):
        ax.annotate(f"{rate:.1%}\nn={size:,}", (i, rate), xytext=(0, 10), textcoords="offset points",
                    ha="center", color=INK, fontsize=8)
    style_axis(ax, "Churn diminui com a permanência", "Taxa de churn")

    ax = axes[1, 0]
    payments = [row[payment_cols.index("payment_method")] for row in payment_rows]
    rates = [row[payment_cols.index("churn_rate")] for row in payment_rows]
    sizes = [row[payment_cols.index("customers")] for row in payment_rows]
    y = np.arange(len(payments))
    ax.barh(y, rates, color=[ORANGE, BLUE, BLUE, BLUE], height=0.62)
    ax.set_yticks(y, [f"{name}  (n={size:,})" for name, size in zip(payments, sizes)], fontsize=8)
    ax.invert_yaxis()
    ax.set_xlim(0, max(rates) * 1.2)
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda value, _: f"{value:.0%}"))
    for yi, rate in zip(y, rates):
        ax.text(rate + 0.01, yi, f"{rate:.1%}", va="center", color=INK, fontsize=9)
    style_axis(ax, "Churn por forma de pagamento", "")
    ax.grid(axis="x", color="#E9EEF0", linewidth=0.8)
    ax.grid(axis="y", visible=False)

    ax = axes[1, 1]
    charge_bands = list(dict.fromkeys(row[charges_cols.index("charge_band")] for row in charges_rows))
    x = np.arange(len(charge_bands))
    no_counts, yes_counts = [], []
    for band in charge_bands:
        rows = [row for row in charges_rows if row[charges_cols.index("charge_band")] == band]
        no_counts.append(next(row[charges_cols.index("customers")] for row in rows if row[charges_cols.index("churn")] == "No"))
        yes_counts.append(next(row[charges_cols.index("customers")] for row in rows if row[charges_cols.index("churn")] == "Yes"))
    ax.bar(x, no_counts, color=BLUE, label="Sem churn")
    ax.bar(x, yes_counts, bottom=no_counts, color=ORANGE, label="Churn")
    ax.set_xticks(x, charge_bands, rotation=15, ha="right", fontsize=8)
    ax.legend(frameon=False, fontsize=8)
    style_axis(ax, "Clientes por faixa de cobrança", "Número de clientes")

    ax = axes[1, 2]
    classes = [row[means_cols.index("churn")] for row in means_rows]
    tenure_means = [row[means_cols.index("mean_tenure_months")] for row in means_rows]
    monthly_means = [row[means_cols.index("mean_monthly_charges")] for row in means_rows]
    pos = np.arange(len(classes))
    width = 0.34
    ax.bar(pos - width / 2, tenure_means, width, color=BLUE, label="Permanência (meses)")
    ax.set_xticks(pos, ["Sem churn" if value == "No" else "Churn" for value in classes])
    ax2 = ax.twinx()
    ax2.bar(pos + width / 2, monthly_means, width, color=ORANGE, label="Cobrança mensal")
    ax2.spines["top"].set_visible(False)
    ax2.spines["left"].set_visible(False)
    ax2.spines["right"].set_color("#D8E0E4")
    ax2.tick_params(colors=MUTED)
    ax2.set_ylabel("Cobrança mensal (unidades originais)", color=MUTED, fontsize=8)
    handles = [plt.Rectangle((0, 0), 1, 1, color=BLUE), plt.Rectangle((0, 0), 1, 1, color=ORANGE)]
    ax.legend(handles, ["Permanência (meses)", "Cobrança mensal"], frameon=False, fontsize=8, loc="upper right")
    style_axis(ax, "Médias por situação de churn", "Permanência (meses)")

    fig.suptitle("Telco Customer Churn · Análise exploratória", fontsize=19, weight="bold", color=INK)
    overview = FIGURES / "eda_overview.png"
    fig.savefig(overview, dpi=180, bbox_inches="tight")
    plt.close(fig)
    print(f"Gráfico salvo: {overview}")


if __name__ == "__main__":
    main()
