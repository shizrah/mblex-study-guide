"""Write the deep-muscle plates and the pelvis and ossicle bone plates into data/atlas/plates.json."""
import json, os
R=json.load(open('regions.json'))
P=os.path.join(os.environ['REPO'],'data/atlas/plates.json')
d=json.load(open(P))
CR=("Rendered for this guide from the Z-Anatomy 3D model (Gauthier Kervyn and Marcin Zielinski, CC BY-SA 4.0), "
    "which builds on BodyParts3D (© The Database Center for Life Science, CC BY-SA 2.1 Japan). "
    "Changes: {x}lit and rendered as a 2D view; outlines traced from the render. This image is shared under CC BY-SA 4.0.")
G='overlying muscles removed and bones shown faded behind the muscles; '
META=[
 ('mus-deep-back','muscles','Deep back','The back with the trapezius, latissimus dorsi and rhomboids removed. Left side: erector spinae, levator scapulae and the rotator cuff muscles behind the scapula. Right side: multifidus and quadratus lumborum under the erector spinae.',G),
 ('mus-shoulder-front','muscles','Shoulder (front, ribs removed)','Right shoulder from the front with the rib cage left out so the front of the scapula shows: subscapularis, coracobrachialis, pectoralis minor, supraspinatus and biceps brachii.','rib cage left out; '),
 ('mus-forearm-back','muscles','Forearm extensors (back)','Back of the right forearm: anconeus, wrist extensors, extensor digitorum and the three thumb muscles that cross the back of the wrist.',G),
 ('mus-forearm-deep','muscles','Deep forearm (front)','Front of the right forearm with the superficial flexors removed: flexor digitorum profundus, flexor pollicis longus, pronator quadratus, supinator and brachialis.',G),
 ('mus-hand-palm','muscles','Hand muscles (palm)','Palm of the right hand with the tendons removed: thenar muscles of the thumb, adductor pollicis, abductor digiti minimi and the interossei between the metacarpals.',G),
 ('mus-hand-back','muscles','Hand muscles (back)','Back of the right hand: dorsal interossei between the metacarpals.',G),
 ('mus-jaw','muscles','Pterygoid muscles','Right side of the skull, with the medial and lateral pterygoid muscles drawn over the faded mandible and cheekbone that cover them.','masseter and temporalis removed; bones shown faded behind the muscles; '),
 ('mus-neck-side','muscles','Neck (side, deep)','Left side of the neck with the sternocleidomastoid and trapezius removed: scalenes, levator scapulae and splenius capitis.',G),
 ('mus-trunk-deep','muscles','Deep trunk (front)','Trunk from the front with the organs removed. Left side: transversus abdominis and internal intercostals. Middle: the diaphragm. Right side: psoas major, iliacus and quadratus lumborum on the back wall.',G),
 ('mus-hip-deep','muscles','Deep hip (back)','Right hip from behind with the gluteus maximus and medius removed: gluteus minimus, piriformis, gemelli, obturator internus, obturator externus and quadratus femoris.',G),
 ('mus-thigh-deep','muscles','Deep thigh (front)','Front of the right thigh with the rectus femoris, sartorius, pectineus and adductor longus removed: vastus intermedius, the other vasti, adductor brevis, adductor magnus, obturator externus and iliopsoas.',G),
 ('mus-calf-deep','muscles','Deep calf (back)','Back of the right leg with the gastrocnemius and soleus removed: plantaris, popliteus, tibialis posterior, flexor digitorum longus and flexor hallucis longus.',G),
 ('mus-leg-side','muscles','Leg (outer side)','Outer side of the right leg: fibularis longus and brevis, tibialis anterior, extensor digitorum longus, soleus and gastrocnemius.','bones shown faded behind the muscles; '),
 ('bone-pelvis-back','bones','Pelvis (back)','Pelvis seen from behind: lumbar vertebrae, sacrum, coccyx, both hip bones and the tops of the femurs.',''),
 ('bone-ossicles','bones','Ear ossicles (enlarged)','The three ossicles of the right middle ear, greatly enlarged and seen from the front: malleus, incus and stapes. Together they are smaller than a fingernail.','enlarged; '),
]
new=[]
for pid,sysid,title,alt,x in META:
    r=R[pid]; order=sorted(r['regions'],key=lambda k:-r['areas'][k])
    new.append({'id':pid,'system':sysid,'title':title,'image':f"data/images/zanatomy/{pid}.webp",'width':r['width'],'height':r['height'],'alt':alt,
      'credit':CR.format(x=x),'sources':[{'id':'z-anatomy'},{'id':'bodyparts3d'}],
      'markers':{k:r['markers'][k] for k in order if r['markers'].get(k)},
      'regions':{k:r['regions'][k] for k in order if r['markers'].get(k)}})
ids={p['id'] for p in new}
keep=[p for p in d['plates'] if p['id'] not in ids]
# keep each system's plates together: insert after the last plate of that system
out=[]
for s in ('bones','muscles','nerves'):
    out+= [p for p in keep if p['system']==s]+[p for p in new if p['system']==s]
d['plates']=out
s=json.dumps(d,indent=1,ensure_ascii=False); open(P,'w').write(s+'\n'); print(len(s)//1024,'KB plates.json')
