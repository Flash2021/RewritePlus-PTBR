import os as _os; RAIZ = _os.environ.get('RAIZ_PTBR') or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..')).replace('\\', '/'); JP_DIR = _os.environ.get('REWRITE_JP') or RAIZ + '/original_jp'; JOGO_DIR = _os.environ.get('JOGO') or 'C:/Program Files (x86)/Steam/steamapps/common/Rewrite+'  # caminhos (ver README)
# roda g_ui.py lendo os originais do backup (a pasta do jogo já tem as traduzidas); o que não está no backup não foi mexido
import sys, os
sys.path.insert(0, (RAIZ + r'/imagens/scripts')); os.chdir((RAIZ + r'/imagens/scripts'))
import ui_base as U, g00
BK = (RAIZ + r'/backup/g00_original')
def quadros(n):
    f = os.path.join(BK, n + '.g00')
    return g00.quadros(f if os.path.exists(f) else os.path.join(U.G, n + '.g00'))
U.quadros = quadros
sys.argv = ['g_ui.py'] + sys.argv[1:]
import runpy; runpy.run_path('g_ui.py', run_name='__main__')
