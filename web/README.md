# Giao diện Next.js gọi API Titanic (B11.4)

Một trang web nhỏ (Next.js, App Router) có form nhập thông tin hành khách, gọi `POST /predict` của API FastAPI ở `api/` và hiển thị xác suất sống sót.

## Chạy

Cần chạy **hai** tiến trình (hai cửa sổ terminal):

1. API (từ thư mục gốc dự án, trong venv Python):

   ```powershell
   uvicorn api.main:app --port 8000
   ```

2. Giao diện (từ thư mục `web/`):

   ```powershell
   cd web
   npm install      # lần đầu
   npm run dev
   ```

Mở <http://localhost:3000>. Có hai nút "Điền nhanh" (nữ hạng 1, nam hạng 3) để thử ngay.

## Cấu hình

Địa chỉ API đọc từ biến môi trường `NEXT_PUBLIC_API_URL` (mặc định `http://localhost:8000`). Sao chép `.env.example` thành `.env.local` để đổi. API chỉ cho phép trang chạy ở `localhost:3000` (CORS).

## Hành vi đã kiểm chứng

- Nữ hạng 1 (29 tuổi, giá vé 80, cảng C) → hiển thị **95.3%**, "sống" (khớp API: 0.9533).
- Nam hạng 3 (22 tuổi, giá vé 7.25, cảng S) → **8.9%**, "chết" (khớp API: 0.0891).
- API tắt → trang hiện "Không kết nối được tới API" kèm lệnh khởi động, không bị treo.
- Dữ liệu sai (API trả 422) → hiện thông báo lỗi tương ứng.
- `npm run build` thành công.

## Cấu trúc

```
web/
  app/layout.js     # khung trang (lang="vi", tiêu đề)
  app/page.js       # form, gọi API, hiển thị kết quả (client component)
  app/globals.css   # giao diện, hỗ trợ sáng/tối theo hệ thống
  .env.example      # mẫu cấu hình địa chỉ API
```

`node_modules/` và `.next/` không được commit (xem `.gitignore`); `npm install` dựng lại được từ `package-lock.json`.
