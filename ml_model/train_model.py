import json
import os
import sys
from datetime import datetime, timezone
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import accuracy_score, f1_score
from sklearn.preprocessing import StandardScaler

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

from services.feature_config import FEATURE_COLUMNS
from dataset.generate_dataset import generate_dataset

DATASET_PATH = os.path.join(BASE_DIR, "dataset", "career_dataset.csv")
MODEL_DIR = os.path.join(BASE_DIR, "ml_model")


def train_and_save_models(dataset_path: str = DATASET_PATH, model_dir: str = MODEL_DIR):
    os.makedirs(model_dir, exist_ok=True)

    if not os.path.exists(dataset_path):
        generate_dataset(output_path=dataset_path)

    df = pd.read_csv(dataset_path)
    missing_cols = [col for col in FEATURE_COLUMNS + ["career"] if col not in df.columns]
    if missing_cols:
        raise ValueError(f"Dataset is missing required columns: {missing_cols}")

    df = df.dropna(subset=FEATURE_COLUMNS + ["career"]).copy()
    X = df[FEATURE_COLUMNS].astype(float)
    y = df["career"].astype(str)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    # 1. Decision Tree Classifier (interpretable baseline & agreement signal)
    dt_model = DecisionTreeClassifier(
        max_depth=14,
        min_samples_split=6,
        min_samples_leaf=3,
        criterion="gini",
        random_state=42,
    )
    dt_model.fit(X_train, y_train)
    dt_pred = dt_model.predict(X_test)
    dt_accuracy = float(accuracy_score(y_test, dt_pred))
    dt_f1 = float(f1_score(y_test, dt_pred, average="weighted"))

    # 2. Random Forest Classifier (primary ensemble probability estimator)
    rf_model = RandomForestClassifier(
        n_estimators=220,
        max_depth=18,
        min_samples_split=4,
        min_samples_leaf=2,
        random_state=42,
        n_jobs=-1,
    )
    rf_model.fit(X_train, y_train)
    rf_pred = rf_model.predict(X_test)
    rf_proba = rf_model.predict_proba(X_test)
    rf_accuracy = float(accuracy_score(y_test, rf_pred))
    rf_f1 = float(f1_score(y_test, rf_pred, average="weighted"))

    # Top-3 and Top-5 hit rate on test set
    classes = list(rf_model.classes_)
    top3_hits = 0
    top5_hits = 0
    for idx, true_label in enumerate(y_test):
        ranked = [classes[i] for i in np.argsort(rf_proba[idx])[::-1]]
        if true_label in ranked[:3]:
            top3_hits += 1
        if true_label in ranked[:5]:
            top5_hits += 1
    top3_acc = float(top3_hits / len(y_test))
    top5_acc = float(top5_hits / len(y_test))

    # 5-fold CV for Random Forest
    cv_scores = cross_val_score(rf_model, X, y, cv=5, scoring="accuracy")

    # 3. Feature centroids + scaler for content-based similarity fallback
    scaler = StandardScaler()
    scaler.fit(X)
    career_centroids = df.groupby("career")[FEATURE_COLUMNS].mean().to_dict(orient="index")

    # Top feature importances from Random Forest
    importances = sorted(
        [
            {"feature": feat, "importance": round(float(imp), 4)}
            for feat, imp in zip(FEATURE_COLUMNS, rf_model.feature_importances_)
        ],
        key=lambda x: x["importance"],
        reverse=True,
    )

    metrics = {
        "trained_at": datetime.now(timezone.utc).isoformat(),
        "dataset_rows": int(len(df)),
        "num_careers": int(df["career"].nunique()),
        "career_classes": sorted(classes),
        "feature_count": len(FEATURE_COLUMNS),
        "features": FEATURE_COLUMNS,
        "train_size": int(len(X_train)),
        "test_size": int(len(X_test)),
        "random_forest": {
            "accuracy": round(rf_accuracy * 100, 2),
            "f1_score": round(rf_f1 * 100, 2),
            "top3_accuracy": round(top3_acc * 100, 2),
            "top5_accuracy": round(top5_acc * 100, 2),
            "cv_mean_accuracy": round(float(cv_scores.mean()) * 100, 2),
            "cv_std": round(float(cv_scores.std()) * 100, 2),
            "n_estimators": 220,
        },
        "decision_tree": {
            "accuracy": round(dt_accuracy * 100, 2),
            "f1_score": round(dt_f1 * 100, 2),
            "max_depth": 14,
        },
        "top_features": importances[:12],
        "career_counts": {k: int(v) for k, v in df["career"].value_counts().sort_index().items()},
    }

    # Save a single compact compressed Joblib bundle (ideal for GitHub & Vercel)
    joblib.dump(
        {
            "rf_model": rf_model,
            "dt_model": dt_model,
            "scaler": scaler,
            "centroids": career_centroids,
            "features": FEATURE_COLUMNS,
            "classes": classes,
            "metrics": metrics,
        },
        os.path.join(model_dir, "career_model.joblib"),
        compress=3,
    )

    with open(os.path.join(model_dir, "model_metrics.json"), "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2)

    print(
        f"Training complete! RF Accuracy: {metrics['random_forest']['accuracy']}% "
        f"(Top-3: {metrics['random_forest']['top3_accuracy']}%, "
        f"CV: {metrics['random_forest']['cv_mean_accuracy']}%) | "
        f"DT Accuracy: {metrics['decision_tree']['accuracy']}%"
    )
    return metrics


if __name__ == "__main__":
    train_and_save_models()
