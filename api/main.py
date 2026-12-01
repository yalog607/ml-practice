"""API dự đoán xác suất sống sót trên tàu Titanic (B11.3).

Bọc mô hình đã lưu ở B1.1 (`models/titanic_logreg.joblib`): đó là một `Pipeline` gồm bộ tiền xử lý
(điền giá trị thiếu bằng trung vị / giá trị phổ biến nhất, one-hot cho cột chữ; không chuẩn hoá) và
logistic regression, nên API nhận **dữ liệu thô** của một
hành khách và trả về xác suất sống sót; không cần làm sạch dữ liệu ở phía gọi.

Chạy (từ thư mục gốc dự án, trong venv):
    uvicorn api.main:app --reload --port 8000
Tài liệu tương tác (Swagger): http://localhost:8000/docs
"""
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Literal, Optional

import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parents[1]
MODEL_PATH = ROOT / "models" / "titanic_logreg.joblib"
THRESHOLD = 0.5                       # xác suất >= ngưỡng thì dự đoán "sống"
NUMERIC_COLUMNS = ["Pclass", "Age", "SibSp", "Parch", "Fare"]
MAX_BATCH = 1000
MAX_BODY_BYTES = 1_000_000            # ~1 MB: đủ cho 1000 hành khách (mỗi người ~120 byte JSON)

state: dict = {}


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Nạp mô hình một lần khi khởi động (không nạp lại ở mỗi request)."""
    if not MODEL_PATH.exists():
        raise RuntimeError(
            f"Không tìm thấy mô hình: {MODEL_PATH}. Chạy notebooks/ch01/B1.1_titanic_logreg.ipynb để tạo file này."
        )
    # Bảo mật: joblib/pickle có thể thực thi code tuỳ ý khi nạp. Ở đây an toàn vì file mô hình do chính
    # dự án này tạo ra (B1.1) và nằm trong thư mục models/ cục bộ. KHÔNG bao giờ nạp file .joblib/.pkl
    # tải từ nguồn không tin cậy, và không cho phép người dùng chỉ định đường dẫn mô hình qua API.
    model = joblib.load(MODEL_PATH)
    if not hasattr(model, "predict_proba"):
        raise RuntimeError("File mô hình không có predict_proba; cần một Pipeline phân loại.")
    state["model"] = model
    yield
    state.clear()


app = FastAPI(
    title="Titanic survival API",
    description="Nhận thông tin một hành khách và trả về xác suất sống sót (logistic regression từ B1.1).",
    version="1.0.0",
    lifespan=lifespan,
)

@app.middleware("http")
async def limit_body_size(request: Request, call_next):
    """Từ chối sớm (HTTP 413) body quá lớn dựa trên header Content-Length, TRƯỚC khi FastAPI đọc và parse body.

    Giới hạn: request dùng `Transfer-Encoding: chunked` không có Content-Length thì không bị chặn ở đây.
    Khi triển khai thật nên đặt giới hạn này ở reverse proxy (nginx, v.v.).
    """
    length = request.headers.get("content-length")
    if length and length.isdigit() and int(length) > MAX_BODY_BYTES:
        return JSONResponse(status_code=413, content={"detail": f"Body quá lớn (tối đa {MAX_BODY_BYTES} byte)."})
    return await call_next(request)


# Cho phép giao diện Next.js chạy ở localhost:3000 gọi API này từ trình duyệt (B11.4).
# (Thêm SAU middleware giới hạn body để CORS bao ngoài, nên cả phản hồi 413 vẫn có header CORS.)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


class Passenger(BaseModel):
    """Dữ liệu thô của một hành khách. Tên trường khớp tên cột của bộ dữ liệu Titanic."""

    Pclass: Literal[1, 2, 3] = Field(..., description="Hạng vé: 1, 2 hoặc 3")
    Sex: Literal["male", "female"] = Field(..., description="Giới tính")
    Age: Optional[float] = Field(None, ge=0, le=120, description="Tuổi (có thể bỏ trống: mô hình sẽ điền trung vị)")
    SibSp: int = Field(0, ge=0, le=20, description="Số anh chị em / vợ chồng đi cùng")
    Parch: int = Field(0, ge=0, le=20, description="Số cha mẹ / con cái đi cùng")
    Fare: Optional[float] = Field(None, ge=0, le=1000, description="Giá vé (có thể bỏ trống)")
    Embarked: Optional[Literal["C", "Q", "S"]] = Field(None, description="Cảng lên tàu (có thể bỏ trống)")

    model_config = {
        "json_schema_extra": {
            "examples": [{"Pclass": 1, "Sex": "female", "Age": 29, "SibSp": 0, "Parch": 0, "Fare": 80, "Embarked": "C"}]
        }
    }


class Prediction(BaseModel):
    survival_probability: float = Field(..., description="Xác suất sống sót, từ 0 đến 1")
    prediction: Literal[0, 1] = Field(..., description="1 = sống, 0 = chết (theo ngưỡng)")
    label: Literal["sống", "chết"]
    threshold: float


def to_frame(passengers: list[Passenger]) -> pd.DataFrame:
    df = pd.DataFrame([p.model_dump() for p in passengers])
    df[NUMERIC_COLUMNS] = df[NUMERIC_COLUMNS].apply(pd.to_numeric)      # None -> NaN để bộ điền giá trị thiếu xử lý
    return df


def predict(passengers: list[Passenger]) -> list[Prediction]:
    model = state.get("model")
    if model is None:
        raise HTTPException(status_code=503, detail="Mô hình chưa được nạp.")
    probs = model.predict_proba(to_frame(passengers))[:, 1]
    return [
        Prediction(
            survival_probability=round(float(p), 4),
            prediction=int(p >= THRESHOLD),
            label="sống" if p >= THRESHOLD else "chết",
            threshold=THRESHOLD,
        )
        for p in probs
    ]


@app.get("/health")
def health() -> dict:
    """Kiểm tra API còn sống và mô hình đã nạp."""
    return {"status": "ok", "model": MODEL_PATH.name, "model_loaded": "model" in state}


@app.post("/predict", response_model=Prediction)
def predict_one(passenger: Passenger) -> Prediction:
    """Dự đoán cho một hành khách."""
    return predict([passenger])[0]


@app.post("/predict/batch", response_model=list[Prediction])
def predict_batch(passengers: list[Passenger]) -> list[Prediction]:
    """Dự đoán cho nhiều hành khách (tối đa 1000), kết quả theo cùng thứ tự."""
    if not passengers:
        raise HTTPException(status_code=422, detail="Danh sách trống.")
    if len(passengers) > MAX_BATCH:
        raise HTTPException(status_code=413, detail=f"Tối đa {MAX_BATCH} hành khách mỗi lần.")
    return predict(passengers)
