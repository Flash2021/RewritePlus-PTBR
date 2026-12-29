import os as _os; RAIZ = _os.environ.get('RAIZ_PTBR') or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..')).replace('\\', '/'); JP_DIR = _os.environ.get('REWRITE_JP') or RAIZ + '/original_jp'; JOGO_DIR = _os.environ.get('JOGO') or 'C:/Program Files (x86)/Steam/steamapps/common/Rewrite+'  # caminhos (ver README)
# Caixas de confirmação, menu do sistema, avisos (usa caixa.py)
import sys, os
sys.path.insert(0, (RAIZ + r'/imagens/scripts'))
import caixa as K, numpy as np, folha, linhas
AV1 = ('You cannot lock all save data in autosave log.', 'Não é possível travar todos os saves do histórico automático.')
AQ1 = ('You cannot lock all save data in quicksave log.', 'Não é possível travar todos os saves do histórico rápido.')
CP = ('Unlock the save data before copying.', 'Destrave o save antes de copiar.')
EX = ('Unlock the save data before exchanging.', 'Destrave o save antes de trocar.')
def j(a, b): return (a[0] + '\n' + b[0], a[1] + '\n' + b[1])
NAO = ("Don't ask again", 'Não perguntar de novo')
S = {}
def sm(n, en, pt): S[n] = dict(t=[(en, pt)] * 10, grupo='sm', limpa=(24, -24, 28), alinha='centro', larg=150)
sm('mn_sm_menu_cbox00', 'Close game', 'Fechar o jogo'); sm('mn_sm_menu_cbox01', 'Return to title', 'Voltar ao título'); S['mn_sm_menu_cbox01']['tm_arq'] = 'mn_sm_menu_cbox00'  # coluna 28 do 01 pega o brilho do R
sm('mn_sm_menu_cbox02', 'Memories', 'Memórias'); sm('mn_sm_menu_cbox03', 'Save', 'Salvar'); sm('mn_sm_menu_cbox04', 'Load', 'Carregar')
sm('mn_sm_menu_cbox05', 'Config', 'Configurações'); sm('mn_sm_menu_cbox06', 'Back', 'Voltar')
for n in ('mn_cfe_cfm_cbox00', 'mn_mw_cfm_cbox00', 'mn_qm_cfm_cbox00', 'mn_mme_cfm_cbox00', 'mn_sva_cfm_cbox00', 'mn_svb_cfm_cbox00'):
    S[n] = dict(t=[NAO] * 12, grupo='nao', ref_g=True, zx=3, limpa=(25, 200, 160), alinha='esq', larg=None, xlim=-3)  # col 160 = fundo limpo (a antiga W-6 era a curva da ponta)
TT = ('Return to title?', 'Voltar ao título?'); CG = ('Close game?', 'Fechar o jogo?')
for n in ('mn_cfe_cfm_label00', 'mn_mme_cfm_label00'): S[n] = dict(grupo='lab', fontes=('segoesb', 'ss3sb'), t=[TT, CG], limpa=(14, -14, 20), alinha='centro', larg=225)
S['mn_qm_cfm_label00'] = dict(grupo='lab', fontes=('segoesb', 'ss3sb'), t=[('Return to last choice?', 'Voltar à última escolha?')], limpa=(14, -14, 20), alinha='centro', larg=225)
S['mn_sva_cfm_label00'] = dict(grupo='lab', fontes=('segoesb', 'ss3sb'), t=[TT, CG, ('Save game?', 'Salvar o jogo?'), ('Save and overwrite?', 'Salvar por cima?'), ('Copy and overwrite?', 'Copiar por cima?'), ('Delete save?', 'Apagar o save?')], limpa=(14, -14, 20), alinha='centro', larg=225)
S['mn_svb_cfm_label00'] = dict(grupo='lab', fontes=('segoesb', 'ss3sb'), t=[TT, CG, ('Load game?', 'Carregar o jogo?'), ('Copy and overwrite?', 'Copiar por cima?'), ('Delete save?', 'Apagar o save?')], limpa=(14, -14, 20), alinha='centro', larg=225)
S['mn_mw_saved00'] = dict(t=[('Autosaved', 'Salvo automaticamente'), ('Quicksaved', 'Salvo rapidamente')], limpa=(8, -8, -12), alinha='esq', larg=185)
S['mn_qm_pin_label00'] = dict(claro=False, zx=1, t=[('Lock menu location', 'Fixar o menu')], limpa=(16, -6, -9), alinha='esq', larg=None, xlim=-4)
S['mn_sva_save00'] = dict(t=[('Saving...', 'Salvando...'), ('Save completed', 'Save concluído')], limpa=(30, -30, 40), yy=(13, -16), tm_de=0, alinha='centro', larg=225)
S['mn_svc_xcd00'] = dict(t=[('Save data exchanged', 'Saves trocados'), ('Save data copied', 'Save copiado'), ('Save data deleted', 'Save apagado')], limpa=(30, -30, 40), yy=(13, -16), alinha='centro', larg=420)
S['mn_sva_warning00'] = dict(t=[AV1, j(AV1, CP), j(AV1, EX), AQ1, j(AQ1, CP), j(AQ1, EX)], limpa=(58, 660, 600), yy=(8, -9), zx=10, alinha='esq', larg=590)
S['mn_svb_warning00'] = dict(t=[AV1, j(AV1, CP), j(AV1, EX), AQ1, j(AQ1, EX), j(AQ1, CP)], limpa=(58, 660, 600), yy=(8, -9), zx=10, alinha='esq', larg=590)
S['mn_cfe_cfm_pbtn00'] = dict(t=[('Yes', 'Sim')] * 5, grupo='yn', fontes=('timesb', 'georgiab'), tams=range(34, 50), limpa=(15, 95, 'plano'), yy=(23, 69), alinha='centro', larg=78)
S['mn_cfe_cfm_pbtn01'] = dict(t=[('No', 'Não')] * 5, grupo='yn', fontes=('timesb', 'georgiab'), tams=range(34, 50), limpa=(12, 90, 'plano'), yy=(20, 70), alinha='centro', larg=78)
for n, en, pt in (('mn_cfa_tab_pbtn00', 'System', 'Sistema'), ('mn_cfa_tab_pbtn01', 'Text', 'Texto'), ('mn_cfa_tab_pbtn02', 'Sound', 'Som')):
    S[n] = dict(t=[(en, pt)] * 6, grupo='tab', ref_fixo=True, claro=False, claro_q={0: True}, tams=range(22, 34), tm_ref=1, nucleo=lambda O: O[..., :3].mean(-1) < 90, fontes=('segoesb', 'ss3sb', 'segoe'), tm_arq='mn_cfa_tab_pbtn01', limpa=(16, -16, 24), yy=(4, -4), alinha='centro', larg=112)
def pitch_de(core):
    b = linhas.faixas(core, minimo=3, junta=2)
    return (b[1][0] - b[0][0]) if len(b) > 1 else None
GEO = {}
REFF = {}
def roda(nomes, saida):
    rows = []
    for n in nomes:
        sp = S[n]; Q = K.quadros(n); feitos = {}; geo = GEO.get(sp.get('grupo')); uni = []
        for i, (reg, q) in enumerate(Q):
            if q.tobytes() not in uni: uni.append(q.tobytes())
        ordem = list(range(len(Q)))
        if 'tm_ref' in sp: ordem = [sp['tm_ref']] + [k for k in ordem if k != sp['tm_ref']]
        for i in ordem:
            reg, q = Q[i]
            key = q.tobytes()
            if key in feitos: feitos[key].save(K.OUT + '%s__%d.png' % (n, i)); continue
            en, pt = sp['t'][uni.index(key)]
            W = q.width
            if sp['limpa']:
                x0, x1, col = sp['limpa'][:3]; x1 = x1 if x1 > 0 else W + x1; col = col if col == 'plano' or col >= 0 else W + col
                yy = sp.get('yy', (0, q.height)); y1 = yy[1] if yy[1] > 0 else q.height + yy[1]
                fonte_tm = K.quadros(sp['tm_arq'])[i][1] if 'tm_arq' in sp else (Q[sp['tm_de']][1] if 'tm_de' in sp else q)
                Tm = K.limpa(fonte_tm, x0, x1, col, yy[0], y1)
            else:
                Tm = sp['tm'] if 'tm' in sp else None
            pit = None
            if '\n' in en:
                O = np.asarray(q.convert('RGBA')).astype(np.float32); D = np.abs(O[..., :3] - Tm[..., :3]).max(-1)
                pit = pitch_de(D > 60)
            K.HALO_OVR[0] = sp.get('halo_q', {}).get(i)
            kw = {k: sp[k] for k in ('fontes', 'tams', 'nucleo') if k in sp}
            K.REF_OVR[0] = REFF.get(n) if sp.get('ref_fixo') else (REFF.get('g:' + sp['grupo']) if sp.get('ref_g') else None)  # ref_g: posição do 1º quadro do grupo (alguns quadros enganam a detecção)
            aj = K.ajusta(q, Tm, en, sp['alinha'], geo=geo, pitch=pit, zona=((x0 + sp.get('zx', 0), x1) + ((yy[0], y1) if 'yy' in sp else ())) if sp['limpa'] else None, claro=sp.get('claro_q', {}).get(i, sp.get('claro', True)), **kw)
            if sp.get('ref_fixo') and n not in REFF: REFF[n] = aj['ref']
            if sp.get('ref_g') and 'g:' + sp['grupo'] not in REFF: REFF['g:' + sp['grupo']] = aj['ref']
            if geo is None:
                geo = aj['geo']
                if sp.get('grupo'): GEO[sp['grupo']] = geo
            larg = sp['larg']
            if larg is None: larg = (W + sp['xlim']) - aj['ref'][0]
            im, s2 = K.desenha(q, Tm, pt, aj, larg)
            im.save(K.OUT + '%s__%d.png' % (n, i)); feitos[key] = im
            rows.append([q, K.img(aj['en']), im]); print(n, i, aj['geo'], aj['r'], aj['g'], aj['k'], round(aj['err'], 1), round(s2, 2), pit)
    folha.folha(rows, saida, esc=2)
if __name__ == '__main__':
    nomes = sys.argv[2:] or list(S)
    roda(nomes, (RAIZ + r'/imagens/zoom/') + sys.argv[1] + '.png')
