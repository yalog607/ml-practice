"""Dữ liệu giả lập (có seed cố định) thay thế dữ liệu YCH cho các Project.

Dùng chung giữa các notebook. Khi có dữ liệu thật, thay bằng file CSV đã ẩn danh ở phần
cấu hình (`CONFIG["data_path"]`) của từng notebook; các hàm ở đây chỉ để sinh dữ liệu mẫu.
"""
import numpy as np
import pandas as pd

# Tác động thật của từng thuộc tính lên thời gian pick (giây): dùng để kiểm chứng LASSO.
PICK_TRUE_WEIGHTS = {
    "n_lines": 25.0, "n_items": 8.0, "n_zones": 15.0, "avg_distance": 0.5,
    "has_heavy": 40.0, "experience": -0.8, "hour": 0.0, "noise_feature": 0.0,
}


def make_synthetic_picking(n=3000, seed=42):
    """Project 1 / Project 5: thời gian pick một đơn hàng (giây) và các thuộc tính của đơn."""
    rng = np.random.default_rng(seed)
    n_lines = rng.poisson(6, n) + 1
    n_items = n_lines + rng.poisson(1.5 * n_lines)
    n_zones = np.minimum(n_lines, rng.integers(1, 6, n))
    avg_distance = rng.gamma(4.0, 15.0, n)
    has_heavy = rng.binomial(1, 0.2, n)
    experience = rng.integers(1, 61, n)
    hour = rng.integers(6, 22, n)
    noise_feature = rng.normal(size=n)
    df = pd.DataFrame({
        "n_lines": n_lines, "n_items": n_items, "n_zones": n_zones,
        "avg_distance": avg_distance, "has_heavy": has_heavy,
        "experience": experience, "hour": hour, "noise_feature": noise_feature,
    })
    df["pick_seconds"] = 60 + sum(PICK_TRUE_WEIGHTS[c] * df[c] for c in PICK_TRUE_WEIGHTS) + rng.normal(0, 40, n)
    return df


# ---------------------------------------------------------------------------
# Project 2 / Chương 9: giỏ hàng (đơn hàng) giả lập có các cặp hàng "hay đi cùng nhau" được gài sẵn.
BASKET_ITEMS = [
    "milk", "bread", "eggs", "rice", "noodles", "coffee", "tea", "sugar", "butter", "soy sauce",
    "shampoo", "conditioner", "toothpaste", "toothbrush", "soap", "tissue",
    "phone case", "screen protector", "charger", "earphones", "laptop", "laptop bag", "mouse",
    "keyboard", "monitor", "hdmi cable", "notebook", "pen", "cups", "snacks",
]
# (hàng A, hàng B, xác suất mua B khi đã có A): quan hệ thật dùng để kiểm chứng kết quả khai phá.
BASKET_RULES = [
    ("phone case", "screen protector", 0.75), ("laptop", "laptop bag", 0.50), ("laptop", "mouse", 0.45),
    ("mouse", "keyboard", 0.30), ("shampoo", "conditioner", 0.70), ("toothpaste", "toothbrush", 0.65),
    ("noodles", "soy sauce", 0.50), ("coffee", "sugar", 0.50), ("milk", "bread", 0.55),
    ("bread", "butter", 0.45), ("monitor", "hdmi cable", 0.60), ("tea", "cups", 0.30),
]


def make_synthetic_baskets(n=5000, seed=42):
    """Trả về danh sách `n` giỏ hàng; mỗi giỏ là danh sách tên mặt hàng không trùng nhau."""
    rng = np.random.default_rng(seed)
    items = np.array(BASKET_ITEMS)
    weights = 1.0 / (np.arange(len(items)) + 3.0) ** 0.8
    weights = weights / weights.sum()
    baskets = []
    for _ in range(n):
        k = min(1 + rng.poisson(1.8), len(items))
        basket = {str(x) for x in rng.choice(items, size=k, replace=False, p=weights)}   # str thuần, không phải np.str_
        for a, b, prob in BASKET_RULES:          # áp dụng lần lượt, nên các luật nối tiếp được (milk -> bread -> butter)
            if a in basket and rng.random() < prob:
                basket.add(b)
        if rng.random() < 0.3:
            basket.add(str(rng.choice(items, p=weights)))
        baskets.append(sorted(basket))
    return baskets


# ---------------------------------------------------------------------------
# Project 4 / Chương 11: đơn hàng dễ pick sai hoặc trễ (lớp thiểu số, khoảng 8%).
ORDER_FEATURES = [
    "n_lines", "n_items", "n_zones", "has_heavy", "has_fragile", "experience",
    "hour", "congestion", "minutes_to_cutoff", "noise_feature",
]


def make_synthetic_orders(n=8000, seed=42, intercept=-4.0):
    """Đơn hàng với nhãn `risky` (1 = pick sai hoặc trễ). Có tương tác phi tuyến để Random Forest có lợi thế."""
    rng = np.random.default_rng(seed)
    n_lines = rng.poisson(6, n) + 1
    n_items = n_lines + rng.poisson(1.5 * n_lines)
    n_zones = np.minimum(n_lines, rng.integers(1, 6, n))
    has_heavy = rng.binomial(1, 0.2, n)
    has_fragile = rng.binomial(1, 0.15, n)
    experience = rng.integers(1, 61, n)
    hour = rng.integers(6, 22, n)
    peak = (((hour >= 10) & (hour <= 12)) | ((hour >= 17) & (hour <= 19))).astype(int)
    congestion = rng.gamma(2.0, 2.0, n) * (1 + 0.8 * peak)          # số đơn đang xử lý trong khu vực
    minutes_to_cutoff = rng.uniform(10, 240, n)                      # thời gian còn lại tới giờ xe lấy hàng
    noise_feature = rng.normal(size=n)
    logit = (
        intercept + 0.18 * n_lines + 0.35 * has_fragile + 0.4 * has_heavy * (n_items > 12)
        - 0.04 * experience + 1.0 * (experience < 12) * peak + 1.3 * (minutes_to_cutoff < 30)
        + 0.12 * congestion + 0.6 * has_fragile * (n_zones >= 4)
    )
    prob = 1.0 / (1.0 + np.exp(-logit))
    return pd.DataFrame({
        "n_lines": n_lines, "n_items": n_items, "n_zones": n_zones, "has_heavy": has_heavy,
        "has_fragile": has_fragile, "experience": experience, "hour": hour,
        "congestion": congestion, "minutes_to_cutoff": minutes_to_cutoff, "noise_feature": noise_feature,
        "risky": (rng.random(n) < prob).astype(int),
    })
