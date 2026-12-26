"""Hình bổ sung cho báo cáo định dạng chương."""
import json, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from scipy.stats import norm

plt.rcParams.update({"font.family": "Liberation Serif", "font.size": 11, "axes.spines.top": False, "axes.spines.right": False, "axes.titleweight": "bold"})
NAVY, BLUE, RED, GREEN, AMBER, GRAY = "#1F3A68", "#1565C0", "#C62828", "#2E7D32", "#B26A00", "#9E9E9E"
OUT = "figures/"

def canvas(w, h, xl, yl):
    fig, ax = plt.subplots(figsize=(w, h)); ax.set_xlim(0, xl); ax.set_ylim(0, yl); ax.axis("off"); return fig, ax
def box(ax, x, y, w, h, t, fc="#EAF1FB", ec=BLUE, tc=NAVY, fs=9.5, bold=True):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08", fc=fc, ec=ec, lw=1.3))
    ax.text(x + w/2, y + h/2, t, ha="center", va="center", fontsize=fs, color=tc, fontweight="bold" if bold else "normal")
def arr(ax, x1, y1, x2, y2, c=NAVY):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=12, color=c, lw=1.2))
def save(n):
    plt.savefig(OUT + n, dpi=200, bbox_inches="tight"); plt.close()

# Hình 3.1 luồng dữ liệu tổng thể
fig, ax = canvas(10, 3.6, 10, 3.6)
top = [("Hugging Face\nParquet (81 tệp)\ncommit 89e8ad0b", "#F3F4F6", GRAY), ("DuckDB: đọc\nnhãn + metadata\n(không đọc audio)", "#EAF1FB", BLUE),
       ("Kiểm tra chất lượng\nthiếu / lặp / nhãn", "#EAF1FB", BLUE), ("Manifest cố định\nseed + shard\n(lưu trước suy luận)", "#FFF4E0", AMBER), ("Đọc audio\ntheo manifest", "#EAF1FB", BLUE)]
for i, (t, fc, ec) in enumerate(top):
    box(ax, 0.1 + i * 2.0, 2.2, 1.75, 1.2, t, fc, ec, "black", 9)
    if i < 4: arr(ax, 1.87 + i * 2.0, 2.8, 2.08 + i * 2.0, 2.8)
bot = [("Tiền xử lý\nmono, 16 kHz,\n64.600 mẫu", "#EAF1FB", BLUE), ("AASIST (T4)\n2 logit → 1 − argmax", "#FDECEA", RED), ("predictions\n_3seeds.csv", "#F3F4F6", GRAY),
       ("Chỉ số + Wilson CI\nFAR, FRR, F1", "#E8F5E9", GREEN), ("Mô phỏng workflow\n(hiệu chỉnh theo\nđiểm vận hành đo)", "#E8F5E9", GREEN)]
for i, (t, fc, ec) in enumerate(bot):
    x = 8.1 - i * 2.0
    box(ax, x, 0.3, 1.75, 1.2, t, fc, ec, "black", 9)
    if i < 4: arr(ax, x - 0.02, 0.9, x - 0.23, 0.9)
arr(ax, 8.97, 2.18, 8.97, 1.52)
ax.text(5.0, 1.85, "Ranh giới: manifest + nguon_du_lieu.json + model_info.json", ha="center", fontsize=9, color=GRAY, style="italic")
save("c3_luong_du_lieu.png")

# Hình 3.3 lấy mẫu theo shard và seed
fig, ax = canvas(10, 3.3, 10, 3.3)
box(ax, 0.1, 1.2, 1.9, 1.0, "Nhóm eval\n533.928 mẫu\n(80 shard)", "#F3F4F6", GRAY, "black", 9.5)
for j, sh in enumerate([19, 39, 59]):
    y = 2.35 - j * 1.05
    box(ax, 2.6, y, 1.6, 0.8, f"Shard {sh}", "#EAF1FB", BLUE, NAVY, 10); arr(ax, 2.02, 1.7, 2.58, y + 0.4)
    for k, s in enumerate([42, 100, 2026]):
        x = 4.8 + k * 1.75
        box(ax, x, y + 0.05, 1.55, 0.7, f"seed {s}\n30 thật + 30 giả", "#FFF4E0" if k == 0 else ("#E8F5E9" if k == 1 else "#FDECEA"), [AMBER, GREEN, RED][k], "black", 8.5, False)
        arr(ax, (4.22 if k == 0 else x - 0.18), y + 0.4, x - 0.02, y + 0.4, GRAY)
ax.text(5.0, -0.15, "Mẫu đã chọn được loại khỏi tập ứng viên trước khi lấy cho seed kế tiếp → 540 mẫu, 0 mã trùng giữa các lần chạy", ha="center", va="center", fontsize=9, color=GRAY, style="italic"); ax.set_ylim(-0.4, 3.3)
save("c3_lay_mau.png")

# Hình 3.4 tiền xử lý
fig, ax = canvas(10, 1.9, 10, 1.9)
steps = ["Bytes FLAC\n(cột audio)", "Giải mã\nsoundfile\nfloat32", "Mono\n(trung bình\nkênh)", "Lấy mẫu lại\n16 kHz\nresample_poly", "Lặp nếu ngắn,\ncắt 64.600\nmẫu đầu", "Tensor (1, 64.600)\n→ AASIST", "ŷ = 1 − argmax\n(0 thật, 1 giả)"]
for i, t in enumerate(steps):
    box(ax, 0.05 + i * 1.43, 0.35, 1.25, 1.2, t, "#FDECEA" if i == 5 else "#EAF1FB", RED if i == 5 else BLUE, "black", 8.5, False)
    if i < 6: arr(ax, 1.32 + i * 1.43, 0.95, 1.46 + i * 1.43, 0.95)
save("c3_tien_xu_ly.png")

# Hình 3.5 kiến trúc AASIST
fig, ax = canvas(10, 3.0, 10, 3.0)
blocks = [("Sóng âm thô\n64.600 mẫu", "#F3F4F6", GRAY), ("Sinc-conv\n70 bộ lọc\n(độ dài 128)", "#EAF1FB", BLUE), ("6 khối residual\n(bộ mã hóa\nphổ – thời gian)", "#EAF1FB", BLUE)]
for i, (t, fc, ec) in enumerate(blocks):
    box(ax, 0.1 + i * 1.75, 1.0, 1.5, 1.1, t, fc, ec, "black", 9, False)
    if i < 2: arr(ax, 1.62 + i * 1.75, 1.55, 1.83 + i * 1.75, 1.55)
box(ax, 5.55, 1.85, 1.6, 0.8, "Đồ thị phổ\n(GAT)", "#E8F5E9", GREEN, "black", 9, False)
box(ax, 5.55, 0.45, 1.6, 0.8, "Đồ thị thời gian\n(GAT)", "#E8F5E9", GREEN, "black", 9, False)
arr(ax, 5.12, 1.7, 5.53, 2.2); arr(ax, 5.12, 1.4, 5.53, 0.85)
box(ax, 7.45, 1.0, 1.35, 1.1, "HS-GAL\n+ nút stack\n(2 tầng)", "#FFF4E0", AMBER, "black", 9, False)
arr(ax, 7.17, 2.25, 7.43, 1.8); arr(ax, 7.17, 0.85, 7.43, 1.3)
box(ax, 9.0, 1.0, 0.95, 1.1, "Readout\n→ 2 logit", "#FDECEA", RED, "black", 9, False); arr(ax, 8.82, 1.55, 8.98, 1.55)
ax.text(5.0, 0.05, "AASIST: ≈ 297 nghìn tham số, trọng số 1,22 MB (huấn luyện trên ASVspoof 2019 LA)", ha="center", fontsize=9, color=GRAY, style="italic")
save("c3_aasist.png")

# Hình 3.8 hiệu chỉnh ngưỡng theo phân vị (S5)
rng = np.random.default_rng(11); n = 400000
g = rng.normal(0, 1, n) + rng.normal(0, 1, n) + 0.5 * rng.normal(0, 1, n)
a = rng.normal(1.929, 1, n) + rng.normal(2 * norm.ppf(0.9), 1, n) + 0.5 * rng.normal(0.5, 1, n)
t1, t2, t3 = np.quantile(g, [0.8, 0.98, 0.998])
fig, ax = plt.subplots(figsize=(10, 3.4))
bins = np.linspace(-6, 11, 220)
ax.hist(g, bins, density=True, color=BLUE, alpha=0.55, label="Người thật")
ax.hist(a, bins, density=True, color=RED, alpha=0.45, label="Kẻ tấn công (S5)")
for t, lab, c, hy in [(t1, "τ₁ = P80", GREEN, 0.95), (t2, "τ₂ = P98", AMBER, 0.85), (t3, "τ₃ = P99,8", RED, 0.75)]:
    ax.axvline(t, color=c, ls="--", lw=1.5); ax.text(t + 0.1, ax.get_ylim()[1] * hy, lab, color=c, fontsize=10)
ax.set_xlabel("Điểm rủi ro r"); ax.set_ylabel("Mật độ"); ax.legend(frameon=False, loc="upper right", bbox_to_anchor=(1, 0.75))
ax.set_title("Ngưỡng đặt theo phân vị điểm của người thật trên tập dev")
save("c3_nguong.png")

# Hình 4.8 nguồn gốc lỗi
fig, ax = plt.subplots(figsize=(10, 2.6))
cats = ["S1 (EER công bố)", "S5 (AASIST đo)"]
# S5: tính lại phân rã
for sc, d in [(0, 2 * norm.ppf(1 - 0.0926)), (1, 1.929)]:
    pass
def decomp(d):
    rng = np.random.default_rng(22)
    gg = rng.normal(0, 1, n) + rng.normal(0, 1, n) + 0.5 * rng.normal(0, 1, n)
    aa = rng.normal(d, 1, n) + rng.normal(2 * norm.ppf(0.9), 1, n) + 0.5 * rng.normal(0.5, 1, n)
    q1, q2, q3 = np.quantile(gg, [0.8, 0.98, 0.998])
    pa = np.mean(aa < q1); pc = np.mean((aa >= q1) & (aa < q2)); pr = np.mean((aa >= q2) & (aa < q3))
    return [pa * 100, pc * 0.05 * 100, (pc * 0.95 + pr) * 0.2 * 100]
vals = [decomp(2 * norm.ppf(1 - 0.0926)), decomp(1.929)]
json.dump(vals, open(OUT + "decomp.json", "w"))
left = np.zeros(2)
for k, (lab, c) in enumerate([("Lọt dải tự động chấp nhận", GREEN), ("Vượt callback (SIM swap)", BLUE), ("Người duyệt bỏ sót", AMBER)]):
    v = np.array([vals[0][k], vals[1][k]])
    ax.barh(cats, v, left=left, color=c, label=lab, height=0.5)
    for i in range(2):
        if v[i] > 0.6: ax.text(left[i] + v[i] / 2, i, f"{v[i]:.2f}".replace(".", ","), ha="center", va="center", color="white", fontsize=9.5)
    left += v
ax.set_xlabel("Điểm phần trăm FAR của P2"); ax.legend(frameon=False, ncol=3, loc="upper center", bbox_to_anchor=(0.5, 1.32))
save("c4_nguon_loi.png")

# Hình 4.9 trích nhật ký thực tế
log = """[cell 7]  Tổng số dòng: 611829 | Mã mẫu bị thiếu: 0 | Mã mẫu bị lặp: 0
          Giả (spoof)      589212   96.30 %
          Thật (bonafide)   22617    3.70 %
[cell 15] Đã nạp mô hình trên: Tesla T4 | Kích thước đầu ra: (1, 2)
          SHA-256 trọng số: 51d2d9cf0738172f61e2a384ec50a54a55363240f67c971ed55a92435bc1a1c0
[cell 22] Số mẫu mỗi lần chạy: seed 42: 90/90 | seed 100: 90/90 | seed 2026: 90/90
          Tổng số mẫu: 540 | Thời gian đọc: 193.29 giây
[cell 24] seed  acc    prec_fake  recall_fake  f1_fake  fake_missed  real_flagged  sec
          42    80.00  77.00      85.56        81.05    14.44        25.56         4.75
          100   83.89  80.81      88.89        84.66    11.11        21.11         3.86
          2026  84.44  81.63      88.89        85.11    11.11        20.00         3.84
          TRUNG BÌNH: accuracy 82.78 ± 2.42 | FAR 12.22 ± 1.92 | FRR 22.22 ± 2.94"""
fig, ax = plt.subplots(figsize=(10, 2.45)); ax.axis("off")
ax.add_patch(FancyBboxPatch((0, 0), 1, 1, boxstyle="round,pad=0.01,rounding_size=0.02", fc="#263238", ec="#263238", transform=ax.transAxes))
ax.text(0.02, 0.95, log, transform=ax.transAxes, va="top", ha="left", family="Liberation Mono", fontsize=8.6, color="#E0E0E0", linespacing=1.45)
save("c4_nhat_ky.png")
print("ok", vals)
