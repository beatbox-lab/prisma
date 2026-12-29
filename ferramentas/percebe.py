# os sentidos do Claude no Skyrim: le o que o robo gravou com "sente" e "filma" e conta em palavras e imagens.
# uso: percebe.py ve NOME | move NOME | refaz SAIDA NOME... | compara A B | vaza FILME_CHAO FILME_AR
import sys,json,os,numpy as np;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cena3d import *
M=70.0
def lado(c,v):   # direcao em relacao ao personagem, em palavras
    a=np.degrees(np.arctan2(v[0],v[1])-c.j['eu']['rumo']);a=(a+180)%360-180;return ['frente','frente-direita','direita','atras-direita','atras','atras-esquerda','esquerda','frente-esquerda'][int(((a+22.5)%360)//45)]
def visto(c,q):   # aparece na camera sem nada na frente?
    if 'bola' not in q:return None
    x,y,z=c.tela(np.array(q['bola'][:3]));
    if z<=0 or not(0<x<1 and 0<y<1):return False
    H,W=c._z.shape;r=max(2,int(q['bola'][3]/z*W/(c.T[1]-c.T[0])/2));X,Y=int(x*W),int(y*H);b=c._z[max(0,Y-r):Y+r:3,max(0,X-r):X+r:3];return bool(b.size and (np.abs(b-z)<q['bola'][3]*1.2).any())
def ve(n):
    c=Cena(n);j=c.j;z,d=c.z();c._z=z;cor=c.cor().astype('f4');L=cor@np.array([.2126,.7152,.0722]);e=j['eu'];R=[];p=lambda *a:print(*a)
    p(f"== {n}: {'dentro' if j['dentro'] else 'fora'} {j['celula']} {j['hora']:.1f}h | vida {e['vida']} vigor {e['vigor']} | voo {e['voo']} flutua {e['flutua']} arma {e['arma']} luta {e['luta']}")
    esc=100*(L<6).mean();est=100*(cor.min(-1)>250).mean();ceu=100*(d>=.99999).mean();p(f"VISAO  brilho mediano {np.median(L):.0f}/255, escuro total {esc:.0f}%, branco estourado {est:.1f}%, ceu {ceu:.0f}%, contraste {np.percentile(L,95)-np.percentile(L,5):.0f}")
    q=z[(d<.99999)];p(f"  distancia: perto {np.percentile(q,5)/M:.1f} m, meio {np.median(q)/M:.1f} m, longe {np.percentile(q,95)/M:.0f} m")
    G=c.raios('camera').reshape(c.gy,c.gx);v=np.stack(np.meshgrid((np.arange(c.gx)+.5)/c.gx,(np.arange(c.gy)+.5)/c.gy),-1);l,r,t,b=c.T[:4];k=c.F+(t+(b-t)*v[...,1:])*c.U+(l+(r-l)*v[...,:1])*c.D;k/=np.linalg.norm(k,axis=-1,keepdims=True);zr=G['d']*(k@c.F);H,W=z.shape;zd=z[(v[...,1]*H).astype(int),(v[...,0]*W).astype(int)]
    m=(G['d']>0)&(zd<11000);dif=(zr-zd)[m];p(f"  parede invisivel ou enfeite sem corpo: olho e tato concordam em {100*(np.abs(dif)<.06*zd[m]+12).mean():.0f}% dos pontos ({m.sum()})")
    V=c.raios('volta');i=np.arange(c.ne);zz=1-2*(i+.5)/c.ne;rr=np.sqrt(1-zz**2);a=i*2.39996323;K=np.stack([rr*np.cos(a),rr*np.sin(a),zz],1);h=(V['d']>0);p('TATO A DISTANCIA (do peito)  '+', '.join(f"{nome} {V['d'][s&h].min()/M:.1f} m" if (s&h).any() else f"{nome} livre" for nome,s in(('chao',zz<-.9),('teto',zz>.9),*[(w,(np.abs(zz)<.3)&np.array([lado(c,u)==w for u in K])) for w in('frente','direita','atras','esquerda')])))
    Z=c.raios('chao').reshape(c.nm,c.nm);alt=np.where(Z['d']>=0,c.eu[2]+c.topo-Z['d'],np.nan);g=c.nm//2;p(f"  chao sob os pes a {(c.eu[2]-alt[g,g])/M:+.2f} m; em volta (3 m) desnivel {(np.nanmax(alt[g-4:g+5,g-4:g+5])-np.nanmin(alt[g-4:g+5,g-4:g+5]))/M:.1f} m")
    C=j['coisas'];
    for q in C:q['dist']=np.linalg.norm(np.array(q['pos'])-c.eu)/M
    C.sort(key=lambda q:q['dist']);p(f"COISAS  {len(C)} em volta");nomes=lambda q:q['nome'] or q['modelo'].split('\\')[-1].split('/')[-1] or q['tipo']
    A=[q for q in C if 'vida' in q];
    for q in A[:8]:p(f"  ser: {nomes(q)} a {q['dist']:.1f} m {lado(c,np.array(q['pos'])-c.eu)}, vida {q['vida']:.0f}{' MORTO' if q['morto'] else ''}{' INIMIGO' if q['inimigo'] else ''}{', a vista' if visto(c,q) else ''}")
    vis=[q for q in C if 'vida' not in q and not any(k in q['modelo'].lower() for k in('roadchunk','shrub','thicket','grass','marker')) and visto(c,q)];p('  a vista: '+', '.join(f"{nomes(q)} {q['dist']:.0f}m" for q in vis[:14]))
    Lz=sorted(j['luzes'],key=lambda q:np.linalg.norm(np.array(q[0])-c.eu));p(f"LUZ  {len(Lz)} lampadas"+''.join(f" | {np.linalg.norm(np.array(q[0])-c.eu)/M:.0f} m {lado(c,np.array(q[0])-c.eu)} raio {q[4]/M:.0f} m forca {q[5]:.1f}" for q in Lz[:4]))
    p(f"SOM  {len(j['sons'])} tocando"+''.join(f" | {q[1]:08X} vol {q[2]:.2f} {'a %.0f m'%(q[3]/M) if 0<q[3]<1e6 else 'sem lugar'}" for q in sorted(j['sons'],key=lambda q:-q[2])[:5]))
    fogo=[q for q in C if any(k in q['modelo'].lower() for k in('fire','smoke','steam','brazier','campfire','torch','candle','forge'))];agua=[q for q in C if 'water' in q['modelo'].lower()];pod=[q for q in C if q.get('morto')];fl=[q for q in C if q['tipo'] in('FLOR','TREE')]
    p('CHEIRO (deduzido)  '+', '.join(f"{w} {len(x)} (mais perto {x[0]['dist']:.0f} m)" for w,x in(('fumaca/fogo',fogo),('agua',agua),('morto',pod),('planta',fl)) if x)+f" | vento {j['clima']['vento']}")
    p(f"GOSTO  {len(j['gosto'])} itens de provar na bolsa"+''.join(f" | {q[0]}: {', '.join(x[0] for x in q[2][:2])}" for q in j['gosto'][:3]))
    P,T,X=c.malha();p(f"CORPO  {len(P)} pontos, {len(X)} pecas ({sum(x[2] for x in X)} escondidas)");avisos=[]
    for v,q in soltos(c)[:5]:avisos.append(f"parado no ar: {nomes(q)} a {q['dist']:.0f} m {lado(c,np.array(q['pos'])-c.eu)}, {v/M:.1f} m acima do chao")
    if np.median(L)<20 and esc<=25:avisos.append(f'cena escura: brilho mediano {np.median(L):.0f}')
    if esc>25:avisos.append(f'escuro demais: {esc:.0f}% da tela sem ver nada')
    if est>3:avisos.append(f'branco estourado em {est:.1f}% da tela')
    if len(P) and not np.isfinite(P).all():avisos.append('ponto do corpo sem lugar (infinito)')
    for x in X:
        q=P[x[3]:x[3]+x[4]]
        if len(q) and not x[2] and np.linalg.norm(q-c.eu,axis=1).max()>1500:avisos.append(f'peca {x[0]} esticada ate {np.linalg.norm(q-c.eu,axis=1).max()/M:.0f} m')
    S=float('nan')if len(P)==0 else 0;p('AVISOS  '+('; '.join(avisos) or 'nenhum'));k=np.clip(255*(1-np.log(np.clip(z,40,20000)/40)/np.log(500)),0,255);grava(c.d+'distancia.jpg',np.repeat(k[::2,::2,None],3,2));mapa(c);corpo(c)
def soltos(c):   # coisa paradas no ar: nada encosta embaixo, comparando com o chao em roda
    Z=c.raios('chao').reshape(c.nm,c.nm);alt=np.where(Z['d']>=0,c.eu[2]+c.topo-Z['d'],-1e9);yy,xx=np.mgrid[0:c.nm,0:c.nm];X=c.eu[0]+(xx-c.nm//2)*c.passo;Y=c.eu[1]+(yy-c.nm//2)*c.passo;R=[]
    for q in c.j['coisas']:
        if 'bola' not in q or 'vida' in q or q['tipo'] not in('STAT','MSTT','ACTI','CONT','FURN','MISC','TREE','WEAP','ARMO') or any(k in q['modelo'].lower() for k in('fx','effect','marker','light','bird','cloud','fog')):continue
        b=np.array(q['bola']);base=q['pos'][2]+q['cx'][0][2]*q['esc'];r=b[3]
        if r<8 or r>900:continue
        d=np.hypot(X-b[0],Y-b[1]);m=(d<r+2.5*c.passo)&(Z['quem']!=q['id'])
        if m.sum()<4 or d.min()>c.passo:continue
        v=base-alt[m].max()
        if v>45:R.append((v,q))
    return sorted(R,key=lambda x:x[1]['dist'])
def corpo(c,W=700,H=900):   # o corpo refeito so com os numeros, de 4 lados, e conferido contra a distancia da tela
    P,T,X=c.malha();T3=np.concatenate([T[x[5]:x[5]+x[6]] for x in X if not x[2]]);u=c.j['eu']['rumo'];U=np.unique(T3);x,y,q=c.tela(P[U]);z,_=c.z();h,w=z.shape;m=(q>20)&(x>0)&(x<1)&(y>0)&(y<1);d=z[(y[m]*h).astype(int),(x[m]*w).astype(int)]-q[m];print(f"CORPO CONFERIDO  {100*(np.abs(d)<4).mean():.0f}% dos pontos encostam no que a tela mostra, {100*(d<-4).mean():.0f}% atras de algo, {100*(d>4).mean():.0f}% fora do lugar")
    a,b,e=(P[T3[:,i]] for i in range(3));n=np.cross(b-a,e-a);A=np.linalg.norm(n,axis=1);n/=np.maximum(A,1e-9)[:,None];Q=[];N=[];g=np.random.default_rng(1);k=np.maximum(1,np.minimum(40,(A*1.2).astype(int)));i=np.repeat(np.arange(len(a)),k);f=np.sqrt(g.random(len(i)));t=g.random(len(i));Q=a[i]*(1-f)[:,None]+b[i]*(f*(1-t))[:,None]+e[i]*(f*t)[:,None];N=n[i];alvo=c.eu+np.array([0,0,65.]);I=[]
    for w0 in(0,90,180,270):
        o=u+np.radians(w0);v=np.array([np.sin(o),np.cos(o),.1]);l=np.abs(N@(v/np.linalg.norm(v)*.8+np.array([0,0,.6])));I.append(olha(Q,(50+190*np.clip(l,0,1))[:,None].repeat(3,1).astype('u1'),alvo+v*230,alvo,W//2,H//2,42,2))
    grava(c.d+'corpo.jpg',np.hstack(I))
def mapa(c,W=776):   # visto de cima: altura do chao, coisas e personagem
    Z=c.raios('chao').reshape(c.nm,c.nm);a=np.where(Z['d']>=0,-Z['d'],np.nan);a=np.nan_to_num(a,nan=np.nanmin(a));gy,gx=np.gradient(a);s=np.clip(.6-.35*(gx-gy)/c.passo,.1,1);h=(a-np.percentile(a,3))/max(1,np.percentile(a,97)-np.percentile(a,3));h=np.clip(h,0,1);im=np.stack([90+110*h,110+60*h,80+80*h],-1)*s[...,None];k=W//c.nm;im=np.repeat(np.repeat(im[::-1],k,0),k,1);n=im.shape[0]
    def ponto(p,cor,r):
        x=int(n/2+(p[0]-c.eu[0])/c.passo*k);y=int(n/2-(p[1]-c.eu[1])/c.passo*k);im[max(0,y-r):y+r+1,max(0,x-r):x+r+1]=cor
    for q in c.j['coisas']:ponto(q['pos'],(230,60,50) if q.get('inimigo') else (250,210,60) if 'vida' in q else (70,120,200),3 if 'vida' in q else 1)
    for q in c.j['luzes']:ponto(q[0],(255,240,180),2)
    u=c.j['eu']['rumo']
    for t in range(0,int(16*c.passo/k),2):ponto(c.eu+np.array([np.sin(u),np.cos(u),0])*t,(255,255,255),1)
    ponto(c.eu,(255,255,255),4);grava(c.d+'mapa.jpg',im)
def refaz(s,ns):
    os.makedirs(S+s,exist_ok=True);Ps=[];Cs=[]
    for n in ns:
        c=Cena(n);p,k=c.pontos(1 if len(ns)<3 else 2,12000);Ps.append(p);Cs.append(k)
    for x in range(len(ns)):   # cada olhar conferido contra o vizinho: o ponto visto por um tem de estar no lugar para o outro
        if len(ns)<2:break
        a=Cena(ns[x]);z,_=a.z();H,W=z.shape;u,y,q=a.tela(Ps[x-1]);m=(q>50)&(u>0)&(u<1)&(y>0)&(y<1);w=z[(y[m]*H).astype(int),(u[m]*W).astype(int)];e=(w-q[m])/q[m];print(f'  {ns[x-1]}->{ns[x]}: {m.sum()} pontos, batem {100*(np.abs(e)<.03).mean():.0f}%, tapados {100*(e<-.03).mean():.0f}%, errados {100*(e>.03).mean():.0f}%')
    if 0:   # as fotos concordam entre si?
        a=Cena(ns[0]);z,_=a.z();H,W=z.shape;x,y,q=a.tela(Ps[1]);m=(q>50)&(x>0)&(x<1)&(y>0)&(y<1);w=z[(y[m]*H).astype(int),(x[m]*W).astype(int)];print(f'olhares 1 e 2: {100*(np.abs(w-q[m])<.03*q[m]+6).mean():.0f}% dos {m.sum()} pontos comuns batem')
    P=np.concatenate(Ps);K=np.concatenate(Cs);D=np.linalg.norm(P-c.eu,axis=1);g=2.0**np.ceil(np.log2(np.maximum(2,D*.0018)));k=np.floor((P-c.eu)/g[:,None]).astype('i8')+(1<<18);_,i=np.unique((np.log2(g).astype('i8')<<57)|(k[:,0]<<38)|(k[:,1]<<19)|k[:,2],return_index=True);P,K=P[i],K[i];e=c.eu+np.array([0,0,90.]);u=c.j['eu']['rumo'];f=np.array([np.sin(u),np.cos(u),0]);r=np.array([np.cos(u),-np.sin(u),0]);print(f'cena com {len(P)} pontos')
    vistas=[('cima',e+np.array([0,0,1500.])-f*20,e),('alto',e-f*900+r*500+np.array([0,0,650.]),e),('longe',e+f*1500-r*900+np.array([0,0,500.]),e),('chao',e+f*420+r*260-np.array([0,0,60.]),e+np.array([0,0,60.]))];Q=[olha(P,K,o,a,960,540,65,3) for _,o,a in vistas];grava(S+s+'/refeita.jpg',np.vstack([np.hstack(Q[:2]),np.hstack(Q[2:])]))
    v=np.zeros(len(P),[('p','<f4',3),('c','u1',3)]);v['p']=(P-c.eu)/M;v['c']=K;open(S+s+'/cena.ply','wb').write(f'ply\nformat binary_little_endian 1.0\nelement vertex {len(P)}\nproperty float x\nproperty float y\nproperty float z\nproperty uchar red\nproperty uchar green\nproperty uchar blue\nend_header\n'.encode()+v.tobytes())
class Filme:
    def __init__(s,n):
        s.d=S+n+'/';s.j=json.loads(open(s.d+'filme.json',encoding='utf8',errors='replace').read());s.nome=[x[0] for x in s.j['nos']];s.pai=np.array([x[1] for x in s.j['nos']]);N=len(s.nome);h=s.j['cab'];a=np.fromfile(s.d+'filme.bin','f4').reshape(-1,h+N*7);s.h=a[:,:h];b=a[:,h:].reshape(-1,N,7);s.p=b[...,:3].astype('f8');s.q=b[...,3:]/np.maximum(np.linalg.norm(b[...,3:],axis=-1,keepdims=True),1e-9);s.t=s.h[:,0];s.toque=np.fromfile(s.d+'filme_toque.bin','u4').reshape(-1,N)
    def i(s,*k):
        for x in k:
            for i,n in enumerate(s.nome):
                if x.lower() in n.lower():return i
    def frente(s):r=s.h[:,4];return np.stack([np.sin(r),np.cos(r),0*r],1),np.stack([np.cos(r),-np.sin(r),0*r],1)
def ritmo(x,t):   # balanco: tamanho e ritmo, sem contar desvio lento
    x=x-np.polyval(np.polyfit(t,x,1),t);T=np.linspace(t[0],t[-1],256);y=np.interp(T,t,x);F=np.abs(np.fft.rfft(y*np.hanning(256)));F[:2]=0;return np.ptp(x),np.argmax(F)/(t[-1]-t[0])
def som(d,t0=0):
    a=d+'som.wav'
    if not os.path.exists(a):return 'sem som gravado'
    x=np.frombuffer(open(a,'rb').read()[44:],'<i2').reshape(-1,2).astype('f4')/32768
    if len(x)<4800:return 'som curto demais'
    r=np.sqrt((x**2).mean(0));db=lambda v:20*np.log10(max(v,1e-6));m=x.mean(1);F=np.abs(np.fft.rfft(m*np.hanning(len(m))))**2;f=np.fft.rfftfreq(len(m),1/48000);T=F.sum()+1e-12;b=[100*F[(f>=a)&(f<z)].sum()/T for a,z in((20,250),(250,2000),(2000,20000))];w=x[:len(x)//480*480].reshape(-1,480,2);e=np.sqrt((w**2).mean((1,2)));pk=[i for i in range(2,len(e)-1) if e[i]>3*np.median(e)+.004 and e[i]==e[max(0,i-8):i+9].max()]
    return f"{db(r.mean()):.0f} dB, esquerda-direita {db(r[0])-db(r[1]):+.1f} dB, grave {b[0]:.0f}% medio {b[1]:.0f}% agudo {b[2]:.0f}%, estouros {100*(np.abs(x)>.99).mean():.2f}%, batidas em "+(', '.join(f'{i/100:.2f}s' for i in pk[:10]) or 'nenhuma')
def move(n):
    s=Filme(n);t=s.t;h=s.h;dt=np.diff(t);p=print;f,r=s.frente();base=h[:,1:4];vel=np.linalg.norm(np.diff(base,axis=0),axis=1)/np.maximum(dt,1e-3)/M;p(f"== {n}: {len(t)} quadros, {t[-1]-t[0]:.1f} s, {1/np.median(dt):.0f} FPS, pior quadro {dt.max()*1000:.0f} ms | voo {h[:,14].mean():.0%} flutua {h[:,15].mean():.0%} arma {h[:,16].mean():.0%}")
    p(f"EQUILIBRIO  velocidade {np.median(vel):.1f} m/s (max {np.percentile(vel,99):.1f}), subida {np.ptp(base[:,2])/M:.2f} m, giro do corpo {np.degrees(np.ptp(np.unwrap(h[:,4]))):.0f} graus");A=[]
    def rel(i):d=s.p[:,i]-base;return (d*r).sum(1),(d*f).sum(1),d[:,2]
    com=s.i('[COM ]','NPC COM');cab=s.i('NPC Head')
    if com is not None and cab is not None:
        u=s.p[:,cab]-s.p[:,com];u/=np.linalg.norm(u,axis=1,keepdims=True);tilt=np.degrees(np.arccos(np.clip(u[:,2],-1,1)));p(f"  tronco inclinado {np.median(tilt):.0f} graus (max {tilt.max():.0f})");A+=[f'corpo de cabeca para baixo em {(tilt>110).sum()} quadros']*int((tilt>110).any())
        if h[:,15].mean()>.8:
            f0,r0=s.frente();ru=lambda a,b:np.degrees(np.arctan2(-((s.p[:,s.i(b)]-s.p[:,s.i(a)])*f0).sum(1),((s.p[:,s.i(b)]-s.p[:,s.i(a)])*r0).sum(1)))
            qd,om=ru('[LThg]','[RThg]'),ru('[LUar]','[RUar]');k=int(np.argmax(np.abs(qd)))
            if abs(qd[k])>12:A.append(f"quadril virado {qd[k]:.0f} graus para o lado (cintura torcida {np.abs(qd-om).max():.0f}) em {s.t[k]:.1f}s")
            i,C=com,[]
            while i>=0:C.append(i);i=s.pai[i]
            x=[np.ptp(rel(i)[0]) for i in C[::-1]];k=next((k for k,v in enumerate(x) if v>2.8),None)
            if k is not None:A.append(f"a base do corpo anda {x[k]/M*100:.0f} cm de lado, comecando no osso {s.nome[C[::-1][k]]}")
        p('CORPO  balanco (lado / frente / altura em cm, ritmo por segundo)')
        for nome,i in(('quadril',s.i('[Pelv]','Pelvis')),('coluna',s.i('[Spn2]','Spine2')),('cabeca',cab),('mao esq',s.i('[LHnd]')),('mao dir',s.i('[RHnd]')),('pe esq',s.i('[Lft ]')),('pe dir',s.i('[Rft ]'))):
            if i is None:continue
            b=[ritmo(x,t) for x in rel(i)];p(f"  {nome:8s} {b[0][0]/M*100:5.1f} {b[1][0]/M*100:5.1f} {b[2][0]/M*100:5.1f}   {b[0][1]:.1f}/s")
            if nome in('quadril','coluna','cabeca') and h[:,15].mean()>.8 and b[0][0]/M*100>4:A.append(f'{nome} balanca {b[0][0]/M*100:.0f} cm de lado flutuando')
    q=np.abs((s.q[1:]*s.q[:-1]).sum(-1)).clip(0,1);g=np.degrees(2*np.arccos(q));lo=g.copy();ok=s.pai>=0
    P=s.q[:,np.where(ok,s.pai,0)]*np.array([1,-1,-1,-1]);a,b=P,s.q;L=np.stack([a[...,0]*b[...,0]-(a[...,1:]*b[...,1:]).sum(-1),*[(a[...,0]*b[...,1+k]+a[...,1+k]*b[...,0]+a[...,1+(k+1)%3]*b[...,1+(k+2)%3]-a[...,1+(k+2)%3]*b[...,1+(k+1)%3]) for k in range(3)]],-1);g=np.degrees(2*np.arccos(np.abs((L[1:]*L[:-1]).sum(-1)).clip(0,1)));v=g/np.maximum(dt,1/144)[:,None]/60   # graus por quadro de 60 FPS, junta contra o osso de cima
    tr=np.argwhere(v[1:-1]>12);pior=v.max(0);k=np.argsort(-pior)[:6];p('  juntas mais rapidas: '+', '.join(f"{s.nome[i]} {pior[i]:.0f}g em {t[1+v[:,i].argmax()]:.2f}s" for i in k));pul=[(i,x) for x in range(v.shape[1]) for i in range(1,len(v)-1) if v[i,x]>12 and v[i,x]>4*max(v[i-1,x],v[i+1,x],.5)]
    if pul:A.append(f'{len(pul)} trancos de um quadro so (ex.: {s.nome[pul[0][1]]} em {t[1+pul[0][0]]:.2f}s)')
    esq=[(i,s.nome.index(x)) for i,x in((i,n.replace('_L','_R',1).replace('L_','R_',1).replace('Left','Right') if 'L' in n else '') for i,n in enumerate(s.nome) if 'wing' in n.lower() or 'asa' in n.lower()) if x and x!=s.nome[i] and x in s.nome]
    if esq:
        D=[];
        for i,j in esq:a=rel(i);b=rel(j);D.append(np.sqrt((a[0]+b[0])**2+(a[1]-b[1])**2+(a[2]-b[2])**2))
        D=np.array(D);w=D.mean(1).argmax();p(f"ASAS  {len(esq)} pares; diferenca entre os lados {np.median(D)/M*100:.0f} cm (pior {s.nome[esq[w][0]]} {D[w].mean()/M*100:.0f} cm)");c=sum(((rel(i)[0]*rel(j)[0])>0)&(np.abs(rel(i)[0])>25) for i,j in esq);A+=[f'asa passou para o outro lado em {(c>0).sum()} quadros']*int((c>0).any())
    tq=s.toque>0;p(f"TATO  {tq.any(1).sum()} quadros com osso atravessando algo"+''.join(f" | {s.nome[i]} {tq[:,i].sum()}q em {np.bincount(s.toque[:,i][tq[:,i]]).argmax():08X}" if s.toque[:,i][tq[:,i]].max()<2**27 else f" | {s.nome[i]} {tq[:,i].sum()}q" for i in np.argsort(-tq.sum(0))[:4] if tq[:,i].any()))
    p('OUVIDO  '+som(s.d)+f" | {len(s.j['sons'])} sons novos no jogo");p('AVISOS  '+('; '.join(A) or 'nenhum'));return s,A
def vaza(chao,ar,ini=1.0,fim=2.4):   # quanto da animacao do chao (sem asas) ainda aparece no ar: mesma junta, mesmo ritmo
    def local(s):
        m=(s.t>ini)&(s.t<fim);q=s.q[m];P=q[:,np.maximum(s.pai,0)]*np.array([1,-1,-1,-1]);A,B=P,q;L=np.stack([A[...,0]*B[...,0]-(A[...,1:]*B[...,1:]).sum(-1),*[(A[...,0]*B[...,1+k]+A[...,1+k]*B[...,0]+A[...,1+(k+1)%3]*B[...,1+(k+2)%3]-A[...,1+(k+2)%3]*B[...,1+(k+1)%3]) for k in range(3)]],-1);t=s.t[m]
        L*=np.sign((L*L[:1]).sum(-1,keepdims=True));M0=L.mean(0,keepdims=True);v=2*np.degrees(L-M0);T=np.linspace(t[0],t[-1],128);w=np.hanning(128)[:,None,None];V=np.stack([[np.interp(T,t,v[:,i,k]) for i in range(v.shape[1])] for k in(1,2,3)],-1).transpose(1,0,2);V=V-V.mean(0);F=np.abs(np.fft.rfft(V*w,axis=0));return np.linalg.norm(np.ptp(v[...,1:],axis=0),axis=-1),F,T[-1]-T[0]
    a,b=Filme(chao),Filme(ar);ga,Fa,_=local(a);gb,Fb,d=local(b);ia={n:i for i,n in enumerate(a.nome)};R=[]
    for j,n in enumerate(b.nome):
        i=ia.get(n)
        if i is None or not n.startswith('NPC') or 'Finger' in n:continue
        x,y=Fa[:,i].ravel(),Fb[:,j].ravel();c=float(x@y/(np.linalg.norm(x)*np.linalg.norm(y)+1e-9));R.append((gb[j],ga[i],c,n))
    R.sort(reverse=True);print(f"== {chao} (chao) x {ar} (ar): junta, graus no ar, graus no chao, semelhanca do ritmo")
    for g,h,c,n in R[:9]:print(f"  {n:26s} {g:5.1f} {h:6.1f}  {c:.2f}")
    print('  repetem o chao:',sum(1 for g,h,c,n in R if g>4 and c>.85 and g>.25*h),'de',len(R),'juntas');return R
def compara(a,b):
    x,y=Cena(a),Cena(b);L=[z.cor()@np.array([.2126,.7152,.0722]) for z in(x,y)];X,Y={q['id']:q for q in x.j['coisas']},{q['id']:q for q in y.j['coisas']};print('sumiu:',[X[k]['nome'] or X[k]['modelo'] for k in X if k not in Y][:8],'apareceu:',[Y[k]['nome'] or Y[k]['modelo'] for k in Y if k not in X][:8]);print('mexeu:',[(X[k]['nome'] or X[k]['modelo'],round(float(np.linalg.norm(np.array(X[k]['pos'])-Y[k]['pos']))/M,1)) for k in X if k in Y and np.linalg.norm(np.array(X[k]['pos'])-Y[k]['pos'])>8][:8]);print('brilho',*(round(float(np.median(l))) for l in L),'| escuro %',*(round(float(100*(l<6).mean())) for l in L))
if __name__=='__main__':
    a=sys.argv
    if a[1]=='ve':[ve(n) for n in a[2:]]
    elif a[1]=='move':[move(n) for n in a[2:]]
    elif a[1]=='refaz':refaz(a[2],a[3:])
    elif a[1]=='vaza':vaza(a[2],a[3])
    elif a[1]=='compara':compara(a[2],a[3])
