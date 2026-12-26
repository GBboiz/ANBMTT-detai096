"""Chạy lại toàn bộ phần thống kê, mô phỏng, hình và kiểm thử bằng 1 lệnh:  python run_all.py
(Phần suy luận AASIST chạy trên Google Colab: notebooks/Deepfake_PhamGiaBao.ipynb)"""
import subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
STEPS = [
    ("Thống kê kết quả AASIST (Wilson CI, Fisher)", ["scripts/real_stats.py"]),
    ("Mô phỏng workflow: 7 chính sách × 4 kịch bản × 5 seed", ["scripts/simulate_workflow.py"]),
    ("Quét ngưỡng τ1", ["scripts/sweep.py"]),
    ("Kịch bản S5–S6 theo điểm đo AASIST", ["scripts/aasist_workflow.py"]),
    ("Vẽ lại hình", ["scripts/make_figures.py"]),
    ("Vẽ lại hình (phần 2)", ["scripts/make_figures_2.py"]),
    ("Kiểm thử tự động", ["-m", "pytest", "-q"]),
]
t0 = time.perf_counter()
for name, args in STEPS:
    print(f"\n=== {name}")
    r = subprocess.run([sys.executable, *args], cwd=ROOT)
    if r.returncode != 0:
        sys.exit(f"Dừng: bước '{name}' lỗi (mã {r.returncode}).")
print(f"\nHoàn tất trong {time.perf_counter() - t0:.1f} giây.")
