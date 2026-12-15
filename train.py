"""Train the Iris classifier that the Flask API serves.

Usage:  python train.py            -> writes model/model.joblib and model/metrics.json
"""
import json
from pathlib import Path

import joblib
from sklearn.datasets import load_iris
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split

MODEL_DIR = Path(__file__).resolve().parent / "model"


def train(seed: int = 42) -> dict:
    iris = load_iris()
    x_train, x_test, y_train, y_test = train_test_split(
        iris.data, iris.target, test_size=0.2, random_state=seed, stratify=iris.target)
    model = RandomForestClassifier(n_estimators=100, max_depth=4, random_state=seed)
    model.fit(x_train, y_train)
    acc = accuracy_score(y_test, model.predict(x_test))

    MODEL_DIR.mkdir(exist_ok=True)
    joblib.dump({"model": model,
                 "target_names": list(iris.target_names),
                 "feature_names": list(iris.feature_names)}, MODEL_DIR / "model.joblib")
    metrics = {"dataset": "iris (scikit-learn)", "train_rows": len(x_train),
               "test_rows": len(x_test), "accuracy": round(float(acc), 4)}
    (MODEL_DIR / "metrics.json").write_text(json.dumps(metrics, indent=2))
    return metrics


if __name__ == "__main__":
    m = train()
    print(f"Model saved to {MODEL_DIR / 'model.joblib'}")
    print(json.dumps(m, indent=2))
