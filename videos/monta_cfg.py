import os as _os; RAIZ = _os.environ.get('RAIZ_PTBR') or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..')).replace('\\', '/'); JP_DIR = _os.environ.get('REWRITE_JP') or RAIZ + '/original_jp'; JOGO_DIR = _os.environ.get('JOGO') or 'C:/Program Files (x86)/Steam/steamapps/common/Rewrite+'  # caminhos (ver README)
"""Monta a config do kfx_pt a partir da letra (JP | EN | PT) e da análise (analisa2.py).

Uso: python monta_cfg.py nome estilo.json
  letra:   letras/<nome>.txt
  análise: analise/<nome>/linhas.json e fades.npy
  estilo:  chaves fixas da config (fonte, tamanho, borda, base, ...); "por_linha" opcional
           = {"n": {chaves}} para linhas com estilo próprio.
Grava letras/<nome>.json e letras/<nome>_fades.npy.
"""
import json, os, sys, shutil
AQUI = os.path.dirname(os.path.abspath(__file__))
nome, est = sys.argv[1], json.load(open(sys.argv[2], encoding='utf-8'))
letra = [l for l in open(os.path.join(AQUI, 'letras', nome + '.txt'), encoding='utf-8').read().splitlines() if l.strip()]
an = json.load(open(os.path.join(AQUI, 'analise', nome, 'linhas.json'), encoding='utf-8'))['linhas']
assert len(letra) == len(an), ('letra x análise', len(letra), len(an))
por = est.pop('por_linha', {})
cfg = {'original': (RAIZ + '/backup/omv_original/%s.omv') % nome,
       'fades': os.path.join(AQUI, 'letras', nome + '_fades.npy').replace('\\', '/'),
       'linha_cor': 600, 'linha_mascara': 840}
cfg.update(est)
cfg['linhas'] = []
for l, a in zip(letra, an):
    jp, en, pt = [x.strip() for x in l.split('|')]
    ln = {'pt': pt, 'en': en, 'jp': jp, 'preench': a['preench'], 'contorno': a['contorno'],
          'ini': a['ini'], 'fim': a['fim'], 'patamar': a['patamar']}
    ln.update(por.get(str(a['n']), {}))
    cfg['linhas'].append(ln)
shutil.copy(os.path.join(AQUI, 'analise', nome, 'fades.npy'), cfg['fades'])
json.dump(cfg, open(os.path.join(AQUI, 'letras', nome + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('ok', len(cfg['linhas']), 'linhas')
