# junta os quadros de gemeo_cine em video: cine_monta.py NOME PASTA [QPS]  (neblina e filtro de cor do jogo; nada de foto)
import sys,json,glob,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from lugar import *
import numpy as np,OpenImageIO as o
from concurrent.futures import ThreadPoolExecutor
N,PA=sys.argv[1:3];D=PASTA+f'{N}/';J=json.load(open(D+'materia.json',encoding='utf8',errors='replace'));ne,fa,pw,cl=J['nevoa'];C=np.array(J['ceu'],'f4');q=J['filtro']['c'];sa,br,ct,ti=q[9:13];tc=np.array(q[13:16],'f4')
arq=sorted(glob.glob(f'{PA}/q*.exr'));os.makedirs(PA+'/png',exist_ok=True)
def abre(a):
    T={}
    for i in range(o.ImageBuf(a).nsubimages):
        b=o.ImageBuf(a,i,0);x=b.get_pixels(o.FLOAT)
        for j,k in enumerate(b.spec().channelnames):T[k]=x[...,j]
    c=lambda *t:next(v for s in t for k,v in T.items() if k.endswith(s));I=np.nan_to_num(np.stack([c('Combined.R','.R'),c('Combined.G','.G'),c('Combined.B','.B')],-1));z=c('Depth.Z','Depth.V','.Z')*70
    f=np.minimum(np.clip((z-ne)/(fa-ne),0,1)**pw,cl)*~(z>6e5);f=f[...,None];return np.clip(I,0,1)**(1/2.2)*(1-f)+(C[1]+(C[12]-C[1])*f)*f
W=np.array([.2125,.7154,.0721],'f4')
with ThreadPoolExecutor(6) as P:
    me=np.array(list(P.map(lambda a:float((abre(a)@W).mean()),arq)));k=np.hanning(27);k/=k.sum();ms=np.convolve(np.pad(me,13,mode='edge'),k,'valid')   # o olho do jogo se acostuma aos poucos
    def faz(i):
        G=abre(arq[i]);lu=(G@W)[...,None];G=lu+(G-lu)*sa;G=G+(lu*tc-G)*ti;G=ms[i]+(G*br-ms[i])*ct;x=(np.clip(G,0,1)*255+.5).astype('uint8');b=o.ImageBuf(o.ImageSpec(x.shape[1],x.shape[0],3,o.UINT8));b.set_pixels(o.ROI(),x);b.write(f'{PA}/png/{i:04d}.png')
    list(P.map(faz,range(len(arq))))
print(len(arq),'quadros, claridade',ms.min().round(3),ms.max().round(3))
