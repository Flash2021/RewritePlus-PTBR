import os as _os; RAIZ = _os.environ.get('RAIZ_PTBR') or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..')).replace('\\', '/'); JP_DIR = _os.environ.get('REWRITE_JP') or RAIZ + '/original_jp'; JOGO_DIR = _os.environ.get('JOGO') or 'C:/Program Files (x86)/Steam/steamapps/common/Rewrite+'  # caminhos (ver README)
# Frases de cena (_ny_ef_dm_001/002/003): texto branco sobre brilho azul-petróleo; o brilho acompanha a largura do texto
import sys, numpy as np, caixa as K, folha
D1 = [('That is what I wish for... deep within my soul...', 'Do fundo da alma... eu peço...'),
 ('I want you to go and visit her...', 'Quero que você passe por lá...'),
 ('She cowers all alone...', 'Até ela, que está encolhida, sozinha...'),
 ('I want you to find the girl on the moon...', 'Quero que você encontre a garota que está na Lua...'),
 ('If someday, you are able to reach the stars...', 'Se um dia alguém chegar ao céu...'),
 ('At least, let me hope...', 'Ao menos, eu peço...'),
 ("A miracle won't leave behind thoughts or emotions.", 'O milagre não deixa para trás nem pensamentos, nem sentimentos.'),
 ('Yeah...', 'Ah...'),
 ('But no matter how much I write down,\nan omnipotent power will immediately take it all apart.', 'Mas, por mais palavras que eu escreva,\no poder onipotente as desfaz num instante.'),
 ('I should record them.', 'Preciso registrar.'),
 ('At the very least, I should etch these feelings into my mind.', 'Ao menos, preciso gravar o que sinto agora.'),
 ('And reach out to an invisible hand.', 'Estendo uma mão invisível.'),
 ('All we can do is hope.', 'Só posso desejar.'),
 ('All we can do is pray.', 'Só me resta rezar.'),
 ('Neither am I.', 'Nem eu estarei lá.'),
 ("However, Kagari isn't there.", 'Mas lá não estará aquela Kagari.'),
 ("We're gonna start over.", 'Vamos recomeçar.'),
 ('A dead planet, desolate and devoid of life.', 'Um planeta morto, arruinado e sem vida.'),
 ("Our home planet that we've been away from for so long.", 'O planeta natal de que ficamos longe por tanto tempo.'),
 ('Earth... Our home.', 'A Terra... nosso lar.'),
 ("It's the second time we've crossed this path.", 'É a segunda vez que atravessamos este lugar.'),
 ('We cross the corridor of life.', 'Atravessamos o corredor da vida.'),
 ('Departing the moon and heading towards Earth,', 'Deixando a Lua, rumo à Terra.'),
 ("It's moving further away.", 'Vai ficando cada vez mais longe.'),
 ('Yeah...', 'Ah...'),
 None,
 ("But, isn't Kagari there?", 'Mas a Kagari estará lá?'),
 ("...Because we will still be in each other's arms...", '...Porque, mesmo assim, nós estamos de mãos dadas...'),
 ('...Do not look back...', '...Sem olhar para trás...'),
 ('...Please...', '...Por favor...'),
 ('...Do not look back...', '...Sem olhar para trás...'),
 ('...Godspeed, humanity...', '...Boa viagem, humanidade...'),
 ('...Go on a journey...', '...E viaje...'),
 ('...Reach humanity once more...', '...Até chegar de novo às pessoas...'),
 ('...Go on a journey of a billion years...', '...Numa viagem de centenas de milhões de anos...'),
 ('...Go...', '...Vá...')]
D3 = [('...Farewell...', '...Adeus...'), ('...Farewell, Tennouji Kotarou...', '...Adeus, Tennouji Kotarou...'),
 ('...Thank you...', '...Obrigada...'), ('...Thank you, Tennouji Kotarou...', '...Obrigada, Tennouji Kotarou...'),
 ('...For caring for me, when I was being selfish...', '...Você, que cuidou com carinho de alguém egoísta como eu...'),
 ('...Tennouji Kotarou said that he wanted to see me...', '...Tennouji Kotarou disse que queria me ver...'),
 ("...But we won't see each other again...", '...Mas não vamos mais nos ver...'),
 ("...I don't hate him...", '...Não é que eu não goste dele...'), ('...But...', '...Mas...'),
 ("...I can't forgive him...", '...Não é permitido...'),
 ('...Wanting an eternal honeymoon is a sin, after all...', '...Porque desejar uma lua de mel eterna é pecado...'),
 ('...Life must be endured in loneliness, after all...', '...Porque a vida precisa suportar a solidão...'),
 ('...Strength is needed to endure this long loneliness, after all...', '...Porque a vida precisa de força para encarar uma longa solidão...'),
 ("...I'm sure humanity will understand that some day...", '...Um dia, a humanidade também vai entender o sentido disso...'),
 ('...A place where not even light can reach...', '...Num lugar aonde nem a luz chega...'),
 None,
 ('...However, that is not something I can forgive...', '...Mas isso não é permitido...'),
 ("...These feelings that I shouldn't have...", '...Era um sentimento que eu não podia admitir...'),
 ('...But, I did it...', '...Mas eu fiz mesmo assim...'),
 ('...I returned what was stolen... and now I return to nothingness...', '...Devolvo o que tirei... e então volto ao nada...'),
 ('...The dream I needed to see has already been seen...', '...Porque já tive o sonho de que precisava...'),
 ('...So I must endure this loneliness...', '...Preciso suportar a solidão...'),
 ('...So long as I have these memories, I can endure...', '...Com as lembranças, eu consigo...'),
 ('...That is enough for me...', '...Para mim, isso basta...')]
D2 = {1: ('Let the cruelty of natural selection begin.', 'Que comece a crueldade da seleção natural.')}
COR = np.array([0, 85, 106], np.float32)
def limpo(O):
    # tira o texto: pixels fora da cor do brilho recebem o alfa típico da linha (mediana do brilho no vão do texto)
    A = O[..., 3].copy(); txt = (np.abs(O[..., :3] - COR).sum(-1) > 30) & (A > 0)
    tx = np.where(txt.any(0))[0]; x0, x1 = tx.min(), tx.max() + 1
    for y in np.where(txt.any(1))[0]:
        v = A[y, x0:x1][~txt[y, x0:x1]]
        A[y][txt[y]] = np.median(v) if len(v) else A[y, x0 - 3]
    # suaviza onde estava o texto (pequenas sobras)
    return A, x0, x1
def monta(A, x0, x1, n0, n1):
    H, W = A.shape; meio = A[:, (x0 + x1) // 2]
    T = np.zeros((H, W, 4), np.float32); T[..., :3] = COR
    for x in range(W):
        if x < n0: j = x - (n0 - x0); col = A[:, j] if 0 <= j < W else 0
        elif x >= n1: j = x - (n1 - x1); col = A[:, j] if 0 <= j < W else 0
        else: col = meio
        T[:, x, 3] = col
    return T
rows = []
for n, D in (('_ny_ef_dm_001', dict(enumerate(D1))), ('_ny_ef_dm_002', D2), ('_ny_ef_dm_003', dict(enumerate(D3)))):
    if len(sys.argv) > 1 and n not in sys.argv[1:]: continue
    Q = K.quadros(n); geo = None
    for i, (r, q) in enumerate(Q):
        if D.get(i) is None:
            q.save(K.OUT + '%s__%d.png' % (n, i)); continue
        en, pt = D[i]
        O = np.asarray(q.convert('RGBA')).astype(np.float32); H, W = O.shape[:2]
        t = (O[..., :3].mean(-1) > 150) & (O[..., 3] > 120); ys, xs = np.where(t); tb = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
        A, x0, x1 = limpo(O)
        Tm = monta(A, x0, x1, x0, x1)
        pit = 42 if '\n' in en else None
        aj = K.ajusta(q, Tm, en, 'centro', fontes=('ss3', 'segoe'), tams=range(26, 42), sxs=(0.9, 0.95, 1.0, 1.05), tracks=(0, 0.5), geo=geo if '\n' not in en else None, pitch=pit)
        if geo is None and '\n' not in en: geo = aj['geo']
        fn, tam, sx, trk = aj['geo']; s2 = sx
        while True:
            M, dx, dy = K.posiciona(pt, (fn, tam, s2, trk), aj['ref'], 'centro', aj['pitch'])
            Z = K.no_quadro(M, H, W, dx + aj['dd'][0], dy + aj['dd'][1]); xz = np.where((Z > 0.3).any(0))[0]
            if (xz.min() >= 60 and xz.max() <= W - 60) or s2 < 0.7: break
            s2 -= 0.02
        mg = (tb[0] - x0, x1 - tb[2]); T2 = monta(A, x0, x1, xz.min() - (tb[0] - x0), xz.max() + 1 + (x1 - tb[2]))
        aj2 = dict(aj); aj2['geo'] = (fn, tam, s2, trk); aj2['cf'] = np.array([255., 255, 255])
        im, _ = K.desenha(q, T2, pt, aj2)
        im.save(K.OUT + '%s__%d.png' % (n, i)); rows.append([q, K.img(aj['en']), im])
        print(n, i, aj['geo'], round(s2, 2), aj['r'], aj['g'], aj['k'], round(aj['err'], 1))
from PIL import Image
def fundo(q):
    b = Image.new('RGBA', q.size, (40, 40, 60, 255)); b.alpha_composite(q.convert('RGBA')); return b.resize((q.width * 2 // 3, q.height * 2 // 3))
rows = [[fundo(x) for x in r] for r in rows]
for k in range(0, len(rows), 12): folha.folha(rows[k:k + 12], (RAIZ + r'/imagens/zoom/dm_pt_%d.png') % (k // 12), esc=1)
