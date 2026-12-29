# le cine.bin: quadros com camera, ossos, pecas, textura e faiscas
import numpy as np,struct
def le(arq):
    b=open(arq,'rb').read();i=0;Q=[];q=None;fl=lambda n:np.frombuffer(b,'<f4',n,i)
    while i<len(b):
        t=b[i:i+1];i+=1
        if t==b'Q':
            q=dict(t=struct.unpack_from('<f',b,i)[0],O={},L={},U={},F={},P=None);i+=4;q['cam']=fl(16);i+=64
        elif t in b'OF' :
            k,n=struct.unpack_from('<ii',b,i);i+=8;m=n*(12 if t==b'O' else 8);q[t.decode()][k]=fl(m).reshape(n,12 if t==b'O' else 8);i+=m*4
        elif t in b'LU':
            k=struct.unpack_from('<i',b,i)[0];i+=4;m=12 if t==b'L' else 4;q[t.decode()][k]=fl(m);i+=m*4
        elif t==b'E':Q.append(q)
        elif t==b'P':Q[-1]['P']=struct.unpack_from('<i',b,i)[0];i+=4
        else:raise ValueError((t,i))
    return Q
if __name__=='__main__':
    import sys,json,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from lugar import *
    D=PASTA+f'{sys.argv[1]}/';Q=le(D+'cine.bin');J=json.load(open(D+'materia.json',encoding='utf8',errors='replace'));T=np.array([q['t'] for q in Q])
    print('quadros',len(Q),'tempo',T[[0,1,-1]].round(2),'fps %.0f'%((len(Q)-1)/(T[-1]-T[1])),'maior buraco %.3f'%np.diff(T[1:]).max())
    a=np.array([q['cam'] for q in Q]);g=np.degrees(np.unwrap(np.arctan2(a[:,3],a[:,0])));print('camera giro',g[[0,1,-1]].round(1),'graus/s %.2f'%((g[-1]-g[1])/(T[-1]-T[1])),'pos',a[0,9:12].round(),a[-1,9:12].round(),'lente',a[0,12:].round(3))
    from collections import Counter
    for x in 'OLU':c=Counter(k for q in Q[1:] for k in q[x]);print(x,len(c),[(J['pecas'][k]['dono'][:18] if k<len(J['pecas']) else '?',n) for k,n in c.most_common(7)])
    print('F',sum(len(f) for f in Q[-1]['F'].values()),'fotos',sum(q['P'] is not None for q in Q))
