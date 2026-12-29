# PRISMA

**P**ercepção por **R**econstrução **I**nterna de **S**imulações, **M**alhas e **A**nimações

Um programa que **lê um jogo 3D por dentro, em números**, e depois **remonta a cena só com esses números**, sem usar nenhuma foto.

![Cena montada só com os dados](imagens/07_montagem_grande.jpg)

*Imagem desenhada no Blender a partir da leitura. Nenhum pixel veio da tela do jogo.*

> **English:** a Skyrim SE plugin that dumps the live scene (geometry, materials, textures, skeletons, sky, fog, lights, particles, sound) as plain data, plus Python/Blender tools that rebuild and re-render it, still or animated, without using screenshots. The data format is documented in [docs/FORMATO.md](docs/FORMATO.md), so you can write a reader for another game. Docs are in Portuguese.

## Para que serve

Nasceu para dar "cinco sentidos" a uma IA que testa mods. Uma foto da tela engana: não mostrou um quadril torcido 50 graus, e os números mostraram.

| Sentido | O que lê |
|---|---|
| Visão | distância de cada ponto da tela, objetos, luzes |
| Tato | raios em volta do personagem, altura do chão, contatos |
| Equilíbrio | todos os ossos, quadro a quadro |
| Audição | sons ativos e gravação do som do jogo |
| Matéria | forma, textura, metal, céu, neblina, faíscas, filtro de cor |

## Comece por aqui

1. **Sem jogo nenhum:** siga o [teste de 2 minutos](docs/COMO-USAR.md#1-teste-sem-jogo).
2. **No Skyrim:** [como instalar e usar](docs/COMO-USAR.md#2-no-skyrim).
3. **Em outro jogo:** [como levar para outro lugar](docs/OUTRO-JOGO.md).
4. **Como chegamos aqui:** [a história, com imagens](#a-história), logo abaixo.

## A história

Tudo isto aconteceu em um dia, 28 de dezembro de 2026, enquanto mexíamos nos mods de um Skyrim.

### 1. A ideia

> "Seus 5 sentidos, toque, a base de matemática…"

A IA testava os mods olhando fotos da tela, e errava. A proposta foi dar a ela sentidos de verdade, em números.

**Visão com distância.** Cada ponto claro está perto, cada ponto escuro está longe:

![Distância](imagens/01_distancia.jpg)

**O corpo, visto só pelos números:**

![Corpo](imagens/02_corpo_por_numeros.jpg)

Valeu na hora: os números mostraram que o personagem levitava com o quadril torcido 52 graus. A IA não tinha notado isso nas fotos.

### 2. Reconstruir o lugar

> "Se você anotar todas as informações que seus sentidos te derem, depois você usa essas informações para reconstruir a cena"

Primeira tentativa: 20 olhares em volta do personagem, juntados numa nuvem de pontos. Funcionou, mas cheia de buracos, e ainda usava as cores da tela:

![Vinte olhares](imagens/03_vinte_olhares.jpg)

### 3. Sem mistura

A tentativa seguinte retocava uma foto do jogo, e levou um puxão de orelha:

> "Sem mistura, usa só o programa. Monta a imagem com o programa primeiro, depois compara com a cena. O objetivo é ajudar você a melhorar o programa"

Aí nasceu a ordem `materia`: ler **do que cada coisa é feita**. A primeira tentativa derrubou o jogo, e por isso hoje cada peça é lida com proteção.

**Primeira montagem.** Dá para reconhecer tudo, mas os pinheiros não têm folhas e a armadura parece gesso:

![Primeira montagem](imagens/04_primeira_montagem.jpg)

**Voltaram as folhas.** Nas árvores do Skyrim, o que parecia transparência era a força do vento:

![Folhas](imagens/05_folhas.jpg)

**Metal, brilho das asas e faíscas:**

![Metal](imagens/06_metal_e_brilho.jpg)

**A versão grande:**

![Montagem grande](imagens/07_montagem_grande.jpg)

**A conferência.** Em cima o programa, embaixo o jogo. Até 20 metros, 96% das formas estavam certas:

![Programa e jogo](imagens/08_programa_e_jogo.jpg)

### 4. Em movimento

> "Novo desafio. Gravar um vídeo em tempo real da cena atual"

O programa passou a anotar o que muda a cada quadro: câmera, ossos, nuvens, brilhos e faíscas. No caminho achou o que deixava tudo apagado, o filtro de cor do jogo. Em cima o programa, embaixo o jogo, no mesmo instante:

![Filtro de cor](imagens/09_filtro_de_cor.jpg)

São 288 quadros, sem nenhuma foto. Clique na imagem para ver o vídeo.

[![Quatro momentos do vídeo](imagens/10_video.jpg)](imagens/video.mp4)

### O que falta

- Vento nas árvores e no capim
- Água mais fiel
- Montanhas ao longe
- Desenhar mais rápido
- Um nome definitivo

## O que tem em cada pasta

- `plugin-skyrim/`: o leitor, em C++, para Skyrim Special Edition
- `ferramentas/`: os programas que entendem e redesenham a leitura
- `exemplo/`: cria uma cena de mentira para testar sem jogo
- `docs/`: guias e formato dos arquivos
- `skill/`: instruções prontas para uma IA usar o programa

## Limites

- O plugin foi testado só no Skyrim SE **1.7.104**, no Windows.
- Vento nas árvores e no capim ainda não é lido.
- A água é uma aproximação.
- O desenho é lento: cerca de 12 segundos por quadro de vídeo em 960x540, num processador de 24 linhas.
- É uma ferramenta experimental. Salve o jogo antes de usar.

## O que não está aqui

Nenhum modelo, textura ou arquivo do Skyrim ou de mods. Nas imagens aparecem conteúdos de outras pessoas, que pertencem aos seus donos: Skyrim é da Bethesda, as asas são de Aion 2 (NCSoft) e a armadura é de Black Desert (Pearl Abyss). **As leituras que você fizer contêm cópias desses arquivos: use só para você e não publique a pasta de leituras.**

Já existem outras ferramentas que capturam cenas de jogos, como Ninja Ripper, RenderDoc e RTX Remix. Este projeto não tem ligação com elas, nem com a Bethesda, a NCSoft, a Pearl Abyss ou a Anthropic.

## Licença e créditos

GPL 3.0, a mesma do [CommonLibSSE-NG](https://github.com/alandtse/CommonLibSSE-NG), que o plugin usa. Também usa spdlog, DirectXTK, minhook e rapidcsv, baixados à parte.

A ideia dos cinco sentidos e a direção são do dono deste repositório. O código foi escrito com o Claude, da Anthropic.
