# junta os pedacos da ordem "mosaico NOME N": mosaico.py NOME N [LARGURA] -> cor.npy (0..1) e fundo.npy (distancia para a frente)
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from lugar import *
from cena3d import *
def junta(n,N=4,W=4800):
    b=Cena(n+'_base');c=b.j['camera'];F,U,R=(np.array(c[k],'f4') for k in('frente','cima','direita'));l,r,t,bo=c['tronco'][:4];H=W*9//16
    X=l+(np.arange(W,dtype='f4')+.5)/W*(r-l);Y=t+(np.arange(H,dtype='f4')+.5)/H*(bo-t);S=np.zeros((H,W,3),'f4');P=np.zeros((H,W),'f4');Z=np.zeros((H,W),'f4');M=np.zeros((H,W),'f4')
    for k in range(N*N):
        s=Cena(f'{n}_{k:02}');q=s.j['camera'];f,u,d=(np.array(q[a],'f4') for a in('frente','cima','direita'));L,Rr,T,B=q['tronco'][:4];im=s.cor().astype('f4')/255;z=np.asarray(s.z()[0],'f4');h,w=z.shape
        im=im**2.2;D=lambda e:F@e+X[None]*(R@e)+Y[:,None]*(U@e)
        g=D(f);x=D(d)/g;y=D(u)/g;px=(x-L)/(Rr-L)*w-.5;py=(y-T)/(B-T)*h-.5;ok=(g>0)&(px>2)&(px<w-3)&(py>2)&(py<h-3)
        ys,xs=np.where(ok.any(1))[0],np.where(ok.any(0))[0];Q=np.s_[ys[0]:ys[-1]+1,xs[0]:xs[-1]+1];px,py,g,ok=px[Q],py[Q],g[Q],ok[Q];px=np.clip(px,1,w-3);py=np.clip(py,1,h-3)
        ix,iy=np.floor(px).astype('i4'),np.floor(py).astype('i4');fx,fy=px-ix,py-iy;o=np.zeros(px.shape+(3,),'f4')
        cub=lambda a:(((-.5*a+1)*a-.5)*a,(1.5*a-2.5)*a*a+1,((-1.5*a+2)*a+.5)*a,(.5*a-.5)*a*a)
        cx,cy=cub(fx),cub(fy)
        for j in range(4):
            for i in range(4):o+=(cx[i]*cy[j])[...,None]*im[iy+j-1,ix+i-1]
        borda=np.minimum(np.minimum(px,w-1-px)/w,np.minimum(py,h-1-py)/h);p=np.where(ok,np.clip(borda/.10,0,1)**2*(3-2*np.clip(borda/.10,0,1))+1e-5,0).astype('f4')
        S[Q]+=np.clip(o,0,None)*p[...,None];P[Q]+=p;zz=z[np.round(py).astype(int),np.round(px).astype(int)]*g;m=p>M[Q];Z[Q]=np.where(m,zz,Z[Q]);M[Q]=np.maximum(M[Q],p)
    print('sem cobertura',float((P==0).mean()));return S/np.maximum(P,1e-9)[...,None],Z
if __name__=='__main__':
    n=sys.argv[1];C,Z=junta(n,int(sys.argv[2]),int(sys.argv[3]) if len(sys.argv)>3 else 4800);p=PASTA+f'{n}_base/';np.save(p+'cor.npy',C.astype('f2'));np.save(p+'fundo.npy',Z);v=(np.clip(C,0,1)**(1/2.2)*255).astype('uint8');grava(p+'junto.jpg',v);grava(p+'junto_p.jpg',v[::3,::3]);h,w=Z.shape;grava(p+'zoom.jpg',v[int(h*.44):int(h*.44)+1000,int(w*.38):int(w*.38)+1400]);print(v.shape,np.percentile(Z,[1,50,99]))
