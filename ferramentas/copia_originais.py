# -*- coding: utf-8 -*-
"""Copia do jogo (Steam) para backup/ os arquivos originais que a tradução usa, conferindo o SHA-1
de cada um pelo instalador/manifesto.txt.

uso: python ferramentas/copia_originais.py ["<pasta do jogo>"]
     (padrão: C:/Program Files (x86)/Steam/steamapps/common/Rewrite+ ou a variável JOGO)

Funciona com o jogo original ou com a tradução já instalada: nesse caso os originais são lidos de
<jogo>/PTBR_Traducao/original, onde o instalador os guarda.

Cria:
  backup/SceneEN.pck, backup/GameexeEN.dat, backup/SiglusEngine_SteamEN.exe
  backup/g00_original/   só as imagens que a tradução troca (lidas pelo grava_todas e pelo monta_instalador)
  backup/g00/            a pasta g00 inteira do jogo, original (lida pelos scripts de imagens/scripts)
  backup/omv_original/   os 13 vídeos que a tradução troca
  backup/omv_extra/      ys00.omv (vídeo do Yoshino sem legenda, referência para refazê-lo)
"""
import hashlib, os, shutil, sys
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JOGO = sys.argv[1] if len(sys.argv) > 1 else (os.environ.get('JOGO') or r'C:/Program Files (x86)/Steam/steamapps/common/Rewrite+')
B = os.path.join(RAIZ, 'backup'); GUARDA = os.path.join(JOGO, 'PTBR_Traducao', 'original')
sha = lambda p: hashlib.sha1(open(p, 'rb').read()).hexdigest()
man = {}
for l in open(os.path.join(RAIZ, 'instalador', 'manifesto.txt'), encoding='utf-8'):
    c = l.rstrip('\n').split('|')
    if c[0] in ('C', 'P'): man[c[1].replace('\\', '/')] = (c[2], c[3])
if not os.path.exists(os.path.join(JOGO, 'SiglusEngine_SteamEN.exe')): sys.exit('não achei o jogo em ' + JOGO)

def original(rel):
    """caminho do arquivo original de rel (no jogo ou guardado pelo instalador); None se não bater"""
    so, sp = man[rel]
    for c in (os.path.join(JOGO, rel), os.path.join(GUARDA, rel)):
        if os.path.exists(c) and sha(c) == so: return c
    a = os.path.join(JOGO, rel)
    if os.path.exists(a) and sha(a) == sp: print('  ' + rel + ': o jogo está com a tradução, mas o original não está em PTBR_Traducao/original')
    else: print('  ' + rel + ': não é o original esperado (a Steam atualizou o jogo?)')
    return None

ruins = 0; n = 0
def poe(src, dst):
    global n
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if not (os.path.exists(dst) and os.path.getsize(dst) == os.path.getsize(src) and sha(dst) == sha(src)): shutil.copyfile(src, dst)
    n += 1
for rel in sorted(man):
    src = original(rel)
    if not src: ruins += 1; continue
    if rel.startswith('g00/'): poe(src, os.path.join(B, 'g00_original', rel[4:])); poe(src, os.path.join(B, 'g00', rel[4:]))
    elif rel.startswith('mov/'): poe(src, os.path.join(B, 'omv_original', rel[4:]))
    else: poe(src, os.path.join(B, rel))
poe(os.path.join(JOGO, 'SiglusEngine_SteamEN.exe'), os.path.join(B, 'SiglusEngine_SteamEN.exe'))
# vídeo do Yoshino sem legenda (a tradução não o troca, mas o ys00_pt.py usa como fundo de referência)
X = os.path.join(JOGO, 'mov', 'ys00.omv')
if os.path.exists(X) and sha(X) == 'da71fcadd689ab5df0ed3d6ea77dd49c09e10bec': poe(X, os.path.join(B, 'omv_extra', 'ys00.omv'))
else: print('  mov/ys00.omv: não é o original esperado (só faz falta para refazer o vídeo do Yoshino)')
G = os.path.join(JOGO, 'g00')
for f in sorted(os.listdir(G)):
    if 'g00/' + f in man: continue          # já copiado acima, conferido
    poe(os.path.join(G, f), os.path.join(B, 'g00', f))
print('%d arquivos em backup/, %d problemas' % (n, ruins))
sys.exit(1 if ruins else 0)
