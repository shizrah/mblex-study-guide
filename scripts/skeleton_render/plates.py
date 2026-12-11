import json
R=json.load(open('regions.json'))
import os
P=os.path.join(os.environ['REPO'],'data/atlas/plates.json')
d=json.load(open(P))
CR="Rendered for this guide from BodyParts3D (© The Database Center for Life Science, CC BY-SA 2.1 Japan; meshes via the Kevin-Mattheus-Moerman/BodyParts3D mirror). Changes: lit and rendered as a 2D view{x}; bone outlines traced from the render. This image is shared under CC BY-SA 2.1 Japan."
META=[
 ('skel-front','Front','Full human skeleton seen from the front in anatomical position, rendered from a 3D model of a real adult skeleton.',', mandible closed'),
 ('skel-back','Back','Full human skeleton seen from behind, rendered from a 3D model of a real adult skeleton.',', mandible closed'),
 ('skull-front','Skull (front)','Skull seen from the front, with the hyoid bone below the jaw.',', mandible closed'),
 ('skull-side','Skull (side)','Left side of the skull, with the hyoid bone below the jaw.',', mandible closed'),
 ('skull-base','Skull (base)','Underside of the skull with the jaw removed: the hard palate, the vomer, the base of the sphenoid and temporal bones, and the occipital bone around the foramen magnum.',''),
 ('spine-side','Spine (side)','Vertebral column seen from the left side, showing the cervical, thoracic and lumbar curves and the sacrum. Intervertebral discs are shown in blue. The coccyx is not in the source model.',''),
 ('hand','Hand and wrist','Bones of the right hand and wrist seen from the palm side, with the ends of the radius and ulna.',''),
 ('foot','Foot','Bones of the right foot seen from above: tarsals, metatarsals and phalanges.',''),
]
old={p['id']:p for p in d['plates']}
new=[]
for pid,title,alt,x in META:
    r=R[pid]
    order=sorted(r['regions'],key=lambda k:-r['areas'][k])
    new.append({'id':pid,'system':'bones','title':title,'image':f'data/images/bodyparts3d/{pid}.webp','width':r['width'],'height':r['height'],'alt':alt,
      'credit':CR.format(x=x),'sources':[{'id':'bodyparts3d'}],
      'markers':{k:r['markers'][k] for k in order if r['markers'].get(k)},
      'regions':{k:r['regions'][k] for k in order if r['markers'].get(k)}})
rest=[p for p in d['plates'] if p['system']!='bones']
d['plates']=new+rest
d['_comment']=d['_comment'].rstrip()+" Optional regions: structure id to an SVG path (plate pixels) outlining it; the atlas uses them as bone-shaped hotspots and places markers as label anchors."
s=json.dumps(d,indent=1,ensure_ascii=False)
open(P,'w').write(s+'\n')
print(len(s))
