import json, re
M=json.load(open('geo/meta.json'))
BY={m['name']:m for m in M}
def base(n): return re.sub(r'\.(l|r)$','',n)
def side(n): return 'right' if n.endswith('.r') else 'left' if n.endswith('.l') else None
CN={'Olfactory nerve (I)':'nrv-cn-olfactory','Optic nerve (II)':'nrv-cn-optic','Oculomotor nerve (III)':'nrv-cn-oculomotor','Trochlear nerve (IV)':'nrv-cn-trochlear',
 'Trigeminal nerve (V)':'nrv-cn-trigeminal','Abducens nerve (VI)':'nrv-cn-abducens','Facial nerve (VII)':'nrv-cn-facial','Vestibulocochlear nerve (VIII)':'nrv-cn-vestibulocochlear',
 'Glossopharyngeal nerve (IX)':'nrv-cn-glossopharyngeal','Vagus nerve (X)':'nrv-cn-vagus','Accessory nerve (XI)':'nrv-cn-accessory','Hypoglossal nerve (XII)':'nrv-cn-hypoglossal'}
EXACT={
 # trigeminal branches
 'Inferior alveolar nerve':'nrv-cn-trigeminal','Mental nerve':'nrv-cn-trigeminal','Nerve to mylohyoid muscle':'nrv-cn-trigeminal','Buccal nerve':'nrv-cn-trigeminal',
 'Posterior division of mandibular nerve':'nrv-cn-trigeminal','Anterior division of mandibular nerve':'nrv-cn-trigeminal','Lingual nerve':'nrv-cn-trigeminal',
 'Maxillary nerve':'nrv-cn-trigeminal','Ophthalmic nerve':'nrv-cn-trigeminal','Meningeal branch of maxillary nerve':'nrv-cn-trigeminal',
 'Sensory root of trigeminal nerve':'nrv-cn-trigeminal','Motor root of trigeminal nerve':'nrv-cn-trigeminal',
 'Chorda tympani':'nrv-cn-facial','Vestibular nerve':'nrv-cn-vestibulocochlear','Cochlear nerve':'nrv-cn-vestibulocochlear',
 # brachial plexus proper
 'Roots of brachial plexus':'nrv-brachial-plexus','Superior trunk of brachial plexus':'nrv-brachial-plexus','Middle trunk of brachial plexus':'nrv-brachial-plexus','Inferior trunk of brachial plexus':'nrv-brachial-plexus',
 'Anterior division of superior trunk of brachial plexus':'nrv-brachial-plexus','Posterior division of superior trunk of brachial plexus':'nrv-brachial-plexus',
 'Anterior division of middle trunk of brachial plexus':'nrv-brachial-plexus','Posterior division of middle trunk of brachial plexus':'nrv-brachial-plexus',
 'Anterior division of inferior trunk of brachial plexus':'nrv-brachial-plexus','Posterior division of inferior trunk of brachial plexus':'nrv-brachial-plexus',
 'Posterior cord of brachial plexus':'nrv-brachial-plexus',
 'Dorsal scapular nerve':'nrv-dorsal-scapular','Long thoracic nerve':'nrv-long-thoracic','Suprascapular nerve':'nrv-suprascapular',
 'Superior subscapular nerve':'nrv-subscapular','Inferior subscapular nerve':'nrv-subscapular','Thoracodorsal nerve':'nrv-thoracodorsal',
 'Lateral pectoral nerve':'nrv-pectoral','Medial pectoral nerve':'nrv-pectoral',
 'Axillary nerve':'nrv-axillary','Muscular branches of axillary nerve':'nrv-axillary','Superior lateral brachial cutaneous nerve':'nrv-axillary',
 'Musculocutaneous nerve':'nrv-musculocutaneous','Lateral antebrachial cutaneous nerve':'nrv-musculocutaneous',
 'Radial nerve':'nrv-radial','Deep branch of radial nerve':'nrv-radial','Posterior interosseous nerve of forearm':'nrv-radial','Superficial branch of radial nerve':'nrv-radial',
 'Dorsal digital branches of radial nerve':'nrv-radial','Posterior antebrachial cutaneous nerve':'nrv-radial','Inferior lateral brachial cutaneous nerve':'nrv-radial','Muscular branches of radial nerve':'nrv-radial',
 'Median nerve':'nrv-median','Anterior interosseous nerve of forearm':'nrv-median','Palmar branch of median nerve':'nrv-median','Common palmar digital branches of median nerve':'nrv-median',
 'Proper palmar digital branches of median nerve':'nrv-median','Muscular branches of median nerve':'nrv-median','(Communicating branch of median nerve with ulnar nerve)':'nrv-median',
 'Ulnar nerve':'nrv-ulnar','Deep branch of ulnar nerve':'nrv-ulnar','Superficial branch of ulnar nerve':'nrv-ulnar','Dorsal branch of ulnar nerve':'nrv-ulnar','Palmar branch of ulnar nerve':'nrv-ulnar',
 'Dorsal digital branches of ulnar nerve':'nrv-ulnar','Common palmar digital branches of ulnar nerve':'nrv-ulnar','Proper palmar digital branches of ulnar nerve':'nrv-ulnar','Muscular branches of ulnar nerve':'nrv-ulnar',
 'Intercostal nerves':'nrv-intercostal','Iliohypogastric nerve':'nrv-iliohypogastric','Ilio-inguinal nerve':'nrv-ilioinguinal',
 'Genitofemoral nerve':'nrv-genitofemoral','Femoral branch of genitofemoral nerve':'nrv-genitofemoral','Genital branch of genitofemoral nerve':'nrv-genitofemoral',
 'Lateral femoral cutaneous nerve':'nrv-lateral-femoral-cutaneous',
 'Femoral nerve':'nrv-femoral','Anterior cutaneous branches of femoral nerve':'nrv-femoral',
 'Saphenous nerve':'nrv-saphenous','Infrapatellar branch of saphenous nerve':'nrv-saphenous','Medial crural cutaneous branches of saphenous nerve':'nrv-saphenous',
 'Obturator nerve':'nrv-obturator','Anterior branch of obturator nerve':'nrv-obturator','Posterior branch of obturator nerve':'nrv-obturator',
 'Superior gluteal nerve':'nrv-superior-gluteal','Sciatic nerve':'nrv-sciatic','Pudendal nerve':'nrv-pudendal',
 'Posterior femoral cutaneous nerve':'nrv-posterior-femoral-cutaneous','Anterior root of posterior femoral cutaneous nerve':'nrv-posterior-femoral-cutaneous','Posterior root of posterior femoral cutaneous nerve':'nrv-posterior-femoral-cutaneous',
 'Tibial nerve':'nrv-tibial','Medial plantar nerve':'nrv-tibial','Lateral plantar nerve':'nrv-tibial','Medial sural cutaneous nerve':'nrv-tibial',
 'Common plantar digital branches of medial plantar nerve':'nrv-tibial','Proper plantar digital branches of medial plantar nerve':'nrv-tibial',
 'Common plantar digital branches of lateral plantar nerve':'nrv-tibial','Proper plantar digital branches of lateral plantar nerve':'nrv-tibial',
 'Sural nerve':'nrv-sural',
 'Common fibular nerve':'nrv-common-fibular','Sural communicating branch of common fibular nerve':'nrv-common-fibular',
 'Superficial fibular nerve':'nrv-superficial-fibular','Medial dorsal cutaneous nerve of foot':'nrv-superficial-fibular','Intermediate dorsal cutaneous nerve of foot':'nrv-superficial-fibular','Dorsal digital branches of superficial fibular nerve':'nrv-superficial-fibular',
 'Deep fibular nerve':'nrv-deep-fibular','Muscular branches of deep fibular nerve':'nrv-deep-fibular','Dorsal digital branches of deep fibular nerve':'nrv-deep-fibular',
 'Sympathetic trunk':'nrv-sympathetic','Ganglia of sympathetic trunk':'nrv-sympathetic','Sympathetic nerves':'nrv-sympathetic',
 'Anterior root of spinal nerve':'nrv-spinal-nerves','Posterior root of spinal nerve':'nrv-spinal-nerves','Spinal ganglion':'nrv-spinal-nerves',
 # CNS
 'Base of peduncle':'nrv-midbrain','Interpeduncular fossa':'nrv-midbrain','Midbrain':'nrv-midbrain','Superior colliculus':'nrv-midbrain','Inferior colliculus':'nrv-midbrain','Aqueduct of midbrain':'nrv-midbrain',
 'Pons':'nrv-pons','Medulla oblongata':'nrv-medulla','Olive':'nrv-medulla','Pyramid of medulla oblongata':'nrv-medulla',
 'Thalamus':'nrv-diencephalon','Hypothalamus':'nrv-diencephalon','Habenula':'nrv-diencephalon','Stria medullaris thalami':'nrv-diencephalon','Lateral geniculate body':'nrv-diencephalon',
 'Medial geniculate body':'nrv-diencephalon','Mamillary body':'nrv-diencephalon','Posterior commissure':'nrv-diencephalon',
}
NONE={'Olfactory tract','Optic chiasm','Optic tract','Third ventricle','Fourth ventricle','Cauda equina','Medial brachial cutaneous nerve','Medial antebrachial cutaneous nerve',
 'Anterior branch of medial antebrachial cutaneous nerve','Posterior branch of medial antebrachial cutaneous nerve','Subclavian nerve','Nerve to piriformis muscle','Nerve to quadratus femoris muscle',
 'Choroid plexus','Lateral ventricle','Falx cerebri','Tentorium cerebelli','Spinal dura',"Central canal'"}
CORD_NAMES={'White matter of spinal cord','Gracile fasciculus','Cuneate fasciculus','Intermediomedial nucleus','Intermediolateral nucleus','Spinal reticular process','Lateral corticospinal tract','Rubrospinal tract','Lateral vestibulospinal tract','Medial reticulospinal tract','Anterior corticospinal tract','Anterior spinothalamic tract','Lateral spinothalamic tract','Posterolateral tract','Posterior spinocerebellar tract','Anterior spinocerebellar tract','Lateral intermediate substance','Posterior fasciculus proprius','Lateral fasciculus proprius','Posterior horn of spinal cord','Anterior fasciculus proprius','Anterior horn of spinal cord','Nucleus of accessory nerve','Tectospinal tract','Spinotectal tract','Medial vestibulospinal tract','Lateral reticulospinal tract','Central canal','Nucleus proprius'}
def sid(n):
    b=base(n); m=BY[n]
    if b in NONE: return None
    if b in CN: return CN[b]
    if b in EXACT: return EXACT[b]
    if b in CORD_NAMES: return 'nrv-spinal-cord'
    cs=m['colls']
    if 'Cerebellum' in cs and m['kind']=='cns': return 'nrv-cerebellum'
    if 'Brainstem' in cs: return 'nrv-brainstem-other'
    if 'Diencephalon' in cs: return 'nrv-diencephalon'
    if any(c in cs for c in ('Cerebrum','Telencephalon')): return 'nrv-cerebrum'
    return None
# groups
def kind(n): return BY[n]['kind']
ALL=[m['name'] for m in M]
BRAIN=[n for n in ALL if kind(n)=='cns' and sid(n) in ('nrv-cerebrum','nrv-cerebellum','nrv-diencephalon','nrv-midbrain','nrv-pons','nrv-medulla','nrv-brainstem-other')]
CORD=[n for n in ALL if kind(n)=='cns' and sid(n)=='nrv-spinal-cord']
NERVES=[n for n in ALL if kind(n)=='nerve' and n!="Central canal'" and 'Ciliary body' not in n]
GANG=[n for n in ALL if base(n) in ('Spinal ganglion','Ganglia of sympathetic trunk','Sensory root of trigeminal nerve','Motor root of trigeminal nerve','Cochlear nerve')]
BONES=[n for n in ALL if kind(n)=='bone' and not any(t in n for t in ('tooth','incisor','canine','molar','premolar','cells of ethmoid','Sinus of'))]
if __name__=='__main__':
    from collections import Counter
    print(Counter(sid(n) for n in NERVES+GANG))
    print([n for n in NERVES if sid(n) is None])
    print(len(BRAIN),len(CORD),Counter(sid(n) for n in BRAIN))
