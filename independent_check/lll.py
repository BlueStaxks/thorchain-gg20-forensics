# Independent pure-Python integer LLL (Cohen, Alg. 2.6.7 with general delta) + HNP lattice of eq. (34).
import random, sys, time
from math import ceil
from multiprocessing import Pool
q = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
PRIMES = [65537, 65539, 65543, 65551, 65557, 65563, 65579, 65581, 65587, 65599, 65609, 65617, 65629, 65633, 65647, 65651, 65657]

def lll(b, dn=99, dd=100):
    n = len(b); m = len(b[0])
    d = [1] + [0]*n            # d[0]=1, d[i] for i=1..n
    lam = [[0]*n for _ in range(n)]
    def dot(u, v): return sum(x*y for x, y in zip(u, v))
    d[1] = dot(b[0], b[0])
    k = 2; kmax = 1
    def red(k, l):
        if 2*abs(lam[k-1][l-1]) > d[l]:
            qq = (2*lam[k-1][l-1] + d[l]) // (2*d[l])
            bk = b[k-1]; bl = b[l-1]
            b[k-1] = [x - qq*y for x, y in zip(bk, bl)]
            lam[k-1][l-1] -= qq*d[l]
            lk = lam[k-1]; ll = lam[l-1]
            for i in range(l-1): lk[i] -= qq*ll[i]
    while k <= n:
        if k > kmax:
            kmax = k
            for j in range(1, k+1):
                u = dot(b[k-1], b[j-1])
                for i in range(1, j):
                    u = (d[i]*u - lam[k-1][i-1]*lam[j-1][i-1]) // d[i-1]
                if j < k: lam[k-1][j-1] = u
                else:
                    d[k] = u
                    if u == 0: raise ValueError("dependent")
        while True:
            red(k, k-1)
            # Lovasz: d_k d_{k-2} >= delta d_{k-1}^2 - lam^2
            if dd*(d[k]*d[k-2] + lam[k-1][k-2]**2) < dn*d[k-1]*d[k-1]:
                # swap
                b[k-1], b[k-2] = b[k-2], b[k-1]
                for j in range(k-2):
                    lam[k-1][j], lam[k-2][j] = lam[k-2][j], lam[k-1][j]
                l_ = lam[k-1][k-2]
                B = (d[k-2]*d[k] + l_*l_) // d[k-1]
                for i in range(k+1, kmax+1):
                    t = lam[i-1][k-1]
                    lam[i-1][k-1] = (d[k]*lam[i-1][k-2] - l_*t) // d[k-1]
                    lam[i-1][k-2] = (B*t + l_*lam[i-1][k-1]) // d[k]
                d[k-1] = B
                k = max(2, k-1)
            else:
                for l in range(k-2, 0, -1): red(k, l)
                k += 1
                break
    return b

def lagrange0(S, j):
    num = 1; den = 1
    for i in S:
        if i != j:
            num = num * i % q; den = den * (i - j) % q
    return num * pow(den, -1, q) % q

def one(args):
    d, npr, fixed, seed = args
    rnd = random.Random(seed)
    n = 18; tplus1 = 12
    xB = rnd.randrange(1, q)
    Z = [rnd.randrange(1, q) for _ in range(n)]   # evaluation points: random field elements (tss-lib derives them from party IDs)
    zB = Z[1]
    lam_s = []; r_s = []; mods = []
    for _ in range(d):
        others = rnd.sample(Z[2:], tplus1 - 2)
        S = [Z[0], zB] + others
        lamb = lagrange0(S, zB)
        w = lamb * xB % q
        if fixed: mod = 65537
        else:
            mod = 1
            for p in rnd.sample(PRIMES, npr): mod *= p
        r = w % mod
        inv = pow(mod, -1, q)
        lam_s.append(inv * lamb % q); r_s.append(inv * r % q); mods.append(mod)
    bits = 16*npr
    F = 1 << bits
    C = q // (2 * (65537**npr))
    rows = []
    for i in range(d):
        row = [0]*(d+2); row[i] = q*F; rows.append(row)
    rows.append([F*l for l in lam_s] + [1, 0])
    rows.append([-F*(r + C) for r in r_s] + [0, q])
    red = lll(rows)
    for v in red:
        if abs(v[-1]) == q:
            cand = v[-2] if v[-1] == q else -v[-2]
            if cand % q == xB: return 1
    return 0

if __name__ == '__main__':
    configs = [("1 prime/sample, random l", 1, False, [(17, 40), (16, 50), (15, 20)]),
               ("2 primes/sample", 2, False, [(8, 50), (9, 50)]),
               ("3 primes/sample", 3, False, [(5, 30), (6, 50)]),
               ("fixed l=65537", 1, True, [(16, 40), (17, 40)])]
    with Pool(3) as pool:
        for name, npr, fixed, ds in configs:
            for d, trials in ds:
                t0 = time.time()
                ok = sum(pool.map(one, [(d, npr, fixed, 1000*d + s + (7 if fixed else 0) + 100000*npr) for s in range(trials)]))
                print(f"{name}: d={d}: {ok}/{trials} recovered  ({(time.time()-t0)/trials*3:.2f}s per reduction, pure Python)", flush=True)
