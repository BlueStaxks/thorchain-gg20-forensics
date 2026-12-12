# Random-order rows, n = 19 check, and how a CRT attacker's failures are spent at kappa = 6; Section 4.4 of the report
import random, statistics as st
import os
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, 'sec4_unified_model.py')).read().split('rng = random.Random(2026)')[0])
rng = random.Random(909)
# random response order (sigma -> inf)
for method, lc, T, cap in (('lattice', False, 1000, 100000), ('crt', True, 300, 100000)):
    Ms = sorted(run(18, 1e9, method, rng, lc, cap=cap) for _ in range(T))
    print('random order', method, lc, 'mean', round(st.mean(Ms),1), 'p10', Ms[T//10], 'p90', Ms[9*T//10], 'max', Ms[-1], flush=True)
# n = 19 check at sigma 6
for method, lc in (('crt', False), ('crt', True), ('lattice', False)):
    Ms = sorted(run(19, 6, method, rng, lc) for _ in range(300))
    print('n19 s6', method, lc, round(st.mean(Ms),1), Ms[30], Ms[270], flush=True)
# CRT sigma=6 no leader: how the failures are spent
def crt_detail(n, sigma, rng, R=16):
    thr = -(-2*n//3) - 1; honest = list(range(1, n)); cnt = {}; rec = set(); d = 0; done = set()
    while True:
        d += 1; L = rng.randrange(n)
        S = session_set(n, thr, sigma, rng, L, honest)
        cnt[S] = cnt.get(S, 0) + 1
        if cnt[S] >= R: rec |= (S - {0}); done.add(S)
        if len(rec) >= thr:
            useful = sum(cnt[s] for s in done)
            top = max(cnt.values())
            return d, len(cnt), len(done), useful/d, sum(1 for v in cnt.values() if v == 1)/len(cnt)
out = [crt_detail(18, 6, rng) for _ in range(300)]
print('crt s6 detail: mean M', st.mean(o[0] for o in out), 'distinct sets', st.mean(o[1] for o in out), 'completed sets', st.mean(o[2] for o in out), 'useful frac', st.mean(o[3] for o in out), 'frac sets seen once', st.mean(o[4] for o in out))
