"""Quét ngưỡng callback của P2 (kịch bản S1) và so sánh P0/P1 ở cùng FRR."""
import numpy as np, json
import simulate_workflow as sw
C = sw.CONFIG
out = {"sweep": [], "matched": []}
for q in [0.50, 0.60, 0.70, 0.80, 0.90, 0.95]:
    vals = []
    for seed in C["seeds"]:
        C["q_callback"] = q
        rng = np.random.default_rng(seed); thr = sw.calibrate(rng)
        n_a = int(C["n_eval"] * C["attack_prevalence"]); n_g = C["n_eval"] - n_a
        sc = sw.SCENARIOS["S1_seen"]
        g = sw.draw(rng, n_g, False, sc); a = sw.draw(rng, n_a, True, sc)
        m = sw.run_policy("P2_risk_based", rng, g, a, thr, sc); vals.append(m)
    out["sweep"].append(dict(q=q, **{k: float(np.mean([v[k] for v in vals])) for k in ["FAR","FRR","review_rate","callback_rate"]}))
C["q_callback"] = 0.80
# matched FRR (0.33%) cho P0/P1 single threshold
for seed in C["seeds"]:
    rng = np.random.default_rng(seed + 1000)
    n_a = int(C["n_eval"] * C["attack_prevalence"]); n_g = C["n_eval"] - n_a
    sc = sw.SCENARIOS["S1_seen"]
    g = sw.draw(rng, n_g, False, sc); a = sw.draw(rng, n_a, True, sc)
    t0 = np.quantile(g[0], 1 - 0.0033); r = sw.risk(*g); t1 = np.quantile(r, 1 - 0.0033)
    out["matched"].append(dict(P0=float(np.mean(a[0] < t0)), P1=float(np.mean(sw.risk(*a) < t1))))
for s in out["sweep"]: print(s)
print("matched FRR 0.33%: P0 FAR", np.mean([m["P0"] for m in out["matched"]]), "P1 FAR", np.mean([m["P1"] for m in out["matched"]]))
json.dump(out, open("results/simulation/sweep.json","w"), indent=2)
