import bpy, json, struct, os, numpy as np
bpy.ops.wm.open_mainfile(filepath="Z-Anatomy/Startup.blend")
OUT="geo2"; os.makedirs(OUT+"/stl",exist_ok=True)
dg=bpy.context.evaluated_depsgraph_get()
def safe(n): return "".join(ch if ch.isalnum() else "_" for ch in n)
meta=[]; seen=set()
KIND={"1: Skeletal system":"bone","4: Muscular system":"muscle","5: Cardiovascular system":"cardio","6: Lymphoid organs":"lymph","8: Visceral systems":"viscera","9: Regions of human body":"skin","7: Nervous system & Sense organs":"nerve","3: Joints":"joint","2: Muscular insertions":"ins"}
for cn,kind in KIND.items():
    for o in bpy.data.collections[cn].all_objects:
        if o.name in seen or o.type not in ('MESH','CURVE'): continue
        seen.add(o.name)
        try:
            ev=o.evaluated_get(dg); me=ev.to_mesh()
        except Exception as e: continue
        me.calc_loop_triangles(); n=len(me.loop_triangles)
        if n<8: ev.to_mesh_clear(); continue
        co=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)
        M=np.array(o.matrix_world); co=(co@M[:3,:3].T+M[:3,3])*1000
        tri=np.empty(n*3,dtype=np.int64); me.loop_triangles.foreach_get('vertices',tri); tri=tri.reshape(-1,3)
        ev.to_mesh_clear()
        f=safe(o.name)+".stl"
        with open(OUT+"/stl/"+f,"wb") as fh:
            fh.write(b"\0"*80+struct.pack("<I",n))
            arr=np.zeros((n,),dtype=[('n','<f4',3),('v','<f4',(3,3)),('a','<u2')]); arr['v']=co[tri]; fh.write(arr.tobytes())
        mats=[m for m in o.data.materials if m] if hasattr(o.data,'materials') else []
        col=None
        if mats:
            m=mats[0]; c=m.diffuse_color; col=[round(c[0],3),round(c[1],3),round(c[2],3)]
        meta.append(dict(name=o.name,file=f,kind=kind,type=o.type,tris=n,colls=[c.name for c in o.users_collection],mat=[m.name for m in mats],col=col,hidden=o.hide_get() if hasattr(o,'hide_get') else False,par=o.parent.name if o.parent else None))
json.dump(meta,open(OUT+"/meta.json","w"))
print("done",len(meta))
