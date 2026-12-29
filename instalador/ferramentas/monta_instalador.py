# -*- coding: utf-8 -*-
"""Monta o pacote do instalador: instalador/arquivos (roteiro, nomes, imagens),
instalador/videos (remendos .omvp, gerados antes por faz_remendo.py) e
instalador/manifesto.txt com o SHA-1 original e traduzido de cada arquivo.
Origem: o jogo com a tradução instalada e testada (ou ../saida) + backup/ com os originais.
uso: python monta_instalador.py "<pasta do jogo traduzido>"
"""
import hashlib, os, shutil, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))     # instalador/
P = os.path.dirname(R)                                               # Rewrite_PTBR/
G = sys.argv[1]
sha = lambda p: hashlib.sha1(open(p, 'rb').read()).hexdigest()
A = os.path.join(R, 'arquivos')
if os.path.isdir(A): shutil.rmtree(A)
os.makedirs(os.path.join(A, 'g00'))
lin = []

def copia(rel, orig):
    so, sp = sha(orig), sha(os.path.join(G, rel))
    assert so != sp, rel
    shutil.copyfile(os.path.join(G, rel), os.path.join(A, rel))
    lin.append('C|%s|%s|%s|arquivos\\%s' % (rel, so, sp, rel))

for f in ['SceneEN.pck', 'GameexeEN.dat']:
    copia(f, os.path.join(P, 'backup', f))
    alt = os.path.join(P, 'saida', f) if f == 'SceneEN.pck' else os.path.join(P, 'traducao', 'saida', f)
    assert sha(alt) == sha(os.path.join(G, f)), 'jogo diferente da saída: ' + f
B = os.path.join(P, 'backup', 'g00_original')
for n in sorted(os.listdir(B)):
    copia('g00\\' + n, os.path.join(B, n))
V = os.path.join(R, 'videos')
for n in sorted(os.listdir(V)):
    if not n.endswith('.omvp'): continue
    v = n[:-5] + '.omv'
    lin.append('P|mov\\%s|%s|%s|videos\\%s' % (v, sha(os.path.join(P, 'backup', 'omv_original', v)), sha(os.path.join(G, 'mov', v)), n))
open(os.path.join(R, 'manifesto.txt'), 'w', encoding='utf-8', newline='\r\n').write(
    '# Rewrite+ PT-BR: TIPO|caminho|sha1 original|sha1 traduzido|fonte no pacote\n' + '\n'.join(lin) + '\n')
tam = sum(os.path.getsize(os.path.join(dp, f)) for d in (A, V) for dp, _, fs in os.walk(d) for f in fs)
print(len(lin), 'itens, pacote %.0f MB' % (tam / 1e6))
