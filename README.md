# Rewrite+ — Tradução PT-BR

**Tradução PT-BR: Flash21** · versão 1.0 · para a versão Steam do jogo

## Baixar

👉 **[Baixe o instalador na página de Releases](https://github.com/Flash2021/RewritePlus-PTBR/releases/latest)** (`RewritePlus_Traducao_PTBR_v1.0.exe`).

1. Feche o jogo.
2. Execute o instalador. Ele encontra o jogo sozinho (ou selecione o `SiglusEngine_SteamEN.exe` na pasta do jogo).
3. Abra o jogo pela Steam. O português entra no lugar do inglês.

São precisos uns 3 GB livres no disco do jogo durante a instalação. Os vídeos com legenda são montados no seu PC a partir dos vídeos originais do jogo.

Opcional: a caixa **Restaurar cenas da versão japonesa** do instalador troca 7 CGs (de Akane, Kotori e Lucia) pelas da versão japonesa. Ela vem desmarcada; para mudar de ideia, execute o instalador de novo.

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
| `imagens/fontes/` | Source Sans 3 (OFL) e TeX Gyre (GUST), com as licenças |
| `instalador/` | Script do Inno Setup, código do motor (C#), manifesto com o SHA-1 de cada arquivo, LEIAME e imagens |

Encontrou um erro? Abra uma *issue* dizendo onde aparece e como está.

## Como refazer a tradução a partir daqui

Tudo o que entrou na v1.0 está aqui ou na Release, do jeito que foi publicado: texto, as 685 imagens prontas em PNG, os remendos dos 13 vídeos e o manifesto com o SHA-1 de cada arquivo. Uma correção futura parte exatamente da tradução publicada e só muda o que for editado. Cada passo abaixo confere o resultado pelo SHA-1.

Requer Windows, Python 3.12.10 (`python -m venv venv` e `venv\Scripts\python -m pip install -r requirements.txt`, com as versões exatas usadas), Inno Setup 6 e o jogo instalado pela Steam (original ou com esta tradução). Rode os comandos da pasta do repositório.

1. `python ferramentas/copia_originais.py "C:/Program Files (x86)/Steam/steamapps/common/Rewrite+"`: copia para `backup/` os arquivos originais que a tradução usa e confere o SHA-1 de cada um pelo `instalador/manifesto.txt`. Se a tradução estiver instalada, ele pega os originais de `PTBR_Traducao/original`. Se a Steam tiver atualizado o jogo, ele avisa.
2. `python ferramentas/monta_videos.py`: baixa da Release os remendos dos vídeos (`RewritePlus_PTBR_v1.0_remendos_videos.zip`, 946 MB) e monta os 13 vídeos traduzidos em `videos/saida/`, idênticos aos da v1.0.
3. **Texto:** corrija `traducao/pt/*.txt` e, de dentro de `ferramentas/`, rode `python confere.py` (progresso e erros) e `python insere.py`, que grava `saida/SceneEN.pck` e relê. Para os nomes, edite `traducao/namae_pt.py` e rode `python ferramentas/grava_gameexe.py`, que grava `traducao/saida/GameexeEN.dat`.
4. **Imagens:** as 685 imagens prontas estão em `imagens/pt/`; edite só a que precisar. Para refazer uma imagem pelo script do grupo (`imagens/scripts/`, com o texto em `imagens/textos_*.py`), saiba que o script regrava o grupo inteiro: depois rode `git status` e devolva com `git checkout -- <arquivo>` toda imagem que mudou sem você querer. Depois rode `python imagens/scripts/grava_todas.py`, que grava `traducao/saida/g00/`.
   - Os scripts leem os originais em `backup/g00`.
   - Usam as fontes livres de `imagens/fontes/` (Source Sans 3, OFL; TeX Gyre, GUST) e as fontes que vêm com o Windows (Segoe UI, Georgia, Times New Roman, Cambria, Gabriola, Comic Sans...).
   - Alguns usam o modelo LaMa: `python ferramentas/baixa_lama.py`.
5. **Vídeos (só para mudar uma legenda):** veja `docs/notas_tecnicas.md`.
   - Rode antes `python videos/prepara_analise.py`: ele recria os arquivos de análise que saem dos vídeos do jogo.
   - No vídeo do Yoshino, rode antes `python videos/ys00/refaz_pedacos.py`. Ele refaz, a partir do vídeo da v1.0, o cache dos trechos já prontos. Depois apague só os trechos da frase que mudou: o resto fica idêntico e não precisa refazer as 8 horas de limpeza.
   - Precisa do ffmpeg com libtheora no PATH. Foi usado o ffmpeg 9.0.2 "essentials" de gyan.dev.
   - Em alguns vídeos, precisa também do jogo japonês em `original_jp/` (ou na variável `REWRITE_JP`).
   - Algumas fontes não podem ser redistribuídas. Cada um baixa a sua (grátis):
     - Museo 500 e Calluna Regular: exljbris, na Fontspring;
     - Caviar Dreams Bold: Nymphont.
   - Ponha essas três em `videos/fontes_licenciadas_NAO_PUBLICAR/`.
6. **Instalador:**
   - `python ferramentas/monta_pasta_traduzida.py`: junta em `saida/jogo_pt` todos os arquivos traduzidos;
   - `python instalador/ferramentas/monta_instalador.py saida/jogo_pt`: pacote e manifesto. Se nada foi editado, o manifesto sai idêntico ao da v1.0;
   - compile o motor de dentro de `instalador/motor/` com `C:/Windows/Microsoft.NET/Framework64/v4.0.30319/csc.exe /nologo /codepage:65001 /platform:x64 /target:winexe /optimize+ /win32icon:..\imagens\icone.ico /out:AplicaPTBR.exe AplicaPTBR.cs`;
   - copie da pasta `g00` da versão japonesa do jogo para `instalador/cenas_jp/g00/` os 7 arquivos listados em `instalador/manifesto_jp.txt` (caixa opcional das cenas japonesas; o SHA-1 de cada um está no manifesto);
   - compile `instalador/Rewrite_PTBR.iss` no Inno Setup 6 (`ISCC.exe`). O instalador sai em `instalador/saida/`.

Para voltar ao original, desinstale ou use "Verificar integridade dos arquivos" na Steam.

## Aviso

Tradução feita por fã, gratuita e sem vínculo com os autores do jogo.
Rewrite+ é um jogo da Key (VISUAL ARTS). Os direitos do jogo, dos textos, imagens e vídeos originais pertencem a eles.
Este repositório não contém o jogo: é preciso ter a versão Steam original.
