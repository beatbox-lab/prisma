# Levar para outro jogo

O projeto tem duas metades:

1. **O leitor**, que roda dentro do jogo. É diferente para cada jogo.
2. **As ferramentas**, que leem os arquivos. **São as mesmas para todos.**

Então, para outro jogo, você escreve só um leitor novo que grave os arquivos descritos em [FORMATO.md](FORMATO.md).

## Caminho sugerido

1. Rode `exemplo/cena_teste.py`. Ele mostra o mínimo que o leitor precisa gravar, em menos de 60 linhas.
2. Ache a forma oficial de fazer mods do seu jogo:
   - **Unity:** BepInEx. Percorra os `Renderer` da cena e grave `Mesh`, `Material` e `Texture`.
   - **Unreal:** UE4SS, ou um plugin no próprio editor se o projeto for seu.
   - **Godot, Blender ou motor próprio:** um script que percorra os objetos da cena.
   - **Bethesda (Fallout 4, Starfield):** parecido com o nosso, com a CommonLib daquele jogo.
3. Comece pequeno, nesta ordem, conferindo a cada passo:
   1. câmera e formas, sem textura
   2. textura de cor
   3. sol, luz ambiente e céu
   4. relevo e metal
   5. personagem, com os pontos já na posição final
   6. movimento (`cine.bin`)
4. Compare com a tela do jogo só **depois** de montar. O que estiver diferente é o que o leitor ainda não percebe.

Esses caminhos para outros jogos são sugestões: até agora só testamos no Skyrim.

## O que é do Skyrim nas ferramentas

O `gemeo.py` entende alguns nomes do Skyrim. No seu leitor, use os mesmos nomes para ganhar o mesmo tratamento:

- `BSLightingShaderProperty`: superfície comum
- `BSEffectShaderProperty`: brilho e efeito transparente
- `BSWaterShaderProperty`: água
- `BSSkyShaderProperty`: céu e nuvens
- 70 unidades valem 1 metro (`E` no `gemeo.py`, `M` no `percebe.py`)

## O que aprendemos do jeito difícil

- Proteja cada leitura contra erro. Uma peça estranha já derrubou o jogo; agora ela é pulada e contada.
- Leia tudo dentro do mesmo quadro, senão a câmera e o corpo não combinam.
- Copie as texturas em pequenos grupos, para o jogo não travar.
- Leia o filtro de cor final do jogo. Sem ele, tudo parece apagado.
- Transparência do ponto nem sempre é transparência: nas árvores do Skyrim é a força do vento.

## Regras

Use em jogos de um jogador e que permitam mods. **Não use em jogos online:** isso costuma violar as regras e pode dar banimento. Não contorne proteções, e não publique modelos ou texturas de outras pessoas.
