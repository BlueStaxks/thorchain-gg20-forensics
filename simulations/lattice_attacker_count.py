import random, statistics as st
def run(rng, n=18, k=12, need=17):
    cnt=[0]*(n-1); d=0
    while True:
        d+=1
        for j in rng.sample(range(n-1), k-1): cnt[j]+=1
        if sum(c>=need for c in cnt) >= k-1: return d
rng=random.Random(3); Ms=sorted(run(rng) for _ in range(10000))
print("lattice attacker, random sets: mean", st.mean(Ms), "median", st.median(Ms), "p99", Ms[9899], "max", Ms[-1])
