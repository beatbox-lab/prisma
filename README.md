# Percepção

*(nome provisório)*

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
4. **Como chegamos aqui:** [a história, com imagens](docs/HISTORIA.md).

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
