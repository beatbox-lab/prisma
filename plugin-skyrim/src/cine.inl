// Cinema: a materia em movimento. materia le tudo uma vez; aqui, a cada quadro do jogo, so o que mudou (camera, ossos, pecas soltas, textura que corre, faiscas). Sai em sentidos/NOME/cine.bin
namespace cine {
struct Rolo {std::vector<RE::NiPointer<RE::BSGeometry>> pecas,faiscas;std::vector<std::uint8_t> b;std::vector<std::vector<float>> osso,lugar,uv;long long t0=0;int quadros=0;
    template<class T> void poe(const T& x){const auto p=(const std::uint8_t*)&x;b.insert(b.end(),p,p+sizeof(T));}
    void lista(const std::vector<float>& v){const auto p=(const std::uint8_t*)v.data();b.insert(b.end(),p,p+v.size()*4);}
    static void junta(std::vector<float>& v,const RE::NiTransform& M){for(int a=0;a<3;++a)for(int c=0;c<3;++c)v.push_back(M.rotate.entry[a][c]*M.scale);v.insert(v.end(),{M.translate.x,M.translate.y,M.translate.z});}
};
inline void quadro(Rolo& z,long long agora){
    const auto cam=RE::Main::WorldRootCamera();if(!cam)return;if(!z.quadros)z.t0=agora;const auto& f=cam->GetRuntimeData2().viewFrustum;
    z.poe('Q');z.poe(float(agora-z.t0)/1000.f);std::vector<float> c;RE::NiTransform W=cam->world;W.scale=1;Rolo::junta(c,W);c.insert(c.end(),{f.fLeft,f.fRight,f.fTop,f.fBottom});z.lista(c);
    z.osso.resize(z.pecas.size());z.lugar.resize(z.pecas.size());z.uv.resize(z.pecas.size());
    for(std::size_t k=0;k<z.pecas.size();++k){const auto g=z.pecas[k].get();if(!g)continue;materia::seguro([&]{const auto& gd=g->GetGeometryRuntimeData();std::vector<float> v;
            if(const auto si=gd.skinInstance.get();si&&si->skinData&&si->bones){const auto n=si->skinData->GetBoneCount();v.reserve(n*12);for(std::uint32_t b=0;b<n;++b)Rolo::junta(v,si->bones[b]?si->bones[b]->world*si->skinData->boneData[b].skinToBone:RE::NiTransform{});if(v!=z.osso[k]){z.poe('O');z.poe(int(k));z.poe(int(n));z.lista(v);z.osso[k]=std::move(v);}}
            else{Rolo::junta(v,g->world);if(v!=z.lugar[k]){if(z.quadros){z.poe('L');z.poe(int(k));z.lista(v);}z.lugar[k]=std::move(v);}}
            const auto sp=static_cast<RE::BSShaderProperty*>(gd.shaderProperty.get());if(sp&&sp->material){const auto m=sp->material;std::vector<float> u{m->texCoordOffset[0].x,m->texCoordOffset[0].y,m->texCoordScale[0].x,m->texCoordScale[0].y};if(u!=z.uv[k]){if(z.quadros){z.poe('U');z.poe(int(k));z.lista(u);}z.uv[k]=std::move(u);}}});}
    for(std::size_t k=0;k<z.faiscas.size();++k){const auto n=netimmerse_cast<RE::NiParticles*>(z.faiscas[k].get());if(!n)continue;materia::seguro([&]{const auto d=n->GetParticlesRuntimeData().particleData.get();if(!d)return;const auto& r=d->GetParticlesRuntimeData();const int q=std::min<int>(d->GetActiveVertexCount(),400);if(q<0||(q&&!r.positions))return;bool mundo=false;if(const auto y=netimmerse_cast<RE::NiParticleSystem*>(n))mundo=y->GetParticleSystemRuntimeData().isWorldspace;
            std::vector<float> v;for(int j=0;j<q;++j){const RE::NiPoint3 a{r.positions[j].x,r.positions[j].y,r.positions[j].z};const auto p=mundo?a:n->world*a;const RE::NiColorA w=r.color?r.color[j]:RE::NiColorA{1,1,1,1};v.insert(v.end(),{p.x,p.y,p.z,(r.radii?r.radii[j]:1)*(r.sizes?r.sizes[j]:1)*n->world.scale,w.red,w.green,w.blue,w.alpha});}
            z.poe('F');z.poe(int(k));z.poe(q);z.lista(v);});}
    z.poe('E');++z.quadros;}
inline bool vaidade(bool liga){const auto k=RE::PlayerCamera::GetSingleton();if(!k)return false;const auto q=k->GetRuntimeData().cameraStates[liga?RE::CameraState::kAutoVanity:RE::CameraState::kThirdPerson].get();if(!q)return false;if(k->currentState.get()!=q)k->SetState(q);return true;}
}
