from pathlib import Path
import joblib
import argparse

from sklearn.datasets import fetch_california_housing
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error

# Thư mục gốc dự án: file này nằm ở src/, nên lên một cấp là gốc
ROOT = Path(__file__).resolve().parents[1]
MODEL_PATH = ROOT / "models" / "model.joblib"

def load_data():
    """Đọc California Housing, trả về (X, y)."""
    data = fetch_california_housing(as_frame=True, data_home=ROOT / "data")
    return data.data, data.target

def split_data(X, y):
    """ Chia 8/2 """
    return train_test_split(X, y, test_size=0.2, random_state=42)

def train_model(X_train, y_train):
    """Huấn luyện hồi quy tuyến tính trên tập train."""
    model = LinearRegression()
    model.fit(X_train, y_train)
    return model

def evaluate(model, X_train, y_train, X_test, y_test):
    """In MAE của mô hình và của baseline (luôn đoán trung bình tập train)."""
    pred = model.predict(X_test)
    mae_model = mean_absolute_error(y_test, pred)

    baseline_pred = [y_train.mean()] * len(y_test)
    mae_baseline = mean_absolute_error(y_test, baseline_pred)

    print("MAE baseline:", round(mae_baseline, 4))
    print("MAE model   :", round(mae_model, 4))
    return mae_model

def save_model(model, path=MODEL_PATH):
    """Lưu mô hình ra file để dùng lại mà không cần huấn luyện lại."""
    path.parent.mkdir(exist_ok=True)
    joblib.dump(model, path)
    print("Da luu:", path)

def run_demo():
    """Chạy toàn bộ quy trình trên California Housing."""
    X, y = load_data()
    X_train, X_test, y_train, y_test = split_data(X, y)
    print("train:", X_train.shape, y_train.shape)
    print("test :", X_test.shape, y_test.shape)

    model = train_model(X_train, y_train)
    evaluate(model, X_train, y_train, X_test, y_test)
    save_model(model)


def main():
    parser = argparse.ArgumentParser(description="Huan luyen mo hinh du doan gia nha")
    parser.add_argument(
        "--demo",
        action="store_true",
        help="chay toan bo quy trinh tren California Housing",
    )
    args = parser.parse_args()

    if args.demo:
        run_demo()
    else:
        parser.print_help()


if __name__ == "__main__":
    main()