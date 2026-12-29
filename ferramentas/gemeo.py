# monta a cena SO com o que o programa leu (materia NOME) e desenha no Blender. Nao abre cor.bmp.
# blender -b -P gemeo.py -- NOME SAIDA [LARGURA] [AMOSTRAS]
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from lugar import *
import bpy,json,numpy as np,math,time
from mathutils import Matrix,Vector
a=sys.argv[sys.argv.index('--')+1:];N,SAI=a[0],a[1];LARG=int(a[2]) if len(a)>2 else 1600;AM=int(a[3]) if len(a)>3 else 48
D=PASTA+f'{N}/';J=json.load(open(D+'materia.json',encoding='utf8',errors='replace'));C=json.load(open(D+'cena.json',encoding='utf8',errors='replace'))['camera'];B=np.memmap(D+'formas.bin','u1','r');t0=time.time();E=1/70.
O=np.array(C['pos']);F,U,R=(np.array(C[k]) for k in('frente','cima','direita'))
CINE=os.environ.get('CINE');bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;faltou={}
def nota(k):faltou[k]=faltou.get(k,0)+1
def meia(x):return x.view('<f2').astype('f4')
class Forma:
    def __init__(s,f,ceu=False):
        s.ceu=ceu
        s.nv,s.nt=f['nv'],f['nt'];z=f['tam'];d=f['desc'];s.fl=d>>44;v=np.array(B[f['v'][0]:f['v'][0]+s.nv*z]).reshape(-1,z);s.ok=len(v)==s.nv and z>0
        if not s.ok:return
        of=lambda k:(d>>(4*k+2))&0x3C
        if f['p'][1]:p=np.frombuffer(B[f['p'][0]:f['p'][0]+f['p'][1]*4].tobytes(),'<f4').reshape(-1,3)
        elif s.fl&1:p=v[:,:12].copy().view('<f4')
        else:s.ok=False;return
        s.p=p;s.uv=meia(v[:,of(1):of(1)+4].copy()) if s.fl&2 else None;s.n=(v[:,of(3):of(3)+3].astype('f4')/127.5-1) if s.fl&8 else None
        s.cor=v[:,of(5):of(5)+4].astype('f4')/255 if s.fl&32 else None
        if s.cor is not None and not s.ceu:s.cor[:,:3]**=2.2
        s.peso=v[:,of(7):of(7)+8].astype('f4')/255 if s.fl&128 else None
        q=f['t'];s.t=np.frombuffer(B[q[0]:q[0]+s.nt*3*q[1]].tobytes(),'<u2' if q[1]==2 else '<u4').reshape(-1,3).astype('i4');s.ok=len(s.t)>0 and s.t.max()<s.nv and np.isfinite(p).all()
perto_tex=set()
if CINE:
    for p in J['pecas']:
        if np.linalg.norm(np.array(p['bola'][:3])-O)-p['bola'][3]<900 and p['bola'][3]<3000:perto_tex|={p.get('cor'),p.get('relevo')}|set(p.get('todas',{}).values())|{x for y in p.get('terra') or [] for x in y}
img={}
def tex(i,cor=True):
    if i is None or i<0 or not J['texturas'][i].get('w') or J['texturas'][i].get('cubo',1)>1:return None
    k=(i,cor)
    if k not in img:
        try:m=bpy.data.images.load(D+f'tex/{i}.dds',check_existing=False);m.colorspace_settings.name='sRGB' if cor else 'Non-Color';m.alpha_mode='CHANNEL_PACKED';m=m if m.size[0] else None
        except Exception:m=None
        if CINE and m and i not in perto_tex and max(m.size)>256:q=max(m.size)/256;m.scale(max(1,int(m.size[0]/q)),max(1,int(m.size[1]/q)))
        if m is None:nota('textura ilegivel formato '+str(J['texturas'][i].get('fmt')))
        img[k]=m
    return img[k]
mats={}
def no(nt,t,**k):
    x=nt.nodes.new(t)
    for a,b in k.items():setattr(x,a,b)
    return x
def imagem(nt,m,uv):
    x=no(nt,'ShaderNodeTexImage',image=m);nt.links.new(uv,x.inputs[0]);return x
def material(p,f):
    k=(str(p.get('todas')),p['pinta'],p.get('cor'),p.get('relevo'),str(p.get('terra')),str(p.get('recorte')),str(p.get('uv')),str(p.get('acende')),str(p.get('tinta')),f.cor is not None,p['bits'],p.get('alfa'),str(p.get('brilho')))
    if k in mats:return mats[k]
    M=bpy.data.materials.new('m');M.use_nodes=True;nt=M.node_tree;nt.nodes.clear();L=nt.links.new;out=no(nt,'ShaderNodeOutputMaterial');b=no(nt,'ShaderNodeBsdfPrincipled');L(b.outputs[0],out.inputs[0]);mats[k]=M;bits=p['bits']
    u=no(nt,'ShaderNodeUVMap').outputs[0];uv=p.get('uv',[0,0,1,1])
    # o jogo conta a textura de cima para baixo
    mp=no(nt,'ShaderNodeMapping',name='anda');L(u,mp.inputs[0]);mp.inputs[1].default_value=(uv[0],1-uv[1]-uv[3]+0*uv[3],0);mp.inputs[3].default_value=(uv[2],uv[3],1);u=mp.outputs[0]
    if p['pinta'].startswith('BSWater'):
        b.inputs['Base Color'].default_value=(.012,.03,.035,1);b.inputs['Roughness'].default_value=.06;b.inputs['IOR'].default_value=1.33;w=no(nt,'ShaderNodeTexNoise');w.inputs['Scale'].default_value=1.6;w.inputs['Detail'].default_value=5;g=no(nt,'ShaderNodeNewGeometry');L(g.outputs[0],w.inputs[0]);q=no(nt,'ShaderNodeBump');q.inputs['Strength'].default_value=.12;q.inputs['Distance'].default_value=.1;L(w.outputs[0],q.inputs['Height']);L(q.outputs[0],b.inputs['Normal']);return M
    m=tex(p.get('cor'));cor=al=None
    if m:x=imagem(nt,m,u);cor,al=x.outputs[0],x.outputs[1]
    x0,x1=cor,al
    n=tex(p.get('relevo'),False);nc=na=None
    if n:x=imagem(nt,n,u);nc,na=x.outputs[0],x.outputs[1]
    if p.get('terra') and f.peso is not None:
        pe=[no(nt,'ShaderNodeAttribute',attribute_name=f'peso{q}') for q in range(2)];sp=[no(nt,'ShaderNodeSeparateColor') for _ in pe];[L(x.outputs[0],y.inputs[0]) for x,y in zip(pe,sp)];w=[sp[0].outputs[0],sp[0].outputs[1],sp[0].outputs[2],sp[1].outputs[0],sp[1].outputs[1],sp[1].outputs[2]];ac=an=None
        for q,(c,r) in enumerate([[p.get('cor'),p.get('relevo')]]+p['terra']):
            for tipo,i in((0,c),(1,r)):
                g=tex(i,tipo==0)
                if not g:continue
                x=imagem(nt,g,u);y=no(nt,'ShaderNodeVectorMath',operation='SCALE');L(x.outputs[0],y.inputs[0]);L(w[q],y.inputs['Scale']);y=y.outputs[0];ant=an if tipo else ac
                if ant:z=no(nt,'ShaderNodeVectorMath',operation='ADD');L(ant,z.inputs[0]);L(y,z.inputs[1]);y=z.outputs[0]
                if tipo:an=y
                else:ac=y
        cor=ac or cor;nc=an or nc;na=None
    x0,x1=cor,al
    if cor is None:nota('sem cor: '+p['pinta']);rgb=no(nt,'ShaderNodeRGB');rgb.outputs[0].default_value=(.2,.2,.2,1);cor=rgb.outputs[0]
    if f.cor is not None and (bits>>37)&1:
        v=no(nt,'ShaderNodeAttribute',attribute_name='tinta');x=no(nt,'ShaderNodeVectorMath',operation='MULTIPLY');L(cor,x.inputs[0]);L(v.outputs[0],x.inputs[1]);cor=x.outputs[0]
        if (bits>>3)&1 and not (bits>>61)&1:
            z=no(nt,'ShaderNodeMath',operation='MULTIPLY');z.inputs[0].default_value=1
            if al:L(al,z.inputs[0])
            L(v.outputs['Alpha'],z.inputs[1]);al=z.outputs[0]
    ceu=p['pinta'].startswith('BSSky');efe=p['pinta'].startswith('BSEffect')
    if ceu or efe:
        t=p.get('tinta',[1,1,1,1]);e=no(nt,'ShaderNodeEmission');tr=no(nt,'ShaderNodeBsdfTransparent');mi=no(nt,'ShaderNodeMixShader');va=no(nt,'ShaderNodeAttribute',attribute_name='tinta') if f.cor is not None else None
        if ceu and p['ceu']==2:
            sp=no(nt,'ShaderNodeSeparateColor');L(va.outputs[0],sp.inputs[0]);so=None
            for q,cc in enumerate((J['ceu'][0],J['ceu'][7],J['ceu'][8])):
                y=no(nt,'ShaderNodeVectorMath',operation='SCALE');y.inputs[0].default_value=cc;L(sp.outputs[q],y.inputs['Scale']);y=y.outputs[0]
                if so:z=no(nt,'ShaderNodeVectorMath',operation='ADD');L(so,z.inputs[0]);L(y,z.inputs[1]);y=z.outputs[0]
                so=y
            g=no(nt,'ShaderNodeGamma');L(so,g.inputs[0]);g.inputs[1].default_value=2.2;L(g.outputs[0],e.inputs[0]);L(e.outputs[0],out.inputs[0]);return M
        x=no(nt,'ShaderNodeVectorMath',operation='MULTIPLY');L(x0 if ceu else cor,x.inputs[0]);x.inputs[1].default_value=[c**2.2 for c in t[:3]];L(x.outputs[0],e.inputs[0]);z=no(nt,'ShaderNodeMath',operation='MULTIPLY',use_clamp=True);z.inputs[0].default_value=1
        if x1:L(x1,z.inputs[0])
        z.inputs[1].default_value=t[3];z=z.outputs[0]
        if va:y=no(nt,'ShaderNodeMath',operation='MULTIPLY');L(z,y.inputs[0]);L(va.outputs['Alpha'],y.inputs[1]);z=y.outputs[0]
        rc=p.get('recorte');soma=rc and ((rc[0]>>5)&15)==0   # destino "um": luz que soma, nao cobre
        if soma or (ceu and p['ceu']==0):ad=no(nt,'ShaderNodeAddShader');L(z,e.inputs[1]);L(tr.outputs[0],ad.inputs[0]);L(e.outputs[0],ad.inputs[1]);L(ad.outputs[0],out.inputs[0]);return M
        L(z,mi.inputs[0]);L(tr.outputs[0],mi.inputs[1]);L(e.outputs[0],mi.inputs[2]);L(mi.outputs[0],out.inputs[0]);return M
    L(cor,b.inputs['Base Color'])
    if nc:
        s1=no(nt,'ShaderNodeSeparateColor');L(nc,s1.inputs[0]);c1=no(nt,'ShaderNodeCombineColor');i1=no(nt,'ShaderNodeInvert');L(s1.outputs[1],i1.inputs[1]);L(s1.outputs[0],c1.inputs[0]);L(i1.outputs[0],c1.inputs[1]);L(s1.outputs[2],c1.inputs[2]);nm=no(nt,'ShaderNodeNormalMap');L(c1.outputs[0],nm.inputs[1]);L(nm.outputs[0],b.inputs['Normal'])
    b.inputs['Roughness'].default_value=.85;b.inputs['Specular IOR Level'].default_value=.3
    br=p.get('brilho')
    td=p.get('todas',{});nomes=p.get('nomes',['']*8);fis=[v for a,v in td.items() if int(a,16)>=0xA0] if (bits>>42)&1 and 'rmaos' in nomes[5].lower() else []
    if fis:   # material fisico: aspereza, metal, sombra dos cantos, brilho
        rm=next((v for v in fis if 'rmaos' in J['texturas'][v]['nome'].lower()),fis[0]);x=imagem(nt,tex(rm,False),u);sq=no(nt,'ShaderNodeSeparateColor');L(x.outputs[0],sq.inputs[0]);L(sq.outputs[0],b.inputs['Roughness']);L(sq.outputs[1],b.inputs['Metallic'])
        y=no(nt,'ShaderNodeVectorMath',operation='SCALE');L(cor,y.inputs[0]);L(sq.outputs[2],y.inputs['Scale']);L(y.outputs[0],b.inputs['Base Color'])
    elif na and br:
        q=no(nt,'ShaderNodeMath',operation='MULTIPLY_ADD');L(na,q.inputs[0]);q.inputs[1].default_value=-.55*min(1,br[3]);q.inputs[2].default_value=.92;L(q.outputs[0],b.inputs['Roughness'])
        ms=tex(td.get('A8'),False) if p.get('tipo')==1 else None
        if ms:x=imagem(nt,ms,u);y=no(nt,'ShaderNodeMath',operation='MULTIPLY',use_clamp=True);L(x.outputs[0],y.inputs[0]);y.inputs[1].default_value=min(1,p.get('reflete',1));L(y.outputs[0],b.inputs['Metallic']);re_=no(nt,'ShaderNodeVectorMath',operation='SCALE');sm=no(nt,'ShaderNodeSeparateColor');L(x.outputs[0],sm.inputs[0]);L(sm.outputs[0],re_.inputs['Scale']);re_.inputs[0].default_value=[c*.22*min(1.2,p.get('reflete',1)) for c in(.8,.95,1)];so_=no(nt,'ShaderNodeVectorMath',operation='ADD');L(cor,so_.inputs[0]);L(re_.outputs[0],so_.inputs[1]);L(so_.outputs[0],b.inputs['Base Color'])
    ac=p.get('acende')
    if ac and max(ac[:3])*ac[3]>.01:
        lu=tex(td.get('A0')) if p.get('tipo')==2 else None
        if lu:x=imagem(nt,lu,u);y=no(nt,'ShaderNodeVectorMath',operation='MULTIPLY');L(x.outputs[0],y.inputs[0]);y.inputs[1].default_value=[(c*ac[3])**2.2 for c in ac[:3]];L(y.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=1
        elif (bits>>22)&1:y=no(nt,'ShaderNodeVectorMath',operation='MULTIPLY');L(cor,y.inputs[0]);y.inputs[1].default_value=[(c*ac[3])**2.2 for c in ac[:3]];L(y.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=1
    rc=p.get('recorte')
    if al and rc and rc[0]&0x201:
        if rc[0]&0x200:z=no(nt,'ShaderNodeMath',operation='GREATER_THAN');z.inputs[1].default_value=rc[1]/255;L(al,z.inputs[0]);al=z.outputs[0]
        L(al,b.inputs['Alpha'])
    return M
mesh={}
perto={(math.floor(p['bola'][0]/2048),math.floor(p['bola'][1]/2048)) for p in J['pecas'] if p.get('tipo') in(8,19)}
def longe(p):return p['classe']=='BSSubIndexTriShape' or p.get('tipo') in(9,18) or (p['bits']>>33)&3
def malha(p):
    k=p['f'];
    if k not in formas:formas[k]=Forma(J['formas'][k],p['pinta'].startswith('BSSky'))
    f=formas[k]
    if not f.ok:nota('forma quebrada');return None
    M=material(p,f);c=(k,M.name)+((str(p['p']),) if longe(p) else ())
    if c in mesh:return mesh[c]
    m=bpy.data.meshes.new('f');t=f.t[(f.t[:,0]!=f.t[:,1])&(f.t[:,1]!=f.t[:,2])&(f.t[:,0]!=f.t[:,2])];P=f.p
    if longe(p) and not p['m']:
        w=(np.array(p['R']).reshape(3,3)@P.T).T*p['s']+np.array(p['p']);c0=np.floor(w[t].mean(1)[:,:2]/2048).astype(int);t=t[[tuple(x) not in perto for x in c0.tolist()]]
        if not len(t):mesh[c]=None;return None
    if p['m']:P=(P-O)*E
    m.vertices.add(f.nv);m.vertices.foreach_set('co',P.astype('f4').ravel());m.loops.add(len(t)*3);m.loops.foreach_set('vertex_index',t.ravel());m.polygons.add(len(t));m.polygons.foreach_set('loop_start',np.arange(len(t),dtype='i4')*3)
    if f.uv is not None:u=np.nan_to_num(f.uv[t.ravel()]).copy();u[:,1]=1-u[:,1];m.uv_layers.new(name='UVMap').data.foreach_set('uv',u.ravel().astype('f4'))
    if f.cor is not None:m.color_attributes.new('tinta','FLOAT_COLOR','POINT').data.foreach_set('color',f.cor.ravel())
    if f.peso is not None:
        for q in range(2):w=np.ones((f.nv,4),'f4');w[:,:3]=f.peso[:,q*3:q*3+3];m.color_attributes.new(f'peso{q}','FLOAT_COLOR','POINT').data.foreach_set('color',w.ravel())
    m.update();m.materials.append(M)
    if f.n is not None and not p['m']:
        n=f.n/np.maximum(np.linalg.norm(f.n,axis=1,keepdims=True),1e-6);m.normals_split_custom_set_from_vertices(n.tolist())
    else:m.shade_smooth()
    mesh[c]=m;return m
formas={};eixo=next((p['p'] for p in J['pecas'] if p.get('ceu')==2),O.tolist());mudas=0;graos=0;camada=0;usa=0;meio=math.hypot(C['tronco'][1],C['tronco'][2])
def bota(p,W):
    m=malha(p)
    if m is None:return
    o=bpy.data.objects.new('o',m);o.matrix_world=W;S.collection.objects.link(o);return o
def matriz(p,extra=None):
    r=np.array(p['R']).reshape(3,3)*p['s'];t=(np.array(p['p'])-O)*E;M=np.eye(4);M[:3,:3]=r*E;M[:3,3]=t;return Matrix(M.tolist())
quem={}
for ip,p in enumerate(J['pecas']):
    if p['some']<.05:continue
    b=np.array(p['bola'][:3])-O;r=p['bola'][3];z=b@F
    if not p['pinta'].startswith('BSSky') and (r<np.linalg.norm(b)*.0025 if CINE else z<-r-600 or (np.linalg.norm(b)>r+4000 and np.linalg.norm(b-z*F)>max(z,0)*meio*1.1+r*1.6)):continue
    if 'moita' in p:
        try:
            a0,n0=J['moitas'][p['moita']];h=np.frombuffer(B[a0:a0+n0//32*32].tobytes(),'<f2').reshape(-1,16).astype('f4');m=malha(p)
            if m is None or not len(h):continue
            capim=p['pinta'].startswith('BSGrass');q=h[:,:3]+np.array(p['p'])-O;zz=q@F;lat=np.linalg.norm(q-zz[:,None]*F,axis=1);dd=np.linalg.norm(q,axis=1);ok=np.isfinite(h[:,:9]).all(1)&(dd<(6000 if capim else 1.2e5)) if CINE else np.isfinite(h[:,:9]).all(1)&(zz>-200)&(lat<zz*1.1+400)&(zz<(9000 if capim else 2e5))
            for w,v in zip(q[ok],h[ok]):
                if not capim and (math.floor((w[0]+O[0])/2048),math.floor((w[1]+O[1])/2048)) in perto:continue
                if capim:r=np.array([v[4:7],v[8:11],[v[12],v[7],v[11]]])*1.0
                else:r=np.array([[v[4],-v[5],0],[v[5],v[4],0],[0,0,1]])*v[3]
                X=np.eye(4);X[:3,:3]=r*E;X[:3,3]=w*E;o=bpy.data.objects.new('g',m);o.matrix_world=Matrix(X.tolist());S.collection.objects.link(o);mudas+=1
        except Exception as e:nota('moita '+type(e).__name__+' '+str(e)[:50])
        continue
    try:o=bota(p,Matrix.Identity(4) if p['m'] else matriz(p))
    except Exception as e:nota('erro '+type(e).__name__+' '+str(e)[:60]);continue
    if o:quem[ip]=o;o['k']=ip
    if o and p['pinta'].startswith('BSSky'):
        # o jogo desenha o ceu primeiro, atras de tudo: afastar a cupula, cada camada um pouco mais perto
        camada+=1;k=(16000 if p['ceu']==2 else 15500-camada*200);o.matrix_world=Matrix.Scale(k,4)@Matrix.Translation(-Vector(((np.array(eixo)-O)*E).tolist()))@o.matrix_world;o.visible_shadow=False;o.visible_diffuse=False
    usa+=1
for q in ([] if CINE else J.get('faiscas',[])):
    if q.get('cor',-1)<0:continue
    g=np.array(q['g'],'f8').reshape(-1,8);d=g[:,:3]-O;z=d@F;ok=(z>20)&(z<9000)&(np.linalg.norm(d-z[:,None]*F,axis=1)<z*1.1+g[:,3]*2)&(g[:,7]>.01)&np.isfinite(g).all(1);g=g[ok]
    if not len(g):continue
    n=len(g);c=(g[:,:3]-O)[:,None];h=g[:,3,None,None];cto=np.array([[-1,-1],[1,-1],[1,1],[-1,1]]);P=(c+h*(cto[:,:1]*R+cto[:,1:]*U))*E;f=type('X',(),{})();f.cor=np.repeat(g[:,4:],4,0).astype('f4');f.cor[:,:3]=np.clip(f.cor[:,:3],0,9)**2.2
    pp=dict(pinta='BSEffect',bits=(1<<37)|(1<<3),cor=q['cor'],tinta=q['tinta'],recorte=q.get('recorte',[0x100D,0]));M=material(pp,f)
    m=bpy.data.meshes.new('fa');m.from_pydata(P.reshape(-1,3).tolist(),[],(np.arange(n*4).reshape(-1,4)).tolist());m.uv_layers.new(name='UVMap').data.foreach_set('uv',np.tile([0,0,1,0,1,1,0,1],n).astype('f4'));m.color_attributes.new('tinta','FLOAT_COLOR','POINT').data.foreach_set('color',f.cor.ravel());m.materials.append(M);o=bpy.data.objects.new('fa',m);o.visible_shadow=False;S.collection.objects.link(o);graos+=n
print('graos',graos,'montadas',usa,'mudas',mudas,'faltou',faltou,'tempo',round(time.time()-t0))
cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);S.collection.objects.link(co);S.camera=co;M=np.eye(4);M[:3,0]=R;M[:3,1]=U;M[:3,2]=-F;co.matrix_world=Matrix(M.tolist());cam.sensor_width=36;cam.lens=18/C['tronco'][1];cam.clip_start=.05;cam.clip_end=1e7
sol=J.get('sol');lin=lambda c:np.array(c)**2.2
if sol:
    l=bpy.data.lights.new('s','SUN');l.color=lin(sol['cor'])/max(1e-3,lin(sol['cor']).max());am=np.mean(J['ambiente'],0);dir_=(am+np.array(sol['cor']))**2.2-am**2.2;l.color=(dir_/dir_.max()).tolist();l.energy=float(dir_.max())*math.pi;l.angle=.01;lo=bpy.data.objects.new('s',l);lo.rotation_mode='QUATERNION';lo.rotation_quaternion=Vector(sol['para']).to_track_quat('-Z','Y');S.collection.objects.link(lo)
wd=bpy.data.worlds.new('w');S.world=wd;wd.use_nodes=True;nt=wd.node_tree;bg=nt.nodes['Background'];ce=J['ceu'];g=nt.nodes.new('ShaderNodeTexCoord');se=nt.nodes.new('ShaderNodeSeparateXYZ');ra=nt.nodes.new('ShaderNodeValToRGB');nt.links.new(g.outputs[0],se.inputs[0]);nt.links.new(se.outputs[2],ra.inputs[0]);nt.links.new(ra.outputs[0],bg.inputs[0]);e=ra.color_ramp.elements;A=J['ambiente'];w=sorted([A[4],A[5]],key=sum);la=np.mean(A[:4],0);e[0].position=0;e[0].color=(*lin(w[0]),1);e[1].position=1;e[1].color=(*lin(w[1]),1);x=e.new(.5);x.color=(*lin(la),1);md=nt.nodes.new('ShaderNodeMapRange');md.inputs[1].default_value=-1;nt.links.new(se.outputs[2],md.inputs[0]);nt.links.new(md.outputs[0],ra.inputs[0])
S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=AM;S.cycles.use_denoising=True;S.cycles.max_bounces=4;S.cycles.transparent_max_bounces=24;S.render.resolution_x=LARG;S.render.resolution_y=LARG*9//16;S.render.threads_mode='FIXED';S.render.threads=int(os.environ.get('FIOS',max(2,os.cpu_count()-3)))
S.view_settings.view_transform='Standard';S.render.image_settings.media_type='MULTI_LAYER_IMAGE';S.render.image_settings.file_format='OPEN_EXR_MULTILAYER';S.view_layers[0].use_pass_z=True;S.view_layers[0].pass_alpha_threshold=.8;S.render.filepath=SAI
if CINE:exec(open(AQUI+os.environ.get('CONT','gemeo_cine.py'),encoding='utf8').read());sys.exit()
bpy.ops.render.render(write_still=True);print('pronto',round(time.time()-t0),'faltou',faltou)
