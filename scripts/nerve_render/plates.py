"""Write the nerve plates (regions, markers, image metadata) into data/atlas/plates.json."""
import json, os
R=json.load(open('regions.json'))
P=os.path.join(os.environ['REPO'],'data/atlas/plates.json')
d=json.load(open(P))
CR=("Rendered for this guide from the Z-Anatomy 3D model (Gauthier Kervyn and Marcin Zielinski, CC BY-SA 4.0), "
    "which builds on BodyParts3D (© The Database Center for Life Science, CC BY-SA 2.1 Japan). "
    "Changes: {x}nerves redrawn as tubes, lit and rendered as a 2D view; outlines traced from the render. This image is shared under CC BY-SA 4.0.")
GHOST='bones shown faded behind the nerves; '
META=[
 ('nrv-body','Whole body (front)','The nervous system seen from the front: brain, spinal cord and the peripheral nerves of both sides over a faded skeleton.',GHOST),
 ('nrv-body-back','Whole body (back)','The nervous system seen from behind: brain, spinal cord and the peripheral nerves of both sides over a faded skeleton.',GHOST),
 ('nrv-brain-side','Brain (side)','Left side of the brain: cerebrum, cerebellum and brainstem, with the top of the spinal cord.',''),
 ('nrv-brain-base','Brain (underside)','Underside of the brain with the stumps of the cranial nerves where they leave it. The olfactory tracts are shown pink; the short yellow olfactory nerve fibres sit at their front ends.','cranial nerves cut short near the brain; '),
 ('nrv-brain-mid','Brain (midline section)','Right half of the brain cut down the middle and seen from the inside: cerebrum, diencephalon, midbrain, pons, medulla, cerebellum and spinal cord.','brain cut at the midline; '),
 ('nrv-head','Head and neck','Left side of the head and neck with the skull faded: the brain, the cranial nerves to the face, tongue and neck, and the cervical spinal cord.',GHOST),
 ('nrv-brachial','Brachial plexus','Right brachial plexus seen from the front, from the neck to the armpit, with its branches to the shoulder, chest wall and arm.',GHOST),
 ('nrv-arm-front','Arm (front)','Nerves of the right upper limb seen from the front, palm forward.',GHOST),
 ('nrv-arm-back','Arm (back)','Nerves of the right upper limb seen from behind: the radial and axillary nerves and the nerves to the back of the shoulder.',GHOST),
 ('nrv-lumbar','Lumbar plexus (front)','Right lumbar plexus nerves seen from the front, from the lower spinal cord to the knee: iliohypogastric, ilioinguinal, genitofemoral, lateral femoral cutaneous, femoral, obturator and saphenous.',GHOST),
 ('nrv-leg-back','Hip and thigh (back)','Nerves of the right buttock and thigh seen from behind: gluteal nerves, the sciatic nerve and the posterior femoral cutaneous nerve.',GHOST),
 ('nrv-calf-back','Leg and foot (back)','Nerves of the right leg seen from behind, from the knee to the sole: tibial, common fibular and sural nerves.',GHOST),
 ('nrv-leg-front','Leg and foot (front)','Nerves of the right leg seen from the front: common, superficial and deep fibular nerves and the saphenous nerve.',GHOST),
 ('nrv-sympathetic','Spinal cord and sympathetic trunk','Thoracic and lumbar spine seen from the front and left: spinal cord, spinal nerve roots and ganglia, and the sympathetic trunk with its ganglia beside the vertebral bodies.',GHOST),
]
new=[]
for pid,title,alt,x in META:
    r=R[pid]; order=sorted(r['regions'],key=lambda k:-r['areas'][k])
    new.append({'id':pid,'system':'nerves','title':title,'image':f"data/images/zanatomy/{pid.replace('nrv-','')}.webp",'width':r['width'],'height':r['height'],'alt':alt,
      'credit':CR.format(x=x),'sources':[{'id':'z-anatomy'},{'id':'bodyparts3d'}],
      'markers':{k:r['markers'][k] for k in order if r['markers'].get(k)},
      'regions':{k:r['regions'][k] for k in order if r['markers'].get(k)}})
keep=[p for p in d['plates'] if p['system']!='nerves']
d['plates']=keep+new
s=json.dumps(d,indent=1,ensure_ascii=False); open(P,'w').write(s+'\n'); print(len(s)//1024,'KB plates.json')
