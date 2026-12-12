"""Map Z-Anatomy muscle object names (Terminologia Anatomica) to atlas muscle ids (mus-*)."""
import json, re, os
GEO=os.environ.get('GEO','geo')
M=json.load(open(GEO+'/meta.json'))
BY={m['name']:m for m in M}
def base(n): return re.sub(r'\.(l|r)$','',n)
EXACT={
 'Frontalis muscle':'mus-occipitofrontalis','Occipitalis muscle':'mus-occipitofrontalis','Epicranial aponeurosis':'mus-occipitofrontalis',
 'Orbital part of orbicularis oculi':'mus-orbicularis-oculi','Palpebral part of orbicularis oculi':'mus-orbicularis-oculi',
 'Orbicularis oris muscle':'mus-orbicularis-oris','Bucinator':'mus-buccinator','Zygomaticus major muscle':'mus-zygomaticus-major','Platysma':'mus-platysma',
 'Deep part of masseter':'mus-masseter','Superficial part of masseter':'mus-masseter','Temporalis muscle':'mus-temporalis',
 'Medial pterygoid muscle':'mus-medial-pterygoid','Inferior head of lateral pterygoid muscle':'mus-lateral-pterygoid','Superior head of lateral pterygoid muscle':'mus-lateral-pterygoid',
 'Sternocleidomastoid muscle':'mus-sternocleidomastoid','Scalenus anterior muscle':'mus-scalenes','Scalenus medius muscle':'mus-scalenes','Scalenus posterior muscle':'mus-scalenes',
 'Splenius capitis muscle':'mus-splenius-capitis','Levator scapulae':'mus-levator-scapulae',
 'Descending part of trapezius muscle':'mus-trapezius','Transverse part of trapezius muscle':'mus-trapezius','Ascending part of trapezius muscle':'mus-trapezius',
 'Rhomboid major muscle':'mus-rhomboid-major','Rhomboid minor muscle':'mus-rhomboid-minor','Serratus anterior muscle':'mus-serratus-anterior',
 'Pectoralis minor muscle':'mus-pectoralis-minor','Subclavius muscle':'mus-subclavius',
 'Clavicular head of pectoralis major muscle':'mus-pectoralis-major','Sternocostal head of pectoralis major muscle':'mus-pectoralis-major','(Abdominal part of pectoralis major muscle)':'mus-pectoralis-major',
 'Latissimus dorsi muscle':'mus-latissimus-dorsi',
 'Acromial part of deltoid muscle':'mus-deltoid','Clavicular part of deltoid muscle':'mus-deltoid','Scapular spinal part of deltoid muscle':'mus-deltoid',
 'Supraspinatus muscle':'mus-supraspinatus','Infraspinatus muscle':'mus-infraspinatus','Teres minor muscle':'mus-teres-minor','Subscapularis muscle':'mus-subscapularis',
 'Teres major muscle':'mus-teres-major','Coracobrachialis muscle':'mus-coracobrachialis',
 'Long head of biceps brachii':'mus-biceps-brachii','Short head of biceps brachii':'mus-biceps-brachii','Brachialis muscle':'mus-brachialis','Brachioradialis muscle':'mus-brachioradialis',
 'Lateral head of triceps brachii':'mus-triceps-brachii','Long head of triceps brachii':'mus-triceps-brachii','Medial head of triceps brachii':'mus-triceps-brachii',
 'Anconeus muscle':'mus-anconeus','Deep head of pronator teres':'mus-pronator-teres','Superficial head of pronator teres':'mus-pronator-teres','Pronator quadratus':'mus-pronator-quadratus',
 'Flexor carpi radialis':'mus-flexor-carpi-radialis','Palmaris longus muscle':'mus-palmaris-longus',
 'Humeral head of flexor carpi ulnaris':'mus-flexor-carpi-ulnaris','Ulnar head of flexor carpi ulnaris':'mus-flexor-carpi-ulnaris',
 'Humero-ulnar head of flexor digitorum superficialis':'mus-flexor-digitorum-superficialis','Radial head of flexor digitorum superficialis':'mus-flexor-digitorum-superficialis',
 'Flexor digitorum profundus':'mus-flexor-digitorum-profundus','Flexor pollicis longus':'mus-flexor-pollicis-longus','Supinator':'mus-supinator',
 'Extensor carpi radialis longus':'mus-extensor-carpi-radialis-longus','Extensor carpi radialis brevis':'mus-extensor-carpi-radialis-brevis','Extensor digitorum':'mus-extensor-digitorum',
 'Humeral head of extensor carpi ulnaris':'mus-extensor-carpi-ulnaris','Ulnar head of extensor carpi ulnaris':'mus-extensor-carpi-ulnaris',
 'Abductor pollicis longus':'mus-abductor-pollicis-longus','Extensor pollicis brevis':'mus-extensor-pollicis-brevis','Extensor pollicis longus':'mus-extensor-pollicis-longus',
 'Abductor pollicis brevis':'mus-abductor-pollicis-brevis','Deep head of flexor pollicis brevis':'mus-flexor-pollicis-brevis','Superficial head of flexor pollicis brevis':'mus-flexor-pollicis-brevis',
 'Opponens pollicis muscle':'mus-opponens-pollicis','Oblique head of adductor pollicis':'mus-adductor-pollicis','Transverse head of adductor pollicis':'mus-adductor-pollicis',
 'Abductor digiti minimi of hand':'mus-abductor-digiti-minimi-hand','Lumbrical muscles of hand':'mus-lumbricals-hand',
 'Dorsal interossei muscles of hand':'mus-dorsal-interossei-hand','Palmar interossei muscles':'mus-palmar-interossei',
 'Diaphragm':'mus-diaphragm','External intercostal muscles':'mus-external-intercostals','Internal intercostal muscles':'mus-internal-intercostals',
 'Rectus abdominis muscle':'mus-rectus-abdominis','External abdominal oblique muscle':'mus-external-oblique','Internal abdominal oblique muscle':'mus-internal-oblique',
 'Transversus abdominis muscle':'mus-transversus-abdominis',
 'Iliocostalis colli muscle':'mus-erector-spinae','Iliocostalis lumborum muscle':'mus-erector-spinae','Iliocostalis thoracis muscle':'mus-erector-spinae',
 'Longissimus capitis muscle':'mus-erector-spinae','Longissimus colli muscle':'mus-erector-spinae','Longissimus thoracis muscle':'mus-erector-spinae',
 'Spinalis capitis muscle':'mus-erector-spinae','Spinalis colli muscle':'mus-erector-spinae','Spinalis thoracis muscle':'mus-erector-spinae',
 'Multifidus colli muscle':'mus-multifidus','Multifidus lumborum muscle':'mus-multifidus','Multifidus thoracis muscle':'mus-multifidus',
 'Quadratus lumborum muscle':'mus-quadratus-lumborum','Psoas major':'mus-psoas-major','Iliacus muscle':'mus-iliacus',
 'Gluteus maximus muscle':'mus-gluteus-maximus','Gluteus medius muscle':'mus-gluteus-medius','Gluteus minimus muscle':'mus-gluteus-minimus','Tensor fasciae latae':'mus-tensor-fasciae-latae',
 'Piriformis muscle':'mus-piriformis','Superior gemellus muscle':'mus-superior-gemellus','Obturator internus':'mus-obturator-internus','Inferior gemellus muscle':'mus-inferior-gemellus',
 'Quadratus femoris muscle':'mus-quadratus-femoris','Obturator externus':'mus-obturator-externus','Sartorius muscle':'mus-sartorius','Rectus femoris muscle':'mus-rectus-femoris',
 'Vastus lateralis muscle':'mus-vastus-lateralis','Vastus medialis muscle':'mus-vastus-medialis','Vastus intermedius muscle':'mus-vastus-intermedius',
 'Pectineus muscle':'mus-pectineus','Adductor longus':'mus-adductor-longus','Adductor brevis':'mus-adductor-brevis','Adductor magnus':'mus-adductor-magnus','(Adductor minimus)':'mus-adductor-magnus',
 'Gracilis muscle':'mus-gracilis','Long head of biceps femoris':'mus-biceps-femoris','Short head of biceps femoris':'mus-biceps-femoris',
 'Semitendinosus muscle':'mus-semitendinosus','Semimembranosus muscle':'mus-semimembranosus','Tibialis anterior muscle':'mus-tibialis-anterior',
 'Extensor digitorum longus':'mus-extensor-digitorum-longus','Extensor hallucis longus':'mus-extensor-hallucis-longus','Fibularis longus muscle':'mus-fibularis-longus',
 'Fibularis brevis muscle':'mus-fibularis-brevis','Lateral head of gastrocnemius':'mus-gastrocnemius','Medial head of gastrocnemius':'mus-gastrocnemius','Soleus muscle':'mus-soleus',
 'Plantaris muscle':'mus-plantaris','Popliteus muscle':'mus-popliteus','Tibialis posterior muscle':'mus-tibialis-posterior','Flexor digitorum longus':'mus-flexor-digitorum-longus',
 'Flexor hallucis longus':'mus-flexor-hallucis-longus',
}
def sid(n): return EXACT.get(base(n))
ALL=[m['name'] for m in M]
MUS=[n for n in ALL if BY[n]['kind']=='muscle']
BONES=[n for n in ALL if BY[n]['kind']=='bone' and not any(t in n for t in ('tooth','incisor','canine','molar','premolar','cells of ethmoid','Sinus of'))]
if __name__=='__main__':
    ids={x['id'] for x in json.load(open(os.path.join(os.environ['REPO'],'data/atlas/muscles.json')))['items']}
    got={sid(n) for n in MUS}
    print('unmapped atlas ids',sorted(ids-got)); print('bad',sorted(got-ids-{None}))
