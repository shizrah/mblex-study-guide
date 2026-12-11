from compose import *
exec(open('spine.py').read().replace("save(V)",""))
D=Diagram('asmt-spine-curves',960,600,'Normal spinal curves and common deviations'); D.views=[]
D.css.append('.card{fill:#f6f1e9;stroke:#e2d9cc}')
meta=[('normal','Normal curves','gentle S-shape','side view, facing right'),('kyph','Hyperkyphosis','rounded upper back','side view, facing right'),('lord','Hyperlordosis','swayback low back','side view, facing right'),('scol','Scoliosis','sideways curve','back view')]
for i,(k,name,sub,view) in enumerate(meta):
    cx=14+i*236; cw=224
    D.extra_back.append(f'<rect class="card" x="{cx}" y="10" width="{cw}" height="560" rx="12"/>')
    w=170; P=D.place([f'sp-{k}'],cx+(cw-w)/2,36,w,f'spine-{k}',bg=None)
    D.caps.append((cx+cw/2,28,view,'cap','middle'))
    D.label(P,name,LV+['Sacrum'],0,'C',sub=sub,pos=(cx+cw/2,490),anchor=('svg',(cx+cw/2,478)))
    D.labels[-1]['lead']=False
D.caps.append((480,592,'3D vertebral column (bones with blue discs). Deviations are exaggerated slightly so they are easy to see; massage therapists note them, they do not diagnose them.','cap','middle'))
D.write(); print('ok')
