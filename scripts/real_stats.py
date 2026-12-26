"""Thống kê từ kết quả AASIST trên ASVspoof 2021 DF (3 seed x 180 mẫu, số liệu lấy từ notebook)."""
import json, math
import numpy as np
from scipy.stats import norm, fisher_exact, t as tdist, binomtest

def wilson(k, n, z=1.96):
    p = k / n; d = 1 + z*z/n
    c = (p + z*z/(2*n)) / d; h = z*math.sqrt(p*(1-p)/n + z*z/(4*n*n)) / d
    return c - h, c + h

seeds = {42: dict(missed=13, flagged=23), 100: dict(missed=10, flagged=19), 2026: dict(missed=10, flagged=18)}
n = 90
out = {"per_seed": {}}
for s, v in seeds.items():
    tp = n - v["missed"]; tn = n - v["flagged"]
    out["per_seed"][s] = dict(FAR=v["missed"]/n, FRR=v["flagged"]/n, acc=(tp+tn)/(2*n),
                             prec=tp/(tp+v["flagged"]), rec=tp/n, f1=2*tp/(2*tp+v["flagged"]+v["missed"]))
K_far = sum(v["missed"] for v in seeds.values()); K_frr = sum(v["flagged"] for v in seeds.values()); N = 3*n
out["pooled"] = dict(FAR=K_far/N, FAR_ci=wilson(K_far, N), FRR=K_frr/N, FRR_ci=wilson(K_frr, N), K_far=K_far, K_frr=K_frr, N=N)
acc_k = 2*N - K_far - K_frr; out["pooled"]["acc"] = acc_k/(2*N); out["pooled"]["acc_ci"] = wilson(acc_k, 2*N)
# HTER
out["pooled"]["HTER"] = (K_far/N + K_frr/N)/2
# t-CI theo seed
for key in ["FAR", "FRR", "acc", "f1"]:
    v = np.array([out["per_seed"][s][key] for s in seeds]); m, sd = v.mean(), v.std(ddof=1)
    out[f"{key}_seed_mean"] = m; out[f"{key}_seed_sd"] = sd; out[f"{key}_seed_tci"] = tdist.ppf(0.975, 2)*sd/math.sqrt(3)
# bất đối xứng FRR vs FAR
out["fisher_p"] = fisher_exact([[K_frr, N-K_frr], [K_far, N-K_far]])[1]
# so với đoán ngẫu nhiên 50%
out["binom_p_vs_chance"] = binomtest(acc_k, 2*N, 0.5, alternative="greater").pvalue
# điểm vận hành -> mô hình Gauss tương đương
t_ = norm.ppf(1 - out["pooled"]["FRR"]); d = t_ - norm.ppf(out["pooled"]["FAR"])
out["equiv_d"] = d; out["equiv_EER"] = norm.cdf(-d/2); out["equiv_thr"] = t_
# 200 mẫu seed 42 (shard 0) và pilot 10
out["run200"] = dict(FAR=17/100, FRR=22/100, acc=0.805, FAR_ci=wilson(17,100), FRR_ci=wilson(22,100))
json.dump(out, open("results/aasist_df/real_stats.json", "w"), indent=2, default=float)
print(json.dumps(out, indent=1, default=float))
