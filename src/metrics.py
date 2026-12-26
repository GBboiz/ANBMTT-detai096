"""Chỉ số đánh giá với lớp dương = mẫu giả."""
import math


def from_counts(tp, fn, fp, tn):
    far = fn / (fn + tp)          # mẫu giả bị bỏ lọt
    frr = fp / (fp + tn)          # mẫu thật bị báo giả
    return {
        "accuracy": (tp + tn) / (tp + tn + fp + fn),
        "precision_fake": tp / (tp + fp) if tp + fp else 0.0,
        "recall_fake": tp / (tp + fn),
        "f1_fake": 2 * tp / (2 * tp + fp + fn),
        "FAR": far, "FRR": frr, "HTER": (far + frr) / 2,
    }


def wilson(k, n, z=1.96):
    """Khoảng tin cậy Wilson cho tỉ lệ k/n."""
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h
