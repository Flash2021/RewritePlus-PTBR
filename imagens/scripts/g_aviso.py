import os as _os; RAIZ = _os.environ.get('RAIZ_PTBR') or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..')).replace('\\', '/'); JP_DIR = _os.environ.get('REWRITE_JP') or RAIZ + '/original_jp'; JOGO_DIR = _os.environ.get('JOGO') or 'C:/Program Files (x86)/Steam/steamapps/common/Rewrite+'  # caminhos (ver README)
# Tela de aviso (mn_tt_war00): fundo branco, texto preto (MS Gothic, como na versão oficial)
import numpy as np, caixa as K, folha
from PIL import Image, ImageDraw, ImageFont
LIN = ['Esta obra é uma ficção.',
 'Todas as pessoas, grupos, lugares, incidentes e profissões que aparecem',
 'são fictícios e não têm nenhuma relação com a realidade.',
 '',
 'Todos os direitos deste produto, incluindo os direitos autorais,',
 'pertencem à VISUAL ARTS Co., Ltd.',
 'É proibido, sem a nossa autorização, usar este produto para aluguel e,',
 'além do uso privado e de outros usos expressamente permitidos por lei,',
 'copiá-lo, modificá-lo, enviá-lo para redes ou trocá-lo, transmiti-lo',
 'ou distribuí-lo por programas P2P.',
 '',
 'Além disso, tem havido muitos envios ilegais para sites de vídeo.',
 'Pedimos que não envie sem autorização as músicas, as imagens, os vídeos',
 'de gameplay etc. deste jogo, com exceção dos vídeos de demonstração.']
q = K.quadros('mn_tt_war00')[0][1].convert('RGBA'); W, H = q.size
out = Image.new('RGBA', (W, H), (255, 255, 255, 255))
f = ImageFont.truetype('C:/Windows/Fonts/msgothic.ttc', 40); SX = 0.87
y = 206 - 7
for t in LIN:
    if t:
        c = Image.new('L', (1800, 60), 0); dr = ImageDraw.Draw(c)
        for ox in (0, 1): dr.text((ox, 0), t, font=f, fill=255)   # negrito leve, como na versão oficial
        c = c.resize((int(900 * SX), 30), Image.LANCZOS)
        preto = Image.new('RGBA', c.size, (0, 0, 0, 255)); out.paste(preto, (283, y), c)
    y += 27
out.save(K.OUT + 'mn_tt_war00.png')
folha.folha([[q], [out]], (RAIZ + r'/imagens/zoom/aviso.png'), esc=1)
