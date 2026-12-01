import "./globals.css";

export const metadata = {
  title: "Titanic: dự đoán sống sót",
  description: "Giao diện gọi API FastAPI (logistic regression) để dự đoán xác suất sống sót của một hành khách Titanic.",
};

export default function RootLayout({ children }) {
  return (
    <html lang="vi">
      <body>{children}</body>
    </html>
  );
}
