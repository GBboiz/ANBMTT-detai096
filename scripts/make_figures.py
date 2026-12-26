"""Vẽ hình cho báo cáo. Số liệu thật lấy từ notebook Deepfake_PhamGiaBao.ipynb; số mô phỏng lấy từ sim/results."""
import json, csv, shutil
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

plt.rcParams.update({"font.family": "Liberation Serif", "font.size": 11, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.titleweight": "bold", "axes.titlesize": 12})
NAVY, BLUE, RED, GREEN, AMBER, GRAY = "#1F3A68", "#1565C0", "#C62828", "#2E7D32", "#B26A00", "#9E9E9E"
OUT = "figures/"
import os; os.makedirs(OUT, exist_ok=True)

def save(name):
    plt.savefig(OUT + name, dpi=200, bbox_inches="tight"); plt.close()

# Hình 1: phân bố nhãn theo nhóm (subset) của ASVspoof 2021 DF
subsets = ["eval", "progress", "hidden"]; spoof = [519059, 53557, 16596]; bona = [14869, 5768, 1980]
fig, ax = plt.subplots(1, 2, figsize=(10, 3.6), gridspec_kw={"width_ratios": [1.5, 1]})
x = np.arange(3)
ax[0].bar(x - 0.2, spoof, 0.4, color=RED, label="Giả (spoof)"); ax[0].bar(x + 0.2, bona, 0.4, color=BLUE, label="Thật (bonafide)")
for i in range(3):
    ax[0].text(x[i] - 0.2, spoof[i], f"{spoof[i]:,}".replace(",", "."), ha="center", va="bottom", fontsize=9)
    ax[0].text(x[i] + 0.2, bona[i], f"{bona[i]:,}".replace(",", "."), ha="center", va="bottom", fontsize=9)
ax[0].set_xticks(x, ["eval", "progress", "hidden"]); ax[0].set_ylabel("Số mẫu"); ax[0].set_yscale("log"); ax[0].set_ylim(1000, 2e6)
ax[0].set_title("Số mẫu theo nhóm đánh giá (thang log)"); ax[0].legend(frameon=False, loc="upper right")
ax[1].pie([589212, 22617], labels=["Giả 96,30%", "Thật 3,70%"], colors=[RED, BLUE], startangle=90,
          wedgeprops=dict(width=0.38, edgecolor="white"), textprops={"fontsize": 10})
ax[1].set_title("Tổng 611.829 nhãn")
save("h1_phan_bo_df.png")

# Hình 2: kiến trúc workflow
fig, ax = plt.subplots(figsize=(10, 5.2)); ax.set_xlim(0, 10); ax.set_ylim(0, 5.7); ax.axis("off")
def box(x, y, w, h, txt, fc, ec, tc="black", fs=10, bold=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08", fc=fc, ec=ec, lw=1.3))
    ax.text(x + w/2, y + h/2, txt, ha="center", va="center", fontsize=fs, color=tc, fontweight="bold" if bold else "normal", wrap=True)
def arr(x1, y1, x2, y2, c=NAVY):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=12, color=c, lw=1.2))
box(0.1, 4.3, 1.9, 0.9, "Yêu cầu giao dịch\nrủi ro cao", NAVY, NAVY, "white", 10, True)
box(2.5, 5.0, 2.4, 0.5, "Tầng 1: AASIST → $s_a$", "#EAF1FB", BLUE, NAVY, 10, True)
box(2.5, 4.45, 2.4, 0.5, "Tầng 2: Liveness → $s_l$", "#EAF1FB", BLUE, NAVY, 10, True)
box(2.5, 3.9, 2.4, 0.5, "Ngữ cảnh phiên → c", "#EAF1FB", BLUE, NAVY, 10, True)
arr(2.0, 4.9, 2.48, 5.2); arr(2.0, 4.75, 2.48, 4.7); arr(2.0, 4.5, 2.48, 4.15)
box(5.4, 4.0, 2.3, 1.1, "Risk engine\nr = $s_a$ + $s_l$ + 0,5·c\n(P3: max($s_a$, $s_l$) + 0,5·c)", RED, RED, "white", 9.5, True)
arr(4.92, 5.25, 5.38, 4.85); arr(4.92, 4.7, 5.38, 4.55); arr(4.92, 4.15, 5.38, 4.25)
box(8.1, 4.0, 1.8, 1.1, "Audit log\n(điểm, ngưỡng,\nquyết định)", "#F3F4F6", GRAY, "black", 9)
arr(7.72, 4.55, 8.08, 4.55, GRAY)
bands = [("r < τ₁ (P80)\nChấp nhận tự động", GREEN, "#E8F5E9"), ("τ₁ ≤ r < τ₂ (P98)\nTầng 3: Callback", BLUE, "#EAF1FB"),
         ("τ₂ ≤ r < τ₃ (P99,8)\nTầng 4: Human review", AMBER, "#FFF4E0"), ("r ≥ τ₃\nTừ chối + khiếu nại", RED, "#FDECEA")]
for i, (t, ec, fc) in enumerate(bands):
    x = 0.1 + i * 2.5
    box(x, 2.1, 2.3, 0.95, t, fc, ec, "black", 10, True); arr(6.55, 3.98, x + 1.15, 3.07, GRAY)
box(2.6, 0.55, 2.3, 0.85, "Đạt (thật 97% /\nkẻ tấn công 5%)", "white", BLUE, BLUE, 9.5)
box(5.1, 0.55, 2.3, 0.85, "Không đạt →\nchuyển human review", "white", AMBER, AMBER, 9.5)
arr(3.5, 2.08, 3.6, 1.42, BLUE); arr(3.9, 2.08, 5.8, 1.42, AMBER); arr(2.58, 0.98, 1.25, 2.08, GREEN); arr(6.3, 1.42, 6.1, 2.08, AMBER)
ax.text(8.0, 1.1, "Fail-safe: tín hiệu lỗi (NaN,\ntimeout) → escalate, không\nbao giờ tự chấp nhận", fontsize=9, color=GRAY, va="center")
save("h2_kien_truc.png")

# Hình 3: ma trận nhầm lẫn từ notebook
# (ảnh ma trận nhầm lẫn được xuất trực tiếp từ notebook)

# Hình 4: chỉ số theo seed
seeds = ["Seed 42", "Seed 100", "Seed 2026"]
M = {"Accuracy": [80.00, 83.89, 84.44], "Precision (giả)": [77.00, 80.81, 81.63], "Recall (giả)": [85.56, 88.89, 88.89],
     "F1 (giả)": [81.05, 84.66, 85.11], "FAR (giả lọt)": [14.44, 11.11, 11.11], "FRR (thật bị báo giả)": [25.56, 21.11, 20.00]}
cols = [NAVY, BLUE, "#64B5F6", GREEN, RED, AMBER]
fig, ax = plt.subplots(figsize=(10, 3.8)); x = np.arange(len(M)); w = 0.26
for j, s in enumerate(seeds):
    vals = [M[k][j] for k in M]
    b = ax.bar(x + (j - 1) * w, vals, w, color=[NAVY, BLUE, "#90CAF9"][j], label=s)
    for xi, v in zip(x + (j - 1) * w, vals): ax.text(xi, v + 1, f"{v:.1f}".replace(".", ","), ha="center", fontsize=7.5)
ax.set_xticks(x, list(M.keys()), fontsize=10); ax.set_ylabel("%"); ax.set_ylim(0, 100); ax.legend(frameon=False, ncol=3, loc="upper center")
ax.set_title("Chỉ số của AASIST trên ASVspoof 2021 DF theo từng seed (90 thật + 90 giả mỗi seed)")
ax.yaxis.grid(True, color="#E0E0E0"); ax.set_axisbelow(True)
save("h4_chi_so_theo_seed.png")

# Hình 5: so sánh với mốc công bố
fig, ax = plt.subplots(figsize=(10, 3.6))
names = ["AASIST\n(2019 LA, công bố)", "LFCC-LCNN\n(2021 DF, công bố)", "RawNet2\n(2021 DF, công bố)", "AASIST trên 2021 DF\n(đo, EER tương đương*)", "AASIST trên 2021 DF\n(đo, HTER)"]
vals = [0.83, 23.48, 22.38, 16.74, 17.22]; colors = [GRAY, GRAY, GRAY, RED, RED]
b = ax.bar(names, vals, color=colors, width=0.55)
for bi, v in zip(b, vals): ax.text(bi.get_x() + bi.get_width()/2, v + 0.5, f"{v:.2f}%".replace(".", ","), ha="center", fontsize=10)
ax.set_ylabel("Tỉ lệ lỗi (%)"); ax.set_ylim(0, 28); ax.tick_params(axis="x", labelsize=9.5)
ax.set_title("Đặt kết quả đo cạnh các mốc đã công bố (không so sánh trực tiếp được — xem mục 4.2)")
ax.yaxis.grid(True, color="#E0E0E0"); ax.set_axisbelow(True)
save("h5_so_sanh_moc.png")

# Hình 6: FAR/FRR các chính sách, S1 và S5
summ = {(r["scenario"], r["policy"]): r for r in csv.DictReader(open("results/simulation/summary.csv"))}
aw = json.load(open("results/simulation/aasist_workflow.json"))
pols = ["P0_audio_threshold", "P1_fusion_threshold", "P2_risk_based", "P3_risk_based_max"]; lab = ["P0", "P1", "P2", "P3"]
fig, ax = plt.subplots(1, 2, figsize=(10, 3.6), sharey=True)
for k, (title, far, frr) in enumerate([
    ("S1: detector theo EER công bố (LFCC-LCNN, 9,26%)", [float(summ[("S1_seen", p)]["FAR_mean"])*100 for p in pols], [float(summ[("S1_seen", p)]["FRR_mean"])*100 for p in pols]),
    ("S5: detector theo điểm đo AASIST trên DF", [aw[f"S5_aasist_df|{p}"]["FAR"]*100 for p in pols], [aw[f"S5_aasist_df|{p}"]["FRR"]*100 for p in pols])]):
    x = np.arange(4)
    b1 = ax[k].bar(x - 0.18, far, 0.36, color=RED, label="FAR"); b2 = ax[k].bar(x + 0.18, frr, 0.36, color=BLUE, label="FRR")
    for bb in list(b1) + list(b2): ax[k].text(bb.get_x() + bb.get_width()/2, bb.get_height() + 0.3, f"{bb.get_height():.2f}".replace(".", ","), ha="center", fontsize=8)
    ax[k].set_xticks(x, lab); ax[k].set_title(title, fontsize=10.5); ax[k].yaxis.grid(True, color="#E0E0E0"); ax[k].set_axisbelow(True)
ax[0].set_ylabel("%"); ax[0].legend(frameon=False)
save("h6_far_frr_chinh_sach.png")

# Hình 7: quét ngưỡng
sw_ = json.load(open("results/simulation/sweep.json"))["sweep"]
q = [f"P{int(s['q']*100)}" for s in sw_]
fig, ax = plt.subplots(figsize=(10, 3.4))
ax.plot(q, [s["callback_rate"]*100 for s in sw_], "o-", color=BLUE, label="Callback rate", lw=2)
ax.plot(q, [s["review_rate"]*100 for s in sw_], "s-", color=AMBER, label="Review workload", lw=2)
ax.plot(q, [s["FAR"]*100 for s in sw_], "^-", color=RED, label="FAR", lw=2)
ax.axvline(3, color=GRAY, ls="--", lw=1); ax.text(3.05, 40, "Điểm chọn τ₁ = P80", color=GRAY, fontsize=9)
ax.set_xlabel("Ngưỡng τ₁ (phân vị risk của người thật)"); ax.set_ylabel("%"); ax.legend(frameon=False)
ax.set_title("Đánh đổi FAR – khối lượng vận hành khi quét τ₁ (P2, kịch bản S1)"); ax.yaxis.grid(True, color="#E0E0E0"); ax.set_axisbelow(True)
save("h7_quet_nguong.png")

# Hình 8: resilience
scen = ["S1_seen", "S2_unseen_audio", "S3_liveness_bypass", "S4_worst_case"]
data = {p: [float(summ[(s, p)]["FAR_mean"])*100 for s in scen] + [aw[f"S5_aasist_df|{p}"]["FAR"]*100, aw[f"S6_aasist_df_liveness_bypass|{p}"]["FAR"]*100] for p in pols}
labels = ["S1\nđã thấy", "S2\nchưa thấy", "S3\nvượt liveness", "S4\nxấu nhất", "S5\nAASIST đo", "S6\nAASIST đo +\nvượt liveness"]
fig, ax = plt.subplots(figsize=(10, 3.8)); x = np.arange(6); w = 0.2
for j, (p, c) in enumerate(zip(pols, [GRAY, BLUE, GREEN, RED])):
    ax.bar(x + (j - 1.5) * w, data[p], w, color=c, label=lab[j])
ax.set_xticks(x, labels, fontsize=9.5); ax.set_ylabel("FAR (%)"); ax.legend(frameon=False, ncol=4, loc="upper left")
ax.set_title("FAR (%) theo kịch bản tấn công — trung bình 5 seed"); ax.yaxis.grid(True, color="#E0E0E0"); ax.set_axisbelow(True)
save("h8_resilience.png")
print("ok")

# Hình: mô hình đe dọa & trust boundary
fig, ax = plt.subplots(figsize=(10, 4.6)); ax.set_xlim(0, 10); ax.set_ylim(0, 5); ax.axis("off")
ax.add_patch(FancyBboxPatch((0.1, 0.2), 2.9, 4.5, boxstyle="round,pad=0.02,rounding_size=0.1", fc="#FDECEA", ec=RED, lw=1.5, ls="--"))
ax.text(1.55, 4.45, "Vùng không tin cậy\n(Internet / nhà mạng)", ha="center", va="center", fontsize=10, color=RED, fontweight="bold")
ax.add_patch(FancyBboxPatch((3.4, 0.2), 6.5, 4.5, boxstyle="round,pad=0.02,rounding_size=0.1", fc="#EAF1FB", ec=NAVY, lw=1.5, ls="--"))
ax.text(6.65, 4.5, "Vùng tin cậy — hệ thống xác minh (container của nhóm)", ha="center", va="center", fontsize=10, color=NAVY, fontweight="bold")
for i, (t, c) in enumerate([("Khách hàng thật", NAVY), ("Kẻ tấn công: TTS/VC,\nface swap, injection", RED), ("Nhà mạng: SIM / số\n(nguy cơ SIM swap)", GRAY)]):
    box(0.35, 3.0 - i * 1.25, 2.4, 0.95, t, "white", c, c, 9.5, True)
comp = {"ivr": (3.7, 3.3, "Kênh thoại / IVR"), "vid": (3.7, 2.05, "Kênh video eKYC"), "cb": (3.7, 0.8, "Dịch vụ callback"),
        "risk": (6.0, 2.7, "Risk engine\n(AASIST + liveness\n+ ngữ cảnh)"), "rev": (6.0, 1.1, "Console\nhuman review"),
        "crm": (8.1, 3.3, "CRM: số đã\nđăng ký"), "log": (8.1, 2.05, "Audit log"), "out": (8.1, 0.8, "Quyết định\ngiao dịch")}
for k, (x, y, t) in comp.items():
    box(x, y, 1.75 if k in ("ivr", "vid", "cb", "crm", "log", "out") else 1.8, 0.95 if k != "risk" else 1.25, t, "white", NAVY, NAVY, 9, True)
arr(2.77, 3.48, 3.68, 3.75); arr(2.77, 2.3, 3.68, 2.5); arr(2.77, 0.98, 3.68, 1.25, GRAY)
arr(5.47, 3.75, 5.98, 3.5); arr(5.47, 2.5, 5.98, 3.0); arr(5.47, 1.25, 5.98, 1.55, AMBER)
arr(6.9, 2.68, 6.9, 2.07); arr(7.82, 3.3, 8.08, 2.5, GRAY); arr(7.82, 1.55, 8.08, 1.25)
arr(8.95, 3.28, 8.95, 3.02, GRAY); ax.text(4.57, 0.45, "tra số từ CRM", ha="center", fontsize=8.5, color=GRAY)
save("h_threat_model.png")
# (ảnh ma trận nhầm lẫn được xuất trực tiếp từ notebook)
