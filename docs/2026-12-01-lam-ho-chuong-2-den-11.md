# Plan: Claude làm hộ Chương 2 đến Chương 11 (B2 → B11)

Ngày: 2026-12-01. Trạng thái: **CHỜ OWNER DUYỆT** (chưa tạo notebook nào).

## 1. Mục tiêu
Tạo 10 notebook, mỗi notebook ứng với một đầu mục lớn của Notion (Chương 2 đến Chương 11), chạy sạch từ đầu đến cuối, có ô markdown giải thích từng đoạn code (làm gì, vì sao, kết quả kỳ vọng) và ô "Kết luận". Mỗi tiểu bài (B2.1, B2.2, ...) là một mục `##` trong notebook của chương.

## 2. Phạm vi
**Trong phạm vi:** B2.1–B2.6, B3.1–B3.8, B4.1–B4.4, B5.1–B5.5, B6.1–B6.4, B7.1–B7.6, B8.1–B8.4, B9.1–B9.4, B10.1–B10.3, B11.1–B11.5.
**Ngoài phạm vi:** B1.2–B1.6 (owner tự làm, Claude kèm tay như cũ), B12 (tự kiểm tra, owner tự trả lời), B0.x và B1.1 (đã xong). Tick Notion vẫn do owner (hoặc Claude làm khi owner yêu cầu).

## 3. File sẽ tạo / sửa
| File | Nội dung |
|---|---|
| `notebooks/ch02/B2_regression.ipynb` | OLS tự code, gradient descent, Ridge, LASSO, so sánh MAE, Project 1 |
| `notebooks/ch03/B3_clustering.ipynb` | K-means tự code, K-means++, elbow/Silhouette, outlier, phân cấp, DBSCAN, Project 3, online K-means |
| `notebooks/ch04/B4_knn.ipynb` | kNN tự code, chọn k bằng CV, kNN có trọng số và hồi quy, độ đo trên TF-IDF |
| `notebooks/ch05/B5_trees_forest.ipynb` | Entropy/IG tính tay, cây, cắt tỉa, Random Forest, so sánh bằng CV |
| `notebooks/ch06/B6_svm.ipynb` | Linear SVM, tham số C, kernel, SVM văn bản + GridSearchCV |
| `notebooks/ch07/B7_probabilistic.ipynb` | MLE, MAP, Naive Bayes tự code, GaussianNB, GMM, logistic regression tự code |
| `notebooks/ch08/B8_neural_net.ipynb` | Perceptron, mạng 1 tầng ẩn bằng numpy (XOR), MLPClassifier, Project 5 |
| `notebooks/ch09/B9_association_rules.ipynb` | Support/confidence tính tay, Apriori tự code, mlxtend, Project 2 |
| `notebooks/ch10/B10_model_selection.ipynb` | Bảng regularization, quy trình train/val/test, so 7 mô hình trên Titanic |
| `notebooks/ch11/B11_projects.ipynb` | Project 4 (Random Forest + mất cân bằng), phân loại văn bản, error analysis |
| `api/main.py`, `api/README` (B11.3) | FastAPI bọc `models/titanic_logreg.joblib`, trả xác suất |
| `web/` (B11.4) | Giao diện Next.js tối thiểu gọi API |
| `README.md` (B11.5) | Mô tả từng bài, kết quả chính, bài học |
| `src/` | Hàm dùng chung từ 2 bài trở lên (loader, hàm vẽ), nếu cần |
| `requirements.txt` | Thêm `mlxtend`, `fastapi`, `uvicorn`, `openpyxl` (nếu đọc xlsx) |
| `CLAUDE.md` | Ghi ngoại lệ "Claude làm hộ" (đã làm) |

## 4. Dữ liệu
- Dùng sẵn: Titanic, California Housing, SMS Spam (trong `data/`), `load_digits`, `make_moons`, `make_circles`, `make_blobs`.
- **Project 1–5 (YCH, chưa có):** dùng dữ liệu công khai hoặc **dữ liệu giả lập có seed cố định** (ghi rõ là dữ liệu thay thế); schema/đường dẫn tách thành cấu hình để thay dữ liệu thật mà không sửa logic. Dữ liệu giả lập còn cho phép kiểm chứng đáp án (vd LASSO phải chỉ ra đúng yếu tố có ảnh hưởng).
- **B9.3 (Online Retail):** cần tải UCI Online Retail (file xlsx, khoảng 23 MB, từ archive.ics.uci.edu). **Sẽ hỏi lại owner ngay trước khi tải**, nêu tên file, nguồn, dung lượng.
- **B7.1 và B9.1:** đề dùng ví dụ trong tài liệu môn học (chiều cao ở Ví dụ 5 với µ = 1,683, σ² ≈ 0,0015; 5 giỏ hàng Milk/Bread). Claude **không có tài liệu đó**. Cần owner cung cấp số liệu, nếu không sẽ dùng dữ liệu tự dựng khớp các con số đã biết và ghi rõ.

## 5. Cách làm và giải thích
- Notebook được sinh bằng một script ở thư mục tạm (không nằm trong repo), rồi **chạy bằng `jupyter nbconvert --execute`** để lưu output thật vào notebook.
- Trước mỗi ô code có ô markdown: **làm gì / vì sao / kết quả kỳ vọng**. Cuối mỗi tiểu bài và cuối notebook có ô tóm tắt/kết luận.
- Bài "tự code": numpy trước, rồi đối chiếu sklearn bằng `np.allclose` hoặc in độ chênh.
- Seed 42; chia train/test trước khi học từ dữ liệu; `Pipeline` khi có tiền xử lý.

## 6. Edge case / rủi ro
- Thời gian chạy (GridSearchCV, MLP, GMM): giữ dữ liệu vừa phải, chỉ CPU.
- Phiên bản thư viện mới (numpy 2.5, pandas 3, scikit-learn 1.9): kiểm chứng từng hàm khi chạy.
- B11.4 cần Node.js; nếu chưa có, sẽ báo trước khi cài.
- Việc cài gói: owner đã cho phép tự cài, vẫn báo lại từng gói đã thêm.

## 7. Cách verify
- Mỗi notebook: `nbconvert --execute` không lỗi, không ô nào báo lỗi, các con số đã biết trong đề được kiểm chứng (vd bootstrap ≈ 63,2% không thuộc phạm vi này; µ = 1,683 ở B7.1).
- B11.3: gọi API thật bằng `curl`, dán response. B11.4: mở trình duyệt, chụp màn hình.
- Sau mỗi 2–3 chương: giao một agent reviewer độc lập kiểm tra.
- Báo cáo từng chương cho owner: file đã tạo, output chính, điểm cần để ý.

## 8. Thứ tự làm đề xuất
Chương 2 → 3 → 4 → 5 → 6 → 7 → 8 → 9 → 10 → 11 (theo thứ tự Notion), dừng báo cáo sau mỗi chương để owner xem.

## 9. Câu hỏi mở (cần owner chốt)
1. Ai commit? Mặc định: Claude **không commit**, chỉ gợi ý message (một dòng, tiếng Anh) để owner tự chạy.
2. Có cung cấp số liệu Ví dụ 5 (B7.1) và ví dụ giỏ hàng (B9.1) từ tài liệu không?
3. Xác nhận bỏ B1.2–B1.6 khỏi phạm vi làm hộ.
