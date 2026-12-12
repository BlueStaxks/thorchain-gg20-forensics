import random, statistics as st, sys
from collections import Counter
# Code-grounded model (thornode v3.18.0 go-tss + tss-lib v0.1.6):
#  - vault of n nodes (A + n-1 honest); signing set = leader + first `thr` responders, thr = ceil(2n/3)-1
#  - leader = hash(msgID, height/20, peer) -> uniform per session
#  - w_j depends on signing set S, so residues only accumulate per S
#  - A picks a fresh prime per (S, run); peer j recovered once some S containing j has >= R runs
#  - if A is leader it announces its preferred set (most-used set so far) -- 'leader_control'
def run(n, sigma, R=16, leader_control=True, rng=None, cap=200000):
    thr = -(-2*n//3) - 1
    honest = list(range(1, n))
    cnt = Counter(); recovered=set(); d=0
    while True:
        d += 1
        L = rng.randrange(n)
        if L == 0 and leader_control and cnt:
            S = cnt.most_common(1)[0][0]
        else:
            # response times: A (0) instant; honest j: j + sigma*N(0,1)
            order = sorted((j + sigma*rng.gauss(0,1), j) for j in honest if j != L)
            others = [0] + [j for _, j in order]
            others = [x for x in others if x != L]
            S = frozenset([L] + others[:thr])
        cnt[S] += 1
        if cnt[S] >= R:
            recovered |= (S - {0})
        if len(recovered) >= thr: return d
        if d > cap: return d
rng = random.Random(42)
for n in (18, 19):
    for sigma in (0, 1, 2, 4, 8, 1e9):
        Ms = [run(n, sigma, rng=rng) for _ in range(300 if sigma<1e8 else 30)]
        print(f"n={n} sigma={sigma:g}: mean sessions {st.mean(Ms):.0f}, median {st.median(Ms):.0f}")
    Ms=[run(n,1e9,leader_control=False,rng=rng,cap=20000) for _ in range(10)]
    print(f"n={n} fully random, no leader control: mean {st.mean(Ms):.0f} (cap 20000)")
