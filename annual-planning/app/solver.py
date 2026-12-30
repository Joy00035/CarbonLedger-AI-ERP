"""Annual procurement: discrete share steps, integer dollars and continuous emissions."""
from scipy.optimize import milp, Bounds, LinearConstraint
import math

def optimize(price,cap,budget):
    assert 0<=price<=10000 and 0<=cap<=60 and 0<=budget<=100000000
    # x,y,z = additional 5% steps. Rounding purchase cost to whole TWD
    # is encoded exactly in cents. E is the annual carbon balance.
    exposure=[2148*1.26*.05,713*3.10*.05,2175000*.474*.05/1000,0,1]
    premium=[2148*900*5,713*2700*5,2175000*115*.05,-100,0]
    base=2148*(1.98-.15*1.26)+713*(4.55-.1*3.1)+2175000*.474/1000
    r=milp([0,0,0,1,price],integrality=[1,1,1,1,0],
        bounds=Bounds([0]*5,[15,17,math.floor(cap/5),budget,base]),
        constraints=[LinearConstraint(exposure,base,base),LinearConstraint(premium,-50,49)],
        options={'mip_rel_gap':0,'time_limit':10})
    if not r.success: raise ValueError(r.message)
    x,y,z,c,e=r.x
    return dict(s=15+5*round(x),a=10+5*round(y),g=5*round(z),cost=round(c),
                emissions=round(e,6),score=round(r.fun,6),gap=r.mip_gap,
                status=r.message,nodes=r.mip_node_count,budget=budget)
