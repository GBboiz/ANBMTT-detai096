"""Tiền xử lý âm thanh cho AASIST, giống cách dùng trong notebook Deepfake_PhamGiaBao.ipynb."""
import math
import numpy as np
from scipy.signal import resample_poly

NB_SAMP = 64600          # độ dài đầu vào của AASIST (≈ 4,04 s ở 16 kHz)
TARGET_SR = 16000


def preprocess(waveform, sample_rate, nb_samp=NB_SAMP):
    """mono -> lấy mẫu lại 16 kHz -> lặp nếu ngắn -> cắt nb_samp mẫu đầu.
    Ném ValueError nếu âm thanh rỗng hoặc chứa giá trị không hữu hạn (fail-fast)."""
    x = np.asarray(waveform, dtype="float32")
    if x.ndim == 2:
        x = x.mean(axis=1)
    if x.size == 0 or not np.isfinite(x).all():
        raise ValueError("Âm thanh rỗng hoặc không hợp lệ.")
    if sample_rate != TARGET_SR:
        g = math.gcd(int(sample_rate), TARGET_SR)
        x = resample_poly(x, TARGET_SR // g, int(sample_rate) // g).astype("float32")
    if len(x) < nb_samp:
        x = np.tile(x, math.ceil(nb_samp / len(x)))
    return x[:nb_samp].copy()


def to_dataset_label(model_argmax):
    """AASIST: 0 = giả, 1 = thật. Bộ dữ liệu: 0 = thật, 1 = giả."""
    if model_argmax not in (0, 1):
        raise ValueError("argmax phải là 0 hoặc 1.")
    return 1 - int(model_argmax)
