// Os sentidos: o jogo inteiro em numeros. "sente NOME" = um instante; "filma NOME S" = quadro a quadro. Sai em PASTA/NOME, quem le e percebe.py
#include <audioclient.h>
#include <mmdeviceapi.h>
#pragma comment(lib,"mmdevapi.lib")
namespace sentidos {
// copia do cabecalho do Windows 10 (o projeto compila mirando o Windows 7 e o esconde)
enum {ATIVA_PROCESSO=1};struct AtivaSom {int tipo;DWORD processo;int modo;};   // modo 0: so este programa e filhos
std::string esc(const char* s){std::string o;for(;s&&*s;++s){const auto c=(unsigned char)*s;if(c=='"'||c=='\\')o+='\\',o+=char(c);else if(c<32)o+=' ';else o+=char(c);}return o;}
std::string p3(const RE::NiPoint3& p){return std::format("[{:.2f},{:.2f},{:.2f}]",p.x,p.y,p.z);}
template<class T> void bin(const std::string& a,const std::vector<T>& v){std::ofstream o(a,std::ios::binary);o.write((const char*)v.data(),v.size()*sizeof(T));}
struct Raio {float d,nx,ny,nz;std::uint32_t quem,camada;};   // d<0: nada
struct Mundo {
    RE::bhkWorld* m{};std::uint32_t grupo{};float e{};
    Mundo(){const auto p=RE::PlayerCharacter::GetSingleton();const auto c=p->GetParentCell();m=c?c->GetbhkWorld():nullptr;RE::CFilter f;p->GetCollisionFilterInfo(f);grupo=f.GetSystemGroup();e=RE::bhkWorld::GetWorldScale();}
    Raio lanca(RE::NiPoint3 a,RE::NiPoint3 b)const{   // quem chama segura worldLock
        RE::bhkPickData k{};k.rayInput.from=RE::hkVector4(a.x*e,a.y*e,a.z*e,0);k.rayInput.to=RE::hkVector4(b.x*e,b.y*e,b.z*e,0);k.rayInput.filterInfo.SetCollisionLayer(RE::COL_LAYER::kLOS);k.rayInput.filterInfo.SetSystemGroup(grupo);k.rayOutput.Reset();m->PickObject(k);
        if(!k.rayOutput.HasHit())return{-1,0,0,0,0,0};const auto& n=k.rayOutput.normal.quad.m128_f32;const auto r=RE::TESHavokUtilities::FindCollidableRef(*k.rayOutput.rootCollidable);
        return{a.GetDistance(b)*k.rayOutput.hitFraction,n[0],n[1],n[2],r?r->GetFormID():0,std::uint32_t(k.rayOutput.rootCollidable->GetCollisionLayer())};}
};
// ---- visao: a profundidade de cada ponto da tela
std::string fundo(const std::string& arq){
    const auto r=RE::BSGraphics::Renderer::GetRendererDataSingleton();if(!r)return "sem desenho";const auto dev=reinterpret_cast<ID3D11Device*>(r->forwarder);const auto ctx=reinterpret_cast<ID3D11DeviceContext*>(r->context);
    const auto t=reinterpret_cast<ID3D11Texture2D*>(RE::BSGraphics::Renderer::GetSingleton()->GetDepthStencilData().depthStencils[0].texture);if(!t)return "sem profundidade";D3D11_TEXTURE2D_DESC d;t->GetDesc(&d);auto q=d;q.Usage=D3D11_USAGE_STAGING;q.BindFlags=0;q.CPUAccessFlags=D3D11_CPU_ACCESS_READ;q.MiscFlags=0;
    ID3D11Texture2D* c{};if(FAILED(dev->CreateTexture2D(&q,nullptr,&c)))return "sem copia";ctx->CopyResource(c,t);D3D11_MAPPED_SUBRESOURCE m;if(FAILED(ctx->Map(c,0,D3D11_MAP_READ,0,&m))){c->Release();return "sem leitura";}
    const int f=int(d.Format);std::vector<float> o(d.Width*d.Height);for(UINT y=0;y<d.Height;++y){const auto* l=(const std::uint8_t*)m.pData+y*m.RowPitch;for(UINT x=0;x<d.Width;++x){auto& v=o[y*d.Width+x];
        if(f==19||f==20)v=*(const float*)(l+x*8);else if(f==39||f==40)v=*(const float*)(l+x*4);else v=float(*(const std::uint32_t*)(l+x*4)&0xFFFFFF)/16777215.f;}}
    ctx->Unmap(c,0);c->Release();bin(arq,o);return std::format("{}x{} formato {}",d.Width,d.Height,f);}
// ---- geometria: cada ponto da pele, da roupa, e da arma, ja no lugar em que esta agora
float meia(std::uint16_t h){const int e=(h>>10)&31;const float m=float(h&1023)/1024.f;const float s=h&0x8000?-1.f:1.f;return e?s*std::ldexp(1+m,e-15):s*std::ldexp(m,-14);}
struct Malha {std::string nome,pai;bool escondida;std::uint32_t v0,nv,t0,nt;};
void malhas(RE::NiAVObject* raiz,std::vector<float>& V,std::vector<std::uint32_t>& T,std::vector<Malha>& L){
    RE::BSVisit::TraverseScenegraphGeometries(raiz,[&](RE::BSGeometry* g){
        const auto& gd=g->GetGeometryRuntimeData();const auto ts=g->AsTriShape();if(!ts)return RE::BSVisit::BSVisitControl::kContinue;bool esconde=false;for(RE::NiAVObject* o=g;o;o=o->parent)if(o->GetFlags().any(RE::NiAVObject::Flag::kHidden)){esconde=true;break;}
        Malha m{g->name.c_str()?g->name.c_str():"",g->parent&&g->parent->name.c_str()?g->parent->name.c_str():"",esconde,std::uint32_t(V.size()/3),0,std::uint32_t(T.size()/3),0};
        const auto si=gd.skinInstance.get();
        if(si&&si->skinPartition&&si->skinData&&si->bones){const auto sp=si->skinPartition.get();const std::uint32_t nv=sp->vertexCount;const auto nb=si->skinData->GetBoneCount();
            std::vector<RE::NiTransform> M(nb);for(std::uint32_t b=0;b<nb;++b)if(si->bones[b])M[b]=si->bones[b]->world*si->skinData->boneData[b].skinToBone;
            const auto b0=sp->numPartitions?sp->partitions[0].buffData:nullptr;if(!b0||!b0->rawVertexData||!nv||nv>200000)return RE::BSVisit::BSVisitControl::kContinue;
            auto vd=b0->vertexDesc;const auto tam=vd.GetSize(),ko=vd.GetAttributeOffset(RE::BSGraphics::Vertex::VA_SKINNING);
            const auto dyn=g->AsDynamicTriShape();const float* dv=dyn?(const float*)dyn->GetDynamicTrishapeRuntimeData().dynamicData:nullptr;const bool pos=vd.HasFlag(RE::BSGraphics::Vertex::VF_VERTEX);if(!pos&&!dv)return RE::BSVisit::BSVisitControl::kContinue;
            for(std::uint32_t k=0;k<nv;++k){const auto* p=b0->rawVertexData+k*tam;RE::NiPoint3 a=dv?RE::NiPoint3{dv[k*4],dv[k*4+1],dv[k*4+2]}:RE::NiPoint3{((const float*)p)[0],((const float*)p)[1],((const float*)p)[2]};RE::NiPoint3 s;float w=0;
                const auto* h=(const std::uint16_t*)(p+ko);const auto* ix=p+ko+8;for(int j=0;j<4;++j){const float q=meia(h[j]);if(q>0&&ix[j]<nb){s=s+(M[ix[j]]*a)*q;w+=q;}}if(w>0)s=s/w;V.insert(V.end(),{s.x,s.y,s.z});}
            for(std::uint32_t q=0;q<sp->numPartitions;++q){const auto& P=sp->partitions[q];const auto id=P.triList?P.triList:P.buffData?P.buffData->rawIndexData:nullptr;if(!id)continue;for(int k=0;k<P.triangles*3;++k)T.push_back(m.v0+id[k]);}
        }else if(const auto rd=gd.rendererData;rd&&rd->rawVertexData&&rd->rawIndexData&&!g->AsDynamicTriShape()){const auto& q=ts->GetTrishapeRuntimeData();auto vd=gd.vertexDesc;const auto tam=vd.GetSize();
            for(int k=0;k<q.vertexCount;++k){const auto* p=(const float*)(rd->rawVertexData+k*tam);const auto s=g->world*RE::NiPoint3{p[0],p[1],p[2]};V.insert(V.end(),{s.x,s.y,s.z});}for(int k=0;k<q.triangleCount*3;++k)T.push_back(m.v0+rd->rawIndexData[k]);
        }else return RE::BSVisit::BSVisitControl::kContinue;
        m.nv=std::uint32_t(V.size()/3)-m.v0;m.nt=std::uint32_t(T.size()/3)-m.t0;L.push_back(m);return RE::BSVisit::BSVisitControl::kContinue;});}
// ---- audicao: o que esta tocando, segundo o jogo, e a onda de verdade (so do jogo, nao do resto do PC)
std::map<std::array<std::uint32_t,3>,std::uint32_t>& nomesSom(){static std::map<std::array<std::uint32_t,3>,std::uint32_t> m;if(m.empty())for(const auto f:RE::TESDataHandler::GetSingleton()->GetFormArray<RE::BGSSoundDescriptorForm>())if(f&&f->soundDescriptor)if(const auto s=skyrim_cast<RE::BGSStandardSoundDef*>(f->soundDescriptor))for(const auto& i:s->soundFiles){std::array<std::uint32_t,3> k;std::memcpy(k.data(),&i,12);m[k]=f->GetFormID();}return m;}
struct Som {std::uint32_t id,quem;float vol,dist;std::uint32_t dur;};
std::vector<Som> sons(){std::vector<Som> r;const auto a=RE::BSAudioManager::GetSingleton();if(!a)return r;for(const auto& [id,s]:a->activeSounds)if(s){std::array<std::uint32_t,3> k;std::memcpy(k.data(),&s->resourceID,12);const auto& n=nomesSom();const auto i=n.find(k);r.push_back({id,i==n.end()?0:i->second,s->volume,s->listenerDistance,s->durationMilliseconds});}return r;}
struct Pronto:IActivateAudioInterfaceCompletionHandler,IAgileObject {std::atomic<long> n{1};HANDLE e=CreateEventW(nullptr,FALSE,FALSE,nullptr);
    HRESULT STDMETHODCALLTYPE QueryInterface(REFIID i,void** o)override{if(i==__uuidof(IUnknown)||i==__uuidof(IActivateAudioInterfaceCompletionHandler))*o=static_cast<IActivateAudioInterfaceCompletionHandler*>(this);else if(i==__uuidof(IAgileObject))*o=static_cast<IAgileObject*>(this);else{*o=nullptr;return E_NOINTERFACE;}AddRef();return S_OK;}
    ULONG STDMETHODCALLTYPE AddRef()override{return ++n;}ULONG STDMETHODCALLTYPE Release()override{return --n;}
    HRESULT STDMETHODCALLTYPE ActivateCompleted(IActivateAudioInterfaceAsyncOperation*)override{SetEvent(e);return S_OK;}};
std::string ouve(const std::string& arq,float seg){   // fora da linha do jogo
    CoInitializeEx(nullptr,COINIT_MULTITHREADED);static Pronto* h=new Pronto;AtivaSom a{ATIVA_PROCESSO,GetCurrentProcessId(),0};
    PROPVARIANT v{};v.vt=VT_BLOB;v.blob.cbSize=sizeof a;v.blob.pBlobData=(BYTE*)&a;IActivateAudioInterfaceAsyncOperation* op{};HRESULT r=ActivateAudioInterfaceAsync(L"VAD\\Process_Loopback",__uuidof(IAudioClient),&v,h,&op);if(FAILED(r))return std::format("som: ativar {:X}",unsigned(r));
    if(WaitForSingleObject(h->e,3000)!=WAIT_OBJECT_0)return "som: demorou";IUnknown* u{};HRESULT x=E_FAIL;op->GetActivateResult(&x,&u);op->Release();if(FAILED(x)||!u)return std::format("som: negado {:X}",unsigned(x));
    IAudioClient* c{};u->QueryInterface(__uuidof(IAudioClient),(void**)&c);u->Release();WAVEFORMATEX w{WAVE_FORMAT_PCM,2,48000,192000,4,16,0};r=c->Initialize(AUDCLNT_SHAREMODE_SHARED,AUDCLNT_STREAMFLAGS_LOOPBACK|AUDCLNT_STREAMFLAGS_AUTOCONVERTPCM,2000000,0,&w,nullptr);IAudioCaptureClient* k{};if(SUCCEEDED(r))r=c->GetService(__uuidof(IAudioCaptureClient),(void**)&k);if(FAILED(r)){c->Release();return std::format("som: preparar {:X}",unsigned(r));}
    std::vector<std::int16_t> o;c->Start();const auto t0=GetTickCount64();while(GetTickCount64()-t0<ULONGLONG(seg*1000)){Sleep(10);UINT32 n=0;while(SUCCEEDED(k->GetNextPacketSize(&n))&&n){BYTE* p{};DWORD f{};if(FAILED(k->GetBuffer(&p,&n,&f,nullptr,nullptr)))break;const auto s=o.size();o.resize(s+n*2);if(!(f&AUDCLNT_BUFFERFLAGS_SILENT))std::memcpy(&o[s],p,n*4);k->ReleaseBuffer(n);}}
    c->Stop();k->Release();c->Release();std::ofstream z(arq,std::ios::binary);const std::uint32_t b=std::uint32_t(o.size()*2),b2=b+36,q=16;z.write("RIFF",4);z.write((char*)&b2,4);z.write("WAVEfmt ",8);z.write((char*)&q,4);z.write((char*)&w,16);z.write("data",4);z.write((char*)&b,4);z.write((char*)o.data(),b);return std::format("som: {:.2f}s",o.size()/96000.f);}
// ---- corpo
std::vector<RE::NiAVObject*> nos(RE::NiAVObject* r,std::vector<int>& pai){std::vector<RE::NiAVObject*> v;const std::function<void(RE::NiAVObject*,int)> f=[&](RE::NiAVObject* o,int p){const auto n=o?o->AsNode():nullptr;if(!n)return;int eu=p;if(n->name.c_str()&&*n->name.c_str()){eu=int(v.size());v.push_back(n);pai.push_back(p);}for(const auto& c:n->GetChildren())f(c.get(),eu);};f(r,-1);return v;}
std::string estado(){const auto p=RE::PlayerCharacter::GetSingleton();RE::NiPoint3 v;p->GetLinearVelocity(v);const auto av=p->AsActorValueOwner();return std::format("\"pos\":{},\"rumo\":{:.4f},\"vel\":{},\"vida\":{:.0f},\"vigor\":{:.0f},\"magia\":{:.0f},\"voo\":{},\"flutua\":{},\"arma\":{},\"luta\":{},\"agua\":{}",p3(p->GetPosition()),p->GetAngleZ(),p3(v),av->GetActorValue(RE::ActorValue::kHealth),av->GetActorValue(RE::ActorValue::kStamina),av->GetActorValue(RE::ActorValue::kMagicka),noAr(),false,p->AsActorState()->IsWeaponDrawn(),p->IsInCombat(),p->AsActorState()->IsSwimming());}
std::string pasta(const std::string& n){const auto d=raiz()+n+"/";std::error_code e;std::filesystem::create_directories(d,e);return d;}
std::string sente(const std::string& n,std::string(*foto)(const std::string&,int)){
    const auto d=pasta(n);const auto pl=RE::PlayerCharacter::GetSingleton();const auto c3=pl->Get3D(false);const auto cam=RE::Main::WorldRootCamera();const auto cel=pl->GetParentCell();if(!c3||!cam||!cel)return "sem personagem";
    std::string diz=foto(d+"cor.bmp",1)+" | fundo "+fundo(d+"fundo.bin");std::ofstream o(d+"cena.json");const auto& f=cam->GetRuntimeData2().viewFrustum;const auto& R=cam->world.rotate;const auto C=cam->world.translate;const auto col=[&](int k){return RE::NiPoint3{R.entry[0][k],R.entry[1][k],R.entry[2][k]};};const auto F=col(0),U=col(1),D=col(2);
    const auto pos=pl->GetPosition();const bool dentro=cel->IsInteriorCell();
    o<<std::format("{{\"celula\":\"{}\",\"dentro\":{},\"hora\":{:.2f},\"fundo\":\"{}\",\n\"eu\":{{{}}},\n\"camera\":{{\"pos\":{},\"frente\":[{:.5f},{:.5f},{:.5f}],\"cima\":[{:.5f},{:.5f},{:.5f}],\"direita\":[{:.5f},{:.5f},{:.5f}],\"tronco\":[{:.5f},{:.5f},{:.5f},{:.5f},{:.3f},{:.1f}]}},\n",esc(cel->GetFormEditorID()),dentro,RE::Calendar::GetSingleton()->GetHour(),diz.substr(diz.find("fundo ")+6),estado(),p3(C),F.x,F.y,F.z,U.x,U.y,U.z,D.x,D.y,D.z,f.fLeft,f.fRight,f.fTop,f.fBottom,f.fNear,f.fFar);
    // tato a distancia: grade da camera, esfera em volta do peito e mapa de altura
    Mundo w;std::vector<Raio> g1,g2,g3;const auto peito=pos+RE::NiPoint3{0,0,90};constexpr int GX=128,GY=72,NE=1500,NM=97;const float passo=dentro?32.f:64.f,topo=dentro?70.f:3000.f;
    if(w.m){RE::BSReadLockGuard l(w.m->worldLock);for(int y=0;y<GY;++y)for(int x=0;x<GX;++x){const float a=f.fLeft+(f.fRight-f.fLeft)*(x+.5f)/GX,b=f.fTop+(f.fBottom-f.fTop)*(y+.5f)/GY;auto v=F+U*b+D*a;v.Unitize();g1.push_back(w.lanca(C,C+v*12000));}
        for(int k=0;k<NE;++k){const float z=1-2*(k+.5f)/NE,r=std::sqrt(1-z*z),a=k*2.39996323f;g2.push_back(w.lanca(peito,peito+RE::NiPoint3{r*std::cos(a),r*std::sin(a),z}*5000));}
        for(int y=0;y<NM;++y)for(int x=0;x<NM;++x){const RE::NiPoint3 a{pos.x+(x-NM/2)*passo,pos.y+(y-NM/2)*passo,pos.z+topo};g3.push_back(w.lanca(a,a-RE::NiPoint3{0,0,topo+4000}));}}
    bin(d+"raios_camera.bin",g1);bin(d+"raios_volta.bin",g2);bin(d+"raios_chao.bin",g3);o<<std::format("\"grade\":[{},{},{},{},{},{}],\n",GX,GY,NE,NM,passo,topo);
    std::vector<float> V;std::vector<std::uint32_t> T;std::vector<Malha> L;malhas(c3,V,T,L);bin(d+"pontos.bin",V);bin(d+"faces.bin",T);
    o<<"\"malhas\":[";for(std::size_t k=0;k<L.size();++k)o<<(k?",\n":"")<<std::format("[\"{}\",\"{}\",{},{},{},{},{}]",esc(L[k].nome.c_str()),esc(L[k].pai.c_str()),int(L[k].escondida),L[k].v0,L[k].nv,L[k].t0,L[k].nt);
    std::vector<int> pai;const auto N=nos(c3,pai);o<<"],\n\"nos\":[";for(std::size_t k=0;k<N.size();++k)o<<(k?",":"")<<std::format("[\"{}\",{},{}]",esc(N[k]->name.c_str()),pai[k],p3(N[k]->world.translate));
    o<<"],\n\"coisas\":[";int nc=0;RE::TES::GetSingleton()->ForEachReferenceInRange(pl,6000,[&](RE::TESObjectREFR* r){const auto b=r?r->GetBaseObject():nullptr;if(!b||r==pl||r->IsDisabled()||nc>=2500)return RE::BSContainer::ForEachResult::kContinue;const auto q=r->Get3D();const auto mo=b->As<RE::TESModel>();const auto a=r->As<RE::Actor>();
        o<<(nc++?",\n":"")<<std::format("{{\"id\":{},\"tipo\":\"{}\",\"nome\":\"{}\",\"modelo\":\"{}\",\"pos\":{},\"giro\":{},\"esc\":{:.3f},\"cx\":[{},{}]",r->GetFormID(),RE::FormTypeToString(b->GetFormType()),esc(r->GetName()),mo&&mo->GetModel()?esc(mo->GetModel()):"",p3(r->GetPosition()),p3(r->GetAngle()),r->GetScale(),p3(r->GetBoundMin()),p3(r->GetBoundMax()));
        if(q)o<<std::format(",\"bola\":[{:.1f},{:.1f},{:.1f},{:.1f}]",q->worldBound.center.x,q->worldBound.center.y,q->worldBound.center.z,q->worldBound.radius);if(a)o<<std::format(",\"vida\":{:.0f},\"morto\":{},\"inimigo\":{}",a->AsActorValueOwner()->GetActorValue(RE::ActorValue::kHealth),a->IsDead(),a->IsHostileToActor(pl));o<<"}";return RE::BSContainer::ForEachResult::kContinue;});
    o<<"],\n\"luzes\":[";if(const auto s=RE::BSShaderManager::State::GetSingleton().shadowSceneNode[0]){int k=0;const auto& r=s->GetRuntimeData();const auto uma=[&](RE::BSLight* l,int sombra){if(!l||!l->light)return;const auto& q=l->light->GetLightRuntimeData();o<<(k++?",":"")<<std::format("[{},{:.3f},{:.3f},{:.3f},{:.0f},{:.2f},{}]",p3(l->light->world.translate),q.diffuse.red,q.diffuse.green,q.diffuse.blue,q.radius.x,q.fade,sombra);};for(const auto& l:r.activeLights)uma(l.get(),0);for(const auto& l:r.activeShadowLights)uma(l.get(),1);}
    o<<"],\n\"sons\":[";{int k=0;for(const auto& s:sons())o<<(k++?",":"")<<std::format("[{},{},{:.3f},{:.1f},{}]",s.id,s.quem,s.vol,s.dist,s.dur);}
    const auto ceu=RE::Sky::GetSingleton();const auto cl=ceu?ceu->currentWeather:nullptr;o<<std::format("],\n\"clima\":{{\"id\":{},\"vento\":{},\"tipo\":{}}},\n\"efeitos\":[",cl?cl->GetFormID():0,cl?int(cl->data.windSpeed):0,cl?int(cl->data.flags.underlying()):0);
    if(const auto l=pl->AsMagicTarget()->GetActiveEffectList()){int k=0;for(const auto e:*l)if(e&&e->GetBaseObject()&&e->GetBaseObject()->GetFullName()&&*e->GetBaseObject()->GetFullName())o<<(k++?",":"")<<std::format("[\"{}\",{:.1f},{:.1f}]",esc(e->GetBaseObject()->GetFullName()),e->magnitude,e->duration);}
    o<<"],\n\"gosto\":[";{int k=0;for(const auto& [b,q]:pl->GetInventory()){const auto m=b?b->As<RE::MagicItem>():nullptr;if(!m||!(b->Is(RE::FormType::AlchemyItem)||b->Is(RE::FormType::Ingredient)))continue;o<<(k++?",\n":"")<<std::format("[\"{}\",{},[",esc(b->GetName()),q.first);int j=0;for(const auto e:m->effects)if(e&&e->baseEffect)o<<(j++?",":"")<<std::format("[\"{}\",{:.1f},{}]",esc(e->baseEffect->GetFullName()),e->GetMagnitude(),e->GetDuration());o<<"]]";}}
    o<<"]}";return diz+std::format(" | {} raios, {} pontos do corpo em {} pecas, {} ossos, {} coisas",g1.size()+g2.size()+g3.size(),V.size()/3,L.size(),N.size(),nc);}
// ---- quadro a quadro: todos os ossos (lugar e giro), estado, som e o que cada osso esta atravessando
struct Filme {std::vector<float> R;std::vector<std::uint32_t> Q;std::vector<RE::NiPointer<RE::NiAVObject>> N;std::vector<int> pai;std::vector<std::string> eventos;std::set<std::uint32_t> tocando;std::uint32_t nq{};long long ult{-1};};
constexpr int CAB=24;
void quadro(Filme& z,long long t){
    const auto pl=RE::PlayerCharacter::GetSingleton();const auto c3=pl->Get3D(false);const auto cam=RE::Main::WorldRootCamera();if(!c3||!cam||t<=z.ult+3)return;z.ult=t;if(z.N.empty()){for(const auto n:nos(c3,z.pai))z.N.emplace_back(n);z.R.reserve(400*(CAB+z.N.size()*7));}
    RE::NiPoint3 v;pl->GetLinearVelocity(v);const auto p=pl->GetPosition();const auto& R=cam->world.rotate;const auto& C=cam->world.translate;float sp=0;pl->GetGraphVariableFloat("Speed",sp);const auto av=pl->AsActorValueOwner();
    const float h[CAB]{float(t)/1000,p.x,p.y,p.z,pl->GetAngleZ(),v.x,v.y,v.z,C.x,C.y,C.z,R.entry[0][0],R.entry[1][0],R.entry[2][0],float(noAr()),float(false),float(pl->AsActorState()->IsWeaponDrawn()),float(pl->AsActorState()->actorState1.sprinting),sp,av->GetActorValue(RE::ActorValue::kHealth),av->GetActorValue(RE::ActorValue::kStamina),float(pl->IsInCombat()),0,0};z.R.insert(z.R.end(),h,h+CAB);
    for(const auto& n:z.N){const auto& w=n->world;RE::NiQuaternion q(w.rotate);z.R.insert(z.R.end(),{w.translate.x,w.translate.y,w.translate.z,q.w,q.x,q.y,q.z});}
    Mundo w;if(w.m){RE::BSReadLockGuard l(w.m->worldLock);for(std::size_t k=0;k<z.N.size();++k){const int a=z.pai[k];std::uint32_t r=0;if(a>0){const auto &A=z.N[a]->world.translate,&B=z.N[k]->world.translate;const float d=A.GetDistance(B);if(d>4&&d<400){const auto q=w.lanca(A,B);if(q.d>=0)r=q.quem?q.quem:1;}}z.Q.push_back(r);}}else z.Q.resize(z.Q.size()+z.N.size());
    std::set<std::uint32_t> agora;for(const auto& s:sons()){agora.insert(s.id);if(!z.tocando.contains(s.id))z.eventos.push_back(std::format("[{:.3f},{},{:.3f},{:.1f},{}]",float(t)/1000,s.quem,s.vol,s.dist,s.dur));}z.tocando=agora;++z.nq;}
std::string fecha(Filme& z,const std::string& n,const std::string& som){const auto d=pasta(n);bin(d+"filme.bin",z.R);bin(d+"filme_toque.bin",z.Q);std::ofstream o(d+"filme.json");o<<std::format("{{\"quadros\":{},\"cab\":{},\"som\":\"{}\",\"nos\":[",z.nq,CAB,som);for(std::size_t k=0;k<z.N.size();++k)o<<(k?",":"")<<std::format("[\"{}\",{}]",esc(z.N[k]->name.c_str()),z.pai[k]);o<<"],\n\"sons\":[";for(std::size_t k=0;k<z.eventos.size();++k)o<<(k?",":"")<<z.eventos[k];o<<"]}";return std::format("filme {} quadros, {} ossos, {} sons novos, {}",z.nq,z.N.size(),z.eventos.size(),som);}
// ---- olhar em volta: camera livre, 12 pontos em roda olhando para o personagem e 8 do personagem para fora
bool volta(const std::string& n,float R,std::string(*foto)(const std::string&,int),std::function<bool(std::function<void()>)> jogo,std::function<void(float)> espera,std::function<void(const std::string&)> diz){
    bool foi=false;std::vector<std::pair<RE::NiPoint3,RE::NiPoint3>> L;
    jogo([&]{const auto pc=RE::PlayerCamera::GetSingleton();const auto pl=RE::PlayerCharacter::GetSingleton();if(!pc||pc->IsInFreeCameraMode())return;const auto o=pl->GetPosition()+RE::NiPoint3{0,0,95};Mundo w;if(!w.m)return;RE::BSReadLockGuard g(w.m->worldLock);
        for(int k=0;k<20;++k){const bool roda=k<12;const float a=(roda?k*30.f:(k-12)*45.f)/57.29578f,alto=roda?(k%3==0?1.05f:k%3==1?.45f:.12f):0;const RE::NiPoint3 d{std::sin(a),std::cos(a),alto};auto p=o+d*(roda?R:45.f);const auto t=w.lanca(o,p);if(t.d>=0)p=o+(p-o)*std::max(.05f,(t.d-18)/o.GetDistance(p));
            L.push_back({p,roda?o:p+RE::NiPoint3{d.x,d.y,(k&1)?-.45f:.1f}*100});}
        pc->ToggleFreeCameraMode(false);foi=true;});
    if(!foi)return false;int ok=0;
    for(std::size_t k=0;k<L.size();++k){const auto poe=[&]{const auto pc=RE::PlayerCamera::GetSingleton();if(!pc->IsInFreeCameraMode())return;const auto f=static_cast<RE::FreeCameraState*>(pc->currentState.get());const auto v=L[k].second-L[k].first;f->translation=L[k].first;f->rotation={-std::atan2(v.z,std::hypot(v.x,v.y)),std::atan2(v.x,v.y)};};
        jogo(poe);espera(.28f);bool livre=false;jogo([&]{livre=RE::PlayerCamera::GetSingleton()->IsInFreeCameraMode();if(livre){sente(std::format("{}_{:02}",n,k),foto);++ok;}});if(!livre)break;}
    jogo([&]{const auto pc=RE::PlayerCamera::GetSingleton();if(pc->IsInFreeCameraMode())pc->ToggleFreeCameraMode(false);});diz(std::format("{} olhares",ok));return ok==int(L.size());}
// a mesma vista, com o tempo parado, em N x N pedacos com zoom: detalhe de verdade do jogo, montado depois por mosaico.py
bool mosaico(const std::string& n,int N,std::string(*foto)(const std::string&,int),std::function<bool(std::function<void()>)> jogo,std::function<void(float)> espera,std::function<void(const std::string&)> diz){
    bool foi=false;RE::NiPoint3 olho,F,U,D;float w0=0,tx=0,ty=0;
    if(!jogo([&]{sente(n+"_base",foto);const auto pc=RE::PlayerCamera::GetSingleton();const auto c=RE::Main::WorldRootCamera();if(!pc||!c||pc->IsInFreeCameraMode())return;const auto& R=c->world.rotate;olho=c->world.translate;F={R.entry[0][0],R.entry[1][0],R.entry[2][0]};U={R.entry[0][1],R.entry[1][1],R.entry[2][1]};D={R.entry[0][2],R.entry[1][2],R.entry[2][2]};
        const auto& f=c->GetRuntimeData2().viewFrustum;tx=f.fRight;ty=f.fTop;w0=pc->worldFOV;pc->ToggleFreeCameraMode(true);foi=true;})||!foi)return false;
    int ok=0;const float sobra=1.3f,novo=2*std::atan(std::tan(w0/114.5916f)*sobra/N)*57.29578f;
    for(int k=0;k<N*N;++k){const float u=(2*(k%N)+1.f)/N-1,v=1-(2*(k/N)+1.f)/N;const auto d=F+D*(u*tx)+U*(v*ty);
        jogo([&]{const auto pc=RE::PlayerCamera::GetSingleton();if(!pc->IsInFreeCameraMode())return;pc->worldFOV=novo;const auto f=static_cast<RE::FreeCameraState*>(pc->currentState.get());f->translation=olho;f->rotation={-std::atan2(d.z,std::hypot(d.x,d.y)),std::atan2(d.x,d.y)};});
        espera(k?.45f:.9f);bool livre=false;jogo([&]{livre=RE::PlayerCamera::GetSingleton()->IsInFreeCameraMode();if(livre){sente(std::format("{}_{:02}",n,k),foto);++ok;}});if(!livre)break;}
    if(!jogo([&]{const auto pc=RE::PlayerCamera::GetSingleton();pc->worldFOV=w0;if(pc->IsInFreeCameraMode())pc->ToggleFreeCameraMode(false);RE::Main::GetSingleton()->freezeTime=false;}))RE::Main::GetSingleton()->freezeTime=false;
    diz(std::format("{} pedacos, abertura {:.1f} -> {:.1f}",ok,w0,novo));return ok==N*N;}
}
