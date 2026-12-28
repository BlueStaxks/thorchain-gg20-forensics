# Data for Figures 3-7 of the report. Usage: python fig_data.py <part> <out.json>   (parts: lll, sets, sec4, traj, fail)
# Reuses the models of lattice_hnp_check.py, sec4_unified_model.py and lattice_variants_check.py with the same seeds,
# so the numbers quoted in the report text come out unchanged.
import random, statistics as st, json, sys, time
from collections import Counter
q = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
primes = [65537,65539,65543,65551,65557,65563,65579,65581,65587,65599,65609,65617,65629,65633,65647,65651,65657]
part, out = sys.argv[1], sys.argv[2]
res = {}

def session_set(n, thr, kappa, rng, L, honest):
    order = sorted((j + kappa*rng.gauss(0, 1), j) for j in honest if j != L)
    others = [x for x in [0] + [j for _, j in order] if x != L]
    return frozenset([L] + others[:thr])

if part == 'lll':
    from fpylll import IntegerMatrix, LLL
    def lagrange(i, S, z):
        num = den = 1
        for j in S:
            if j == i: continue
            num = num * z[j] % q; den = den * (z[j] - z[i]) % q
        return num * pow(den, -1, q) % q
    def reduce_ok(d, ts, us, k, xB):
        Bd = q // (65537**k); c = Bd // 2; F = q // Bd
        M = [[0]*(d+2) for _ in range(d+2)]
        for i in range(d): M[i][i] = q * F
        for i in range(d): M[d][i] = ts[i] * F; M[d+1][i] = -((us[i] + c) % q) * F
        M[d][d] = 1; M[d+1][d+1] = q
        L = IntegerMatrix.from_matrix(M); LLL.reduction(L)
        for row in L:
            if abs(row[d+1]) == q:
                x = row[d] if row[d+1] == q else -row[d]
                if x % q == xB: return True
        return False
    # (a) 17 random primes, one per sample: identical to lattice_hnp_check.py (seed 11, same order), extra d appended
    def trial_a(d, rng):
        n = 18; z = [rng.randrange(1, q) for _ in range(n)]
        xB = rng.randrange(q); ts, us = [], []
        for _ in range(d):
            S = [0, 1] + rng.sample(range(2, n), 10)
            lam = lagrange(1, S, z); w = lam * xB % q
            l = rng.choice(primes); r = w % l; li = pow(l, -1, q)
            ts.append(li * lam % q); us.append(li * r % q)
        return reduce_ok(d, ts, us, 1, xB)
    rng = random.Random(11); a = {}
    for d in (15, 16, 17, 18, 20, 13, 14, 19):
        a[d] = sum(trial_a(d, rng) for _ in range(100)); print('a', d, a[d], flush=True)
    res['primes17'] = a
    # (b) fixed 65537, (c) two primes per run, (d) three primes per run: same trial as lattice_variants_check.py
    def trial_k(d, k, rng, fixed=False):
        n = 18; z = [rng.randrange(1, q) for _ in range(n)]
        xB = rng.randrange(q); ts, us = [], []
        for _ in range(d):
            S = [0, 1] + rng.sample(range(2, n), 10)
            lam = lagrange(1, S, z); w = lam * xB % q
            if fixed: m = 65537
            else:
                m = 1
                for l in rng.sample(primes, k): m *= l
            r = w % m; mi = pow(m, -1, q)
            ts.append(mi * lam % q); us.append(mi * r % q)
        return reduce_ok(d, ts, us, k, xB)
    rng = random.Random(7)
    for key, k, fixed, ds in (('fixed65537', 1, True, range(13, 21)), ('two', 2, False, range(5, 12)), ('three', 3, False, range(3, 9))):
        res[key] = {}
        for d in ds:
            res[key][d] = sum(trial_k(d, k, rng, fixed) for _ in range(100)); print(key, d, res[key][d], flush=True)

if part == 'sets':
    # probability of each signing set, ranked, for several kappa (leader uniform, A answers first)
    n, thr = 18, 11; honest = list(range(1, n)); T = 400000
    for kappa in (0, 1, 2, 4, 6):
        rng = random.Random(100 + kappa)
        c = Counter(session_set(n, thr, kappa, rng, rng.randrange(n), honest) for _ in range(T))
        freq = sorted(c.values(), reverse=True)
        res[str(kappa)] = dict(top=[f / T for f in freq[:3000]], distinct=len(c), pmax=freq[0] / T)
        print(kappa, len(c), freq[0] / T, flush=True)

if part == 'sec4':
    # identical to sec4_unified_model.py (seed 2026, same loop order); keeps every trial
    def run(n, sigma, method, rng, leader_control=False, R=16, Lneed=17, cap=100000):
        thr = -(-2*n//3) - 1; honest = list(range(1, n))
        cnt = {}; per = [0]*n; rec = set(); d = 0
        while d < cap:
            d += 1
            L = rng.randrange(n)
            if L == 0 and leader_control and cnt: S = max(cnt, key=cnt.get)
            else: S = session_set(n, thr, sigma, rng, L, honest)
            if method == 'crt':
                cnt[S] = cnt.get(S, 0) + 1
                if cnt[S] >= R: rec |= (S - {0})
                if len(rec) >= thr: return d
            else:
                for j in S:
                    if j: per[j] += 1
                if sum(c >= Lneed for c in per) >= thr: return d
        return d
    rng = random.Random(2026)
    for sigma in (0, 1, 2, 3, 4, 5, 6, 8):
        for method, lc in (('lattice', False), ('crt', False), ('crt', True)):
            Ms = sorted(run(18, sigma, method, rng, lc) for _ in range(300))
            key = method if method == 'lattice' else ('crt-leader' if lc else 'crt')
            res[f'{key}|{sigma}'] = Ms
            print(key, sigma, round(st.mean(Ms), 1), Ms[30], Ms[270], Ms[-1], flush=True)

if part == 'traj':
    # one session sequence at kappa = 6: CRT stops when one set reaches 16, lattice when 11 honest peers reach 17
    n, thr = 18, 11; honest = list(range(1, n)); kappa = 6
    for seed in range(1, 400):
        rng = random.Random(seed); seq = []; cnt = Counter()
        while True:
            S = session_set(n, thr, kappa, rng, rng.randrange(n), honest); seq.append(S); cnt[S] += 1
            if cnt[S] == 16: break
        if 855 <= len(seq) <= 875: break
    M = len(seq); win = seq[-1]
    top = [S for S, _ in cnt.most_common(6)]
    curves = {i: [] for i in range(len(top))}; run_c = Counter()
    for S in seq:
        run_c[S] += 1
        for i, T in enumerate(top): curves[i].append(run_c[T])
    per = [0]*n; per_curves = [[] for _ in range(n)]; m_lat = None
    for d, S in enumerate(seq, 1):
        for j in S:
            if j: per[j] += 1
        for j in range(1, n): per_curves[j].append(per[j])
        if m_lat is None and sum(c >= 17 for c in per[1:]) >= thr: m_lat = d
    once = sum(1 for v in cnt.values() if v == 1)
    res = dict(seed=seed, M_crt=M, M_lat=m_lat, distinct=len(cnt), once=once, top_counts=[cnt[T] for T in top],
               curves=[curves[i] for i in range(len(top))], per=[per_curves[j][:80] for j in range(1, n)])
    print(seed, M, m_lat, len(cnt), once, round(once / len(cnt), 3), [cnt[T] for T in top], flush=True)

if part == 'fail':
    # identical to lattice_variants_check.py 'fail' (seed 2026, same order); keeps every trial
    def run(kappa, rng, need, P=None, n=18, cap=5000):
        thr = -(-2*n//3) - 1; honest = list(range(1, n))
        cnt = {}; samples = [0]*n; d = 0
        while d < cap:
            d += 1
            S = session_set(n, thr, kappa, rng, rng.randrange(n), honest)
            c = cnt.get(S, 0); cnt[S] = c + 1
            if P is None or c < P:
                for j in S:
                    if j: samples[j] += 1
            if sum(s >= need for s in samples) >= thr: return d
        return None
    rng = random.Random(2026)
    for label, need, P in (('two', 9, None), ('three', 6, None), ('one', 17, 1), ('seventeen', 17, 17)):
        for kappa in (0, 1, 2, 3, 4, 5, 6, 8, 1e9):
            Ms = [run(kappa, rng, need, P) for _ in range(300)]
            k = 'rnd' if kappa > 100 else str(kappa)
            res[f'{label}|{k}'] = sorted(m for m in Ms if m is not None) if all(m is not None for m in Ms) else None
            r = res[f'{label}|{k}']; print(label, k, round(st.mean(r)) if r else 'never', flush=True)

json.dump(res, open(out, 'w'))
