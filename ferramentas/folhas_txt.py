# Folhas de conferência das imagens com texto (cada região empilhada) - Rewrite+ PT-BR
import sys, os
sys.path.insert(0, os.path.dirname(__file__)); import g00
from PIL import Image, ImageDraw
def pilha(caminho, larg=380):
    res, w, h = g00.le(caminho)
    ims = [im for r, im in res if im is not None]
    if len(ims) == 1: ims = [ims[0]]
    W = max(i.width for i in ims); H = sum(i.height + 4 for i in ims)
    t = Image.new('RGBA', (W, H), (200, 200, 200, 255)); y = 0
    for i in ims:
        bg = Image.new('RGBA', i.size, (200, 200, 200, 255)); bg.alpha_composite(i); t.paste(bg, (0, y)); y += i.height + 4
        ImageDraw.Draw(t).line((0, y-2, W, y-2), fill=(255, 0, 0))
    t.thumbnail((larg, 900)); return t.convert('RGB')
if __name__ == '__main__':
    G, lista, saida = sys.argv[1], sys.argv[2], sys.argv[3]
    os.makedirs(saida, exist_ok=True)
    L = [n for n in open(lista).read().split() if n.endswith('.g00')]
    k = 0; S = None
    col = 0; y = 0; folha = 0; x = 0
    def nova(): return Image.new('RGB', (1560, 1400), (90, 40, 40))
    S = nova(); d = ImageDraw.Draw(S); alt = 0
    for n in L:
        t = pilha(os.path.join(G, n))
        if x + 390 > 1560: x = 0; y += alt + 20; alt = 0
        if y + t.height + 18 > 1400:
            S.save(os.path.join(saida, 'f%02d.png' % folha)); folha += 1; S = nova(); d = ImageDraw.Draw(S); x = y = alt = 0
        S.paste(t, (x, y + 16)); d.text((x + 2, y + 2), n, fill=(255, 255, 0)); alt = max(alt, t.height + 16); x += 390
    S.save(os.path.join(saida, 'f%02d.png' % folha)); print(folha + 1)
