# Independent arithmetic checks (fresh code, no reuse of project scripts)
from math import comb, ceil, log2, lgamma, log, exp
from fractions import Fraction
def isprime(n):
    if n < 2: return False
    i = 2
    while i*i <= n:
        if n % i == 0: return False
        i += 1
    return True
ps = [p for p in range(65537, 65658) if isprime(p)]
print("primes 65537..65657:", len(ps), ps[0], ps[-1])
prod = 1
for p in ps: prod *= p
print("product bits (17):", prod.bit_length())
p16 = 1
for p in ps[:16]: p16 *= p
print("smallest-16 product bits:", p16.bit_length(), " > 2^256:", p16 > 2**256)
q = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
print("q bits", q.bit_length(), "p16>q", p16 > q)
print("all > 2^16:", all(p > 2**16 for p in ps), " pi(1000)=", sum(isprime(i) for i in range(1000)))
print("273+1776 =", 273+1776, "(product of 273-bit and 1776-bit numbers is 2048 or 2049 bits)")
print("a=N/l bits ~", 2048-16, "; two primes", 2048-32, "; e_B*r0 bits ~", 256+2048, "; rho/e_B ~ 2^", 2048-256)
print("q^3 bits:", (q**3).bit_length())
print("mean l:", sum(ps)/len(ps), " 2*mean:", 2*sum(ps)/len(ps))
print("C(17,11) =", comb(17, 11))
for n in (18, 19):
    t = ceil(2*n/3) - 1
    print("n", n, "t", t, "t+1", t+1, "16n", 16*n, "17(n-1)/t", 17*(n-1)/t, "9(n-1)/t", 9*(n-1)/t, "6(n-1)/t", 6*(n-1)/t)
print("864/60h =", 864/60, "per h; 27 fails ->", 27/(864/60), "h; 14 ->", 14/(864/60), "h; 10 ->", 60*10/(864/60), "min")
print("864/16", 864/16, "864/27", 864/27, "864/26", 864/26, "864/31", 864/31, "864/9", 864/9, "864/16", 864/16, "864/13", 864/13, "864/11", 864/11)
print("16/864 =", 16/864, " 1/0.018 =", 1/0.018, " 1/0.0175 =", 1/0.0175)
for pm in (0.67, 2/3, 0.057, 0.0175): print("16/pmax", pm, 16/pm)
print("1-16/878 =", 1-16/878)
# Lagrange example
def lag0(zs):
    out = []
    for i in zs:
        v = Fraction(1)
        for j in zs:
            if j != i: v *= Fraction(j, j - i)
        out.append(v)
    return out
print("lagrange at 0 for z=1..4:", lag0([1,2,3,4]))
