import os as _os; RAIZ = _os.environ.get('RAIZ_PTBR') or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..')).replace('\\', '/'); JP_DIR = _os.environ.get('REWRITE_JP') or RAIZ + '/original_jp'; JOGO_DIR = _os.environ.get('JOGO') or 'C:/Program Files (x86)/Steam/steamapps/common/Rewrite+'  # caminhos (ver README)
# Confere se as fontes do jogo têm as letras do português
from PIL import ImageFont
J = (JOGO_DIR + r'/dat/')
LET = 'áàâãéêíóôõúüçÁÀÂÃÉÊÍÓÔÕÚÜÇ“”‘’–—…ºª'
for nome in ['KosugiMaru-Regular-RSP.ttf', 'KosugiMaru-Regular.ttf']:
    f = ImageFont.truetype(J + nome, 40)
    nd = bytes(f.getmask('\uE7FF'))
    falta = [c for c in LET if bytes(f.getmask(c)) == nd or f.getmask(c).getbbox() is None]
    print(nome, 'faltando:', ''.join(falta) or 'nenhuma')
