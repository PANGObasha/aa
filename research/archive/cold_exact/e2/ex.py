"""Bit-exact port of the rust rounding and close-grid price (v7.12 closes.rs, hyperliquid.py calc_ideal_orders)."""
import math
def r10(x): return math.floor(x*1e10+.5)/1e10
def r_up(n,s): return r10(math.ceil(n/s)*s)
def r_dn(n,s): return r10(math.floor(n/s)*s)
def r_(n,s): return r10(math.floor(n/s+.5)*s)
def dyn_up(n,d):
    m=10.0**(d-math.floor(math.log10(abs(n)))-1); return r10(math.ceil(n*m)/m)
def close_px(A,we,ps,s,e,L,stepx=None):
    a=r_up(A*(1+s),ps);b=r_up(A*(1+e),ps)
    r=we/L
    c=min(a,b) if r>1 else r_up(a+(b-a)*min(1,r),ps)
    c=r_(c,ps)
    return r_(dyn_up(round(c,6),5),stepx or ps)
