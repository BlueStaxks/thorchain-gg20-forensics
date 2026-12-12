# Grid over the response-order jitter for the first CRT model (sec6_code_grounded_model.py); superseded by sec4_unified_model.py
import random, statistics as st, json, os
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, 'sec6_code_grounded_model.py')).read().split('rng = random.Random(42)')[0])
rng = random.Random(2026)
out=[]
for lc in (True, False):
    for sigma in (0,1,2,3,4,5,6,8):
        Ms=sorted(run(18,sigma,leader_control=lc,rng=rng,cap=100000) for _ in range(300))
        out.append(dict(mode='leader' if lc else 'none', sigma=sigma, mean=round(st.mean(Ms)), p10=Ms[30], p90=Ms[270]))
        print(out[-1], flush=True)
for lc,cap,T in ((True,100000,300),(False,20000,10)):
    Ms=sorted(run(18,1e9,leader_control=lc,rng=rng,cap=cap) for _ in range(T))
    print('random', lc, st.mean(Ms), Ms[0], Ms[-1])
# n=19 check at sigma 6 no control
Ms=sorted(run(19,6,leader_control=False,rng=rng) for _ in range(200)); print('n19 s6', st.mean(Ms), Ms[20], Ms[180])
json.dump(out, open(os.path.join(HERE, 'sec4_grid_results.json'),'w'))
