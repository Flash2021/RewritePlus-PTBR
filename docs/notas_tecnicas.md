# Notas técnicas — Rewrite+ PT-BR

Tudo o que foi descoberto sobre os arquivos do jogo (versão Steam, appid 1680000, SiglusEngine) e sobre como a tradução é montada.

## Roteiro: `SceneEN.pck`

- 168 cenas. Cada cena é cifrada com a chave de 256 bytes que fica no `SiglusEngine_SteamEN.exe` (procurada pelos bytes `70 F8 A6 B0`, em 0x6dc320) e depois comprimida em LZSS. A versão em inglês não usa a chave extra de 16 bytes.
- O texto de cada cena tem XOR `0x7087 * índice` por caractere (UTF-16LE).
- `ferramentas/siglus.py`: `le_pck()` / `textos()` leem tudo (o texto original extraído está em `analise/textos_en.json`).
- `ferramentas/grava.py`: `grava_pck(saida, {cena: textos})` recomprime só as cenas trocadas (LZSS próprio). Mantém o cabeçalho e a cauda de 4.805.938 bytes (código-fonte cifrado do jogo).
- `ferramentas/insere.py` lê `traducao/pt/*.txt`, grava `saida/SceneEN.pck` e relê para conferir. Rodar de dentro de `ferramentas/`.
- Só há texto em inglês. Os nomes internos de quem fala estão em japonês (ex.: "吉野＿体験版"). São 84.952 frases e cerca de 854 mil palavras.
- `seen09200` (só na Steam, umas 1.299 falas) já vem em japonês no pacote EN. `sys98` é o menu de depuração e conquistas ("Video tests").
- Fonte do texto: `dat/KosugiMaru-Regular-RSP.ttf` ("Kosugi Maru RSP"). Ela tem todos os acentos do português, menos º e ª (por isso "nº 1" foi escrito por extenso). A `KosugiMaru-Regular.ttf` não tem acentos.

## Roteiro japonês (base da tradução)

- Veio do Rewrite+ PC japonês (2017): `Scene.pck` e `Gameexe.dat`. Ele usa a chave extra de 16 bytes `siglus.CHAVE_JP`; `le_pck_jp()` gera `analise/textos_jp.json` (160 cenas).
- `ferramentas/pareia.py` e `alinha.py` alinham JP com EN por cena (programação dinâmica por tamanho entre os comandos fixos) e geram `traducao/alinhamento.json`.
- `ferramentas/lotes.py` gera `traducao/lotes/NNN.txt` no formato `id|quem fala|JP|EN`. "^" no JP quer dizer que a frase está junto com a linha de cima.
- A tradução fica em `traducao/pt/NNN.txt` (`id|texto`): 346 lotes e 103.699 falas.
- `ferramentas/confere.py` mostra o progresso e os erros. `ferramentas/brancos.py` copia do EN as falas que são só espaço.
- Onde o JP está desalinhado (telas de mapa `_m00`), seguiu-se o sentido do EN daquele espaço. Strings estranhas como " (Z" ficam iguais.

## Nomes da caixa de fala: `GameexeEN.dat`

- 8 bytes zero de cabeçalho, depois o mesmo XOR com a chave do exe em 0x6dc220, depois LZSS.
- `ferramentas/grava_gameexe.py` troca os 576 `#NAMAE` (tabela em `traducao/namae_pt.py`: EN → PT, com sobreposição pela chave JP) e o aviso de sair do jogo. Grava `traducao/saida/GameexeEN.dat`.

## Imagens: `g00/*.g00`

- `ferramentas/g00.py` lê os 3 tipos (0, 1 e 2). As partes são coladas em `px-rx, py-ry`; `compoe()` monta a imagem.
- `ferramentas/g00_grava.py` grava. O tipo 0 precisa do tamanho descomprimido (`w*h*4`) no cabeçalho; sem isso o jogo fecha com 0xc0000005.
- 685 imagens traduzidas. Os PNGs prontos estão em `imagens/pt/<nome>__<quadro>.png`. `imagens/scripts/grava_todas.py` lê os originais de `backup/g00_original` e grava `traducao/saida/g00`.
- Comparando JP com Steam byte a byte, 745 g00 diferem (`analise/g00_diferentes_todos.txt`). O `g00/md5.txt` do jogo (resto do build) só lista 396 delas.
- Geradores (cada um faz um grupo, com folha de conferência em `imagens/zoom/`):

| Script | O que faz |
|---|---|
| `g_bgm` | fichas das músicas |
| `g_tm` | lista do reprodutor |
| `g_nomes` | nomes de monstros e pistas |
| `g_cartoes`, `cartoes` | fichas e pistas (fundo limpo pela moda da linha) |
| `g_menu` | menus |
| `g_pilulas` | botões em pílula |
| `g_info` | telas de salvar/carregar |
| `g_cfm` | rótulos de confirmação |
| `g_caixas`, `caixa` | caixas de confirmação e menu do sistema |
| `g_sv` | ajuda de salvar/carregar |
| `g_diario` | diário (letra de mão) |
| `g_desenhos` | desenhos |
| `g_oj`, `g_oppai`, `g_opptext` | efeitos da Akane |
| `g_prologo` | aberturas em fatias de 33 px |
| `g_jsdoc` | documento latino |
| `g_fglc` | bilhete e lista em perspectiva |
| `g_exbg` | fundo da galeria |
| `g_exit` | botão do minigame |
| `g_ui` | interface com estados normal, destaque e apertado |

- Textos das imagens: `imagens/textos_*.py`.
- `g_ui.py`, `ui_base.py` e `ui_fit.py` ajustam o texto em camadas (brilho, halo, contorno, preenchimento, sombra, letra vazada `anel`/`inl`, cores fixas `cf_fix`/`co_fix`). Uso: `python imagens/scripts/roda_ui.py <grupo> [filtro]`, com os grupos titulo, mw, sn, galeria, pequenos, qm, copy, body e cab. O fundo limpo usa LaMa (ONNX, `videos/modelos_lama/lama_fp32.onnx`, não incluído: baixe o "LaMa ONNX fp32").
- Cuidados que já deram defeito:
  - Os geradores precisam ler os ORIGINAIS (`backup/`), nunca a pasta do jogo com a tradução instalada.
  - Em botões com vários quadros (normal, destaque, apertado), conferir todos os quadros: a limpeza pode pegar o brilho de outra letra.
  - A dilatação quadrada deixa contornos grossos com cantos retos; use uma elíptica.
  - Ao limpar texto por limiar, restrinja às manchas na faixa do texto, para não apagar partes claras do cenário.
- Ficam em inglês porque já são inglês no original japonês: "Gallery", títulos de músicas como "Fertilizer" e "Raised bed", "Moon/Terra", "Auto", "Normal" e os créditos.

## Vídeos: `mov/*.omv`

- Formato OMV:
  - cabeçalho de 0xa8 bytes: largura e altura de exibição, µs por quadro, páginas e quadros;
  - tabela de páginas, 7 ints: índice, 0x100, tamanho, offset, sequência, nº de pacotes que começam, 1º quadro;
  - tabela de quadros, 8 ints: quadro, página, índice na página, 0x19DA00|key, último keyframe, página dele, ms de início, ms de fim;
  - depois vem um Ogg Theora yuv444p.
- `videos/omv.py` remonta um OMV byte a byte (testado em todos).
- `*_kfx.omv` é a sobreposição de karaokê (1280x960): 720 linhas de cor sobre verde e mais 240 linhas de máscara. Na máscara, verde é a letra JP no topo e vermelho é a linha EN embaixo. Só a linha EN é trocada.
  - `videos/kfx_pt.py` regrava só os GOPs com legenda, em paralelo.
  - `analisa2.py` mede os patamares da máscara, decodificando pacote a pacote (quadros vazios repetem o anterior).
  - `monta_cfg.py <nome> <estilo.json>` gera a configuração a partir da letra e da análise.
  - Letras em `videos/letras/*.txt` no formato `JP | EN | PT` (" / " = 2 linhas).
  - Modelos de desenho: "reto" (cor chapada, máscara no V) e "deriva" (`kfx_deriva.py`: cada quadro PT derivado do original, com partículas).
- Fontes medidas letra a letra:

| Vídeo | Fonte |
|---|---|
| op00_kfx | Segoe UI Bold 29 |
| op01_kfx | EB Garamond |
| ed00_kfx, ed_kfx_akane, ed_kfx_en02 | Museo 500 |
| ed_kfx_en01 | Comfortaa Bold v2.003 |
| chihaya, kotori, lucia | Libre Caslon Text Bold |
| ed_kfx_shizuru | Calluna Regular |
| ed_kfx_en00 | Caviar Dreams Bold |

- Museo, Calluna e Caviar Dreams têm licença que proíbe redistribuir o arquivo. Por isso não estão aqui: quem for refazer esses vídeos precisa obtê-las por conta própria (`videos/fontes_licenciadas_NAO_PUBLICAR/`). As fontes OFL estão em `videos/fontes/`.
- `op00.omv` (abertura principal), com `videos/op00_pt.py`, `op00_b.py` e `letras/op00.json`:
  - o fundo limpo vem do `op00.wmv` japonês (mesma montagem; decodificar com `fps=30,trim`, de forma que o índice seja o pacote do OMV), corrigido por ganho e desvio local;
  - estilo A (5 falas): Gabriola;
  - estilo B (4 frases verdes): Gabriola com zoom e revelação por coluna;
  - créditos não traduzidos.
- `ys00_en.omv` (vídeo do Yoshino), em `videos/ys00/`:
  - `limpa.py` tira o EN usando o quadro JP e o preenchimento LaMa;
  - `frases.py` rastreia as 31 frases vermelhas por homografia (`videos/analise/ys00_rastreio.pkl`);
  - `desenha.py` e `ys00_pt.py` desenham e gravam;
  - estilo: vermelho YUV (76,85,255) com borda preta opaca de 12 px, fonte Coelacanth Semibold (OFL); karaokê em Comic Sans MS 57,38 (do Windows, só desenhada);
  - quadros < 288 (cartão de título) ficam intactos.
  - `ys00_pt.py` grava em pedaços de 64 quadros (do quadro-chave 288 em diante) e guarda cada pedaço pronto em `videos/saida/ys00_pedacos/`. `refaz_pedacos.py` reconstrói esse cache a partir do vídeo da v1.0 (testado: 58/58 iguais ao cache original).
- ffmpeg com libtheora no PATH (ou variável `FFMPEG`).
- `op01.omv`, `ed00.omv`, `ys00.omv` (JP) e os efeitos não têm texto e ficam como estão.

## Instalador

- `instalador/Rewrite_PTBR.iss` (Inno Setup 6) + `instalador/motor/AplicaPTBR.cs` (C#; de dentro de `instalador/motor/`: `C:/Windows/Microsoft.NET/Framework64/v4.0.30319/csc.exe /nologo /codepage:65001 /platform:x64 /target:winexe /optimize+ /win32icon:..\imagens\icone.ico /out:AplicaPTBR.exe AplicaPTBR.cs`).
- O motor tem os modos confere, instala e desinstala. Ele lê `manifesto.txt` (`TIPO|caminho|sha1 original|sha1 traduzido|fonte`) e move os originais para `<jogo>/PTBR_Traducao/original`. Se der erro, desfaz tudo.
- Os vídeos vão como remendos `.omvp` (`faz_remendo.py`: trechos copiados do original + bytes novos), aplicados no PC do jogador sem ffmpeg.
- O instalador aceita um arquivo do jogo se ele for o original ou a tradução já listada no `PTBR_Traducao/manifesto.txt`, com o original guardado. Qualquer outra versão faz parar sem mexer em nada.
- Testes feitos numa cópia do jogo:
  - instalar, reinstalar (0 gravados);
  - arquivo de outra versão e jogo aberto: recusa sem criar nada;
  - desinstalar com o jogo aberto: aborta e mantém o PT;
  - desinstalar: volta ao original byte a byte.

## Decisões de tradução

Ver `docs/GLOSSARIO.md`.

- Base: o japonês, com o inglês de apoio, sem suavizar.
- Honoríficos mantidos.
- Nomes como na Steam: ordem japonesa, "Sizuru", "Kotarou".
- Narração no presente.
- As 3 CGs que a Steam trocou (FGAK04, FGKT05, FGLC02) não são mexidas pela tradução.
