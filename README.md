# Rewrite+ — Tradução PT-BR

**Tradução PT-BR: Flash21** · versão 1.0 · para a versão Steam do jogo

## Baixar

👉 **[Baixe o instalador na página de Releases](https://github.com/Flash2021/RewritePlus-PTBR/releases/latest)** (`RewritePlus_Traducao_PTBR_v1.0.exe`).

1. Feche o jogo.
2. Execute o instalador. Ele encontra o jogo sozinho (ou selecione o `SiglusEngine_SteamEN.exe` na pasta do jogo).
3. Abra o jogo pela Steam. O português entra no lugar do inglês.

São precisos uns 3 GB livres no disco do jogo durante a instalação. Os vídeos com legenda são montados no seu PC a partir dos vídeos originais do jogo.

Se a Steam restaurar os arquivos do jogo, é só executar o instalador de novo. Para remover, desinstale pelo Windows (Configurações > Aplicativos): todos os arquivos voltam a ser os originais. Mais detalhes no [LEIAME](instalador/LEIAME.txt).

Guia na Steam: https://steamcommunity.com/sharedfiles/filedetails/?id=3865698675

## Sobre a tradução

Tradução completa para português do Brasil, feita a partir do **japonês original**, com o inglês de apoio, sem cortes nem censura. O que a versão em inglês cortou ou amenizou voltou como está no japonês. Os honoríficos (-san, -kun, -chan, -sama, sensei, senpai) foram mantidos.

- O roteiro inteiro: prólogo, rota comum, as rotas da Kotori, Chihaya, Akane, Sizuru e Lucia, Moon, Terra e os extras
- Os nomes na caixa de fala, menus, opções, mapa, galeria, músicas, fichas dos personagens e monstros, dicas, avisos e o diário
- As legendas dos vídeos: karaokê da abertura e dos finais, as falas da abertura e o vídeo do Yoshino

Continuam no original: os créditos da equipe, o logotipo e os títulos dos vídeos, o que já é inglês no próprio jogo japonês (como "Gallery") e o que a Steam mostra fora do jogo.

## Apoie o tradutor

A tradução é **gratuita**. Se ela te ajudou e você quiser apoiar o trabalho (totalmente opcional):

**LivePix: https://livepix.gg/flash21**

<img src="apoio_livepix.png" alt="QR code do LivePix de Flash21" width="220">

## O que tem neste repositório

Tudo o que é preciso para refazer ou corrigir a tradução, menos os arquivos do jogo (é só ter o jogo instalado pela Steam).

| Pasta | Conteúdo |
|---|---|
| `traducao/` | A tradução (`pt/NNN.txt`: `id\|português`), os lotes de trabalho com o japonês e o inglês lado a lado (`lotes/NNN.txt`: `id\|quem fala\|JP\|EN`), o alinhamento JP × EN e os nomes da caixa de fala (`namae_pt.py`) |
| `docs/` | Glossário com a ficha de cada personagem, notas técnicas do formato e, em `steam/`, o texto e a capa do guia da Steam |
| `analise/` | O texto original extraído (`textos_jp.json`, `textos_en.json`) e as listas das revisões (honoríficos, censura, imagens diferentes entre JP e Steam) |
| `ferramentas/` | Scripts Python: leitura e gravação do `SceneEN.pck`, do `GameexeEN.dat` e das imagens `.g00`, conferências |
| `imagens/` | As 685 imagens traduzidas em PNG (`pt/`), os textos de cada imagem e os scripts que as geraram (`scripts/`) |
| `videos/` | Scripts dos vídeos (formato OMV, karaokê, abertura, Yoshino), as letras `JP \| EN \| PT`, as configurações medidas e as fontes livres (OFL) |
| `instalador/` | Script do Inno Setup, código do motor (C#), manifesto com o SHA-1 de cada arquivo, LEIAME e imagens |

Encontrou um erro? Abra uma *issue* dizendo onde aparece e como está.

## Como refazer a tradução a partir daqui

Requer Windows, Python 3.12 (`pip install -r requirements.txt`), Inno Setup 6 e o jogo instalado pela Steam (original ou com esta tradução). Rode os comandos da pasta do repositório.

1. `python ferramentas/copia_originais.py "C:/Program Files (x86)/Steam/steamapps/common/Rewrite+"`: copia para `backup/` os arquivos originais que a tradução usa e confere o SHA-1 de cada um pelo `instalador/manifesto.txt`. Se a tradução estiver instalada, ele pega os originais de `PTBR_Traducao/original`. Se a Steam tiver atualizado o jogo, ele avisa.
2. **Texto:** corrija `traducao/pt/*.txt` e, de dentro de `ferramentas/`, rode `python confere.py` (progresso e erros) e `python insere.py`, que grava `saida/SceneEN.pck` e relê. Para os nomes, edite `traducao/namae_pt.py` e rode `python ferramentas/grava_gameexe.py`, que grava `traducao/saida/GameexeEN.dat`.
3. **Imagens:** edite o PNG em `imagens/pt/` (ou o texto em `imagens/textos_*.py` e rode o script do grupo em `imagens/scripts/`, que também gera uma folha de conferência em `imagens/zoom/`). Depois rode `python imagens/scripts/grava_todas.py`, que grava `traducao/saida/g00/`. Os scripts de interface usam a pasta `backup/g00` (cópia original) e, alguns, as fontes do Windows, as TeX Gyre (`imagens/fontes/gyre`, baixe em gust.org.pl), a Source Sans 3 (`imagens/fontes`, baixe da Adobe/Google Fonts) e o modelo LaMa ONNX (`videos/modelos_lama/lama_fp32.onnx`).
4. **Vídeos:** os vídeos traduzidos não estão aqui (são do jogo). Para gerar o instalador sem refazê-los, use os vídeos de um jogo com esta tradução instalada. Para refazer um vídeo, veja `docs/notas_tecnicas.md`: precisa do ffmpeg com libtheora e, em alguns, do jogo japonês em `original_jp/` (ou na variável `REWRITE_JP`) e de fontes que não podem ser redistribuídas.
5. **Instalador:** copie os arquivos de `saida/` e `traducao/saida/` para uma cópia da pasta do jogo que já tenha os vídeos traduzidos. Depois rode:
   - `python instalador/ferramentas/faz_remendos.py "<cópia>/mov"`: remendos dos vídeos;
   - `python instalador/ferramentas/monta_instalador.py "<cópia>"`: pacote e manifesto;
   - compile o motor de dentro de `instalador/motor/` com `C:/Windows/Microsoft.NET/Framework64/v4.0.30319/csc.exe /nologo /codepage:65001 /platform:x64 /target:winexe /optimize+ /win32icon:..\imagens\icone.ico /out:AplicaPTBR.exe AplicaPTBR.cs` e `instalador/Rewrite_PTBR.iss` no Inno Setup 6 (`ISCC.exe`). O instalador sai em `instalador/saida/`.

Para voltar ao original, desinstale ou use "Verificar integridade dos arquivos" na Steam.

## Aviso

Tradução feita por fã, gratuita e sem vínculo com os autores do jogo.
Rewrite+ é um jogo da Key (VISUAL ARTS). Os direitos do jogo, dos textos, imagens e vídeos originais pertencem a eles.
Este repositório não contém o jogo: é preciso ter a versão Steam original.
