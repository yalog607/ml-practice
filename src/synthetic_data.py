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
