# Como usar

## 1. Teste sem jogo

Você precisa só do [Blender](https://www.blender.org/download/) (testado na versão 5.2). Ele já traz o Python com o que é necessário.

No PowerShell, dentro da pasta do projeto, ajuste o caminho do Blender:

```powershell
$B = "C:\Program Files\Blender Foundation\Blender 5.2"
$PY = "$B\5.2\python\bin\python.exe"
$env:PERCEPCAO = "C:\Percepcao"
$env:PYTHONUTF8 = "1"

& $PY exemplo\cena_teste.py
& "$B\blender.exe" -b -P ferramentas\gemeo.py -- teste C:\Percepcao\teste\a.exr 640 16
& $PY ferramentas\acaba.py teste C:\Percepcao\teste\a.exr C:\Percepcao\teste\a.jpg
```

Se deu certo, `C:\Percepcao\teste\a.jpg` fica assim:

![Exemplo](../imagens/exemplo.jpg)

## 2. No Skyrim

### Instalar

1. Skyrim Special Edition 1.7.104 com [SKSE64](https://skse.silverlock.org/) e [Address Library](https://www.nexusmods.com/skyrimspecialedition/mods/32444).
2. Baixe o plugin pronto em [Releases](../../../releases) e instale pelo Mod Organizer. Se fizer isso, pule para o passo 4.

   Ou compile você mesmo. Precisa do Visual Studio 2022 com C++ e CMake, e do Git:
   ```powershell
   cd plugin-skyrim
   powershell -ExecutionPolicy Bypass -File baixa_libs.ps1
   powershell -ExecutionPolicy Bypass -File compila.ps1
   ```
   Deu certo se aparecer `saida 0`.
3. Copie `build\Percepcao.dll` para `Data\SKSE\Plugins\` (ou crie um mod no Mod Organizer com essa pasta).
4. Se quiser outra pasta de saída, copie também o `Percepcao.ini`, mude a linha `pasta=` e use o mesmo caminho na variável `PERCEPCAO`.

### Dar ordens

Entre no jogo com um personagem. Depois:

```powershell
powershell -ExecutionPolicy Bypass -File ferramentas\ordem.ps1 "sente teste1; materia cena1"
```

| Ordem | O que faz |
|---|---|
| `sente NOME` | lê um instante |
| `filma NOME S` | ossos, contatos e som durante S segundos |
| `volta NOME [raio]` | 20 olhares em volta do personagem (NOME_00 a NOME_19) |
| `materia NOME [teto]` | forma, textura, luz e céu de tudo em volta. `teto` é o tamanho máximo das texturas |
| `mosaico NOME [N]` | a mesma vista em N x N pedaços com zoom |
| `vaidade 1` / `vaidade 0` | liga e desliga a câmera que gira em volta |
| `cine NOME S [teto]` | matéria mais movimento, para vídeo |
| `dorme S` | espera |

Uma leitura de `materia` ocupa de 90 a 640 MB.

### Entender a leitura

```powershell
& $PY ferramentas\percebe.py ve teste1
& $PY ferramentas\percebe.py move filme1
& $PY ferramentas\percebe.py compara antes depois
& $PY ferramentas\percebe.py refaz saida volta_00 volta_01 volta_02
```

- `ve`: relatório em palavras, mapa e distâncias
- `move`: balanço, trancos, quadril virado e contatos. Só para leituras de `filma`
- `compara`: o que mudou entre dois instantes
- `refaz`: junta vários olhares numa nuvem de pontos

### Montar uma imagem

```powershell
& "$B\blender.exe" -b -P ferramentas\gemeo.py -- cena1 C:\Percepcao\cena1\a.exr 1920 40
& $PY ferramentas\acaba.py cena1 C:\Percepcao\cena1\a.exr C:\Percepcao\cena1\a.jpg
& $PY ferramentas\gemeo_compara.py cena1 C:\Percepcao\cena1\a.jpg C:\Percepcao\cena1\comparacao.jpg
```

O último passo só confere: ele põe a montagem e a tela do jogo lado a lado e diz quanto da forma e da luz ficou certo.

### Montar um vídeo

Grave com a câmera girando. Não mexa no mouse durante a gravação, senão ela sai do giro:

```powershell
powershell -ExecutionPolicy Bypass -File ferramentas\ordem.ps1 "vaidade 1; dorme 2; cine v1 12; vaidade 0"
```

Confira a gravação e desenhe:

```powershell
& $PY ferramentas\cine.py v1
$env:QPS = "24"; $env:CINE = "0:9999:1:C"
& "$B\blender.exe" -b -P ferramentas\gemeo.py -- v1 C:\Percepcao\v1\q 960 4
Remove-Item Env:CINE
& $PY ferramentas\cine_monta.py v1 C:\Percepcao\v1\q
& "$B\blender.exe" -b -P ferramentas\cine_video.py -- C:\Percepcao\v1\q\png C:\Percepcao\v1\video.mp4 24
```

Demora: 12 segundos de vídeo levaram perto de uma hora. Se parar no meio, repita o comando e ele continua de onde estava.

## Problemas comuns

- **Sem resposta:** o plugin só atende dentro do jogo, com personagem carregado. Veja `C:\Percepcao\resposta.txt`.
- **Falta algo na imagem:** olhe `perdidas` no `materia.json`. É a lista do que ele não entendeu.
- **Memória cheia:** use `teto` 512 na leitura.
