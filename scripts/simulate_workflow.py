"""Mô phỏng risk-based identity verification workflow (liveness + callback + human review).

Điểm detector âm thanh được hiệu chỉnh theo EER công bố của baseline ASVspoof 2021
(LFCC-LCNN: LA 9.26%, DF 23.48%). Các tham số khác là GIẢ ĐỊNH, được nêu rõ trong CONFIG.
Chạy: python simulate_workflow.py  -> results/raw_results.csv, results/summary.csv, results/config.json
"""
import json, time, os, platform
import numpy as np
from scipy.stats import norm, t as tdist

CONFIG = {
    "seeds": [11, 22, 33, 44, 55],
    "n_dev_genuine": 100_000,          # dùng để hiệu chỉnh ngưỡng (tách khỏi eval -> không rò rỉ)
    "n_eval": 200_000,                 # phiên đánh giá mỗi seed
    "attack_prevalence": 0.05,         # tỉ lệ phiên tấn công (kịch bản stress)
    "eer_audio_seen": 0.0926,          # LFCC-LCNN, ASVspoof 2021 LA eval
    "eer_audio_unseen": 0.2348,        # LFCC-LCNN, ASVspoof 2021 DF eval
    "eer_liveness": 0.10,              # giả định
    "context_shift": 0.5,              # giả định: tín hiệu ngữ cảnh yếu (thiết bị mới, giờ lạ...)
    "w_context": 0.5,
    "callback_genuine_pass": 0.97,     # giả định: người thật nghe máy & xác nhận
    "callback_attacker_pass": 0.05,    # giả định: kẻ tấn công kiểm soát số đăng ký (SIM swap)
    "review_genuine_approve": 0.95,    # giả định
    "review_attack_catch": {"default": 0.80, "weak": 0.50},
    "q_callback": 0.80,                # phân vị risk của người thật -> bắt đầu callback
    "q_review": 0.98,                  # -> human review
    "q_reject": 0.998,                 # -> từ chối tự động
    "review_minutes_per_case": 3.0,    # giả định chi phí vận hành
}

def d_from_eer(eer):
    return 2 * norm.ppf(1 - eer)

def draw(rng, n, attack, scen):
    c = CONFIG
    d_a = d_from_eer(c["eer_audio_unseen"] if scen["unseen"] else c["eer_audio_seen"])
    d_l = 0.0 if scen["liveness_bypass"] else d_from_eer(c["eer_liveness"])
    s_a = rng.normal(d_a if attack else 0, 1, n)
    s_l = rng.normal(d_l if attack else 0, 1, n)
    ctx = rng.normal(c["context_shift"] if attack else 0, 1, n)
    return s_a, s_l, ctx

FUSION = {"mode": "sum"}

def risk(s_a, s_l, ctx, use_liveness=True):
    if FUSION["mode"] == "max" and use_liveness:
        # weakest-link: kênh nào nghi ngờ nhất quyết định (chuẩn hoá theo d của kênh)
        return np.maximum(s_a, s_l) + CONFIG["w_context"] * ctx
    r = s_a + CONFIG["w_context"] * ctx
    if use_liveness:
        r = r + s_l
    return r

def run_policy(policy, rng, gen, att, thr, scen):
    if policy == "P3_risk_based_max":
        FUSION["mode"] = "max"
        try:
            return run_policy("P2_risk_based", rng, gen, att, thr["p3"], scen)
        finally:
            FUSION["mode"] = "sum"
    """Trả về dict: FAR, FRR, review_rate, callback_rate cho một policy."""
    c = CONFIG
    catch = c["review_attack_catch"]["weak" if scen["weak_reviewer"] else "default"]
    out = {}
    n_g, n_a = len(gen[0]), len(att[0])
    if policy == "P0_audio_threshold":
        t0 = thr["p0"]
        out["FAR"] = np.mean(att[0] < t0); out["FRR"] = np.mean(gen[0] >= t0)
        out["review_rate"] = 0.0; out["callback_rate"] = 0.0
        return out
    if policy == "P1_fusion_threshold":
        t1 = thr["p1"]
        rg, ra = risk(*gen), risk(*att)
        out["FAR"] = np.mean(ra < t1); out["FRR"] = np.mean(rg >= t1)
        out["review_rate"] = 0.0; out["callback_rate"] = 0.0
        return out
    use_l = policy != "A2_no_liveness"
    key = "p2_noliv" if not use_l else "p2"
    tc, tr, tj = thr[key]
    res = {}
    for name, data, is_att in (("g", gen, False), ("a", att, True)):
        r = risk(*data, use_liveness=use_l)
        n = len(r)
        accept = r < tc
        band_cb = (r >= tc) & (r < tr)
        band_rv = (r >= tr) & (r < tj)
        reject = r >= tj
        u = rng.random(n); u2 = rng.random(n)
        to_review = band_rv.copy()
        cb_used = np.zeros(n, bool)
        if policy == "A1_no_callback":
            to_review |= band_cb
        else:
            cb_used = band_cb
            p_pass = c["callback_attacker_pass"] if is_att else c["callback_genuine_pass"]
            cb_pass = band_cb & (u < p_pass)
            accept = accept | cb_pass
            to_review |= band_cb & ~cb_pass
        if policy == "A3_no_review":
            rev_accept = np.zeros(n, bool)
            reject = reject | to_review
            to_review_count = np.zeros(n, bool)
        else:
            p_ok = (1 - catch) if is_att else c["review_genuine_approve"]
            rev_accept = to_review & (u2 < p_ok)
            to_review_count = to_review
        final_accept = accept | rev_accept
        res[name] = dict(acc=final_accept, rev=to_review_count, cb=cb_used)
    out["FAR"] = np.mean(res["a"]["acc"]); out["FRR"] = 1 - np.mean(res["g"]["acc"])
    tot = n_g + n_a
    out["review_rate"] = (res["g"]["rev"].sum() + res["a"]["rev"].sum()) / tot
    out["callback_rate"] = (res["g"]["cb"].sum() + res["a"]["cb"].sum()) / tot
    return out

SCENARIOS = {
    "S1_seen":            dict(unseen=False, liveness_bypass=False, weak_reviewer=False),
    "S2_unseen_audio":    dict(unseen=True,  liveness_bypass=False, weak_reviewer=False),
    "S3_liveness_bypass": dict(unseen=False, liveness_bypass=True,  weak_reviewer=False),
    "S4_worst_case":      dict(unseen=True,  liveness_bypass=True,  weak_reviewer=True),
}
POLICIES = ["P0_audio_threshold", "P1_fusion_threshold", "P2_risk_based", "P3_risk_based_max",
            "A1_no_callback", "A2_no_liveness", "A3_no_review"]

def calibrate(rng):
    """Ngưỡng chỉ hiệu chỉnh trên tập dev GENUINE + dev attack 'seen' (không dùng eval)."""
    c = CONFIG; n = c["n_dev_genuine"]
    g = draw(rng, n, False, SCENARIOS["S1_seen"])
    a = draw(rng, n, True, SCENARIOS["S1_seen"])
    thr = {}
    # P0: ngưỡng EER trên dev
    allv = np.sort(np.concatenate([g[0], a[0]]))
    cand = np.quantile(allv, np.linspace(0.01, 0.99, 2000))
    far = np.array([np.mean(a[0] < x) for x in cand]); frr = np.array([np.mean(g[0] >= x) for x in cand])
    thr["p0"] = cand[np.argmin(np.abs(far - frr))]
    rg = risk(*g); ra = risk(*a)
    cand = np.quantile(np.concatenate([rg, ra]), np.linspace(0.01, 0.99, 2000))
    far = np.array([np.mean(ra < x) for x in cand]); frr = np.array([np.mean(rg >= x) for x in cand])
    thr["p1"] = cand[np.argmin(np.abs(far - frr))]
    thr["p2"] = tuple(np.quantile(rg, [c["q_callback"], c["q_review"], c["q_reject"]]))
    FUSION["mode"] = "max"; rgm = risk(*g); ram = risk(*a); FUSION["mode"] = "sum"
    t3 = dict(thr); t3["p2"] = tuple(np.quantile(rgm, [c["q_callback"], c["q_review"], c["q_reject"]]))
    thr["p3"] = t3
    rg2 = risk(*g, use_liveness=False)
    thr["p2_noliv"] = tuple(np.quantile(rg2, [c["q_callback"], c["q_review"], c["q_reject"]]))
    return thr

def main():
    os.makedirs("results/simulation", exist_ok=True)
    rows = []
    t_start = time.perf_counter()
    for seed in CONFIG["seeds"]:
        rng = np.random.default_rng(seed)
        thr = calibrate(rng)
        n_a = int(CONFIG["n_eval"] * CONFIG["attack_prevalence"]); n_g = CONFIG["n_eval"] - n_a
        for sname, scen in SCENARIOS.items():
            gen = draw(rng, n_g, False, scen); att = draw(rng, n_a, True, scen)
            for p in POLICIES:
                t0 = time.perf_counter()
                m = run_policy(p, rng, gen, att, thr, scen)
                m.update(seed=seed, scenario=sname, policy=p, sec=time.perf_counter() - t0)
                rows.append(m)
    total = time.perf_counter() - t_start
    import csv
    keys = ["seed", "scenario", "policy", "FAR", "FRR", "review_rate", "callback_rate", "sec"]
    with open("results/simulation/raw_results.csv", "w", newline="") as f:
        w = csv.DictWriter(f, keys); w.writeheader(); [w.writerow({k: r[k] for k in keys}) for r in rows]
    # tổng hợp mean, std, 95% CI (t, n=5)
    summ = []
    for s in SCENARIOS:
        for p in POLICIES:
            sub = [r for r in rows if r["scenario"] == s and r["policy"] == p]
            d = dict(scenario=s, policy=p)
            for k in ["FAR", "FRR", "review_rate", "callback_rate"]:
                v = np.array([r[k] for r in sub]); m, sd = v.mean(), v.std(ddof=1)
                hw = tdist.ppf(0.975, len(v) - 1) * sd / np.sqrt(len(v))
                d[k + "_mean"] = m; d[k + "_std"] = sd; d[k + "_ci95"] = hw
            summ.append(d)
    with open("results/simulation/summary.csv", "w", newline="") as f:
        w = csv.DictWriter(f, list(summ[0].keys())); w.writeheader(); [w.writerow(x) for x in summ]
    meta = dict(CONFIG, total_seconds=total, python=platform.python_version(),
                numpy=np.__version__, cpu=platform.processor() or platform.machine())
    json.dump(meta, open("results/simulation/config.json", "w"), indent=2, default=str)
    for d in summ:
        print(f'{d["scenario"]:20s} {d["policy"]:22s} FAR {100*d["FAR_mean"]:6.2f}±{100*d["FAR_ci95"]:.2f}  '
              f'FRR {100*d["FRR_mean"]:6.2f}±{100*d["FRR_ci95"]:.2f}  review {100*d["review_rate_mean"]:5.2f}%  '
              f'callback {100*d["callback_rate_mean"]:5.2f}%')
    print("total seconds", round(total, 1))

if __name__ == "__main__":
    main()
