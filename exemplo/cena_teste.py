# cria uma leitura de mentira (chao, tres blocos e uma placa que brilha), sem nenhum jogo. Mostra o formato minimo.
# python cena_teste.py  ->  PERCEPCAO/teste/{cena.json,materia.json,formas.bin,cine.bin,tex/0.dds}
import os,sys,json,struct,math,numpy as np
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','ferramentas'));from lugar import PASTA
D=PASTA+'teste/';os.makedirs(D+'tex',exist_ok=True)
# --- textura xadrez 64x64, RGBA de 8 bits (formato DXGI 28), num DDS com cabecalho DX10
W=64;t=np.zeros((W,W,4),'u1');x,y=np.meshgrid(np.arange(W),np.arange(W));t[...,:3]=np.where(((x//8+y//8)%2)[...,None],(190,170,140),(80,95,70));t[...,3]=255
h=[0x20534444,124,0x100f,W,W,W*4,1,1]+[0]*11+[32,4,0x30315844]+[0]*5+[0x1000]+[0]*4+[28,3,0,1,0];open(D+'tex/0.dds','wb').write(struct.pack('<37I',*h)+t.tobytes())
# --- uma caixa: 24 pontos de 20 bytes = posicao (3 float) + uv (2 meio-float) + normal (4 bytes)
def caixa(lx,ly,lz):
    P,U,N,T=[],[],[],[]
    for e in range(3):
        for s in(-1,1):
            n=np.zeros(3);n[e]=s;a=np.zeros(3);b=np.zeros(3);a[(e+1)%3]=1;b[(e+2)%3]=s;i=len(P)
            for u,v in((-1,-1),(1,-1),(1,1),(-1,1)):P.append((n+a*u+b*v)*(lx,ly,lz));U.append(((u+1)/2,(v+1)/2));N.append(n)
            T+=[i,i+1,i+2,i,i+2,i+3]
    v=np.zeros((24,20),'u1');v[:,:12]=np.array(P,'<f4').view('u1').reshape(24,12);v[:,12:16]=np.array(U,'<f2').view('u1').reshape(24,4);v[:,16:19]=np.round((np.array(N)+1)*127.5).astype('u1');return v.tobytes(),np.array(T,'<u2').tobytes()
# desc: tamanho/4 nos bits 0-3; posicao de cada atributo; bits 44+: tem ponto(1), uv(2), normal(8)
desc=5|(3<<8)|(4<<16)|((1|2|8)<<44)
B=b'';F=[]
for c in((2000,2000,10),(60,60,60),(40,40,120)):
    v,i=caixa(*c);a=len(B);B+=v;b=len(B);B+=i;F.append(dict(nv=24,nt=12,tam=20,desc=desc,v=[a,len(v)],t=[b,2],p=[0,0]))
open(D+'formas.bin','wb').write(B)
def peca(f,p,r,g=0,**k):
    c,s=math.cos(g),math.sin(g);return dict(dict(f=f,m=0,dono='teste',quem=0,some=1,classe='BSTriShape',pinta='BSLightingShaderProperty',bits=0,al=1,cor=0,uv=[0,0,1,1],tipo=0,brilho=[1,1,1,.5,40],R=[c,-s,0,s,c,0,0,0,1],p=p,s=1,bola=p+[r]),**k)
G=[peca(0,[0,0,-10],2900),peca(1,[-150,0,60],110,.5),peca(2,[120,80,120],140,.2),peca(1,[60,-160,60],110,1,acende=[.2,.6,1,1.5],bits=1<<22)]
json.dump(dict(ceu=[[.35,.5,.7]]*17,ambiente=[[.3,.33,.38]]*6,nevoa=[0,60000,.5,.8],sol=dict(para=[.5,.6,-.62],cor=[.9,.8,.65],fade=1),formas=F,moitas=[],texturas=[dict(nome='xadrez',w=W,h=W,fmt=28,cubo=1)],pecas=G,faiscas=[],perdidas={}),open(D+'materia.json','w'))
# --- camera: frente, cima, direita, e a abertura da lente
def olho(a):
    C=np.array([700*math.sin(a),-700*math.cos(a),330]);f=np.array([0,0,70])-C;f/=np.linalg.norm(f);d=np.cross(f,[0,0,1]);d/=np.linalg.norm(d);return C,f,np.cross(d,f),d
C,f,u,d=olho(0);json.dump(dict(camera=dict(pos=C.tolist(),frente=f.tolist(),cima=u.tolist(),direita=d.tolist(),tronco=[-.8,.8,.45,-.45,10,300000])),open(D+'cena.json','w'))
# --- movimento: 2 s, a camera anda em volta e um bloco sobe e desce
o=open(D+'cine.bin','wb')
for q in range(62):
    s=max(0,q-1)/30;C,f,u,d=olho(s*.4);o.write(b'Q'+struct.pack('<f',s)+np.r_[np.stack([f,u,d],1).ravel(),C,[-.8,.8,.45,-.45]].astype('<f4').tobytes())
    if q:o.write(b'L'+struct.pack('<i',1)+np.r_[np.array(G[1]['R']),[-150,0,60+40*abs(math.sin(s*3))]].astype('<f4').tobytes())
    o.write(b'E')
o.close();print('pronto:',D)
