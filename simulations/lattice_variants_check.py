# Lattice variants (one, two or three primes per run; fixed prime), failures needed per κ, and residue recovery at real size; Sections 3.4, 4.1.2 and 4.5 of the report
import random, statistics as st, sys, time
from fpylll import IntegerMatrix, LLL
q = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
primes = [65537,65539,65543,65551,65557,65563,65579,65581,65587,65599,65609,65617,65629,65633,65647,65651,65657]
part = sys.argv[1]

if part == 'lattice':
    def lagrange(i, S, z):
        num = den = 1
        for j in S:
            if j == i: continue
            num = num * z[j] % q; den = den * (z[j] - z[i]) % q
        return num * pow(den, -1, q) % q
    def trial(d, k, rng, fixed=False):
        n = 18; z = [rng.randrange(1, q) for _ in range(n)]
        xB = rng.randrange(q); A, B = 0, 1
        ts, us = [], []
        for _ in range(d):
            S = [A, B] + rng.sample(range(2, n), 10)
            lam = lagrange(B, S, z); w = lam * xB % q
            if fixed: m = 65537
            else:
                m = 1
                for l in rng.sample(primes, k): m *= l
            r = w % m; mi = pow(m, -1, q)
            ts.append(mi * lam % q); us.append(mi * r % q)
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
    rng = random.Random(7)
    for k, d, fixed in ((2, 8, 0), (2, 9, 0), (3, 5, 0), (3, 6, 0), (1, 16, 1), (1, 17, 1), (1, 18, 1)):
        t0 = time.time(); ok = sum(trial(d, k, rng, fixed) for _ in range(100))
        print(f'k={k} fixed65537={bool(fixed)} d={d}: {ok}/100 ({(time.time()-t0)*10:.0f} ms/trial)', flush=True)

if part == 'fail':
    def session_set(n, thr, kappa, rng, L, honest):
        order = sorted((j + kappa*rng.gauss(0, 1), j) for j in honest if j != L)
        others = [x for x in [0] + [j for _, j in order] if x != L]
        return frozenset([L] + others[:thr])
    def run(kappa, rng, need, P=None, n=18, cap=5000):
        thr = -(-2*n//3) - 1; honest = list(range(1, n))
        cnt = {}; samples = [0]*n; d = 0
        while d < cap:
            d += 1
            S = session_set(n, thr, kappa, rng, rng.randrange(n), honest)
            c = cnt.get(S, 0); cnt[S] = c + 1
            if P is None or c < P:          # a new (S, prime) combination only while unused primes remain for S
                for j in S:
                    if j: samples[j] += 1
            if sum(s >= need for s in samples) >= thr: return d
        return None
    rng = random.Random(2026)
    for label, need, P in (('2 primes/run (need 9)', 9, None), ('3 primes/run (need 6)', 6, None), ('1 prime only (need 17)', 17, 1), ('17 primes (need 17)', 17, 17)):
        row = []
        for kappa in (0, 1, 2, 3, 4, 5, 6, 8, 1e9):
            Ms = [run(kappa, rng, need, P) for _ in range(300)]
            ok = [m for m in Ms if m is not None]
            row.append(f"k={'rnd' if kappa > 100 else kappa}: " + (f"{st.mean(ok):.0f} (max {max(ok)}, fail {len(Ms)-len(ok)})" if ok else 'never'))
        print(label, '|', '; '.join(row), flush=True)

if part == 'recover':
    # real-size check of eq. (23)-(24) with a = N/m for m = product of 1, 2, 3 small primes
    def is_prime(x, rng):
        if x % 2 == 0: return False
        dd, s = x - 1, 0
        while dd % 2 == 0: dd //= 2; s += 1
        for _ in range(20):
            a = rng.randrange(2, x - 1); y = pow(a, dd, x)
            if y in (1, x - 1): continue
            for _ in range(s - 1):
                y = y * y % x
                if y == x - 1: break
            else: return False
        return True
    rng = random.Random(5)
    small = 1
    for l in primes: small *= l
    while True:
        P = rng.getrandbits(2048 - small.bit_length()) | (1 << (2047 - small.bit_length())) | 1
        if is_prime(P, rng) and (small * P).bit_length() == 2048: break
    N = small * P
    for k in (1, 2, 3):
        ok = 0
        for _ in range(500):
            m = 1
            for l in rng.sample(primes, k): m *= l
            a = N // m; b = rng.randrange(q)
            r0 = rng.randrange(N); rho = rng.randrange(N); e = rng.getrandbits(256) | (1 << 255)
            Y = (a * b + r0) % N; tau = e * r0 + rho
            r0p = (tau + e // 2) // e
            Yh = (Y - r0p) % N
            got = ((Yh + a // 2) // a) % m
            ok += (got == b % m)
        print(f'{k} prime(s): exact recovery {ok}/500, a bits {a.bit_length()}')
