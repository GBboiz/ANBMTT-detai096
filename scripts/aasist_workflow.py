"""Kịch bản S5/S6: điểm detector âm thanh hiệu chỉnh theo điểm vận hành AASIST đo thật trên ASVspoof 2021 DF
(FAR 12,22%, FRR 22,22% -> d = 1,929, EER tương đương 16,74%). Dùng lại toàn bộ logic của simulate_workflow.py."""
import json, numpy as np
from scipy.stats import t as tdist
import simulate_workflow as sw

sw.CONFIG["eer_audio_seen"] = 0.167440345625759
SC = {"S5_aasist_df": sw.SCENARIOS["S1_seen"], "S6_aasist_df_liveness_bypass": sw.SCENARIOS["S3_liveness_bypass"]}
POL = sw.POLICIES
rows = []
for seed in sw.CONFIG["seeds"]:
    rng = np.random.default_rng(seed); thr = sw.calibrate(rng)
    n_a = int(sw.CONFIG["n_eval"] * sw.CONFIG["attack_prevalence"]); n_g = sw.CONFIG["n_eval"] - n_a
    for sn, sc in SC.items():
        g = sw.draw(rng, n_g, False, sc); a = sw.draw(rng, n_a, True, sc)
        for p in POL:
            m = sw.run_policy(p, rng, g, a, thr, sc); m.update(seed=seed, scenario=sn, policy=p); rows.append(m)
summ = {}
for sn in SC:
    for p in POL:
        sub = [r for r in rows if r["scenario"] == sn and r["policy"] == p]; d = {}
        for k in ["FAR", "FRR", "review_rate", "callback_rate"]:
            v = np.array([r[k] for r in sub]); d[k] = v.mean(); d[k+"_ci"] = tdist.ppf(0.975, 4)*v.std(ddof=1)/np.sqrt(5)
        summ[f"{sn}|{p}"] = d
        print(f"{sn:30s} {p:22s} FAR {100*d['FAR']:6.2f}±{100*d['FAR_ci']:.2f} FRR {100*d['FRR']:5.2f} rev {100*d['review_rate']:5.2f} cb {100*d['callback_rate']:5.2f}")
# so sánh cùng FRR 0,33% cho P0/P1
far = {"P0": [], "P1": []}
for seed in sw.CONFIG["seeds"]:
    rng = np.random.default_rng(seed + 1000); sc = SC["S5_aasist_df"]
    n_a = int(sw.CONFIG["n_eval"] * sw.CONFIG["attack_prevalence"]); n_g = sw.CONFIG["n_eval"] - n_a
    g = sw.draw(rng, n_g, False, sc); a = sw.draw(rng, n_a, True, sc)
    far["P0"].append(np.mean(a[0] < np.quantile(g[0], 1-0.0033))); r = sw.risk(*g); far["P1"].append(np.mean(sw.risk(*a) < np.quantile(r, 1-0.0033)))
summ["matched"] = {k: float(np.mean(v)) for k, v in far.items()}
print("matched FRR 0.33%:", summ["matched"])
json.dump(summ, open("results/simulation/aasist_workflow.json", "w"), indent=2, default=float)
