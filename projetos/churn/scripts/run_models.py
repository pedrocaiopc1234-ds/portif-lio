"""Compare and tune churn classifiers with stratified validation."""

import json
import sqlite3
import warnings
from pathlib import Path

import joblib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import loguniform, randint
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    average_precision_score,
    balanced_accuracy_score,
    brier_score_loss,
    confusion_matrix,
    f1_score,
    fbeta_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.calibration import calibration_curve
from sklearn.model_selection import (
    RandomizedSearchCV,
    StratifiedKFold,
    cross_val_predict,
    train_test_split,
)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier


ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "churn.db"
RESULTS = ROOT / "results"
FIGURES = RESULTS / "figures"
MODELS = ROOT / "models"
SEED = 42
TEST_SIZE = 0.20
N_SPLITS = 5
N_ITER = 14
TARGET = "churn_flag"
NUMERIC_FEATURES = ["senior_citizen", "tenure_months", "monthly_charges", "total_charges"]
CATEGORICAL_FEATURES = [
    "gender", "partner", "dependents", "phone_service", "multiple_lines",
    "internet_service", "online_security", "online_backup", "device_protection",
    "tech_support", "streaming_tv", "streaming_movies", "contract",
    "paperless_billing", "payment_method",
]
FEATURES = NUMERIC_FEATURES + CATEGORICAL_FEATURES


def make_preprocessor():
    numeric = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
    ])
    categorical = Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("onehot", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
    ])
    return ColumnTransformer(
        [("numeric", numeric, NUMERIC_FEATURES),
         ("categorical", categorical, CATEGORICAL_FEATURES)],
        remainder="drop",
        sparse_threshold=0.0,
    )


def build_pipeline(classifier):
    return Pipeline([("preprocess", make_preprocessor()), ("classifier", classifier)])


def score_metrics(y_true, probability, threshold):
    prediction = (probability >= threshold).astype(int)
    tn, fp, fn, tp = confusion_matrix(y_true, prediction, labels=[0, 1]).ravel()
    return {
        "threshold": float(threshold),
        "precision": precision_score(y_true, prediction, zero_division=0),
        "recall": recall_score(y_true, prediction, zero_division=0),
        "f1": f1_score(y_true, prediction, zero_division=0),
        "f2": fbeta_score(y_true, prediction, beta=2, zero_division=0),
        "balanced_accuracy": balanced_accuracy_score(y_true, prediction),
        "average_precision": average_precision_score(y_true, probability),
        "roc_auc": roc_auc_score(y_true, probability),
        "brier_score": brier_score_loss(y_true, probability),
        "tn": int(tn), "fp": int(fp), "fn": int(fn), "tp": int(tp),
    }


def threshold_curve(y_true, probability):
    records = []
    for threshold in np.linspace(0.05, 0.95, 181):
        metrics = score_metrics(y_true, probability, threshold)
        records.append({key: metrics[key] for key in ("threshold", "precision", "recall", "f1", "f2")})
    return pd.DataFrame(records)


def choose_threshold(y_true, probability):
    curve = threshold_curve(y_true, probability)
    best = curve.sort_values(["f2", "recall", "precision"], ascending=[False, False, False]).iloc[0]
    return float(best["threshold"]), curve


def stratified_bootstrap(y_true, probability, threshold, iterations=1000):
    """Percentile intervals resample each class separately to preserve test prevalence."""
    y_array = np.asarray(y_true)
    prob_array = np.asarray(probability)
    negative = np.flatnonzero(y_array == 0)
    positive = np.flatnonzero(y_array == 1)
    rng = np.random.default_rng(SEED)
    samples = {key: [] for key in ("precision", "recall", "f1", "f2", "average_precision", "brier_score")}
    for _ in range(iterations):
        index = np.concatenate([
            rng.choice(negative, size=len(negative), replace=True),
            rng.choice(positive, size=len(positive), replace=True),
        ])
        metrics = score_metrics(y_array[index], prob_array[index], threshold)
        for key in samples:
            samples[key].append(metrics[key])
    return {key: [float(np.percentile(values, 2.5)), float(np.percentile(values, 97.5))]
            for key, values in samples.items()}


def load_model_frame():
    if not DB.exists():
        raise FileNotFoundError("Banco não encontrado. Rode `python scripts/run_eda.py` primeiro.")
    query = f"SELECT {', '.join(FEATURES + [TARGET])} FROM clean_telco"
    with sqlite3.connect(DB) as connection:
        frame = pd.read_sql_query(query, connection)
    if frame.empty or frame[TARGET].nunique() != 2:
        raise ValueError("clean_telco não contém as duas classes do alvo.")
    return frame[FEATURES], frame[TARGET].astype("int8")


def candidate_models():
    return {
        "LogisticRegression": build_pipeline(LogisticRegression(
            class_weight="balanced", max_iter=2000, random_state=SEED)),
        "DecisionTree": build_pipeline(DecisionTreeClassifier(
            class_weight="balanced", random_state=SEED)),
        "RandomForest": build_pipeline(RandomForestClassifier(
            n_estimators=250, class_weight="balanced_subsample", n_jobs=1,
            random_state=SEED)),
        "HistGradientBoosting": build_pipeline(HistGradientBoostingClassifier(
            class_weight="balanced", max_iter=150, random_state=SEED)),
    }


def parameter_space(name):
    if name == "LogisticRegression":
        return {
            "classifier__C": loguniform(0.01, 30),
            "classifier__class_weight": ["balanced", None],
        }
    if name == "DecisionTree":
        return {
            "classifier__max_depth": [3, 5, 8, 12, None],
            "classifier__min_samples_split": randint(2, 30),
            "classifier__min_samples_leaf": randint(1, 25),
            "classifier__max_features": [None, "sqrt", 0.8],
        }
    if name == "RandomForest":
        return {
            "classifier__n_estimators": [200, 350, 500],
            "classifier__max_depth": [None, 8, 12, 18],
            "classifier__min_samples_split": randint(2, 20),
            "classifier__min_samples_leaf": randint(1, 12),
            "classifier__max_features": ["sqrt", 0.7, 0.9],
            "classifier__class_weight": ["balanced", "balanced_subsample"],
        }
    return {
        "classifier__learning_rate": loguniform(0.02, 0.2),
        "classifier__max_iter": [100, 150, 250, 350],
        "classifier__max_leaf_nodes": [7, 15, 31, 63],
        "classifier__min_samples_leaf": [10, 20, 35, 50],
        "classifier__l2_regularization": loguniform(0.001, 10),
        "classifier__class_weight": ["balanced", None],
    }


def markdown_table(frame, columns, formats=None):
    formats = formats or {}
    headers = "| " + " | ".join(columns) + " |"
    separator = "| " + " | ".join("---" for _ in columns) + " |"
    lines = [headers, separator]
    for _, row in frame[columns].iterrows():
        values = []
        for column in columns:
            value = row[column]
            if column in formats:
                value = formats[column].format(value)
            elif isinstance(value, (float, np.floating)):
                value = f"{value:.3f}"
            values.append(str(value))
        lines.append("| " + " | ".join(values) + " |")
    return "\n".join(lines)


def write_plots(comparison, threshold_points, final_metrics, y_test, test_probability):
    FIGURES.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.family": "DejaVu Sans", "figure.facecolor": "white", "axes.facecolor": "white"})
    ink, blue, orange, green = "#263238", "#246B8E", "#E67E50", "#3B8F75"

    fig, ax = plt.subplots(figsize=(10, 5.5), constrained_layout=True)
    x = np.arange(len(comparison))
    width = 0.34
    ax.bar(x - width / 2, comparison["cv_average_precision"], width, label="Average precision (PR-AUC)", color=blue)
    ax.bar(x + width / 2, comparison["cv_f2"], width, label="F2 no limiar escolhido", color=orange)
    ax.set_xticks(x, comparison["model"], rotation=15, ha="right")
    ax.set_ylim(0, 1)
    ax.set_ylabel("Métrica em validação cruzada OOF")
    ax.set_title("Comparação de classificadores no conjunto de desenvolvimento", loc="left", color=ink, weight="bold")
    ax.legend(frameon=False)
    ax.grid(axis="y", alpha=0.2)
    ax.set_axisbelow(True)
    fig.savefig(FIGURES / "model_cv_comparison.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(9, 5), constrained_layout=True)
    ax.plot(threshold_points["threshold"], threshold_points["recall"], label="Recall", color=blue, linewidth=2)
    ax.plot(threshold_points["threshold"], threshold_points["precision"], label="Precision", color=green, linewidth=2)
    ax.plot(threshold_points["threshold"], threshold_points["f2"], label="F2", color=orange, linewidth=2.5)
    ax.axvline(final_metrics["threshold"], color=ink, linestyle="--", label=f"Limiar escolhido ({final_metrics['threshold']:.3f})")
    ax.set_xlabel("Limiar de classificação")
    ax.set_ylabel("Métrica")
    ax.set_ylim(0, 1)
    ax.set_title("Trade-off de limiar — conjunto de validação", loc="left", color=ink, weight="bold")
    ax.legend(frameon=False)
    ax.grid(alpha=0.2)
    fig.savefig(FIGURES / "threshold_tradeoff_validation.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

    cm = np.array([[final_metrics["tn"], final_metrics["fp"]], [final_metrics["fn"], final_metrics["tp"]]])
    fig, ax = plt.subplots(figsize=(5.6, 4.8), constrained_layout=True)
    ax.imshow(cm, cmap="Blues")
    for (row, col), value in np.ndenumerate(cm):
        ax.text(col, row, f"{value:,}", ha="center", va="center", fontsize=17, color=ink, weight="bold")
    ax.set_xticks([0, 1], ["Previsto sem churn", "Previsto churn"])
    ax.set_yticks([0, 1], ["Real sem churn", "Real churn"])
    ax.set_title("Matriz de confusão — teste final", loc="left", color=ink, weight="bold")
    fig.savefig(FIGURES / "final_test_confusion_matrix.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

    observed_rate, mean_probability = calibration_curve(
        y_test, test_probability, n_bins=10, strategy="quantile",
    )
    fig, ax = plt.subplots(figsize=(6.5, 5.5), constrained_layout=True)
    ax.plot([0, 1], [0, 1], linestyle="--", color="#7b858b", label="Calibração perfeita")
    ax.plot(mean_probability, observed_rate, marker="o", color=blue, linewidth=2,
            label="Regressão logística")
    ax.set(xlim=(0, 1), ylim=(0, 1), xlabel="Probabilidade média prevista",
           ylabel="Fração observada de churn")
    ax.set_title("Calibração das probabilidades — teste final", loc="left", color=ink, weight="bold")
    ax.legend(frameon=False)
    ax.grid(alpha=0.2)
    fig.savefig(FIGURES / "final_test_calibration.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


def main():
    warnings.filterwarnings("ignore", category=UserWarning)
    RESULTS.mkdir(parents=True, exist_ok=True)
    MODELS.mkdir(parents=True, exist_ok=True)
    X, y = load_model_frame()
    X_development, X_test, y_development, y_test = train_test_split(
        X, y, test_size=TEST_SIZE, random_state=SEED, stratify=y,
    )
    X_train, X_validation, y_train, y_validation = train_test_split(
        X_development, y_development, test_size=0.20, random_state=SEED, stratify=y_development,
    )
    cv = StratifiedKFold(n_splits=N_SPLITS, shuffle=True, random_state=SEED)

    # Initial model comparison: out-of-fold probabilities from training only.
    comparison_rows = []
    models = candidate_models()
    for name, pipeline in models.items():
        probability = cross_val_predict(
            pipeline, X_train, y_train, cv=cv, method="predict_proba", n_jobs=-1,
        )[:, 1]
        threshold, _ = choose_threshold(y_train, probability)
        at_threshold = score_metrics(y_train, probability, threshold)
        at_default = score_metrics(y_train, probability, 0.5)
        comparison_rows.append({
            "model": name,
            "cv_average_precision": at_threshold["average_precision"],
            "cv_roc_auc": at_threshold["roc_auc"],
            "threshold_0_5_recall": at_default["recall"],
            "threshold_0_5_precision": at_default["precision"],
            "cv_threshold": threshold,
            "cv_recall": at_threshold["recall"],
            "cv_precision": at_threshold["precision"],
            "cv_f1": at_threshold["f1"],
            "cv_f2": at_threshold["f2"],
        })

    comparison = pd.DataFrame(comparison_rows).sort_values(
        ["cv_f2", "cv_average_precision", "cv_recall"], ascending=False,
    ).reset_index(drop=True)
    selected_name = str(comparison.iloc[0]["model"])
    selected_pipeline = models[selected_name]

    # Randomized hyperparameter search uses only the development split.
    search = RandomizedSearchCV(
        selected_pipeline,
        param_distributions=parameter_space(selected_name),
        n_iter=N_ITER,
        scoring="average_precision",
        cv=cv,
        n_jobs=-1,
        random_state=SEED,
        refit=True,
        return_train_score=False,
    )
    search.fit(X_train, y_train)
    tuned = search.best_estimator_

    # Use the separate validation partition to choose the decision threshold.
    baseline = selected_pipeline.fit(X_train, y_train)
    baseline_validation_probability = baseline.predict_proba(X_validation)[:, 1]
    baseline_validation_default = score_metrics(y_validation, baseline_validation_probability, 0.5)
    validation_probability = tuned.predict_proba(X_validation)[:, 1]
    threshold, curve = choose_threshold(y_validation, validation_probability)
    validation_metrics = score_metrics(y_validation, validation_probability, threshold)
    validation_default_metrics = score_metrics(y_validation, validation_probability, 0.5)

    # Freeze parameters and threshold, refit on all development data, then test once.
    tuned.fit(X_development, y_development)
    test_probability = tuned.predict_proba(X_test)[:, 1]
    test_metrics = score_metrics(y_test, test_probability, threshold)
    intervals = stratified_bootstrap(y_test, test_probability, threshold)
    final_metrics = {**test_metrics, "model": selected_name, "threshold": threshold}

    comparison["selected_for_tuning"] = comparison["model"].eq(selected_name)
    comparison.to_csv(RESULTS / "model_cv_comparison.csv", index=False)
    curve.to_csv(RESULTS / "threshold_tradeoff_validation.csv", index=False)
    pd.DataFrame([{
        "model": selected_name,
        "best_cv_average_precision": search.best_score_,
        "cv_average_precision_before_tuning": float(comparison.loc[comparison["model"] == selected_name, "cv_average_precision"].iloc[0]),
        "validation_average_precision": validation_metrics["average_precision"],
        "baseline_validation_recall_at_0_5": baseline_validation_default["recall"],
        "baseline_validation_precision_at_0_5": baseline_validation_default["precision"],
        "tuned_validation_recall_at_0_5": validation_default_metrics["recall"],
        "tuned_validation_precision_at_0_5": validation_default_metrics["precision"],
        "selected_threshold": threshold,
        "validation_recall_at_selected_threshold": validation_metrics["recall"],
        "validation_precision_at_selected_threshold": validation_metrics["precision"],
        "validation_f1_at_selected_threshold": validation_metrics["f1"],
        "validation_f2_at_selected_threshold": validation_metrics["f2"],
        "best_params": json.dumps(search.best_params_, sort_keys=True),
    }]).to_csv(RESULTS / "tuned_model_validation_summary.csv", index=False)
    pd.DataFrame([final_metrics]).to_csv(RESULTS / "final_test_metrics.csv", index=False)
    pd.DataFrame([
        {"actual": actual, "predicted": predicted, "count": count}
        for actual, row in zip([0, 1], [[test_metrics["tn"], test_metrics["fp"]], [test_metrics["fn"], test_metrics["tp"]]])
        for predicted, count in zip([0, 1], row)
    ]).to_csv(RESULTS / "final_test_confusion_matrix.csv", index=False)
    pd.DataFrame([
        {"metric": metric, "lower_95": bounds[0], "upper_95": bounds[1]}
        for metric, bounds in intervals.items()
    ]).to_csv(RESULTS / "final_test_bootstrap_intervals.csv", index=False)

    write_plots(comparison, curve, final_metrics, y_test, test_probability)
    report = [
        "# Modelagem de churn — comparação, ajuste e avaliação",
        "",
        "> Classificação retrospectiva do rótulo `Churn` desta fotografia estática. A base não permite afirmar previsão temporal de churn futuro.",
        "",
        "## Protocolo",
        "",
        f"- Divisão estratificada: treino 64%, validação 16% e teste final 20% da base; `random_state={SEED}`.",
        f"- Comparação e ajuste: {N_SPLITS}-fold `StratifiedKFold` somente no treino; validação separada para escolher o limiar; nenhum dado do teste foi usado na seleção do modelo, hiperparâmetros ou limiar.",
        "- Pipeline: imputação, escalonamento numérico e one-hot encoding ajustados dentro de cada fold; `customer_id` excluído.",
        f"- Alvo de comparação inicial: F2 em probabilidades OOF para dar peso maior ao recall; hiperparâmetros otimizados por average precision. O limiar final foi escolhido apenas na validação separada.",
        "- Desbalanceamento tratado com `class_weight` nos modelos compatíveis; sem oversampling. A prevalência natural foi mantida no teste.",
        "- O teste separado foi avaliado uma única vez após congelar modelo e limiar.",
        "",
        "## Comparação inicial em validação cruzada",
        "",
        markdown_table(comparison, ["model", "cv_average_precision", "cv_threshold", "cv_recall", "cv_precision", "cv_f1", "cv_f2"], {
            "cv_average_precision": "{:.3f}", "cv_threshold": "{:.3f}", "cv_recall": "{:.3f}",
            "cv_precision": "{:.3f}", "cv_f1": "{:.3f}", "cv_f2": "{:.3f}",
        }),
        "",
        "![Comparação de modelos em validação cruzada](figures/model_cv_comparison.png)",
        "",
        "## Ajuste de hiperparâmetros",
        "",
        f"- Modelo selecionado antes do ajuste: **{selected_name}**.",
        f"- `RandomizedSearchCV`: {N_ITER} amostragens aleatórias, {N_SPLITS} folds estratificados, objetivo `average_precision`.",
        f"- Melhor average precision média do search: **{search.best_score_:.3f}**.",
        f"- Parâmetros escolhidos: `{json.dumps(search.best_params_, sort_keys=True)}`.",
        f"- Average precision em CV antes do ajuste: **{float(comparison.loc[comparison['model'] == selected_name, 'cv_average_precision'].iloc[0]):.3f}**; média de CV do search após ajuste: **{search.best_score_:.3f}**.",
        f"- Limiar de decisão definido na validação para maximizar F2: **{threshold:.3f}** (F2={validation_metrics['f2']:.3f}, recall={validation_metrics['recall']:.3f}, precision={validation_metrics['precision']:.3f}).",
        "",
        "![Trade-off de limiar calculado na validação](figures/threshold_tradeoff_validation.png)",
        "",
        "## Avaliação final no conjunto de teste",
        "",
        f"Modelo: **{selected_name}**; limiar congelado: **{threshold:.3f}**.",
        "",
        markdown_table(pd.DataFrame([test_metrics]), ["precision", "recall", "f1", "f2", "balanced_accuracy", "average_precision", "roc_auc", "tn", "fp", "fn", "tp"], {
            "precision": "{:.3f}", "recall": "{:.3f}", "f1": "{:.3f}", "f2": "{:.3f}",
            "balanced_accuracy": "{:.3f}", "average_precision": "{:.3f}", "roc_auc": "{:.3f}",
        }),
        "",
        "### Intervalos bootstrap de 95% das métricas no teste",
        "",
        "ICs percentis com reamostragem estratificada por classe (1.000 réplicas), mantendo a prevalência do conjunto de teste.",
        "",
        markdown_table(pd.DataFrame([
            {"metric": metric, "lower_95": bounds[0], "upper_95": bounds[1]}
            for metric, bounds in intervals.items()
        ]), ["metric", "lower_95", "upper_95"], {"lower_95": "{:.3f}", "upper_95": "{:.3f}"}),
        "",
        "![Matriz de confusão do teste final](figures/final_test_confusion_matrix.png)",
        "",
        f"Brier score no teste: **{test_metrics['brier_score']:.3f}** (menor é melhor; mede erro quadrático das probabilidades).",
        "",
        "![Curva de calibração das probabilidades no teste final](figures/final_test_calibration.png)",
        "",
        "## Interpretação e limites",
        "",
        "Recall mede a fração dos churners observados que o classificador identificou; precision mede a fração dos alertas que corresponde a churners observados. F2 prioriza recall sobre precision (beta=2), mas não representa custo financeiro real sem custos de contato, oferta, falso alarme e cliente perdido.",
        "",
        "O limiar escolhido na validação é uma decisão analítica, não uma política de retenção comprovada. Para operação, seria necessário definir capacidade de contato ou custos econômicos e selecionar o limiar correspondente.",
        "",
        "Como não há timestamp, histórico nem definição de janela futura, nem a divisão estratificada nem as métricas finais demonstram performance em clientes futuros ou em outro período. A avaliação mede generalização para registros semelhantes da mesma base estática. Uma implantação exigiria dados point-in-time e validação temporal.",
        "",
        "Os ICs bootstrap descrevem incerteza de amostragem condicional ao holdout e não corrigem viés de seleção, limitações da amostra ou ausência de validação temporal.",
    ]
    (RESULTS / "model_evaluation.md").write_text("\n".join(report) + "\n", encoding="utf-8")
    joblib.dump({"pipeline": tuned, "threshold": threshold, "features": FEATURES, "target": TARGET}, MODELS / "churn_classifier.joblib")
    print(f"Modelo selecionado: {selected_name}")
    print(f"Limiar selecionado na validação: {threshold:.3f}")
    print(f"Resultados: {RESULTS / 'model_evaluation.md'}")
    print(f"Métricas finais: {RESULTS / 'final_test_metrics.csv'}")


if __name__ == "__main__":
    main()
