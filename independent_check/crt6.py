import numpy as np, sys
from collections import Counter
from sim import gen
rng = np.random.default_rng(777)
for kappa, n, T in ((6, 18, 3000), (6, 19, 1500), (4, 18, 1500)):
    out = []
    for _ in range(T):
        cnt = Counter(); d = 0; done = False
        while not done:
            _, masks, _, _ = gen(kappa, 1500, rng, n)
            for m in masks.tolist():
                d += 1; cnt[m] += 1
                if cnt[m] == 16: done = True; break
        out.append(d)
    out = np.array(out)
    print(f"kappa={kappa} n={n}: T={T} mean={out.mean():.1f} +- {out.std()/np.sqrt(T):.1f} (SE)  sd={out.std():.0f} p10={np.percentile(out,10):.0f} p90={np.percentile(out,90):.0f}  Pr[>=864]={np.mean(out>=864):.2f}", flush=True)
# pmax with many sessions
for kappa in (4, 6):
    c = Counter()
    for _ in range(10):
        _, masks, _, _ = gen(kappa, 400000, rng, 18)
        u, k = np.unique(masks, return_counts=True)
        for a, b in zip(u.tolist(), k.tolist()): c[a] += b
    top = c.most_common(3)
    print(f"kappa={kappa}: pmax (4M sessions) = {top[0][1]/4e6:.4f}; next {top[1][1]/4e6:.4f}, {top[2][1]/4e6:.4f}")
