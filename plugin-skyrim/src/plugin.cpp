// Percepcao: le o jogo por dentro e escreve tudo em numeros. Ordens em PASTA/ordens.txt, resposta em PASTA/resposta.txt
#include <windows.h>
#include <d3d11.h>
#include <dxgi.h>
#include <array>
#include <atomic>
#include <chrono>
#include <filesystem>
#include <format>
#include <fstream>
#include <functional>
#include <future>
#include <map>
#include <set>
#include <sstream>
#include <thread>
#pragma comment(lib,"ole32.lib")
#pragma comment(lib,"user32.lib")
using namespace std::literals;
namespace {
// pasta de saida: primeira linha "pasta=..." de Data/SKSE/Plugins/Percepcao.ini
const std::string& raiz(){static const std::string r=[]{std::string p="C:/Percepcao/",l;std::ifstream f("./Data/SKSE/Plugins/Percepcao.ini");while(std::getline(f,l)){if(!l.empty()&&l.back()=='\r')l.pop_back();if(l.starts_with("pasta=")&&l.size()>6){p=l.substr(6);std::replace(p.begin(),p.end(),'\\','/');if(p.back()!='/')p+='/';}}return p;}();return r;}
long long agoraMs(){return std::chrono::duration_cast<std::chrono::milliseconds>(std::chrono::steady_clock::now().time_since_epoch()).count();}
bool noAr(){const auto p=RE::PlayerCharacter::GetSingleton();const auto c=p?p->GetCharController():nullptr;return c&&c->context.currentState!=RE::hkpCharacterStateType::kOnGround;}
#include "sentidos.inl"
#include "materia.inl"
#include "cine.inl"
std::ofstream sai;long long ini=0;
void diz(const std::string& s){sai<<std::format("{:.2f} {}",float(agoraMs()-ini)/1000,s)<<std::endl;}
void dorme(float s){std::this_thread::sleep_for(std::chrono::duration<float>(s));}
bool noJogo(std::function<void()> f){auto p=std::make_shared<std::promise<void>>();auto fu=p->get_future();SKSE::GetTaskInterface()->AddTask([p,f]{f();p->set_value();});return fu.wait_for(60s)==std::future_status::ready;}
std::string imagem(const std::string& arq,int passo){   // copia o ultimo quadro desenhado para um bmp
        const auto r=RE::BSGraphics::Renderer::GetRendererDataSingleton();if(!r)return "sem desenho";const auto dev=reinterpret_cast<ID3D11Device*>(r->forwarder);const auto ctx=reinterpret_cast<ID3D11DeviceContext*>(r->context);const auto sc=reinterpret_cast<IDXGISwapChain*>(r->renderWindows[0].swapChain);if(!dev||!ctx||!sc)return "sem tela";
        ID3D11Texture2D *t{},*c{};if(FAILED(sc->GetBuffer(0,__uuidof(ID3D11Texture2D),(void**)&t)))return "sem quadro";D3D11_TEXTURE2D_DESC d;t->GetDesc(&d);auto q=d;q.Usage=D3D11_USAGE_STAGING;q.BindFlags=0;q.CPUAccessFlags=D3D11_CPU_ACCESS_READ;q.MiscFlags=0;
        std::string e;if(d.SampleDesc.Count!=1)e="quadro com varias amostras";else if(FAILED(dev->CreateTexture2D(&q,nullptr,&c)))e="sem copia";else{ctx->CopyResource(c,t);D3D11_MAPPED_SUBRESOURCE m;
            if(FAILED(ctx->Map(c,0,D3D11_MAP_READ,0,&m)))e="sem leitura";else{const int W=int(d.Width)/passo,H=int(d.Height)/passo,L=(W*3+3)&~3;std::vector<unsigned char> o(L*H);const bool bgr=d.Format==DXGI_FORMAT_B8G8R8A8_UNORM||d.Format==DXGI_FORMAT_B8G8R8A8_UNORM_SRGB,dez=d.Format==DXGI_FORMAT_R10G10B10A2_UNORM;
                for(int y=0;y<H;++y)for(int x=0;x<W;++x){int s[3]{};for(int j=0;j<passo;++j)for(int i=0;i<passo;++i){const auto* p=(const unsigned char*)m.pData+(y*passo+j)*m.RowPitch+(x*passo+i)*4;if(dez){const auto v=*(const std::uint32_t*)p;s[2]+=(v&1023)>>2;s[1]+=((v>>10)&1023)>>2;s[0]+=((v>>20)&1023)>>2;}else{s[bgr?0:2]+=p[0];s[1]+=p[1];s[bgr?2:0]+=p[2];}}
                    auto* k=&o[(H-1-y)*L+x*3];for(int n=0;n<3;++n)k[n]=(unsigned char)(s[n]/(passo*passo));}
                ctx->Unmap(c,0);BITMAPFILEHEADER f{0x4D42,DWORD(54+o.size()),0,0,54};BITMAPINFOHEADER b{40,W,H,1,24,BI_RGB,DWORD(o.size()),0,0,0,0};std::ofstream z(arq,std::ios::binary);z.write((char*)&f,14);z.write((char*)&b,40);z.write((char*)o.data(),o.size());e=std::format("foto {} {}x{} formato {}",arq,W,H,int(d.Format));}}
        if(c)c->Release();if(t)t->Release();return e;}
bool faz(const std::string& linha){
    std::istringstream i(linha);std::string c;i>>c;if(c.empty())return true;bool ok=true;const auto J=[](std::function<void()> f){return noJogo(f);};const auto D=[](const std::string& s){diz(s);};const auto Z=[](float s){dorme(s);};
    if(c=="dorme"){float s=1;i>>s;dorme(s);}
    else if(c=="sente"){std::string n="agora";i>>n;ok=noJogo([n]{diz(sentidos::sente(n,imagem));});}
    else if(c=="filma"){std::string n="filme";float g=3;i>>n>>g;const auto z=std::make_shared<sentidos::Filme>();const auto som=std::make_shared<std::string>();const auto dir=sentidos::pasta(n);const auto t0=agoraMs();std::thread ov([=]{*som=sentidos::ouve(dir+"som.wav",g);});
        while(ok&&agoraMs()-t0<g*1000){ok=noJogo([=]{sentidos::quadro(*z,agoraMs()-t0);});dorme(.003f);}ov.join();diz(sentidos::fecha(*z,n,*som));}
    else if(c=="volta"){std::string n="volta";float R=450;i>>n>>R;ok=sentidos::volta(n,R,imagem,J,Z,D);}
    else if(c=="mosaico"){std::string n="mosaico";int N=4;i>>n>>N;ok=sentidos::mosaico(n,std::clamp(N,2,6),imagem,J,Z,D);}
    else if(c=="materia"){std::string n="materia";int teto=1024;i>>n>>teto;ok=materia::le(n,UINT(std::clamp(teto,64,4096)),imagem,J,D);}
    else if(c=="vaidade"){int q=1;i>>q;noJogo([&]{ok=cine::vaidade(q!=0);});}
    else if(c=="cine"){std::string n="cine";float g=8;int teto=1024;i>>n>>g>>teto;auto z=std::make_shared<cine::Rolo>();
        ok=materia::le(n,UINT(std::clamp(teto,64,4096)),imagem,J,D,[z](materia::Coleta& q){z->pecas=q.gp;z->faiscas=q.gf;cine::quadro(*z,agoraMs());});
        const auto t0=agoraMs();int fotos=0;while(ok&&agoraMs()-t0<g*1000){ok=noJogo([&]{cine::quadro(*z,agoraMs());if(agoraMs()-t0>fotos*2000+500){imagem(std::format("{}ref{}.bmp",sentidos::pasta(n),fotos),1);z->poe('P');z->poe(fotos);++fotos;}});dorme(.002f);}
        std::ofstream o(sentidos::pasta(n)+"cine.bin",std::ios::binary);o.write((const char*)z->b.data(),z->b.size());diz(std::format("cine {} quadros, {} pecas, {:.0f} MB",z->quadros,z->pecas.size(),z->b.size()/1e6));noJogo([z]{z->pecas.clear();z->faiscas.clear();});}
    else{diz("nao conheco: "+c);return false;}
    diz((ok?"ok ":"FALHOU ")+linha);return ok;
}
void espera(){namespace fs=std::filesystem;std::error_code e;fs::create_directories(raiz(),e);const auto arq=raiz()+"ordens.txt",lendo=raiz()+"lendo.txt";
    for(;;){dorme(.25f);if(!fs::exists(arq,e))continue;dorme(.05f);fs::remove(lendo,e);fs::rename(arq,lendo,e);if(e)continue;std::ifstream f(lendo);std::stringstream t;t<<f.rdbuf();f.close();auto s=t.str();if(s.starts_with("\xEF\xBB\xBF"))s=s.substr(3);std::replace(s.begin(),s.end(),'\n',';');std::replace(s.begin(),s.end(),'\r',' ');
        ini=agoraMs();sai.open(raiz()+"resposta.txt",std::ios::trunc);std::istringstream i(s);std::string o;bool bem=true;while(bem&&std::getline(i,o,';')){o.erase(0,o.find_first_not_of(' '));if(o.empty()||o.find_first_not_of(" \t")==o.npos)continue;
            auto pronto=std::make_shared<bool>(false);if(!noJogo([pronto]{const auto p=RE::PlayerCharacter::GetSingleton();*pronto=p&&p->Get3D(false)&&p->GetParentCell();})||!*pronto){diz("entre no jogo com um personagem primeiro");bem=false;break;}bem=faz(o);}
        diz("FIM");sai.close();}}
}
extern "C" __declspec(dllexport) constinit SKSE::PluginVersionData SKSEPlugin_Version=[]{
    SKSE::PluginVersionData d;d.PluginVersion({1,0,0,0});d.PluginName("Percepcao");d.AuthorName("Percepcao");
    d.UsesAddressLibrary();d.UsesNoStructs();d.CompatibleVersions({REL::Version(1,7,104,0)});return d;
}();
extern "C" __declspec(dllexport) bool SKSEPlugin_Load(const SKSE::LoadInterface* skse){
    SKSE::Init(skse);SKSE::GetMessagingInterface()->RegisterListener([](SKSE::MessagingInterface::Message* m){if(m->type==SKSE::MessagingInterface::kDataLoaded){static std::once_flag um;std::call_once(um,[]{std::thread(espera).detach();});}});return true;
}
