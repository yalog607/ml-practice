"""Test cho API (chạy: python -m pytest api -q, từ thư mục gốc dự án)."""
import pytest
from fastapi.testclient import TestClient

from api.main import MODEL_PATH, app

pytestmark = pytest.mark.skipif(not MODEL_PATH.exists(), reason="chưa có models/titanic_logreg.joblib (chạy B1.1)")


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:          # `with` để chạy lifespan (nạp mô hình)
        yield c


FEMALE_FIRST = {"Pclass": 1, "Sex": "female", "Age": 29, "SibSp": 0, "Parch": 0, "Fare": 80, "Embarked": "C"}
MALE_THIRD = {"Pclass": 3, "Sex": "male", "Age": 22, "SibSp": 1, "Parch": 0, "Fare": 7.25, "Embarked": "S"}


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["model_loaded"] is True


def test_predict_returns_probability_in_range(client):
    r = client.post("/predict", json=FEMALE_FIRST)
    assert r.status_code == 200
    body = r.json()
    assert 0.0 <= body["survival_probability"] <= 1.0
    assert body["prediction"] in (0, 1)
    assert body["label"] in ("sống", "chết")


def test_model_makes_sense(client):
    female = client.post("/predict", json=FEMALE_FIRST).json()
    male = client.post("/predict", json=MALE_THIRD).json()
    assert female["survival_probability"] > 0.8 and female["prediction"] == 1
    assert male["survival_probability"] < 0.3 and male["prediction"] == 0
    assert female["survival_probability"] > male["survival_probability"]


def test_missing_optional_fields_are_imputed(client):
    r = client.post("/predict", json={"Pclass": 3, "Sex": "male"})            # bỏ Age, Fare, Embarked
    assert r.status_code == 200
    assert 0.0 <= r.json()["survival_probability"] <= 1.0


@pytest.mark.parametrize("bad", [
    {"Pclass": 4, "Sex": "male"},                    # hạng vé không hợp lệ
    {"Pclass": 1, "Sex": "unknown"},                 # giới tính không hợp lệ
    {"Pclass": 1, "Sex": "male", "Age": -5},         # tuổi âm
    {"Pclass": 1, "Sex": "male", "Embarked": "X"},   # cảng không hợp lệ
    {"Sex": "male"},                                 # thiếu trường bắt buộc
])
def test_invalid_input_is_rejected(client, bad):
    assert client.post("/predict", json=bad).status_code == 422


def test_batch_keeps_order_and_matches_single(client):
    r = client.post("/predict/batch", json=[FEMALE_FIRST, MALE_THIRD])
    assert r.status_code == 200
    batch = r.json()
    assert len(batch) == 2
    assert batch[0] == client.post("/predict", json=FEMALE_FIRST).json()
    assert batch[1] == client.post("/predict", json=MALE_THIRD).json()


def test_oversized_body_is_rejected_before_parsing(client):
    big = [MALE_THIRD] * 20000                                   # ~2.5 MB JSON, vượt giới hạn 1 MB
    r = client.post("/predict/batch", json=big)
    assert r.status_code == 413


def test_batch_limits(client):
    assert client.post("/predict/batch", json=[]).status_code == 422
    assert client.post("/predict/batch", json=[MALE_THIRD] * 1001).status_code == 413
