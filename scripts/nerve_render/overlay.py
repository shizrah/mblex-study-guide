import json,os,re,sys,numpy as np,cv2
from PIL import Image
R=json.load(open('regions.json'))
for pid in sys.argv[1:]:
    r=R[pid]; im=cv2.cvtColor(np.array(Image.open(os.environ.get('REPO','.')+'/data/images/zanatomy/{pid[4:]}.webp').convert('RGB')),cv2.COLOR_RGB2BGR)
    rng=np.random.default_rng(3)
    for k,d in r['regions'].items():
        col=tuple(int(c) for c in rng.integers(30,220,3))
        for sub in re.findall(r'M[^Z]*Z',d):
            pts=np.array([[float(a) for a in p.split()] for p in re.split('[ML]',sub[:-1]) if p.strip()],np.int32)
            cv2.polylines(im,[pts],True,col,1)
        for x,y in r['markers'][k]:
            X,Y=int(x/100*r['width']),int(y/100*r['height']); cv2.circle(im,(X,Y),3,col,-1)
            cv2.putText(im,k[4:],(X+4,Y),cv2.FONT_HERSHEY_SIMPLEX,0.33,(0,0,0),1)
    cv2.imwrite(f'out/{pid}-ov.png',im)
