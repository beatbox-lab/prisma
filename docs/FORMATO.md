# Formato dos arquivos

Cada leitura é uma pasta `PERCEPCAO/NOME/`. O exemplo mais simples e completo está em [`exemplo/cena_teste.py`](../exemplo/cena_teste.py).

## Convenções

- Eixo Z para cima. 70 unidades = 1 metro.
- Números em little-endian.
- Matriz `R`: 9 números, linha por linha. Ponto no mundo = `R * ponto * s + p`.

## cena.json

O necessário para desenhar é só a câmera:

```json
{"camera": {"pos": [x,y,z], "frente": [..], "cima": [..], "direita": [..],
            "tronco": [esquerda, direita, topo, base, perto, longe]}}
```

`tronco` são as aberturas da lente (tangentes): uma lente de 90 graus na horizontal tem direita = 1. O `percebe.py` usa também personagem, objetos, luzes e sons, que o plugin grava no mesmo arquivo.

## materia.json

| Campo | O que é |
|---|---|
| `ceu` | 17 cores. Usadas: 0 alto, 7 meio, 8 horizonte, 1 neblina perto, 12 neblina longe |
| `ambiente` | 6 cores da luz ambiente: +x, -x, +y, -y, +z, -z |
| `nevoa` | início, fim, potência, máximo |
| `sol` | `para` (direção para onde a luz vai), `cor`, `fade` |
| `filtro` | opcional. `c[9..15]` = saturação, brilho, contraste, força da tinta, tinta RGB |
| `formas` | descrição dos blocos em `formas.bin` |
| `texturas` | `nome`, `w`, `h`, `fmt` (número DXGI), `cubo`. O arquivo é `tex/N.dds` |
| `pecas` | uma por objeto desenhado |
| `moitas` | capim e árvores repetidas (opcional, pode ser `[]`) |
| `faiscas` | partículas (opcional) |
| `perdidas` | o que o leitor não entendeu, com a contagem |

### Uma forma

`nv` pontos, `nt` triângulos, `tam` bytes por ponto, `v` [início, tamanho], `t` [início, bytes por índice: 2 ou 4], `p` [início, quantos floats] ou `[0,0]`.

`p` guarda posições já calculadas, usadas quando a peça tem ossos.

`desc` diz o que há em cada ponto:
- bits 0 a 3: tamanho dividido por 4
- posição do atributo `k`, em bytes: `(desc >> (4*k+2)) & 0x3C`, com k = 1 uv, 3 normal, 4 tangente, 5 cor, 6 pele, 7 chão
- bits 44 em diante: 1 ponto, 2 uv, 8 normal, 16 tangente, 32 cor, 64 pele, 128 chão

Tipos: ponto = 3 floats; uv = 2 meio-floats; normal e cor = bytes; pele = 4 meio-floats de peso e 4 bytes de osso.

### Uma peça

| Campo | O que é |
|---|---|
| `f` | número da forma |
| `m` | 1 se os pontos já estão no mundo (peças com ossos), 0 se não |
| `R`, `p`, `s` | giro, lugar e escala |
| `bola` | centro e raio |
| `pinta` | tipo de desenho (veja [OUTRO-JOGO.md](OUTRO-JOGO.md)) |
| `classe`, `tipo`, `bits` | detalhes do material do Skyrim. Na dúvida, `"BSTriShape"`, 0 e 0 |
| `cor`, `relevo` | número da textura |
| `uv` | deslocamento x, y e escala x, y |
| `brilho` | cor, força e polimento |
| `acende` | luz própria: cor e força. Precisa do bit 22 em `bits` |
| `recorte` | modo e limite da transparência |
| `todas`, `nomes` | texturas extras: reflexo, metal, aspereza |
| `some` | 0 a 1: abaixo de 0,05 não aparece |

## cine.bin

Uma fila de registros. Cada um começa com uma letra. Só entra o que mudou desde o quadro anterior.

| Letra | Conteúdo |
|---|---|
| `Q` | começa o quadro: tempo (float), câmera (9 giro + 3 lugar + 4 lente) |
| `O` | peça (int), ossos (int), e 12 floats por osso (9 giro + 3 lugar) |
| `L` | peça (int), 12 floats: nova posição |
| `U` | peça (int), 4 floats: uv novo |
| `F` | fonte de faísca (int), quantas (int), 8 floats cada: lugar, tamanho, cor |
| `E` | fim do quadro |
| `P` | número de uma foto de conferência (int) |

O primeiro quadro é o mesmo instante do `materia.json`.
