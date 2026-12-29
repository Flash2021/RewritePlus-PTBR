import os as _os; RAIZ = _os.environ.get('RAIZ_PTBR') or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..')).replace('\\', '/'); JP_DIR = _os.environ.get('REWRITE_JP') or RAIZ + '/original_jp'; JOGO_DIR = _os.environ.get('JOGO') or 'C:/Program Files (x86)/Steam/steamapps/common/Rewrite+'  # caminhos (ver README)
# Monta folhas de miniaturas das CGs (uma por imagem) para revisão visual
import os, sys, g00
from PIL import Image, ImageDraw
G = (RAIZ + '/backup/g00')
pref = sys.argv[1] if len(sys.argv) > 1 else 'CGM'
saida = os.path.join(os.path.dirname(__file__), '..', 'analise', 'folhas_' + pref.lower())
os.makedirs(saida, exist_ok=True)
fs = sorted(f[:-4] for f in os.listdir(G) if f.upper().startswith(pref.upper()) and f.endswith('.g00'))
TW, TH, C, L = 240, 135, 8, 6
for n in range(0, len(fs), C*L):
    folha = Image.new('RGB', (TW*C, (TH+14)*L), (40, 40, 40)); d = ImageDraw.Draw(folha)
    for i, f in enumerate(fs[n:n+C*L]):
        try:
            im = g00.compoe(G + '/' + f + '.g00')
            bg = Image.new('RGBA', im.size, (90, 90, 90, 255)); bg.alpha_composite(im)
            bg.thumbnail((TW, TH))
            x, y = (i % C)*TW, (i // C)*(TH+14)
            folha.paste(bg.convert('RGB'), (x, y))
        except Exception as e:
            x, y = (i % C)*TW, (i // C)*(TH+14)
            d.text((x+4, y+40), 'ERRO ' + str(e)[:30], fill=(255, 80, 80))
        d.text((x+2, y+TH), f, fill=(255, 255, 0))
    folha.save(os.path.join(saida, '%03d.png' % (n // (C*L))))
print(len(fs), 'imagens', saida)
