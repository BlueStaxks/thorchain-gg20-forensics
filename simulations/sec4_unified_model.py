import random, statistics as st, json, os
HERE = os.path.dirname(os.path.abspath(__file__))
# Unified session model (thornode v3.18.0): vault n=18 (A=0, honest 1..17), signing set = leader + first thr responders.
# A answers first. Honest j answers at j + sigma*N(0,1). Leader uniform over 18 members.
# CRT attacker: needs R=16 runs under one identical set per peer (fresh prime per run); leader exploitation optional.
# Lattice attacker: needs L=17 runs with a peer under any sets.
def session_set(n, thr, sigma, rng, L, honest):
    order = sorted((j + sigma*rng.gauss(0,1), j) for j in honest if j != L)
    others = [0] + [j for _, j in order]
    others = [x for x in others if x != L]
    return frozenset([L] + others[:thr])
def run(n, sigma, method, rng, leader_control=False, R=16, Lneed=17, cap=100000):
    thr = -(-2*n//3) - 1; honest = list(range(1, n))
    cnt = {}; per = [0]*n; rec = set(); d = 0
    while d < cap:
        d += 1
        L = rng.randrange(n)
        if L == 0 and leader_control and cnt:
            S = max(cnt, key=cnt.get)
        else:
            S = session_set(n, thr, sigma, rng, L, honest)
        if method == 'crt':
            cnt[S] = cnt.get(S, 0) + 1
            if cnt[S] >= R: rec |= (S - {0})
            if len(rec) >= thr: return d
        else:
            for j in S:
                if j: per[j] += 1
            if sum(c >= Lneed for c in per) >= thr: return d
    return d
rng = random.Random(2026); out = []
sig = [0,1,2,3,4,5,6,8]
for sigma in sig:
    for method, lc in (('lattice', False), ('crt', False), ('crt', True)):
        Ms = sorted(run(18, sigma, method, rng, lc) for _ in range(300))
        row = dict(method=method if method=='lattice' else ('crt-leader' if lc else 'crt'), sigma=sigma, mean=round(st.mean(Ms),1), p10=Ms[30], p90=Ms[270], max=Ms[-1])
        out.append(row); print(row, flush=True)
for method, lc, T, cap in (('lattice', False, 1000, 100000), ('crt', True, 300, 100000), ('crt', False, 10, 20000)):
    Ms = sorted(run(18, 1e9, method, rng, lc, cap=cap) for _ in range(T))
    print('random order', method, lc, round(st.mean(Ms),1), Ms[0], Ms[-1], flush=True)
json.dump(out, open(os.path.join(HERE, 'sec4_unified_results.json'),'w'))
