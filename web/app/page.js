"use client";

import { useState } from "react";

// Địa chỉ API FastAPI (B11.3). Đổi bằng biến môi trường NEXT_PUBLIC_API_URL (xem web/.env.example).
const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

const INITIAL = { Pclass: "3", Sex: "male", Age: "", SibSp: "0", Parch: "0", Fare: "", Embarked: "" };

const EXAMPLES = [
  { name: "Nữ, hạng 1", values: { Pclass: "1", Sex: "female", Age: "29", SibSp: "0", Parch: "0", Fare: "80", Embarked: "C" } },
  { name: "Nam, hạng 3", values: { Pclass: "3", Sex: "male", Age: "22", SibSp: "1", Parch: "0", Fare: "7.25", Embarked: "S" } },
];

function describeError(status, body) {
  if (status === 422 && Array.isArray(body?.detail)) {
    return body.detail.map((d) => `${(d.loc || []).slice(1).join(".") || "dữ liệu"}: ${d.msg}`).join("; ");
  }
  return body?.detail ? String(body.detail) : `API trả về lỗi ${status}.`;
}

export default function Home() {
  const [form, setForm] = useState(INITIAL);
  const [status, setStatus] = useState("idle"); // idle | loading | done | error
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");

  const update = (key) => (e) => setForm((f) => ({ ...f, [key]: e.target.value }));

  async function onSubmit(e) {
    e.preventDefault();
    setStatus("loading");
    setError("");
    const payload = {
      Pclass: Number(form.Pclass),
      Sex: form.Sex,
      Age: form.Age === "" ? null : Number(form.Age),
      SibSp: Number(form.SibSp || 0),
      Parch: Number(form.Parch || 0),
      Fare: form.Fare === "" ? null : Number(form.Fare),
      Embarked: form.Embarked === "" ? null : form.Embarked,
    };
    try {
      const res = await fetch(`${API_URL}/predict`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const body = await res.json().catch(() => null);
      if (!res.ok) throw new Error(describeError(res.status, body));
      if (!body || typeof body.survival_probability !== "number") {
        throw new Error("API trả về dữ liệu không đúng định dạng.");
      }
      setResult(body);
      setStatus("done");
    } catch (err) {
      const offline = err instanceof TypeError; // fetch ném TypeError khi mạng lỗi; trình duyệt cũng báo CORS bằng TypeError
      setError(
        offline
          ? `Không kết nối được tới API (${API_URL}), hoặc trình duyệt chặn vì CORS (API chỉ cho phép trang chạy ở localhost:3000). Hãy chạy: uvicorn api.main:app --port 8000`
          : err.message
      );
      setStatus("error");
    }
  }

  const pct = result ? Math.round(result.survival_probability * 1000) / 10 : 0;

  return (
    <main className="page">
      <header className="header">
        <p className="eyebrow">Machine Learning IT3190 · B11.4</p>
        <h1>Bạn có sống sót trên tàu Titanic?</h1>
        <p className="lead">
          Nhập thông tin một hành khách. Giao diện gọi API FastAPI (logistic regression đã huấn luyện ở B1.1) và hiển thị
          xác suất sống sót.
        </p>
      </header>

      <div className="grid">
        <form className="card" onSubmit={onSubmit} aria-label="Thông tin hành khách">
          <div className="examples">
            <span>Điền nhanh:</span>
            {EXAMPLES.map((ex) => (
              <button type="button" key={ex.name} className="chip" onClick={() => setForm(ex.values)}>
                {ex.name}
              </button>
            ))}
          </div>

          <div className="row">
            <label>
              Hạng vé
              <select value={form.Pclass} onChange={update("Pclass")} required>
                <option value="1">Hạng 1</option>
                <option value="2">Hạng 2</option>
                <option value="3">Hạng 3</option>
              </select>
            </label>
            <label>
              Giới tính
              <select value={form.Sex} onChange={update("Sex")} required>
                <option value="male">Nam</option>
                <option value="female">Nữ</option>
              </select>
            </label>
          </div>

          <div className="row">
            <label>
              Tuổi <small>(có thể bỏ trống)</small>
              <input type="number" min="0" max="120" step="any" inputMode="decimal" value={form.Age} onChange={update("Age")} placeholder="vd. 29" />
            </label>
            <label>
              Giá vé <small>(có thể bỏ trống)</small>
              <input type="number" min="0" max="1000" step="any" inputMode="decimal" value={form.Fare} onChange={update("Fare")} placeholder="vd. 32.2" />
            </label>
          </div>

          <div className="row">
            <label>
              Anh chị em / vợ chồng đi cùng
              <input type="number" min="0" max="20" step="1" value={form.SibSp} onChange={update("SibSp")} />
            </label>
            <label>
              Cha mẹ / con cái đi cùng
              <input type="number" min="0" max="20" step="1" value={form.Parch} onChange={update("Parch")} />
            </label>
          </div>

          <label>
            Cảng lên tàu <small>(có thể bỏ trống)</small>
            <select value={form.Embarked} onChange={update("Embarked")}>
              <option value="">Không rõ</option>
              <option value="C">Cherbourg (C)</option>
              <option value="Q">Queenstown (Q)</option>
              <option value="S">Southampton (S)</option>
            </select>
          </label>

          <button type="submit" className="primary" disabled={status === "loading"}>
            {status === "loading" ? "Đang dự đoán…" : "Dự đoán"}
          </button>
        </form>

        <section className="card result" aria-live="polite" aria-label="Kết quả dự đoán">
          {status === "idle" && <p className="muted">Kết quả sẽ hiện ở đây sau khi bạn bấm “Dự đoán”.</p>}
          {status === "loading" && <p className="muted">Đang gọi API…</p>}
          {status === "error" && (
            <div className="error" role="alert">
              <strong>Không dự đoán được.</strong>
              <p>{error}</p>
            </div>
          )}
          {status === "done" && result && (
            <>
              <p className="muted">Xác suất sống sót</p>
              <p className={`big ${result.prediction === 1 ? "alive" : "dead"}`} data-testid="probability">{pct}%</p>
              <div className="bar" role="img" aria-label={`Xác suất sống sót ${pct}%`}>
                <div className={`fill ${result.prediction === 1 ? "alive" : "dead"}`} style={{ width: `${pct}%` }} />
                <div className="mark" title="Ngưỡng quyết định 50%" />
              </div>
              <p className="verdict" data-testid="label">
                Mô hình dự đoán: <strong>{result.label}</strong>
              </p>
              <p className="muted small">
                Ngưỡng quyết định {Math.round(result.threshold * 100)}%. Đây là kết quả của một mô hình học máy đơn giản
                trên dữ liệu lịch sử (độ chính xác khoảng 80% trên dữ liệu kiểm tra), không phải sự thật về một cá nhân.
              </p>
            </>
          )}
        </section>
      </div>
    </main>
  );
}
