#!/usr/bin/env python3
"""Machine-checks the concrete (numeric) facts used in the flaw explanations of items.jsonl.
This does NOT prove the proofs correct; it checks the counterexamples/arithmetic quoted in error_explanation.
Exit code 0 only if every check passes."""
import math, sys
from math import gcd
res = {}
def chk(name, cond): res[name] = bool(cond)

# T01: ab = |a||b| fails for a=1,b=-1; and the claimed equality |a+b|^2 == (|a|+|b|)^2 fails
a, b = 1, -1
chk("T01 ab != |a||b|", a*b != abs(a)*abs(b))
chk("T01 |a+b|^2 != (|a|+|b|)^2", abs(a+b)**2 != (abs(a)+abs(b))**2)
# T02: 2*3*5*7*11*13+1 = 30031 = 59*509 composite
N = 2*3*5*7*11*13 + 1
chk("T02 N=30031", N == 30031); chk("T02 59*509", 59*509 == N)
chk("T02 no p_i divides N", all(N % p for p in (2,3,5,7,11,13)))
# T03: n^2 - n + 2n == n^2 + n (not n^2+2n); (n+1)^2-1 != (n+1)n at n=1
chk("T03 -n+2n identity", all(n*(n-1)+2*n == n*n+n for n in range(50)))
chk("T03 slip value differs", all(n*n+2*n != n*n+n for n in range(1,50)))
chk("T03 (n+1)^2-1 != (n+1)n at n=1", (1+1)**2-1 == 3 and (1+1)*1 == 2)
chk("T03 theorem true n<60", all(2*sum(range(n)) == n*(n-1) for n in range(60)))
# T04: AM-GM cited claim fails at a=b=-1; true inequality holds on a grid incl. negatives
a = b = -1
chk("T04 sqrt(ab)=1 > (a+b)/2=-1", math.sqrt(a*b) > (a+b)/2)
chk("T04 4ab<=(a+b)^2 grid", all(4*x*y <= (x+y)**2 for x in range(-20,21) for y in range(-20,21)))
# T05: p=5,a=2: 2^5 mod 5 = 2 (not 1); 2^4 mod 5 = 1; Fermat holds for primes <60
chk("T05 2^5 mod 5 == 2", pow(2,5,5) == 2); chk("T05 2^4 mod 5 == 1", pow(2,4,5) == 1)
def isp(n): return n > 1 and all(n % d for d in range(2, int(n**.5)+1))
chk("T05 Fermat primes<200", all(pow(a,p-1,p)==1 for p in range(2,200) if isp(p) for a in range(1,p)))
# T06: f(x)=1/x on (0,1]: for any delta in (0,1], x=delta, y=delta/2 are within delta but |f diff|=1/delta >=1
chk("T06 1/x not uniformly continuous (eps=1)", all(abs(1/d - 1/(d/2)) >= 1 and abs(d - d/2) < d+1e-12 for d in [1,0.5,0.1,0.01,1e-6]))
# T07: x^n on [0,1] -> 0 for x<1, 1 at x=1; sup|x^n - f| does not -> 0
chk("T07 pointwise limit discontinuous", [x**1000 for x in (0.5, 0.99)] < [1e-6,1] and 1**1000 == 1)
chk("T07 sup error does not shrink: x_n=0.5**(1/n) in [0,1) has x_n^n=0.5", all(abs((0.5**(1/n))**n - 0.5) < 1e-9 and 0.5**(1/n) < 1 for n in (1,10,100,1000)))
# T08: a_0=100, a_n=1/n: L=0, |a_0| > |L|+1; others within |L|+1
seq = [100] + [1/n for n in range(1,100)]
chk("T08 a_0 > L+1", abs(seq[0]) > 0+1); chk("T08 tail < L+1", all(abs(x) <= 1 for x in seq[1:]))
# T09: n=3 is 4k+3 and 9%4==1; squares mod 4 in {0,1}; 4k+3 not even/4k+1
chk("T09 squares mod 4", all((n*n) % 4 in (0,1) for n in range(-200,200)))
chk("T09 3 not in {even} u {4k+1}", 3 % 2 == 1 and 3 % 4 == 3)
# T10: 12 | 36 but 12 does not divide 6; 12 not a perfect square; 3 route valid for small p,q
chk("T10 12|36", 36 % 12 == 0); chk("T10 12 !| 6", 6 % 12 != 0)
chk("T10 12 not square", math.isqrt(12)**2 != 12)
chk("T10 no p^2=12q^2 small", all(p*p != 12*q*q for p in range(1,500) for q in range(1,500)))
for k, v in res.items(): print(("PASS " if v else "FAIL ") + k)
print(f"{sum(res.values())}/{len(res)} checks passed")
sys.exit(0 if all(res.values()) else 1)
