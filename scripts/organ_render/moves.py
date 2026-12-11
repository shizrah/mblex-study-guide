exec(open('joints2.py').read().split("J={}")[0])
def cen(a,b,d=4.0): return contact(a,b,d).mean(0)
sh_c,_=sphere_fit(contact('Humerus.r','Scapula.r'))
ank_c,_=sphere_fit(contact('Talus.r','Tibia.r'))
sub_c=cen('Talus.r','Calcaneus.r')
_rv=verts('Radius.r'); rad_head=_rv[_rv[:,2]>_rv[:,2].max()-12].mean(0)
# distal radioulnar: contact points with lowest z
cu=contact('Ulna.r','Radius.r',3.0); uln_head=cu[cu[:,2]<cu[:,2].min()+25].mean(0)
ank_dist=verts('Fibula.r'); 
FOOT=[n for n in BY if n.endswith('.r') and BY[n]['kind']=='bone' and any(k in n for k in ('Talus','Calcaneus','Navicular','Cuboid','cuneiform','metatarsal','finger of foot','Sesamoid bones of foot'))]
FOOT_NOTAL=[n for n in FOOT if n!='Talus.r']
ARM=['Humerus.r','Radius.r','Ulna.r']+HAND
FORE=['Radius.r','Ulna.r']+HAND
LEG=['Femur.r','Patella.r','Tibia.r','Fibula.r']+FOOT
TRUNK=[n for n in BY if BY[n]['kind']=='bone' and (' rib.' in n or n.startswith('Vertebra') or n in ('Atlas (C1)','Axis (C2)','Sacrum','Manubrium of sternum','Body of sternum','Xiphoid process','Scapula.r','Clavicle.r','Scapula.l','Clavicle.l','Hip bone.r','Hip bone.l')) or n.startswith('Costal cartilage')]
hum_ax=(elb_c-sh_c); hum_ax/=np.linalg.norm(hum_ax)
leg_ax=(ank_c-fem_c); leg_ax/=np.linalg.norm(leg_ax)
pro_ax=(uln_head-rad_head); pro_ax/=np.linalg.norm(pro_ax)
def R(p,a,d): return dict(p=[float(x) for x in p],a=[float(x) for x in a],deg=float(d))
M={}
M['flex']=dict(dir=[1,0,0],up=[0,0,1],ctx=['Humerus.r'],mov={'f':FORE},ch=lambda t:{'f':[R(elb_c,[1,0,0],-t)]},frames=[0,70,130],mode='mono',piv=elb_c,rad=(150,330),lbl='Flexion / extension',sub='angle closes / opens',view='elbow, side view')
M['abd']=dict(dir=[0,1,0],up=[0,0,1],ctx=TRUNK,mov={'a':ARM},ch=lambda t:{'a':[R(sh_c,[0,1,0],t)]},frames=[0,45,90],mode='mono',piv=sh_c,rad=(260,700),lbl='Abduction / adduction',sub='away from / toward the midline',view='shoulder, front view')
M['rot']=dict(dir=[0,1,0],up=[0,0,1],ctx=['Hip bone.r','Hip bone.l','Sacrum'],mov={'l':LEG},ch=lambda t:{'l':[R(fem_c,leg_ax,t)]},frames=[0,-30,30],mode='sym',piv=fem_c,rad=(220,950),lbl='Medial / lateral rotation',sub='turns on its long axis',view='hip, front view')
M['circ']=dict(dir=[0.8,1,-0.25],up=[0,0,1],ctx=TRUNK,mov={'a':ARM},ch=lambda t:{'a':[R(sh_c,[1,0,0],-35*np.cos(np.radians(t))),R(sh_c,[0,1,0],25+20*np.sin(np.radians(t)))]},frames=[0,90,180,270],mode='circ',piv=sh_c,rad=(260,700),lbl='Circumduction',sub='limb draws a cone',view='shoulder')
M['dorsi']=dict(dir=[1,0,0],up=[0,0,1],ctx=['Tibia.r','Fibula.r'],mov={'f':FOOT},ch=lambda t:{'f':[R(ank_c,[1,0,0],t)]},frames=[0,-18,35],mode='sym',piv=ank_c,rad=(160,260),lbl='Dorsiflexion / plantar flexion',sub='toes up / toes down',view='ankle, side view')
M['inv']=dict(dir=[0,-1,0],up=[0,0,1],ctx=['Tibia.r','Fibula.r','Talus.r'],mov={'f':FOOT_NOTAL},ch=lambda t:{'f':[R(sub_c,[0,1,0.35],t)]},frames=[0,-22,12],mode='sym',piv=sub_c,rad=(140,140),lbl='Inversion / eversion',sub='sole in / sole out',view='right foot, back view')
M['pron']=dict(dir=[0,1,0],up=[0,0,1],ctx=['Humerus.r','Ulna.r'],mov={'r':['Radius.r']+HAND},ch=lambda t:{'r':[R(rad_head,pro_ax,t)]},frames=[0,-80,-160],mode='mono',piv=(rad_head+uln_head)/2,rad=(260,300),lbl='Pronation / supination',sub='palm down / palm up',view='forearm, front view')
SPINE=['Atlas (C1)','Axis (C2)']+[f'Vertebra C{i}' for i in range(3,8)]+[f'Vertebra T{i}' for i in range(1,13)]+[f'Vertebra L{i}' for i in range(1,6)]
SKULL=[n for n in BY if BY[n]['kind']=='bone' and any(k in n for k in ('Frontal bone','Parietal','Occipital bone','Temporal bone','Sphenoid bone','Ethmoid bone','Nasal bone','Lacrimal','Maxilla','Palatine','Zygomatic','Mandible','Vomer','concha'))]
M['lat']=dict(dir=[0,-1,0],up=[0,0,1],ctx=['Hip bone.r','Hip bone.l','Sacrum','Coccyx'],mov='spine',frames=[0,1,-1],mode='sym',piv=verts('Vertebra T8').mean(0),rad=(500,500),lbl='Lateral flexion',sub='bends to the side',view='trunk, back view')
def spine_groups(t):
    cent={n:verts(n).mean(0) for n in SPINE}; order=SPINE[::-1]; g={}; ch={}
    for i,n in enumerate(order):
        c=[]
        for m in order[:i+1][::-1]: c.append(R(cent[m],[0,1,0],2.2*t*(1 if m.startswith('Vertebra L') or m.startswith('Vertebra T') else 0.6)))
        ch[n]=c; g[n]=[n]
        lv=n.split()[-1] if n.startswith('Vertebra T') else None
        if lv:
            k=int(lv[1:]); nm=['First','Second','Third','Fourth','Fifth','Sixth','Seventh','Eighth','Ninth','Tenth','Eleventh','Twelfth'][k-1]
            g[n]+= [x for x in (f'{nm} rib.r',f'{nm} rib.l') if x in BY]
    g['Atlas (C1)']+=SKULL
    return g,ch
