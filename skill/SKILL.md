---
name: percepcao
description: Percebe um jogo 3D por números (visão com distância, tato, corpo, equilíbrio, som, luz, matéria) e refaz a cena só com esses dados. Usar em testes e análises de mods no jogo, antes e depois de cada mudança.
---
# Percepção

A foto da tela engana; os números mostram. Use os dois: números para achar defeito, foto e opinião da pessoa para julgar beleza.

## Ciclo

1. Ver se o jogo está aberto com um personagem. Não fechar nem recarregar o jogo da pessoa.
2. Mandar ordens: `ferramentas/ordem.ps1 "sente antes"`. Lista em `docs/COMO-USAR.md`.
3. Ler: `percebe.py ve NOME` ou `percebe.py move NOME`.
4. Fazer a mudança, repetir a MESMA ordem e usar `percebe.py compara antes depois`.
5. Só dizer que está pronto com os números novos na mão.

## Refazer a cena

Primeiro montar só com os dados, depois comparar com a tela. Nunca usar `cor.bmp` para montar. A diferença mostra o que o leitor ainda não percebe; ver também `perdidas` em `materia.json`.

`gemeo.py` desenha, `acaba.py` põe neblina e filtro de cor, `gemeo_compara.py` confere.

## Armadilhas

- Nome de leitura sem espaço. Repetir um nome apaga a leitura anterior.
- `materia` ocupa até 640 MB; no `cine`, avisar a pessoa para não mexer no mouse.
- Um desenhista por vez: cada um usa uns 4 GB de memória.
- As leituras contêm modelos e texturas do jogo: nunca publicar.
