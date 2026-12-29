# gemeo_compara.py NOME montada.jpg saida.jpg : o que o programa montou x o que o jogo mostrou (so para conferir, nunca para montar)
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from lugar import *
from cena3d import *
import OpenImageIO as o
n,m,s=sys.argv[1:4];g=o.ImageBuf(m).get_pixels(o.UINT8)[...,:3];c=Cena(n);j=c.cor();H,W=g.shape[:2];y=((np.arange(H)+.5)*j.shape[0]/H).astype(int);x=((np.arange(W)+.5)*j.shape[1]/W).astype(int);j=j[y][:,x];grava(s,np.vstack([g,j])[::max(1,W//960),::max(1,W//960)]);e=m.replace('.jpg','.exr');z=None
for i in range(o.ImageBuf(e).nsubimages):
    b=o.ImageBuf(e,i,0)
    if 'ViewLayer.Depth.Z' in b.spec().channelnames:z=b.get_pixels(o.FLOAT)[...,0]*70
q=np.asarray(c.z()[0])[y][:,x];r=np.abs(np.log(np.clip(z,1,3e5)/np.clip(q,1,3e5)));hud=(np.arange(H)[:,None]>H*.09);ceu=q>2.5e5;ok=(r<.05)|(ceu&(z>2.5e5))
print('forma certa na tela toda %.0f%%'%(100*ok[hud[:,0]].mean()))
for a,k in(('ate 20 m',q<1400),('20 a 200 m',(q>=1400)&(q<14000)),('longe',(q>=14000)&~ceu),('ceu',ceu)):
    k=k&hud
    if k.any():print(f'  {a}: {100*k.mean():.0f}% da tela, forma certa {100*ok[k].mean():.0f}%, falta {100*(z[k]>q[k]*1.05).mean():.0f}%, sobra {100*(z[k]<q[k]*.95).mean():.0f}%, cor programa {np.median(g[k],0).astype(int)} jogo {np.median(j[k],0).astype(int)}')
gl,jl=(a[hud[:,0]].astype('f4')@[.2126,.7152,.0722] for a in(g,j));b=lambda a:a[:a.shape[0]//12*12,:a.shape[1]//12*12].reshape(a.shape[0]//12,12,-1,12).mean((1,3));A,B=b(gl),b(jl);print('desenho de luz e sombra parecido: %.2f (1 = igual)'%np.corrcoef(A.ravel(),B.ravel())[0,1],'| contraste programa %.0f jogo %.0f'%(gl.std(),jl.std()))
