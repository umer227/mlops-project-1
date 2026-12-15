"""Flask application for MLOps Project 1.

GET  /         -> welcome page ("Welcome M. Umer to this MLOPS Class.")
GET  /health   -> JSON health check (used by Docker HEALTHCHECK and Jenkins smoke test)
POST /predict  -> Iris model wrapped in the Flask API
"""
import json
import os
from pathlib import Path

import joblib
from flask import Flask, jsonify, render_template_string, request

STUDENT_NAME = "M. Umer"
WELCOME_MESSAGE = f"Welcome {STUDENT_NAME} to this MLOPS Class."
APP_VERSION = os.getenv("APP_VERSION", "dev")
MODEL_PATH = Path(os.getenv("MODEL_PATH", Path(__file__).resolve().parent / "model" / "model.joblib"))

app = Flask(__name__)
_bundle = None


def get_accuracy():
    """Test accuracy written by train.py (shown on the home page)."""
    metrics = MODEL_PATH.parent / "metrics.json"
    if metrics.exists():
        return json.loads(metrics.read_text()).get("accuracy")
    return None


def get_model():
    """Load the trained model once (lazy, so the welcome page works even without a model)."""
    global _bundle
    if _bundle is None and MODEL_PATH.exists():
        _bundle = joblib.load(MODEL_PATH)
    return _bundle


PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>MLOps Project 1</title>
<style>
 body{font-family:Segoe UI,Arial,sans-serif;background:#f4f6fb;margin:0;color:#1f2937}
 .card{max-width:760px;margin:60px auto;background:#fff;border-radius:12px;padding:36px 44px;
       box-shadow:0 4px 18px rgba(0,0,0,.08)}
 h1{color:#1d4ed8;margin-top:0} code{background:#eef2ff;padding:2px 6px;border-radius:4px}
 table{border-collapse:collapse;margin-top:12px} td{padding:4px 14px 4px 0}
 .tag{display:inline-block;background:#dcfce7;color:#166534;padding:3px 10px;border-radius:20px;font-size:14px}
</style></head><body><div class="card">
<h1>{{ message }}</h1>
<p>Python Flask web application deployed automatically with <b>Git</b>, <b>Jenkins</b> and <b>Docker</b>.</p>
<span class="tag">version {{ version }}</span> <span class="tag">model: {{ model_state }}</span>
<table>
 <tr><td>Student</td><td>M. Umer (SAP ID 70154603)</td></tr>
 <tr><td>Course</td><td>MLOps, The University of Lahore</td></tr>
 <tr><td>Model</td><td>Iris RandomForest, test accuracy {{ accuracy }}</td></tr>
 <tr><td>Container</td><td>{{ host }}</td></tr>
</table>
<h3>API</h3>
<p><code>GET /health</code> &nbsp; <code>POST /predict</code> with
<code>{"features": [5.1, 3.5, 1.4, 0.2]}</code></p>
</div></body></html>"""


@app.get("/")
def index():
    return render_template_string(PAGE, message=WELCOME_MESSAGE, version=APP_VERSION,
                                  model_state="loaded" if get_model() else "not found",
                                  accuracy=get_accuracy(), host=os.getenv("HOSTNAME", "local"))


@app.get("/health")
def health():
    return jsonify(status="ok", version=APP_VERSION, model_loaded=get_model() is not None)


@app.post("/predict")
def predict():
    bundle = get_model()
    if bundle is None:
        return jsonify(error="model not found, run train.py first"), 503
    data = request.get_json(silent=True) or {}
    features = data.get("features")
    if (not isinstance(features, list) or len(features) != 4
            or not all(isinstance(v, (int, float)) for v in features)):
        return jsonify(error="send JSON {'features': [sepal_len, sepal_wid, petal_len, petal_wid]}"), 400
    model = bundle["model"]
    idx = int(model.predict([features])[0])
    proba = model.predict_proba([features])[0]
    return jsonify(prediction=bundle["target_names"][idx],
                   probabilities={n: round(float(p), 3) for n, p in zip(bundle["target_names"], proba)},
                   version=APP_VERSION)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.getenv("PORT", "5000")))
