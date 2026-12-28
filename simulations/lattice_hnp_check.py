# Lattice (HNP) recovery of x_B from residues taken under random signing sets; Section 4.1.2 of the report (needs fpylll)
import random
from fpylll import IntegerMatrix, LLL, BKZ
from fpylll.algorithms.bkz2 import BKZReduction
q = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
primes = [65537,65539,65543,65551,65557,65563,65579,65581,65587,65599,65609,65617,65629,65633,65647,65651,65657]
def lagrange(i, S, z):
    num = den = 1
    for j in S:
        if j == i: continue
        num = num * z[j] % q; den = den * (z[j] - z[i]) % q
    return num * pow(den, -1, q) % q
def trial(d, rng, bkz=False):
    n = 18; z = [rng.randrange(1, q) for _ in range(n)]
    xB = rng.randrange(q); A, B = 0, 1
    ts, us = [], []
    for _ in range(d):
        others = rng.sample(range(2, n), 10); S = [A, B] + others   # a different 12-member set each time
        lam = lagrange(B, S, z); w = lam * xB % q
        l = rng.choice(primes); r = w % l
        li = pow(l, -1, q)
        ts.append(li * lam % q); us.append(li * r % q)   # (t*x - u) mod q = (w - r)/l  in [0, q/l)
    Bd = q // 65537; c = Bd // 2; F = q // Bd
    M = [[0]*(d+2) for _ in range(d+2)]
    for i in range(d): M[i][i] = q * F
    for i in range(d): M[d][i] = ts[i] * F; M[d+1][i] = -((us[i] + c) % q) * F
    M[d][d] = 1; M[d+1][d+1] = q
    L = IntegerMatrix.from_matrix(M)
    LLL.reduction(L)
    if bkz: BKZ.reduction(L, BKZ.Param(block_size=min(20, d+2)))
    for row in L:
        if abs(row[d+1]) == q:
            x = row[d] if row[d+1] == q else -row[d]
            if x % q == xB: return True
    return False
import time
rng = random.Random(11)
for d in (15, 16, 17, 18, 20):
    t0 = time.time(); ok = sum(trial(d, rng) for _ in range(100)); dt = (time.time() - t0) / 100
    print(f"d={d}: LLL {ok}/100, {dt*1000:.0f} ms per trial", flush=True)
