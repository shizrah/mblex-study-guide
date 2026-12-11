import json, numpy as np
M=json.load(open('/tmp/r3/geo/meta.json')); BY={m['name']:m for m in M}
FRONT=dict(dir=[0,1,0],up=[0,0,1]); BACK=dict(dir=[0,-1,0],up=[0,0,1]); RSIDE=dict(dir=[-1,0,0],up=[0,0,1]); LSIDE=dict(dir=[1,0,0],up=[0,0,1])
# x: body's left (+), y: posterior (+), z: up
def names(kind=None, coll=None, pred=None, side=None):
    out=[]
    for m in M:
        if kind and m['kind']!=kind: continue
        if coll and coll not in m['colls']: continue
        if pred and not pred(m['name']): continue
        if side=='r' and m['name'].endswith('.l'): continue
        if side=='l' and m['name'].endswith('.r'): continue
        out.append(m['name'])
    return out
def verts(n):
    d=open('/tmp/r3/geo/stl/'+BY[n]['file'],'rb').read()[84:]
    return np.frombuffer(d,dtype=[('n','<f4',3),('v','<f4',(3,3)),('a','<u2')])['v'].reshape(-1,3)
def ctr(ns):
    V=np.concatenate([verts(n) for n in ns]); return V.mean(0), V.min(0), V.max(0)
def H(rgb): return int(rgb.lstrip('#'),16)
def save(V,f='views.json'): json.dump(V,open(f,'w'))
