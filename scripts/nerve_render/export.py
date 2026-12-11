"""Export the Z-Anatomy nervous system, skeleton and body-region meshes: meshes to geo/stl (mm), nerve curves as centre lines in geo/meta.json."""
import bpy, json, struct, os, numpy as np
bpy.ops.wm.open_mainfile(filepath=os.environ.get("BLEND", "Z-Anatomy/Startup.blend"))
OUT="geo"; os.makedirs(OUT+"/stl",exist_ok=True)
dg=bpy.context.evaluated_depsgraph_get()
def safe(n): return "".join(ch if ch.isalnum() else "_" for ch in n)
meta=[]
def write_mesh(o,kind):
    ev=o.evaluated_get(dg); me=ev.to_mesh()
    me.calc_loop_triangles()
    n=len(me.loop_triangles)
    if n==0: ev.to_mesh_clear(); return
    co=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)
    M=np.array(o.matrix_world); co=(co@M[:3,:3].T+M[:3,3])*1000
    tri=np.empty(n*3,dtype=np.int64); me.loop_triangles.foreach_get('vertices',tri); tri=tri.reshape(-1,3)
    ev.to_mesh_clear()
    f=safe(o.name)+".stl"
    with open(OUT+"/stl/"+f,"wb") as fh:
        fh.write(b"\0"*80+struct.pack("<I",n))
        arr=np.zeros((n,),dtype=[('n','<f4',3),('v','<f4',(3,3)),('a','<u2')])
        arr['v']=co[tri]; fh.write(arr.tobytes())
    meta.append(dict(name=o.name,file=f,kind=kind,colls=[c.name for c in o.users_collection],mat=[m.name for m in o.data.materials if m]))
def write_curve(o):
    c=o.data; old=c.bevel_depth; c.bevel_depth=0; oe=c.extrude; c.extrude=0
    bpy.context.view_layer.update(); dg2=bpy.context.evaluated_depsgraph_get()
    ev=o.evaluated_get(dg2); me=ev.to_mesh()
    co=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)
    M=np.array(o.matrix_world); co=(co@M[:3,:3].T+M[:3,3])*1000
    ed=np.empty(len(me.edges)*2,dtype=np.int64); me.edges.foreach_get('vertices',ed); ed=ed.reshape(-1,2)
    ev.to_mesh_clear(); c.bevel_depth=old; c.extrude=oe
    # chain edges into polylines
    adj={}
    for a,b in ed.tolist(): adj.setdefault(a,[]).append(b); adj.setdefault(b,[]).append(a)
    seen=set(); lines=[]
    starts=[v for v in adj if len(adj[v])!=2]+list(adj)
    for s in starts:
        for nb in adj[s]:
            if (min(s,nb),max(s,nb)) in seen: continue
            line=[s]; prev=s; cur=nb
            while True:
                seen.add((min(prev,cur),max(prev,cur))); line.append(cur)
                if len(adj[cur])!=2: break
                nxt=[x for x in adj[cur] if x!=prev][0]
                if (min(cur,nxt),max(cur,nxt)) in seen: break
                prev,cur=cur,nxt
            lines.append([[round(float(x),2) for x in co[i]] for i in line])
    meta.append(dict(name=o.name,kind='nerve',lines=lines,colls=[x.name for x in o.users_collection],mat=[m.name for m in c.materials if m]))
nerv=bpy.data.collections["7: Nervous system & Sense organs"]
for o in nerv.all_objects:
    if o.type=='CURVE': write_curve(o)
    elif o.type=='MESH' and len(o.data.vertices)>20: write_mesh(o,'cns')
for o in bpy.data.collections["1: Skeletal system"].all_objects:
    if o.type=='MESH' and len(o.data.vertices)>50 and not o.name.endswith('.g'): write_mesh(o,'bone')
for cn in ["9: Regions of human body"]:
    for o in bpy.data.collections[cn].all_objects:
        if o.type=='MESH' and len(o.data.vertices)>50 and not o.name.endswith('.g'): write_mesh(o,'skin')
json.dump(meta,open(OUT+"/meta.json","w"))
print("done",len(meta))
