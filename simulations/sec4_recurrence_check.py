# Checks M_CRT ~ 16/p_max (eq. 38) and the random-order CRT wait; Section 4.3 of the report
import random, statistics as st
from collections import Counter
import os
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, 'sec4_unified_model.py')).read().split('rng = random.Random(2026)')[0])
rng = random.Random(77)
import json
res = json.load(open(os.path.join(HERE, 'sec4_unified_results.json')))
crt = {r['sigma']: r['mean'] for r in res if r['method']=='crt'}
for sigma in (0,1,2,3,4,5,6,8):
    c = Counter(session_set(18, 11, sigma, rng, rng.randrange(18), list(range(1,18))) for _ in range(400000))
    pmax = c.most_common(1)[0][1]/400000
    print(f"sigma {sigma}: p_max {pmax:.4f}, 16/p_max {16/pmax:.0f}, sim mean M_CRT {crt[sigma]}, distinct sets in 400k {len(c)}")
# random order: 12376 equiprobable honest subsets
import math
print("C(17,11) =", math.comb(17,11))
def wait(rng, K=math.comb(17,11), R=16):
    cnt = [0]*K; d = 0
    while True:
        d += 1; k = rng.randrange(K); cnt[k] += 1
        if cnt[k] >= R: return d
Ms = sorted(wait(rng) for _ in range(200))
print("random order CRT (no leader use): mean", round(st.mean(Ms)), "p10", Ms[20], "p90", Ms[180])
