import os as _os; RAIZ = _os.environ.get('RAIZ_PTBR') or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..')).replace('\\', '/'); JP_DIR = _os.environ.get('REWRITE_JP') or RAIZ + '/original_jp'; JOGO_DIR = _os.environ.get('JOGO') or 'C:/Program Files (x86)/Steam/steamapps/common/Rewrite+'  # caminhos (ver README)
from PIL import Image, ImageDraw, ImageFont
J = (JOGO_DIR + r'/dat/')
im = Image.new('RGB', (1500, 260), 'white'); d = ImageDraw.Draw(im)
for i, nome in enumerate(['KosugiMaru-Regular-RSP.ttf', 'KosugiMaru-Regular.ttf']):
    f = ImageFont.truetype(J + nome, 44)
    d.text((10, 10 + i*125), 'áàâãéêíóôõúüç ÁÀÂÃÉÊÍÓÔÕÚÜÇ', font=f, fill='black')
    d.text((10, 65 + i*125), '“Olá” ‘é’ – — … ºª Ação, coração!', font=f, fill='black')
im.save('../analise/fonte_acentos.png')
