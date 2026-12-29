# continuacao do gemeo.py com CINE=1: move a cena com o cine.bin e desenha varios quadros
# CINE=ini:fim:passo[:motor]  blender -b -P gemeo.py -- NOME PASTA LARGURA AMOSTRAS   (30 quadros por segundo)
import cine
from bisect import bisect_right
z=CINE.split(':');ini,fim,passo=map(int,z[:3]);motor=z[3] if len(z)>3 else 'E';os.makedirs(SAI,exist_ok=True)
Q=cine.le(D+'cine.bin');T0=Q[1]['t'];TT=[q['t']-T0 for q in Q];FPS=int(os.environ.get('QPS',24))
# historia de cada coisa: tempo e valor
H={x:{} for x in 'OLU'}
for j,q in enumerate(Q):
    for x in 'OLU':
        for k,v in q[x].items():H[x].setdefault(k,[]).append((j,v))
def valor(l,j0,j1,f):
    i=[a for a,_ in l];a=l[max(0,bisect_right(i,j0)-1)][1];b=l[max(0,bisect_right(i,j1)-1)][1]
    return a if a is b else a+(b-a)*f
pele={}
for k,l in H['O'].items():
    if k not in quem or np.linalg.norm(np.array(J['pecas'][k]['bola'][:3])-O)>4000:continue   # bicho longe nao aparece mexendo
    p=J['pecas'][k];f=J['formas'][p['f']];d=f['desc'];oz=(d>>26)&0x3C;v=np.array(B[f['v'][0]:f['v'][0]+f['nv']*f['tam']]).reshape(-1,f['tam']);w=meia(v[:,oz:oz+8].copy()).astype('f4');ix=v[:,oz+8:oz+12].astype(int);n=len(l[0][1]);w=np.where((w>0)&(ix<n),w,0);ix=np.minimum(ix,n-1);s_=w.sum(1,keepdims=True);w=w/np.maximum(s_,1e-6)
    x0=formas[p['f']].p;A=np.einsum('vj,vjk->vk',w,l[0][1][ix]);R0=A[:,:9].reshape(-1,3,3);dt=np.linalg.det(R0);ok=np.abs(dt)>1e-9;R0[~ok]=np.eye(3);base=np.linalg.solve(R0,(x0-A[:,9:])[...,None])[...,0];pele[k]=(w,ix,base,ok,x0,l)
# faiscas: um objeto por fonte, placas viradas para o olho a cada quadro
fa=[]
for i,q in enumerate(J.get('faiscas',[])):
    if q.get('cor',-1)<0:fa.append(None);continue
    X=type('X',(),{})();X.cor=np.ones((1,4));fa.append(material(dict(pinta='BSEffect',bits=(1<<37)|(1<<3),cor=q['cor'],tinta=q['tinta'],recorte=q.get('recorte',[0x100D,0])),X))
ofa={}
def quadro(n):
    t=n/FPS;j=min(max(1,bisect_right(TT,t)-1),len(Q)-2);f=min(1,max(0,(t-TT[j])/(TT[j+1]-TT[j])))
    c=Q[j]['cam']+(Q[j+1]['cam']-Q[j]['cam'])*f;R_=c[:9].reshape(3,3);F1,U1,D1=(R_[:,i]/np.linalg.norm(R_[:,i]) for i in range(3));C1=c[9:12]
    M=np.eye(4);M[:3,0]=D1;M[:3,1]=U1;M[:3,2]=-F1;M[:3,3]=(C1-O)*E;co.matrix_world=Matrix(M.tolist())
    for k,(w,ix,base,ok,x0,l) in pele.items():
        if len(l)<2:continue
        A=np.einsum('vj,vjk->vk',w,valor(l,j,j+1,f)[ix]);P=np.einsum('vab,vb->va',A[:,:9].reshape(-1,3,3),base)+A[:,9:];P[~ok]=x0[~ok];m=quem[k].data;m.vertices.foreach_set('co',((P-O)*E).astype('f4').ravel());m.update()
    for k,l in H['L'].items():
        if k in quem and not J['pecas'][k]['pinta'].startswith('BSSky') and not J['pecas'][k]['m']:
            p=J['pecas'][k];v=valor([(0,np.r_[np.array(p['R'])*p['s'],p['p']])]+l,j,j+1,f);M=np.eye(4);M[:3,:3]=v[:9].reshape(3,3)*E;M[:3,3]=(v[9:]-O)*E;quem[k].matrix_world=Matrix(M.tolist())
    for k,l in H['U'].items():
        if k in quem:
            u=J['pecas'][k]['uv'];i=[a for a,_ in l];a,b=(np.array(u) if q<i[0] else l[bisect_right(i,q)-1][1] for q in(j,j+1));u=a+(b-a)*f if np.abs(b-a).max()<.5 else a;m=quem[k].data.materials[0].node_tree.nodes.get('anda')
            if m:m.inputs[1].default_value=(u[0],1-u[1]-u[3],0);m.inputs[3].default_value=(u[2],u[3],1)
    for i,M in enumerate(fa):
        if i in ofa:o=ofa.pop(i);m=o.data;bpy.data.objects.remove(o);bpy.data.meshes.remove(m)
        g=Q[j]['F'].get(i);h=Q[j+1]['F'].get(i)
        if M is None or g is None or not len(g):continue
        g=g.astype('f8')
        if h is not None and len(h)==len(g):ok=np.linalg.norm(h[:,:3]-g[:,:3],axis=1)<np.maximum(g[:,3]*3,15);g[ok]+=(h[ok]-g[ok])*f
        g=g[(g[:,7]>.01)&np.isfinite(g).all(1)&(np.linalg.norm(g[:,:3]-C1,axis=1)<9000)]
        if not len(g):continue
        r=len(g);c=(g[:,:3]-O)[:,None];h=g[:,3,None,None];cto=np.array([[-1,-1],[1,-1],[1,1],[-1,1]]);P=(c+h*(cto[:,:1]*D1+cto[:,1:]*U1))*E;cor=np.repeat(g[:,4:],4,0).astype('f4');cor[:,:3]=np.clip(cor[:,:3],0,9)**2.2
        m=bpy.data.meshes.new('fa');m.from_pydata(P.reshape(-1,3).tolist(),[],np.arange(r*4).reshape(-1,4).tolist());m.uv_layers.new(name='UVMap').data.foreach_set('uv',np.tile([0,0,1,0,1,1,0,1],r).astype('f4'));m.color_attributes.new('tinta','FLOAT_COLOR','POINT').data.foreach_set('color',cor.ravel());m.materials.append(M);o=bpy.data.objects.new('fa',m);o.visible_shadow=False;S.collection.objects.link(o);ofa[i]=o
if motor=='E':
    S.render.engine='BLENDER_EEVEE';S.eevee.taa_render_samples=AM;S.eevee.use_raytracing=False
else:S.render.use_persistent_data=True;S.cycles.debug_bvh_type='DYNAMIC_BVH';S.cycles.max_bounces=2;S.cycles.transparent_max_bounces=16
print('cena pronta',round(time.time()-t0),'peles',len(pele),'quadros do jogo',len(Q),flush=True)
for n in range(ini,min(fim,int(TT[-1]*FPS)),passo):
    a=f'{SAI}/q{n:04d}.exr'
    if os.path.exists(a) and os.path.getsize(a)>1000:continue
    t1=time.time();quadro(n);t2=time.time();S.render.filepath=a;bpy.ops.render.render(write_still=True);print('quadro',n,'move %.1f desenha %.1f'%(t2-t1,time.time()-t2),flush=True)
print('pronto',faltou)
