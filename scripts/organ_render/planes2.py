exec(open('body.py').read())
c=np.array([0,-10,880.0])
PL=[dict(p=c.tolist(),n=[1,0,0],u=[0,0,1],w=1880,h=380,c=0x3f6fb5,ec=0x2c4f86,o=0.30,id=900),
    dict(p=c.tolist(),n=[0,1,0],u=[0,0,1],w=1880,h=760,c=0x2e9a7a,ec=0x1f6e57,o=0.26,id=901),
    dict(p=[0,-10,1010.0],n=[0,0,1],u=[1,0,0],w=760,h=380,c=0xd9772b,ec=0xa85a1f,o=0.30,id=902)]
V=[dict(id='planes',dir=[0.62,1,-0.42],up=[0,0,1],width=640,items=ecorche(),planes=PL,pad=0.16,ao=10)]
save(V)
