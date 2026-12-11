from compose import *
exec(open('rc.py').read().split("c,mn,mx")[0])
D=Diagram('kin-rotator-cuff',960,430,'Rotator cuff muscles (SITS)'); D.views=[]
Pb=D.place(['rc-back'],245,46,265,'rotator-cuff-back',crop=(90,0,600,500),bg=(255,255,255,255))
Pf=D.place(['rc-front'],505,46,265,'rotator-cuff-front',crop=(0,0,510,500),bg=(255,255,255,255))
D.label(Pb,'Supraspinatus',['Supraspinatus muscle.r'],0,'L',sub='starts abduction (first ~15 degrees)')
D.label(Pb,'Infraspinatus',['Infraspinatus muscle.r'],0,'L',sub='lateral (external) rotation',ay=0.25)
D.label(Pb,'Teres minor',['Teres minor muscle.r'],0,'L',sub='lateral (external) rotation',ay=0.75)
D.label(Pb,'Scapula',['Scapula.r'],0,'L',sub='shoulder blade',ay=0.85)
D.label(Pf,'Subscapularis',['Subscapularis muscle.r'],0,'R',sub='medial (internal) rotation')
D.label(Pf,'Humerus',['Humerus.r'],0,'R',sub='upper arm bone',ay=0.8)
D.layout(235,775,70,300,gap=50)
D.caps+= [(377,30,'Right shoulder, back view','ttl','middle'),(637,30,'Right shoulder, front view','ttl','middle'),
  (480,378,'SITS: supraspinatus, infraspinatus and teres minor attach to the greater tubercle; subscapularis to the lesser tubercle.','cap','middle'),
  (480,398,'Together they hold the head of the humerus in the shallow glenoid fossa.','cap','middle')]
D.write(); print('ok')
