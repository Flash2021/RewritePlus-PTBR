# Grava o GameexeEN.dat com os nomes (#NAMAE) em PT-BR - Rewrite+ PT-BR
import re, sys, struct
sys.path.insert(0, __import__('os').path.dirname(__file__))
from siglus import *
from grava import lzss_comp
sys.path.insert(0, BASE + '/traducao')
from namae_pt import EN, JP

def chave_ge():
    e = open(EXE, 'rb').read(); return e[0x6dc220:0x6dc220+256]

def le():
    d = open(BASE + '/backup/GameexeEN.dat', 'rb').read()
    return d[:8], lzss_dec(xor(d[8:], chave_ge())).decode('utf-16le')

def pt_nome(j, e):
    if j in JP: return JP[j]
    if e in EN: return EN[e]
    m = re.match(r'Newsreader (\w)$', e)
    if m: return 'Noticiário ' + m.group(1)
    raise KeyError((j, e))

def traduz(s):
    falta = []
    def rep(m):
        try: return m.group(1) + pt_nome(m.group(2), m.group(3)) + m.group(4)
        except KeyError as k: falta.append(k); return m.group(0)
    r = re.sub(r'(#NAMAE\s*=\s*"([^"]*)",\s*")([^"]*)(")', rep, s)
    return r, falta

if __name__ == '__main__':
    cab8, s = le()
    r, falta = traduz(s)
    r = r.replace('"Are you sure you want to exit the game?"', '"Tem certeza de que quer sair do jogo?"')
    if falta: print('FALTA', falta); sys.exit(1)
    out = sys.argv[1] if len(sys.argv) > 1 else BASE + '/traducao/saida/GameexeEN.dat'
    import os; os.makedirs(os.path.dirname(out), exist_ok=True)
    comp = lzss_comp(r.encode('utf-16le'))
    open(out, 'wb').write(cab8 + xor(comp, chave_ge()))
    # confere relendo
    d = open(out, 'rb').read()
    assert lzss_dec(xor(d[8:], chave_ge())).decode('utf-16le') == r
    print('ok', out, len(d))
