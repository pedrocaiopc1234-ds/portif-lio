"""Build Power BI import tables from the public Telco Customer Churn CSV."""

from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data" / "raw" / "WA_Fn-UseC_-Telco-Customer-Churn.csv"
OUTPUT = ROOT / "data" / "model"


def main():
    if not SOURCE.exists():
        raise FileNotFoundError(
            f"CSV not found at {SOURCE}. Download it from the Kaggle link in README.md."
        )

    frame = pd.read_csv(SOURCE, dtype=str, keep_default_na=False)
    frame.columns = [column.strip() for column in frame.columns]
    frame = frame.rename(columns={
        "customerID": "cliente_id", "gender": "genero", "SeniorCitizen": "idoso",
        "Partner": "parceiro", "Dependents": "dependentes", "tenure": "permanencia_meses",
        "PhoneService": "servico_telefone", "MultipleLines": "multiplas_linhas",
        "InternetService": "servico_internet", "OnlineSecurity": "seguranca_online",
        "OnlineBackup": "backup_online", "DeviceProtection": "protecao_dispositivo",
        "TechSupport": "suporte_tecnico", "StreamingTV": "streaming_tv",
        "StreamingMovies": "streaming_filmes", "Contract": "contrato",
        "PaperlessBilling": "fatura_digital", "PaymentMethod": "forma_pagamento",
        "MonthlyCharges": "mensalidade", "TotalCharges": "cobranca_total",
        "Churn": "churn",
    })
    for column in frame.columns:
        frame[column] = frame[column].str.strip()

    frame["idoso"] = pd.to_numeric(frame["idoso"], errors="coerce").astype("Int64")
    frame["permanencia_meses"] = pd.to_numeric(frame["permanencia_meses"], errors="coerce").astype("Int64")
    frame["mensalidade"] = pd.to_numeric(frame["mensalidade"], errors="coerce")
    frame["cobranca_total"] = pd.to_numeric(frame["cobranca_total"].replace("", "0"), errors="coerce")
    frame["churn_flag"] = frame["churn"].map({"No": 0, "Yes": 1}).astype("Int64")

    label_maps = {
        "genero": {"Female": "Feminino", "Male": "Masculino"},
        "parceiro": {"Yes": "Sim", "No": "Não"},
        "dependentes": {"Yes": "Sim", "No": "Não"},
        "servico_telefone": {"Yes": "Sim", "No": "Não"},
        "multiplas_linhas": {"Yes": "Sim", "No": "Não", "No phone service": "Sem serviço de telefone"},
        "servico_internet": {"DSL": "DSL", "Fiber optic": "Fibra ótica", "No": "Sem internet"},
        "seguranca_online": {"Yes": "Sim", "No": "Não", "No internet service": "Sem serviço de internet"},
        "backup_online": {"Yes": "Sim", "No": "Não", "No internet service": "Sem serviço de internet"},
        "protecao_dispositivo": {"Yes": "Sim", "No": "Não", "No internet service": "Sem serviço de internet"},
        "suporte_tecnico": {"Yes": "Sim", "No": "Não", "No internet service": "Sem serviço de internet"},
        "streaming_tv": {"Yes": "Sim", "No": "Não", "No internet service": "Sem serviço de internet"},
        "streaming_filmes": {"Yes": "Sim", "No": "Não", "No internet service": "Sem serviço de internet"},
        "contrato": {"Month-to-month": "Mensal", "One year": "Anual", "Two year": "Bienal"},
        "fatura_digital": {"Yes": "Sim", "No": "Não"},
        "forma_pagamento": {
            "Electronic check": "Cheque eletrônico", "Mailed check": "Cheque enviado",
            "Bank transfer (automatic)": "Transferência bancária automática",
            "Credit card (automatic)": "Cartão de crédito automático",
        },
    }
    for column, labels in label_maps.items():
        frame[column] = frame[column].replace(labels)

    tenure_bins = [-1, 6, 12, 24, 48, float("inf")]
    tenure_labels = ["00-06 meses", "07-12 meses", "13-24 meses", "25-48 meses", "49+ meses"]
    frame["faixa_permanencia"] = pd.cut(
        frame["permanencia_meses"].astype(float), bins=tenure_bins, labels=tenure_labels,
    ).astype("string")

    dimension_specs = {
        "contrato": ["Mensal", "Anual", "Bienal"],
        "forma_pagamento": [
            "Cheque eletrônico", "Cheque enviado", "Transferência bancária automática",
            "Cartão de crédito automático",
        ],
        "servico_internet": ["DSL", "Fibra ótica", "Sem internet"],
        "faixa_permanencia": tenure_labels,
    }
    dimension_keys = {
        "contrato": "contrato_id",
        "forma_pagamento": "pagamento_id",
        "servico_internet": "internet_id",
        "faixa_permanencia": "permanencia_faixa_id",
    }
    dimensions = {}
    for column, labels in dimension_specs.items():
        key = dimension_keys[column]
        dimension = pd.DataFrame({key: range(1, len(labels) + 1), column: labels})
        if column == "faixa_permanencia":
            dimension["ordem"] = range(len(labels))
        dimensions[column] = dimension
        lookup = dict(zip(labels, range(1, len(labels) + 1)))
        frame[key] = frame[column].map(lookup).astype("Int64")

    fact_columns = [
        "cliente_id", "churn_flag", "idoso", "parceiro", "dependentes", "genero",
        "permanencia_meses", "mensalidade", "cobranca_total", "servico_telefone",
        "multiplas_linhas", "seguranca_online", "backup_online", "protecao_dispositivo",
        "suporte_tecnico", "streaming_tv", "streaming_filmes", "fatura_digital",
        "contrato_id", "pagamento_id", "internet_id", "permanencia_faixa_id",
    ]
    OUTPUT.mkdir(parents=True, exist_ok=True)
    frame[fact_columns].to_csv(OUTPUT / "FatoClientes.csv", index=False, encoding="utf-8-sig")
    for column, dimension in dimensions.items():
        filename = {
            "contrato": "DimContrato.csv",
            "forma_pagamento": "DimPagamento.csv",
            "servico_internet": "DimInternet.csv",
            "faixa_permanencia": "DimPermanencia.csv",
        }[column]
        dimension.to_csv(OUTPUT / filename, index=False, encoding="utf-8-sig")
    print(f"Exportadas {len(frame):,} linhas para {OUTPUT}")


if __name__ == "__main__":
    main()
