import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import app as flask_app  # noqa: E402
import train  # noqa: E402


@pytest.fixture(scope="session", autouse=True)
def model():
    return train.train()


@pytest.fixture
def client():
    return flask_app.app.test_client()


def test_welcome_message(client):
    r = client.get("/")
    assert r.status_code == 200
    assert b"Welcome M. Umer to this MLOPS Class." in r.data
    assert b"test accuracy 0.9" in r.data


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.get_json()["status"] == "ok"
    assert r.get_json()["model_loaded"] is True


def test_predict_setosa(client):
    r = client.post("/predict", json={"features": [5.1, 3.5, 1.4, 0.2]})
    assert r.status_code == 200
    assert r.get_json()["prediction"] == "setosa"


def test_predict_bad_input(client):
    r = client.post("/predict", json={"features": [1, 2]})
    assert r.status_code == 400


def test_model_accuracy(model):
    assert model["accuracy"] >= 0.9
