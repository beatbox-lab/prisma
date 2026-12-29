# acabamento do gemeo so com dados: neblina do jogo pela distancia. acaba.py NOME ENTRADA.exr SAIDA.jpg [luz]
import sys,json,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from lugar import *
from cena3d import *
import OpenImageIO as o
J=json.load(open(PASTA+f'{sys.argv[1]}/materia.json',encoding='utf8',errors='replace'));P=[o.ImageBuf(sys.argv[2],i,0) for i in range(o.ImageBuf(sys.argv[2]).nsubimages)];T={}
for b in P:
    a=b.get_pixels(o.FLOAT)
    for i,x in enumerate(b.spec().channelnames):T[x]=a[...,i]
c=lambda *t:next(v for q in t for x,v in T.items() if x.endswith(q));I=np.nan_to_num(np.stack([c('Combined.R','.R'),c('Combined.G','.G'),c('Combined.B','.B')],-1));z=c('Depth.Z','Depth.V','.Z','.V','Z')*70
l=float(sys.argv[4]) if len(sys.argv)>4 else 1;ne,fa,pw,cl=J['nevoa'];C=np.array(J['ceu']);ceu=z>6e5;f=np.minimum(np.clip((z-ne)/(fa-ne),0,1)**pw,cl)*~ceu;cor=C[1]+(C[12]-C[1])*f[...,None]
G=np.clip(I*l,0,None);G=np.where(ceu[...,None],I,G);G=np.clip(G,0,1)**(1/2.2);G=G*(1-f[...,None])+cor*f[...,None];
q=(J.get('filtro') or {}).get('c')
if q:   # o filtro do jogo: saturacao, tinta, brilho e contraste em volta da claridade media
    sa,br,ct,ti=q[9:13];tc=np.array(q[13:16]);lu=(G@[.2125,.7154,.0721])[...,None];me=float(sys.argv[5]) if len(sys.argv)>5 else lu.mean();G=lu+(G-lu)*sa;G=G+(lu*tc-G)*ti;G=me+(G*br-me)*ct;print('media',round(float(lu.mean()),4))
grava(sys.argv[3],(np.clip(G,0,1)*255).astype('uint8'));print(G.shape,'mediana',np.median(G).round(3),'z',np.percentile(z,[5,50,95]).round())
