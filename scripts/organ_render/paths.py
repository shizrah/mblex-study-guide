import numpy as np
def smooth(pts):
    P=[np.array(p,float) for p in pts]
    if len(P)==2: return f'M{P[0][0]:.0f},{P[0][1]:.0f} L{P[1][0]:.0f},{P[1][1]:.0f}'
    d=f'M{P[0][0]:.0f},{P[0][1]:.0f}'
    for i in range(len(P)-1):
        p0=P[max(i-1,0)];p1=P[i];p2=P[i+1];p3=P[min(i+2,len(P)-1)]
        c1=p1+(p2-p0)/6; c2=p2-(p3-p1)/6
        d+=f' C{c1[0]:.0f},{c1[1]:.0f} {c2[0]:.0f},{c2[1]:.0f} {p2[0]:.0f},{p2[1]:.0f}'
    return d
