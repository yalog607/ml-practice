# Thực hành Machine Learning (IT3190)

Repo thực hành môn Machine Learning theo danh sách bài tập trên Notion (64 bài, mã B0.1 đến B12). Mỗi chương là một notebook có ô markdown giải thích trước mỗi ô code (làm gì, vì sao, kết quả kỳ vọng) và ô **Kết luận** cuối notebook; các bài "tự code" viết bằng numpy rồi đối chiếu với scikit-learn.

> **Ghi chú về nguồn gốc:** B0 và B1.1 do chủ repo tự làm theo hướng dẫn; các notebook Chương 2 đến Chương 11, API và giao diện (B11.3, B11.4) được viết với sự hỗ trợ của Claude (Anthropic): mỗi notebook chạy sạch từ đầu đến cuối, rồi một lượt review độc lập đã tìm ra và sửa một số lỗi (rò rỉ do tin SMS trùng lặp, một mô phỏng chọn tham số, vài câu giải thích không khớp output). Các phần giải thích vẫn nên được đọc như nhận định cần tự kiểm chứng. B1.2 đến B1.6 và B12 chưa làm.

## Cấu trúc

```
README.md
requirements.txt
data/             # dữ liệu thô (KHÔNG commit): train.csv (Titanic), spam.csv (SMS Spam), cal_housing_py3.pkz
models/           # mô hình đã lưu (KHÔNG commit): titanic_logreg.joblib
notebooks/
  ch00/ ch01/     # chuẩn bị, Titanic từ đầu đến cuối
  ch02/ ... ch11/ # mỗi chương một notebook
src/
  synthetic_data.py   # bộ sinh dữ liệu giả lập dùng chung (Project 1, 2, 4, 5)
  train_model.py      # B0.4: quy trình train → đánh giá → lưu trên California Housing
api/              # B11.3: API FastAPI bọc mô hình Titanic
web/              # B11.4: giao diện Next.js gọi API
docs/             # plan (docs/2026-12-01-lam-ho-chuong-2-den-11.md)
```

## Cài đặt và chạy

```powershell
python -m venv .venv                  # dùng Python chính thức 3.12 (không dùng Python của MSYS2)
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
jupyter lab                           # mở các notebook trong notebooks/
```

**Dữ liệu cần tự đặt vào `data/`:** `train.csv` (Titanic, Kaggle) và `spam.csv` (SMS Spam Collection, Kaggle). California Housing tự tải qua scikit-learn. Các **Project dùng dữ liệu giả lập** có seed cố định (`src/synthetic_data.py`) vì chưa có dữ liệu YCH; mỗi project có `CONFIG["data_path"]` để thay bằng dữ liệu thật mà không sửa logic. Riêng B9.3 sẽ tự dùng UCI Online Retail nếu bạn đặt file `Online Retail.xlsx` vào `data/`.

**API và giao diện (B11.3, B11.4):** xem [api/README.md](api/README.md) và [web/README.md](web/README.md). Tóm tắt:

```powershell
uvicorn api.main:app --port 8000      # terminal 1, từ thư mục gốc
cd web; npm install; npm run dev      # terminal 2, mở http://localhost:3000
```

## Các bài và kết quả chính

| Chương | Notebook | Nội dung | Kết quả chính |
|---|---|---|---|
| 0 | `ch00/B0.1_setup`, `B0.3_datasets`, `src/train_model.py` | Môi trường, repo, 3 bộ dữ liệu, quy trình ML 5 bước | `train_model.py --demo` trên California Housing: MAE baseline 0.9061, mô hình 0.5332 |
| 1 | `ch01/B1.1_titanic_logreg` | Titanic bằng logistic regression | Baseline accuracy 0.6145, F1 0; mô hình accuracy 0.8045, F1 0.7244 |
| 2 | `ch02/B2_regression` | OLS, gradient descent, Ridge, LASSO, Project 1 | OLS tự code khớp sklearn (chênh 4e-10); LASSO xếp đúng 3 yếu tố ảnh hưởng nhất ở Project 1 (cột nhiễu có trọng số rất nhỏ nhưng không bằng 0); Random Forest MAE 0.33 so với 0.53 của mô hình tuyến tính |
| 3 | `ch03/B3_clustering` | K-means, K-means++, DBSCAN, phân cấp, Project 3 | K-means++ ổn định hơn nhiều (SSE độ lệch chuẩn 196 so với 1180); DBSCAN ARI 1.0 so với 0.25 của K-means trên dữ liệu hình trăng |
| 4 | `ch04/B4_knn` | kNN tự code, chọn k, có trọng số, độ đo trên TF-IDF | kNN trùng sklearn 100%; Titanic `k = 17` test 0.81; vectơ rỗng làm Euclid kém cosine (F1 spam 0.51 so với 0.90, sau khi bỏ tin SMS trùng) |
| 5 | `ch05/B5_trees_forest` | Entropy/IG tính tay, cây, cắt tỉa, Random Forest | IG(Outlook) ≈ 0.322; cây không giới hạn quá khớp (train 0.98); rừng thắng cây đầy đủ 3 điểm phần trăm trong CV |
| 6 | `ch06/B6_svm` | Linear SVM, tham số C, kernel, SVM văn bản | Chỉ 3 support vector quyết định ranh giới; RBF 1.0 so với 0.53 của linear trên hai vòng tròn; SMS Spam F1 0.923 (sau khi bỏ tin trùng) |
| 7 | `ch07/B7_probabilistic` | MLE, MAP, Naive Bayes tự code, GMM, logistic tự code | µ = 1.683, σ² = 0.0015; NB và logistic tự code trùng sklearn 100%; GMM ARI 0.95 so với 0.48 của K-means |
| 8 | `ch08/B8_neural_net` | Perceptron, mạng 2-4-1 tự code (XOR), MLP, Project 5 | Perceptron không học được XOR; mạng 1 tầng ẩn học được (gradient khớp 6e-11); mạng nơron không vượt OLS trên dữ liệu tuyến tính |
| 9 | `ch09/B9_association_rules` | Support/confidence/lift, Apriori tự code, Project 2 | Apriori tự code trùng `mlxtend` (153 tập, 100 luật); xếp hàng theo nhóm giảm 7.1% số khu vực phải đi trên đơn hold-out (9.3% in-sample) |
| 10 | `ch10/B10_model_selection` | Bảng regularization, train/val/test, so 7 mô hình | Chọn tham số bằng test làm điểm báo cáo lạc quan khoảng +2 điểm phần trăm; 4 mô hình đầu (SVM, MLP, kNN, cây) cách nhau chưa đến 1 điểm phần trăm trong CV |
| 11 | `ch11/B11_projects`, `api/`, `web/` | Dữ liệu mất cân bằng, phân loại văn bản, API, giao diện | Chỉnh ngưỡng giảm chi phí cảnh báo 24% so với không cảnh báo gì và 14% so với ngưỡng 0.5 (tỉ lệ chi phí 5:1 là giả định); n-gram ký tự nâng macro-F1 CV của SMS Spam từ 0.965 lên 0.977 (spam bị bỏ sót trên test 17 → 11); API và giao diện kiểm chứng bằng curl và trình duyệt |

## Bài học rút ra (tổng hợp)

1. **Chia dữ liệu trước, chỉ học từ train.** Mọi bước `fit` (chuẩn hoá, điền giá trị thiếu, TF-IDF, chọn tham số) chỉ được thấy dữ liệu train; dùng `Pipeline` để làm điều đó tự động trong cross-validation. Chọn siêu tham số bằng validation hoặc CV, **chạm test đúng một lần**: chọn bằng test làm điểm báo cáo lạc quan (Chương 10).
2. **Luôn có baseline và thước đo đúng.** Với dữ liệu mất cân bằng, accuracy đánh lừa (đoán toàn "bình thường" được 87% đến 92%); dùng recall, precision, F1, macro-F1, average precision. Chỉnh ngưỡng quyết định thường hiệu quả hơn các kỹ thuật cân bằng dữ liệu (Chương 11).
3. **Tập test nhỏ cho điểm nhiễu.** Titanic chỉ có 179 mẫu test (sai số chuẩn ±3%): thứ hạng giữa các mô hình gần nhau có thể đảo ngược giữa hai lần chia. So sánh bằng cross-validation lặp và nhìn độ dao động (Chương 5, 8, 10).
4. **Mô hình phức tạp không phải lúc nào cũng thắng.** Trên dữ liệu bảng nhỏ có quan hệ gần tuyến tính, OLS và LASSO ngang hoặc hơn mạng nơron và Random Forest, lại dễ giải thích (Chương 2, 8, 10).
5. **Kiểm chứng mọi bài "tự code"**: so với thư viện bằng `allclose` và kiểm tra gradient bằng sai phân hữu hạn; lỗi công thức thường không báo lỗi mà chỉ cho kết quả sai.
6. **Đọc từng trường hợp lỗi** cho ra giả thuyết cụ thể và cải tiến kiểm chứng được (vectơ rỗng ở B4.4, n-gram ký tự ở B11.2). Các chỉ số tiện lợi có thể đánh lừa: độ quan trọng kiểu giảm tạp chất xếp cột nhiễu hạng 3; confidence cao chưa chắc là cặp kết hợp mạnh (cần lift).
7. **Dữ liệu giả lập kiểm chứng được phương pháp nhưng không thay thế dữ liệu thật**: các kết luận của Project 1 đến 5 cần chạy lại với dữ liệu YCH thật.
8. **Dữ liệu trùng lặp gây rò rỉ:** SMS Spam có 403 tin trùng văn bản; với chia ngẫu nhiên, 11.6% tin test có bản y hệt trong train (20% số tin spam test), làm điểm cao giả. Bỏ tin trùng trước khi chia (Chương 4, 6, 7, 11). Tin *gần trùng* vẫn còn.

## Hạn chế

- Các Project (B2.6, B3.7, B8.4, B9.4, B11.1) dùng dữ liệu **giả lập**; B7.1 và B9.1 dùng số liệu tự dựng khớp các con số của đề vì tài liệu gốc không có sẵn.
- B9.3 chạy trên giỏ hàng giả lập vì chưa có UCI Online Retail trong `data/`.
- Các so sánh trên Titanic (179 mẫu test) có sai số chuẩn khoảng ±3 điểm phần trăm; các chương SMS có thể còn hơi lạc quan vì tin gần trùng chưa được loại.
- API và giao diện là bản học tập: không xác thực, không giới hạn tần suất, chỉ cho phép gọi từ `localhost:3000`.
- B1.2 đến B1.6 và B12 chưa làm.
