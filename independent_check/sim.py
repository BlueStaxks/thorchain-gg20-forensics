# Independent re-implementation of the signer-selection model in Section 4 of the report (fresh code).
import numpy as np, sys, json
from math import ceil
from collections import Counter

def gen(kappa, B, rng, n=18):
    t = ceil(2*n/3) - 1; H = n - 1
    if kappa is None: times = rng.random((B, H))
    else: times = np.arange(1, H+1) + kappa * rng.standard_normal((B, H))
    leader = rng.integers(0, n, B)            # 0 = attacker A, 1..H honest
    hl = np.nonzero(leader > 0)[0]
    times[hl, leader[hl]-1] = -np.inf         # honest leader is always in its own set
    part = np.argpartition(times, t-1, axis=1)[:, :t]
    masks = (np.int64(1) << part.astype(np.int64)).sum(axis=1)
    return leader, masks, part, t

def pmax(kappa, rng, n=18, B=400000):
    _, masks, _, _ = gen(kappa, B, rng, n)
    u, c = np.unique(masks, return_counts=True)
    return c.max()/B, len(u)

def trial(kappa, rng, n=18, chunk=4000, need_single=True, hard_cap=400000):
    """one session sequence; returns stopping times for all attackers"""
    H = n-1
    res = {}
    cnt = Counter(); cntL = Counter(); bestL = None; bestLc = 0
    part_n = np.zeros(H, int)                 # sessions per honest validator
    seen = {}                                 # set -> count (natural sequence)
    single = np.zeros(H, int)                 # distinct sets per validator (1 prime)
    d = 0; t = None
    stats = None
    while True:
        leader, masks, part, t = gen(kappa, chunk, rng, n)
        for i in range(chunk):
            d += 1
            m = int(masks[i])
            # CRT, no leader steering
            if 'crt' not in res:
                cnt[m] += 1
                if cnt[m] == 16:
                    res['crt'] = d
                    vals = list(cnt.values())
                    stats = (len(vals), sum(1 for v in vals if v == 1))
            # CRT with leader steering
            if 'crtL' not in res:
                s = bestL if (leader[i] == 0 and bestL is not None) else m
                cntL[s] += 1
                if cntL[s] > bestLc: bestLc = cntL[s]; bestL = s
                if cntL[s] == 16: res['crtL'] = d
            # lattice attackers (natural sets)
            if 'lat6' not in res or 'lat9' not in res or 'lat17' not in res or ('lat1p' not in res and need_single):
                mem = part[i]
                part_n[mem] += 1
                for key, thr in (('lat17', 17), ('lat9', 9), ('lat6', 6)):
                    if key not in res and (part_n >= thr).sum() >= t: res[key] = d
                if 'lat1p' not in res and need_single:
                    if m not in seen:
                        seen[m] = 1; single[mem] += 1
                        if (single >= 17).sum() >= t: res['lat1p'] = d
            if len(res) == (6 if need_single else 5) or d >= hard_cap:
                res['stats'] = stats
                return res

if __name__ == '__main__':
    mode = sys.argv[1]
    rng = np.random.default_rng(int(sys.argv[2]) if len(sys.argv) > 2 else 20261211)
    if mode == 'pmax':
        for k in (0, 1, 2, 3, 4, 5, 6, 7, 8):
            pm, nu = pmax(k, rng)
            print(f"kappa={k}: pmax={pm:.4f} distinct={nu} 16/pmax={16/pm:.0f}", flush=True)
        pm, nu = pmax(6, rng, n=19); print(f"n=19 kappa=6: pmax={pm:.4f}")
    elif mode == 'grid':
        T = int(sys.argv[3]) if len(sys.argv) > 3 else 300
        out = {}
        for k in (0, 1, 2, 3, 4, 5, 6, 7, 8):
            # single-prime lattice at kappa=0 never finishes: skip it there
            rs = [trial(k, rng, need_single=(k > 0), hard_cap=60000) for _ in range(T)]
            row = {}
            for key in ('crt', 'crtL', 'lat17', 'lat9', 'lat6', 'lat1p'):
                v = np.array([r[key] for r in rs if key in r])
                if len(v): row[key] = dict(n=len(v), mean=float(v.mean()), p10=float(np.percentile(v, 10)), p90=float(np.percentile(v, 90)), max=int(v.max()), med=float(np.median(v)))
            st = [r['stats'] for r in rs if r.get('stats')]
            row['distinct'] = float(np.mean([s[0] for s in st])); row['single_frac'] = float(np.mean([s[1]/s[0] for s in st]))
            out[k] = row
            print(k, json.dumps(row), flush=True)
        json.dump(out, open(f'grid_{sys.argv[2]}.json', 'w'))
    elif mode == 'n19':
        T = 300
        rs = [trial(6, rng, n=19, need_single=False)['crt'] for _ in range(T)]
        print("n=19 kappa=6 CRT no-leader mean", np.mean(rs), "p10/p90", np.percentile(rs, 10), np.percentile(rs, 90))
    elif mode == 'random':
        T = int(sys.argv[3]) if len(sys.argv) > 3 else 100
        rs = [trial(None, rng, chunk=20000) for _ in range(T)]
        for key in ('crt', 'crtL', 'lat17', 'lat9', 'lat6', 'lat1p'):
            v = np.array([r[key] for r in rs])
            print("random order", key, "mean", v.mean(), "p10", np.percentile(v, 10), "p90", np.percentile(v, 90), "max", v.max(), flush=True)
