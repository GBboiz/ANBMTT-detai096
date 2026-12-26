"""Kiểm thử đơn vị, tích hợp và âm tính. Chạy: python -m pytest -q"""
import sys
from pathlib import Path
import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts"))
from src.preprocess import preprocess, to_dataset_label, NB_SAMP
from src.metrics import from_counts, wilson
import simulate_workflow as sw


# ---------- tiền xử lý (unit)
def test_short_audio_is_tiled_to_fixed_length():
    x = preprocess(np.arange(1000, dtype="float32"), 16000)
    assert x.shape == (NB_SAMP,) and x[1000] == 0.0

def test_long_audio_is_cropped():
    assert preprocess(np.ones(100000), 16000).shape == (NB_SAMP,)

def test_stereo_to_mono_and_resample():
    x = preprocess(np.ones((48000, 2)), 48000)
    assert x.shape == (NB_SAMP,) and abs(float(x[5000]) - 1.0) < 1e-3

# ---------- kiểm thử âm tính
@pytest.mark.parametrize("bad", [np.array([]), np.array([0.1, np.nan, 0.2]), np.array([np.inf, 1.0])])
def test_invalid_audio_raises(bad):
    with pytest.raises(ValueError):
        preprocess(bad, 16000)

def test_label_mapping_and_invalid_argmax():
    assert to_dataset_label(0) == 1 and to_dataset_label(1) == 0
    with pytest.raises(ValueError):
        to_dataset_label(2)

# ---------- chỉ số khớp với output notebook
@pytest.mark.parametrize("seed,missed,flagged,acc,f1", [(42, 13, 23, 80.00, 81.05), (100, 10, 19, 83.89, 84.66), (2026, 10, 18, 84.44, 85.11)])
def test_metrics_match_notebook(seed, missed, flagged, acc, f1):
    m = from_counts(tp=90 - missed, fn=missed, fp=flagged, tn=90 - flagged)
    assert round(m["accuracy"] * 100, 2) == acc and round(m["f1_fake"] * 100, 2) == f1

def test_wilson_interval_of_pooled_far():
    lo, hi = wilson(33, 270)
    assert round(lo * 100, 2) == 8.84 and round(hi * 100, 2) == 16.67

# ---------- mô phỏng workflow (integration)
def test_thresholds_ordered_and_d_from_eer():
    assert abs(sw.d_from_eer(0.0926) - 2.650) < 1e-3
    tc, tr, tj = sw.calibrate(np.random.default_rng(11))["p2"]
    assert tc < tr < tj

def test_p2_frr_close_to_design_and_beats_p0():
    sw.CONFIG["n_dev_genuine"] = 50_000
    rng = np.random.default_rng(11); thr = sw.calibrate(rng); sc = sw.SCENARIOS["S1_seen"]
    g = sw.draw(rng, 95_000, False, sc); a = sw.draw(rng, 5_000, True, sc)
    p0 = sw.run_policy("P0_audio_threshold", rng, g, a, thr, sc)
    p2 = sw.run_policy("P2_risk_based", rng, g, a, thr, sc)
    assert 0.001 < p2["FRR"] < 0.006          # thiết kế ≈ 0,32%
    assert p2["FRR"] < p0["FRR"] and p2["review_rate"] < 0.05
