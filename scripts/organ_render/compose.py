"""Compose renders into a webp + labelled SVG diagram (house style)."""
import json, numpy as np, cv2, os, html
from PIL import Image
REPO='/home/user/mblex-study-guide'
FONT="&apos;Source Sans 3&apos;, Arial, Helvetica, sans-serif"
STYLE=".lbl .dot{fill:#fff;stroke:#333;stroke-width:2}.lbl text{fill:#222;font-weight:600}.lbl text.sub{font-weight:400;fill:#555}.reg{fill:#000;fill-opacity:0;stroke:none}.cap{fill:#555}.ttl{fill:#333;font-weight:700}"
def load_layer(vid, views):
    v=json.load(open(f'/tmp/r3/out/{vid}-view.json')) if os.path.exists(f'/tmp/r3/out/{vid}-view.json') else [x for x in views if x['id']==vid][0]
    fg=Image.open(f'/tmp/r3/out/{vid}-fg.png').convert('RGBA')
    ids=np.array(Image.open(f'/tmp/r3/out/{vid}-ids.png').convert('RGB')).astype(int)
    idm=ids[...,0]+256*ids[...,1]
    names={x['id']:x['n'] for x in v['items']}
    info=json.load(open(f'/tmp/r3/out/{vid}-info.json'))
    return dict(v=v,fg=fg,idm=idm,names=names,info=info)
def project(info,p):
    L,R,B,T=info['box']; r=np.array(info['right']); u=np.array(info['up']); p=np.array(p)
    return ((p@r-L)/(R-L)*info['W'], (T-p@u)/(T-B)*info['H'])
def est_w(s,size=13,bold=True): return len(s)*size*(0.56 if bold else 0.5)
class Diagram:
    def __init__(s, did, W, H, title):
        s.did=did; s.W=W; s.H=H; s.title=title; s.layers=[]; s.labels=[]; s.extra_back=[]; s.extra=[]; s.defs=[]; s.css=[]; s.caps=[]; s.imgs=[]
    def place(s, layers, x, y, w, name, crop=None, bg=None, frame_class=None):
        """composite render layers (bottom->top) into one webp placed at x,y width w. returns a placement handle"""
        Ls=[load_layer(l,s.views) for l in layers]
        base=Image.new('RGBA',Ls[0]['fg'].size,(255,255,255,0))
        for L in Ls: base.alpha_composite(L['fg'].resize(base.size))
        W1,H1=Ls[0]['info']['W'],Ls[0]['info']['H']
        cx0,cy0,cx1,cy1=crop or (0,0,W1,H1)
        SS=base.size[0]/W1
        im=base.crop((int(cx0*SS),int(cy0*SS),int(cx1*SS),int(cy1*SS)))
        h=w*(cy1-cy0)/(cx1-cx0)
        pw=min(im.size[0], int(w*1.6)); im=im.resize((pw,int(pw*im.size[1]/im.size[0])),Image.LANCZOS)
        if bg is not None:
            b=Image.new('RGBA',im.size,bg); b.alpha_composite(im); im=b.convert('RGB')
        os.makedirs(f'{REPO}/data/images/zanatomy',exist_ok=True)
        im.save(f'{REPO}/data/images/zanatomy/{name}.webp',quality=80,method=6)
        P=dict(crop=(cx0,cy0,cx1,cy1),x=x,y=y,w=w,h=h,sx=w/(cx1-cx0),cx0=cx0,cy0=cy0,layers=Ls,name=name)
        s.imgs.append((P,frame_class))
        return P
    def px(s,P,pt):  # render pixel -> svg
        return (P['x']+(pt[0]-P['cx0'])*P['sx'], P['y']+(pt[1]-P['cy0'])*P['sx'])
    def p3(s,P,p,layer=0): return s.px(P,project(P['layers'][layer]['info'],p))
    def mask(s,P,names,layer):
        L=P['layers'][layer]; inv={}
        for k,n in L['names'].items(): inv.setdefault(n,[]).append(k)
        m=np.isin(L['idm'],[k for n in names for k in inv.get(n,[])])
        if P.get('crop'):
            cx0,cy0,cx1,cy1=P['crop']; w=np.zeros_like(m); w[int(cy0):int(cy1),int(cx0):int(cx1)]=1; m&=w.astype(bool)
        for U in P['layers'][layer+1:]: m&=(U['idm']==0)
        return m.astype(np.uint8)
    def label(s,P,text,names=None,layer=0,side='L',sub=None,anchor=None,reg=True,minarea=30,ay=None,pt3=None,pos=None,polys=None):
        regs=[]; a=None
        if names:
            m=s.mask(P,names,layer)
            # crop window
            cs,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
            cs=[c for c in cs if cv2.contourArea(c)>=minarea]
            if not cs: print('WARN no pixels',text); 
            for c in cs:
                c=cv2.approxPolyDP(c,1.2,True).reshape(-1,2)
                if len(c)<3: continue
                regs.append('M'+' L'.join(f'{a_[0]:.1f},{a_[1]:.1f}' for a_ in (s.px(P,(q[0]+.5,q[1]+.5)) for q in c))+' Z')
            if cs:
                big=np.zeros_like(m); cv2.drawContours(big,[max(cs,key=cv2.contourArea)],-1,1,-1); big&=m
                dt=cv2.distanceTransform(big,cv2.DIST_L2,3)
                if ay is not None:  # prefer anchor near given relative height
                    ys,xs=np.nonzero(big); 
                    t=ys.min()+(ys.max()-ys.min())*ay; dt=dt*np.exp(-((np.arange(m.shape[0])[:,None]-t)/(0.15*(ys.max()-ys.min()+1)))**2)
                yy,xx=np.unravel_index(np.argmax(dt),dt.shape); a=s.px(P,(xx+.5,yy+.5))
        if polys:
            for poly in polys: regs.append('M'+' L'.join(f'{q[0]:.1f},{q[1]:.1f}' for q in (s.px(P,pp) for pp in poly))+' Z')
        if pt3 is not None: a=s.p3(P,pt3,layer)
        if anchor is not None: a=s.px(P,anchor) if anchor[0]!='svg' else anchor[1]
        d=dict(text=text,sub=sub,a=a,side=side,regs=regs if reg else [])
        if pos: d['x'],d['y']=pos
        s.labels.append(d)
    def layout(s, lx, rx, top, bot, gap=34):
        for side,x in (('L',lx),('R',rx)):
            ls=sorted([l for l in s.labels if l['side']==side and 'y' not in l],key=lambda l:l['a'][1])
            ys=[]; 
            for l in ls:
                h=gap+(14 if l['sub'] else 0)
                y=max(l['a'][1], (ys[-1][0]+ys[-1][1]) if ys else top); ys.append((y,h))
            # push up if overflow
            for i in range(len(ys)-1,-1,-1):
                lim=bot if i==len(ys)-1 else ys[i+1][0]-ys[i][1]
                if ys[i][0]>lim: ys[i]=(lim,ys[i][1])
            for l,(y,h) in zip(ls,ys): l['y']=y; l['x']=x
    def svg(s, notes=''):
        o=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {s.W} {s.H}" font-family="{FONT}" font-size="13">',f'<title>{html.escape(s.title)}</title>',
           f'<style>{STYLE}{"".join(s.css)}</style>']
        if s.defs: o.append('<defs>'+''.join(s.defs)+'</defs>')
        o.append(f'<rect class="bg" width="{s.W}" height="{s.H}" fill="#fff"/>')
        o+=s.extra_back
        for P,fc in s.imgs:
            cl=f' class="{fc}"' if fc else ''
            o.append(f'<image{cl} href="data/images/zanatomy/{P["name"]}.webp" x="{P["x"]:.0f}" y="{P["y"]:.0f}" width="{P["w"]:.0f}" height="{P["h"]:.0f}"/>')
        o+=s.extra
        for l in s.labels:
            for r in l['regs']: o.append(f'<path class="reg" data-for="{html.escape(l["text"])}" d="{r}"/>')
        for l in s.labels:
            ax,ay=l['a']; x,y=l['x'],l['y']; L=l['side']=='L'
            if l['side']=='C':
                tw=max(est_w(l['text']),est_w(l['sub'] or '',12,False)); rh=25+(17 if l['sub'] else 0)
                g=[f'<g class="lbl" data-label="{html.escape(l["text"])}">']
                if l.get('lead',True): g.append(f'<path d="M{ax:.0f},{ay:.0f} L{x:.0f},{y:.0f}" stroke="#444" stroke-width="1.2" fill="none"/>')
                g+=[f'<rect x="{x-tw/2-6:.0f}" y="{y+8:.0f}" width="{tw+12:.0f}" height="{rh}" rx="6" fill="#fff" opacity=".9" stroke="#d8d1c7"/>',f'<circle class="dot" cx="{x:.0f}" cy="{y:.0f}" r="6"/>',f'<text x="{x:.0f}" y="{y+25:.0f}" text-anchor="middle" font-size="13">{html.escape(l["text"])}</text>']
                if l['sub']: g.append(f'<text class="sub" x="{x:.0f}" y="{y+42:.0f}" text-anchor="middle" font-size="12">{html.escape(l["sub"])}</text>')
                o.append(''.join(g)+'</g>'); continue
            tw=max(est_w(l['text']),est_w(l['sub'] or '',12,False))
            dx=x+(-6 if L else 6)
            rx0=(x-6-10-tw-6) if L else (x+6)
            rh=25+(17 if l['sub'] else 0)
            g=[f'<g class="lbl" data-label="{html.escape(l["text"])}">',f'<path d="M{ax:.0f},{ay:.0f} L{x:.0f},{y:.0f}" stroke="#444" stroke-width="1.2" fill="none"/>',
               f'<rect x="{(x-16-tw) if L else (x+6):.0f}" y="{y-15:.0f}" width="{tw+10:.0f}" height="{rh}" rx="6" fill="#fff" opacity=".9" stroke="#d8d1c7"/>',
               f'<circle class="dot" cx="{x:.0f}" cy="{y:.0f}" r="6"/>',
               f'<text x="{(x-10) if L else (x+10):.0f}" y="{y+4:.0f}" text-anchor="{"end" if L else "start"}" font-size="13">{html.escape(l["text"])}</text>']
            if l['sub']: g.append(f'<text class="sub" x="{(x-10) if L else (x+10):.0f}" y="{y+21:.0f}" text-anchor="{"end" if L else "start"}" font-size="12">{html.escape(l["sub"])}</text>')
            o.append(''.join(g)+'</g>')
        for (x,y,t,cls,anc) in s.caps:
            o.append(f'<text class="{cls}" x="{x}" y="{y}" text-anchor="{anc}" font-size="{13 if cls=="ttl" else 12}">{html.escape(t)}</text>')
        o.append('</svg>')
        return '\n'.join(o)+'\n'
    def write(s):
        open(f'{REPO}/data/diagrams/{s.did}.svg','w').write(s.svg())
