"""Imagens do instalador com a arte do próprio jogo (arte e logo da biblioteca da Steam):
logo em cima sobre fundo claro, as heroínas embaixo. icone.ico e creditos.bmp são os de todos os projetos."""
import os
from PIL import Image, ImageFilter
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
L = 'C:/Program Files (x86)/Steam/appcache/librarycache/1680000/'
h = Image.open(L + 'library_hero.jpg').convert('RGB')
logo = Image.open(L + 'logo.png').convert('RGBA')
W, H = 410, 785
# fundo: branco com um leve rosado embaixo (as cores da arte)
can = Image.new('RGB', (W, H), (255, 255, 255))
grad = Image.linear_gradient('L').resize((W, H)).point(lambda v: v * 60 // 255)
can.paste(Image.new('RGB', (W, H), (238, 196, 206)), (0, 0), grad)
cena = h.crop((1090, 0, 1850, 620))
cena = cena.resize((W + 40, round(620 * (W + 40) / 760)), Image.LANCZOS)
# o fundo da arte é branco: some com o branco por cima do degradê
m = cena.convert('L').point(lambda v: 0 if v > 247 else 255).filter(ImageFilter.GaussianBlur(1.2))
can.paste(cena, (-20, H - cena.height), m)
bb = logo.getbbox(); lg = logo.crop(bb)
lw = 340; lg = lg.resize((lw, round(lg.height * lw / lg.width)), Image.LANCZOS)
can.paste(lg, ((W - lw) // 2, 90), lg)
can.save('imagens/wizard.bmp')
h.crop((1170, 300, 1470, 600)).resize((138, 138), Image.LANCZOS).save('imagens/wizard_pequena.bmp')
print('ok', lg.size, cena.size)
