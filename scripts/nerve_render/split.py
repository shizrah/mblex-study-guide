"""Model fix-ups after export: the model's 'Olfactory nerve (I)' curve also holds the olfactory tract.
Keep only the short fila (the true olfactory nerve, through the cribriform plate) under that name and
move the long tract lines to 'Olfactory tract', which is drawn but never labelled."""
import json
P='geo/meta.json'; M=json.load(open(P))
if not any(m['name'].startswith('Olfactory tract') for m in M):
    for m in list(M):
        if m['name'].startswith('Olfactory nerve (I)'):
            fila,tract=[],[]
            for L in m['lines']:
                xs=[p[0] for p in L]; ys=[p[1] for p in L]; zs=[p[2] for p in L]
                vertical=(max(xs)-min(xs))<3 and (max(ys)-min(ys))<6 and (max(zs)-min(zs))>=5
                (fila if vertical else tract).append(L)
            m['lines']=fila
            M.append(dict(name='Olfactory tract'+m['name'][-2:],kind='nerve',lines=tract,colls=['Brain'],mat=[]))
            print(m['name'],len(fila),'fila',len(tract),'tract lines')
    json.dump(M,open(P,'w'))
