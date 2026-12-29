import os as _os; RAIZ = _os.environ.get('RAIZ_PTBR') or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..')).replace('\\', '/'); JP_DIR = _os.environ.get('REWRITE_JP') or RAIZ + '/original_jp'; JOGO_DIR = _os.environ.get('JOGO') or 'C:/Program Files (x86)/Steam/steamapps/common/Rewrite+'  # caminhos (ver README)
# Interface (menus/botões em inglês no próprio JP) - fontes extras e utilidades
import sys, os
sys.path.insert(0, (RAIZ + r'/ferramentas')); sys.path.insert(0, (RAIZ + r'/imagens')); sys.path.insert(0, os.path.dirname(__file__))
import texto, g00, numpy as np
W = r'C:/Windows/Fonts/'; V = (RAIZ + r'/videos/fontes/')
texto.FONTES.update({'georgia': W + 'georgia.ttf', 'georgiab': W + 'georgiab.ttf', 'georgiai': W + 'georgiai.ttf', 'georgiaz': W + 'georgiaz.ttf',
    'times': W + 'times.ttf', 'timesb': W + 'timesbd.ttf', 'timesbi': W + 'timesbi.ttf', 'timesi': W + 'timesi.ttf',
    'cambriab': W + 'cambriab.ttf', 'cambriaz': W + 'cambriaz.ttf', 'pala': W + 'pala.ttf', 'palab': W + 'palab.ttf', 'palabi': W + 'palabi.ttf',
    'constanb': W + 'constanb.ttf', 'caslonb': V + 'LibreCaslonText-Bold.ttf', 'garamond': V + 'EBGaramond[wght].ttf',
    'coelab': V + 'CoelacanthBold.otf', 'coelasb': V + 'CoelacanthSemibd.otf', 'trebb': W + 'trebucbd.ttf', 'arialb': W + 'arialbd.ttf', 'arialbi': W + 'arialbi.ttf'})
G = (RAIZ + '/backup/g00')
def quadros(n): return g00.quadros(os.path.join(G, n + '.g00'))
SERIF = ('georgia', 'georgiab', 'times', 'timesb', 'cambriab', 'pala', 'palab', 'constanb', 'caslonb', 'coelab', 'coelasb')
D_GY = (RAIZ + r'/imagens/fontes/gyre/')   # TeX Gyre (licença GUST, livre); só para desenhar
texto.FONTES.update({'bonumb': D_GY + 'texgyrebonum-bold.otf', 'bonum': D_GY + 'texgyrebonum-regular.otf', 'bonumbi': D_GY + 'texgyrebonum-bolditalic.otf',
    'scholab': D_GY + 'texgyreschola-bold.otf', 'schola': D_GY + 'texgyreschola-regular.otf', 'scholabi': D_GY + 'texgyreschola-bolditalic.otf',
    'pagellab': D_GY + 'texgyrepagella-bold.otf', 'termesb': D_GY + 'texgyretermes-bold.otf'})
texto.FONTES.update({'arial': W + 'arial.ttf', 'verdanab': W + 'verdanab.ttf', 'verdanaz': W + 'verdanaz.ttf', 'tahoma': W + 'tahoma.ttf', 'tahomab': W + 'tahomabd.ttf',
    'calibrib': W + 'calibrib.ttf', 'calibriz': W + 'calibriz.ttf', 'segoeuiz': W + 'segoeuiz.ttf', 'impact': W + 'impact.ttf', 'trebbi': W + 'trebucbi.ttf',
    'cambriai': W + 'cambriai.ttf', 'palai': W + 'palai.ttf', 'constani': W + 'constani.ttf', 'bonumi': D_GY + 'texgyrebonum-italic.otf', 'scholai': D_GY + 'texgyreschola-italic.otf', 'pagellai': D_GY + 'texgyrepagella-italic.otf', 'termesi': D_GY + 'texgyretermes-italic.otf'})
CANDS = ('bonumb', 'bonum', 'scholab', 'schola', 'georgiab', 'georgia', 'timesb', 'times', 'pagellab', 'cambriab', 'caslonb')
