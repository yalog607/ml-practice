# API dự đoán sống sót trên tàu Titanic (B11.3)

API FastAPI bọc mô hình đã lưu ở B1.1 (`models/titanic_logreg.joblib`). Mô hình là một `Pipeline` (điền giá trị thiếu bằng trung vị / giá trị phổ biến nhất, one-hot cho cột chữ, logistic regression; không chuẩn hoá) nên API nhận **dữ liệu thô** của hành khách và trả về **xác suất sống sót**.

## Chuẩn bị

1. Đã chạy notebook `notebooks/ch01/B1.1_titanic_logreg.ipynb` để có file `models/titanic_logreg.joblib` (file này không được commit vì `.gitignore` chặn `models/*.joblib`). **Lưu ý:** B1.1 lưu mô hình bằng đường dẫn tương đối `../models/...`, tính theo thư mục chạy của kernel Jupyter; hãy mở JupyterLab từ thư mục `notebooks/` (như đã làm) thì file mới nằm đúng ở `models/` của dự án. Nếu API báo không tìm thấy mô hình, kiểm tra xem file có bị ghi vào `notebooks/models/` không và chép nó sang `models/`.
2. Đã cài thư viện: `pip install -r requirements.txt` (cần `fastapi`, `uvicorn`).

## Chạy API

Từ thư mục gốc dự án, trong venv:

```powershell
.\.venv\Scripts\Activate.ps1
uvicorn api.main:app --reload --port 8000
```

Tài liệu tương tác (Swagger) tự sinh: <http://localhost:8000/docs>.

## Endpoint

| Phương thức | Đường dẫn | Mô tả |
|---|---|---|
| GET | `/health` | Kiểm tra API sống và mô hình đã nạp |
| POST | `/predict` | Dự đoán cho **một** hành khách |
| POST | `/predict/batch` | Dự đoán cho nhiều hành khách (tối đa 1000), kết quả cùng thứ tự |

### Dữ liệu vào (`POST /predict`)

| Trường | Kiểu | Bắt buộc | Ràng buộc |
|---|---|---|---|
| `Pclass` | số nguyên | có | 1, 2 hoặc 3 |
| `Sex` | chuỗi | có | `"male"` hoặc `"female"` |
| `Age` | số | không | 0 đến 120; bỏ trống thì mô hình điền trung vị |
| `SibSp` | số nguyên | không (mặc định 0) | 0 đến 20 |
| `Parch` | số nguyên | không (mặc định 0) | 0 đến 20 |
| `Fare` | số | không | 0 đến 1000; bỏ trống thì điền trung vị |
| `Embarked` | chuỗi | không | `"C"`, `"Q"` hoặc `"S"`; bỏ trống thì điền giá trị phổ biến nhất |

Dữ liệu sai (ví dụ `Pclass = 4`) bị từ chối với **HTTP 422** và thông báo lỗi chỉ rõ trường sai.

### Dữ liệu ra

```json
{ "survival_probability": 0.9533, "prediction": 1, "label": "sống", "threshold": 0.5 }
```

`prediction = 1` khi xác suất ≥ `threshold` (0.5).

## Ví dụ

```powershell
curl.exe http://localhost:8000/health

curl.exe -X POST http://localhost:8000/predict -H "Content-Type: application/json" `
  -d '{\"Pclass\":1,\"Sex\":\"female\",\"Age\":29,\"SibSp\":0,\"Parch\":0,\"Fare\":80,\"Embarked\":\"C\"}'
```

Kết quả đã kiểm chứng khi chạy thật: nữ hạng 1 → `0.9533`; nam hạng 3 (22 tuổi, giá vé 7.25, cảng S) → `0.0891`; bỏ trống `Age`, `Fare`, `Embarked` vẫn dự đoán được.

## Chạy test

```powershell
python -m pytest api -q
```

12 test: `/health`, xác suất nằm trong [0, 1], mô hình cho kết quả hợp lý (nữ hạng 1 cao, nam hạng 3 thấp), trường tuỳ chọn để trống, 5 trường hợp dữ liệu sai bị từ chối, batch giữ thứ tự và trùng với dự đoán đơn lẻ, giới hạn batch, body quá lớn bị từ chối với 413. Nếu chưa có file mô hình, các test bị **bỏ qua (skipped)** thay vì báo lỗi, nên hãy kiểm tra dòng tổng kết có chữ `passed` chứ không chỉ `skipped`.

## Lưu ý

- **CORS:** chỉ cho phép trang chạy ở `http://localhost:3000` (giao diện Next.js ở `web/`) gọi từ trình duyệt. Đổi trong `api/main.py` nếu triển khai ở địa chỉ khác.
- **Bảo mật:** `joblib` có thể thực thi code tuỳ ý khi nạp file; ở đây an toàn vì file mô hình do chính dự án tạo ra. Không nạp file mô hình từ nguồn không tin cậy.
- **Giới hạn kích thước:** body lớn hơn 1 MB bị từ chối sớm (HTTP 413) dựa trên header `Content-Length`, trước khi parse; request dùng `chunked` không có header này thì không bị chặn ở tầng ứng dụng, nên khi triển khai thật cần đặt giới hạn ở reverse proxy.
- **Phạm vi:** đây là API cho mục đích học tập (không xác thực, không giới hạn tần suất). Mô hình chỉ đạt độ chính xác khoảng 80% trên dữ liệu kiểm tra của Titanic.
