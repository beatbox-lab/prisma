# le um instante gravado por "sente" e refaz a cena em 3D. usado por percebe.py
import json,os,numpy as np
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lugar import PASTA
S=PASTA
def texto(a):   # nomes em utf8 ou no alfabeto antigo do Windows, linha por linha
    def u(l):
        try:return l.decode('utf8')
        except UnicodeDecodeError:return l.decode('cp1252','replace')
    return '\n'.join(u(l) for l in open(a,'rb').read().split(b'\n'))
def bmp(a):
    d=open(a,'rb').read();W,H=np.frombuffer(d,'<i4',2,18);L=(W*3+3)&~3
    return np.frombuffer(d,'u1',L*H,54).reshape(H,L)[::-1,:W*3].reshape(H,W,3)[...,::-1]
class Cena:
    def __init__(s,n):
        s.n=n;d=S+n+'/';s.d=d;s.j=json.loads(texto(d+'cena.json'));c=s.j['camera'];s.C=np.array(c['pos']);s.F,s.U,s.D=(np.array(c[k]) for k in('frente','cima','direita'));s.T=c['tronco'];s.eu=np.array(s.j['eu']['pos'])
        s.gx,s.gy,s.ne,s.nm,s.passo,s.topo=s.j['grade']
    def cor(s):return bmp(s.d+'cor.bmp')
    def raios(s,q):
        a=np.fromfile(s.d+f'raios_{q}.bin',np.dtype([('d','f4'),('n','f4',3),('quem','u4'),('cam','u4')]));return a
    def z(s):   # distancia para a frente, em unidades do jogo (70 = 1 m)
        W,H=map(int,s.j['fundo'].split()[0].split('x'));d=np.fromfile(s.d+'fundo.bin','f4').reshape(H,W);n,f=s.T[4],s.T[5];return n*f/np.maximum(f-d.astype('f8')*(f-n),1e-6),d
    def pontos(s,pula=2,longe=9000):   # cada ponto da tela no lugar certo do mundo, com a cor
        z,d=s.z();H,W=z.shape;y,x=np.mgrid[0:H:pula,0:W:pula];q=z[::pula,::pula];l,r,t,b=s.T[:4];a=l+(r-l)*(x+.5)/W;v=t+(b-t)*(y+.5)/H
        P=s.C+q[...,None]*(s.F+v[...,None]*s.U+a[...,None]*s.D);c=s.cor();c=c[(y*c.shape[0]//H),(x*c.shape[1]//W)];m=(q<longe)&~((y<.045*H)&(np.abs(x/W-.5)<.17))   # sem a bussola do jogo
        # beirada: a cor ali mistura o que esta atras (ceu nos galhos). so fica quem tem vizinhos na mesma distancia
        Z=z;viz=[np.abs(np.roll(Z,s_,a_)-Z)<.03*Z+4 for s_,a_ in((1,0),(-1,0),(1,1),(-1,1))];m&=(sum(viz)>=3)[::pula,::pula];return P[m],c[m]
    def tela(s,P):   # onde um ponto do mundo aparece na tela
        v=np.asarray(P)-s.C;z=v@s.F;l,r,t,b=s.T[:4];k=np.maximum(z,1e-3);return (v@s.D/k-l)/(r-l),(v@s.U/k-t)/(b-t),z
    def malha(s):return np.fromfile(s.d+'pontos.bin','f4').reshape(-1,3),np.fromfile(s.d+'faces.bin','u4').reshape(-1,3),s.j['malhas']
def olha(P,c,olho,alvo,W=1280,H=720,campo=65,ponto=2,fundo=(18,20,26)):   # desenha a nuvem de pontos de qualquer lugar
    olho=np.asarray(olho,float);f=np.asarray(alvo,float)-olho;f/=np.linalg.norm(f);up=np.array([0,0,1.]) if abs(f[2])<.98 else np.array([0,1.,0]);r=np.cross(f,up);r/=np.linalg.norm(r);u=np.cross(r,f)
    k=W/2/np.tan(np.radians(campo/2));v=P-olho;z=v@f;m=z>8;v,z,c=v[m],z[m],c[m];x=(W/2+k*(v@r)/z).astype(int);y=(H/2-k*(v@u)/z).astype(int);im=np.zeros((H,W,3),'u1')+np.array(fundo,'u1');o=np.argsort(-z);x,y,c=x[o],y[o],c[o]
    for dy in range(ponto):
        for dx in range(ponto):
            X,Y=x+dx,y+dy;m=(X>=0)&(X<W)&(Y>=0)&(Y<H);im[Y[m],X[m]]=c[m]   # o de perto escreve por ultimo
    return im
def grava(a,im):
    import OpenImageIO as o;im=np.ascontiguousarray(im.astype('u1'));b=o.ImageBuf(o.ImageSpec(im.shape[1],im.shape[0],3,o.UINT8));b.set_pixels(o.ROI(),im);b.write(a)
