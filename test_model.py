"""Automatic checks. GitHub runs these on every push.

Run:  python train.py
      pytest -q
If any check fails, no new image is published.
"""
import importlib

import joblib
import pandas as pd
from fastapi.testclient import TestClient

# A real penguin from the data file (row 1, an Adelie)
ADELIE = {
    "culmen_length_mm": 39.1,
    "culmen_depth_mm": 18.7,
    "flipper_length_mm": 181,
    "body_mass_g": 3750,
}


def make_client(monkeypatch):
    # Give the app a test token, load it, and wrap it in a pretend browser
    monkeypatch.setenv("API_TOKEN", "test-token")
    import app
    importlib.reload(app)
    return TestClient(app.app)


def test_model_file_loads():
    # The saved file must open
    model = joblib.load("model.joblib")
    assert model is not None


def test_model_is_accurate_enough():
    # The model must still be good on the whole data set
    model = joblib.load("model.joblib")
    penguins = pd.read_csv("penguins_size.csv")
    X = penguins[["culmen_length_mm", "culmen_depth_mm", "flipper_length_mm", "body_mass_g"]]
    y = penguins["species"]
    accuracy = model.score(X, y)
    assert accuracy >= 0.90


def test_health_says_ok(monkeypatch):
    client = make_client(monkeypatch)
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_api_predicts_adelie(monkeypatch):
    client = make_client(monkeypatch)
    response = client.post("/predict", json=ADELIE, headers={"x-token": "test-token"})
    assert response.status_code == 200
    assert response.json()["species"] == "Adelie"


def test_api_refuses_wrong_token(monkeypatch):
    client = make_client(monkeypatch)
    response = client.post("/predict", json=ADELIE, headers={"x-token": "guess"})
    assert response.status_code == 401


def test_api_refuses_nonsense_input(monkeypatch):
    client = make_client(monkeypatch)
    bad_penguin = dict(ADELIE)
    bad_penguin["body_mass_g"] = -5
    response = client.post("/predict", json=bad_penguin, headers={"x-token": "test-token"})
    assert response.status_code == 422
