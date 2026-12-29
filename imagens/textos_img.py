# Textos das imagens (EN do original Steam -> PT). Uma lista por quadro; None = quadro igual ao anterior/sem mudança.
# Rewrite+ PT-BR

# --- rótulos de menu (5 quadros = estados do botão, mesmo texto) ---
MENU = {
    'mn_cfd_vol_moji00': ('Master', 'Geral'), 'mn_cfd_vol_moji01': ('BGM', 'Música'), 'mn_cfd_vol_moji02': ('Use fade', 'Usar fade'),
    'mn_cfd_vol_moji03': ('Voice', 'Voz'), 'mn_cfd_vol_moji04': ('SFX', 'Efeitos'), 'mn_cfd_vol_moji05': ('System', 'Sistema'),
    'mn_cfd_vspd_label00': ('If set to normal (x1) speed, speed playback has no effect', 'Na velocidade normal (x1), a reprodução acelerada não tem efeito'),
    'mn_cfb_cfm_moji00': ('Save/Load', 'Salvar/Carregar'),
    'mn_cfb_cfm_moji01': ('Save and overwrite', 'Salvar por cima'),
    'mn_cfb_cfm_moji02': ('Copy and overwrite', 'Copiar por cima'),
    'mn_cfb_cfm_moji03': ('Delete save data', 'Apagar save'),
    'mn_cfb_cfm_moji04': ('Quicksave/Quickload', 'Salvar/Carregar rápido'),
    'mn_cfb_cfm_moji05': ('Return to last choice', 'Voltar à última escolha'),
    'mn_cfb_cfm_moji06': ('Return to menu', 'Voltar ao menu'),
    'mn_cfb_cfm_moji07': ('Close game', 'Fechar o jogo'),
    'mn_cfb_etc_moji00': ('Scroll down advances text', 'Rolar a roda para baixo avança o texto'),
    'mn_cfb_etc_moji02': ('Subtitles for videos and ending theme sequences', 'Legendas nos vídeos e nas músicas de encerramento'),  # só existe no EN
    'mn_cfb_etc_moji01': ('Slows down the game to improve performance of other programs',
                          'Prioriza o desempenho de outros programas'),
    'mn_cfc_auto_moji00': ('Use auto mode', 'Usar o modo automático'),
    'mn_cfc_mspd_moji00': ('No wait', 'Sem espera'),
    'mn_cfd_play_moji00': ('Voice playback continues even after proceeding to the next line',
                           'A voz continua tocando mesmo ao avançar para a próxima fala'),
    'mn_cfd_vspd_moji00': ('Enable voice speed playback', 'Mudar a velocidade da voz'),
}
# botões (fundo de pílula)
BOTOES = {
    'mn_cfb_asave_pbtn00': ('Use', 'Usar'),
    'mn_cfb_asave_pbtn01': ("Don't use", 'Não usar'),
    'mn_cfb_date_pbtn00': ('Display', 'Mostrar'),
    'mn_cfb_date_pbtn01': ('Hide', 'Ocultar'),
    'mn_cfb_dspd_pbtn00': ('Normal', 'Normal'),
    'mn_cfb_dspd_pbtn01': ('Fast', 'Rápido'),
    'mn_cfb_dspd_pbtn02': ('Instant', 'Imediato'),
    'mn_cfb_etc_pbtn00': ('Movie settings', 'Ajustes de vídeo'),
    'mn_cfb_rc_pbtn07': ('Back one screen', 'Voltar uma tela'),
    'mn_cfb_rc_pbtn00': ('Quick Menu A', 'Menu rápido A'), 'mn_cfb_rc_pbtn01': ('Quick Menu B', 'Menu rápido B'),
    'mn_cfb_rc_pbtn02': ('Hide window', 'Ocultar janela'), 'mn_cfb_rc_pbtn03': ('Memories screen', 'Tela de memórias'),
    'mn_cfb_rc_pbtn04': ('Save screen', 'Tela de salvar'), 'mn_cfb_rc_pbtn05': ('Load screen', 'Tela de carregar'),
    'mn_cfb_rc_pbtn06': ('Config screen', 'Tela de ajustes'),
    'mn_cfb_scrn_pbtn00': ('Windowed', 'Janela'),
    'mn_cfb_scrn_pbtn01': ('Fullscreen', 'Tela cheia'),
    'mn_cfb_scrn_pbtn02': ('Advanced settings', 'Ajustes avançados'),
    'mn_cfb_skip_pbtn00': ('Read text only', 'Só texto já lido'),
    'mn_cfb_skip_pbtn01': ('Include unread text', 'Incluir não lido'),
    'mn_cfc_mspd_pbtn00': ('Font settings', 'Ajustes de fonte'),
    'mn_cfd_cv_pbtn00': ('All ON', 'Ligar todas'),
    'mn_cfd_cv_pbtn01': ('All OFF', 'Desligar todas'),
    'mn_cfe_com_pbtn00': ('Reset settings', 'Restaurar padrão'),
}
# um texto por quadro
QUADROS = {
    'mn_mw_cfm_label00': [('Return to last choice?', 'Voltar à última escolha?'), ('Quicksave?', 'Salvar rápido?'),
                          ('Quickload?', 'Carregar rápido?'), ('Return to title?', 'Voltar ao título?'),
                          ('Close game?', 'Fechar o jogo?'), ('Return to menu?', 'Voltar ao menu?'),
                          ('Return to this point?', 'Voltar a este ponto?')],
    'mn_cfd_cv_name00': [None] * 12 + [('Key', 'Chave'), None],
}
# nomes do álbum de personagens (só os que mudam; os outros ficam iguais ao original)
NOMES = {
    'f0060': ('Kagari (Moon)', 'Kagari (Lua)'), 'f0070': ('Kagari (Earth)', 'Kagari (Terra)'),
    'f0210': ('Mr. Gen', 'Seu Gen'), 'f0220': ('Glasses Man (Sekime)', 'Homem de óculos (Sekime)'),
    'f0230': ('Unremarkable Guy (Moriguchi)', 'Sujeito comum (Moriguchi)'),
    'f0240': ('Bandana Man (Marcus Noe)', 'Homem de bandana (Marcus Noé)'),
    'f0250': ('Gramps (Tsurumi)', 'Vovô (Tsurumi)'),
    'f0260': ('Eagle-nosed man\n(Okonogi Reijin)', 'Homem de nariz adunco\n(Okonogi Reijin)'),
    'f0270': ('Winter Fang', 'Presa do Inverno'), 'f0290': ('Homeroom Teacher', 'Professora responsável'),
    'f0330': ('Instructor Shimizu', 'Instrutor Shimizu'), 'f0360': ('Jasmine', 'Yasmin'),
    'f0380': ('Sakuya HB (Heavy Body)', 'Sakuya PP (Peso Pesado)'),
    'f0390': ('London Bridge Tamura and\nWent Up the Clock Katou', 'Tum-Tum Murata e\nPá-Pá-Pum Katou'),
    'f0430': ('Father Tennouji', 'Pai do Tennouji'), 'f0440': ('Mother Tennouji', 'Mãe do Tennouji'),
    'f0560': ('Ms. Suzuki', 'Srta. Suzuki'), 'f0570': ('Former President', 'Ex-presidente'),
    'f0580': ('Cafeteria Lady', 'Tia do refeitório'), 'f0590': ('Bicycle Store Owner', 'Dono da bicicletaria'),
    'f0600': ('Kazamatsuri Police Department\nNight Counter', 'Plantão noturno da Delegacia\nde Kazamatsuri'),
    'f0610': ('Kazamatsuri Red Dragon Federation', 'Federação Dragão Vermelho\nde Kazamatsuri'),
    'f0630': ('Autosave Spirit', 'Espírito do salvamento\nautomático'),
    'f0640': ('Mr. Con Artist', 'Tio trambiqueiro'), 'f0650': ('Wandering Man', 'Andarilho'),
    'f0660': ('Prince of Porn Magazines', 'Príncipe das Revistas Eróticas'), 'f0670': ('Mr. Right-away', 'Logan'),
    'f0680': ('Hyena-like Guy', 'Cara Tipo Hiena'), 'f0690': ('King of Games', 'Rei dos Jogos'),
    'f0730': ('Spoon', 'Colher'), 'f0740': ('Ballpen', 'Caneta'), 'f0750': ('Psychic', 'Médium'),
    'f0760': ('Dry Ice Eater', 'Comedor de gelo-seco'), 'f0770': ('High-Level Otaku', 'Otaku de alto teor'),
    'f0780': ('Mythical World Warrior', 'Guerreiro do mundo de fantasia'), 'f0810': ('Hissy the Cat', 'Gato Chiador'),
    'f0830': ('Ex-martial Artist / Web Designer', 'Ex-lutador e atual web designer'),
    'f0840': ('Sukumon Boy', 'Garoto do Sukumon'), 'f0850': ('My Sukumon', 'Meu Sukumon'),
    'f0860': ('Sukumon Trainer', 'Treinador Sukumon'), 'f0870': ('Shun of Inazuma', 'Shun Relâmpago'),
    'f0880': ('Ran of the Swift Gale', 'Ran Ventania'), 'f0890': ('Daisaku of the Raging Stream', 'Daisaku Correnteza'),
    'f0900': ('Sukumon Champion', 'Campeão Sukumon'), 'f0920': ('Vice-homeroom Teacher', 'Professor auxiliar'),
    'f0930': ('Ms. Gothic Lolita', 'Dona Gótica'), 'f0970': ('Candy Shop Lady', 'Vovó da lojinha de doces'),
    'f0980': ('Former Black Spice Company Manager', 'Ex-gerente da Liga Sombria\ndo Ardor Extremo'),
    'f0990': ('Former Black Spice Company Employee', 'Ex-atendente da Liga Sombria\ndo Ardor Extremo'),
    'f1000': ('Magical Third Planet\nFairy Creamy☆Kagarin', 'Fadinha Mágica do Terceiro\nPlaneta, Creamy☆Kagarin'),
    'f1020': ('Mr. Ogino', 'Seu Ogino'), 'f1030': ('Classmates', 'Colegas de classe'), 'f1050': ('Kanbe Kotori (Young)', 'Kanbe Kotori (criança)'),
    'f1060': ('Senri Akane (Young)', 'Senri Akane (criança)'), 'f1070': ('Divine Spirit Erohim', 'Divino Erohim'),
}
# pistas (rótulo); as conquistas q0220-q0310 têm título em inglês já no original japonês: ficam
PISTAS = {
    'q0010': ('Clue "Terrifying! An army of old men!"', 'Pista "Terror! O exército de tiozões"'),
    'q0020': ('Clue "Tsuchinoko sighting at the school!"', 'Pista "Tsuchinoko avistado na escola?!"'),
    'q0030': ('Clue "Unidentified Flying Objects hovering over town?!"', 'Pista "Objeto voador misterioso pairando sobre a cidade?!"'),
    'q0040': ('Clue "Haunted house on lease with no money down"', 'Pista "Imóvel sem caução nem luvas, com fantasma de colega de quarto"'),
    'q0050': ('Clue "Monster in the Forest?! The Legend of a Wooden Man!"', 'Pista "Monstro que vive na floresta?! Na trilha da lenda do Homem de Madeira!"'),
    'q0060': ('Clue "Rumors of a mysterious structure in town / ghost location"', 'Pista "Construção misteriosa na cidade / boato de ponto assombrado"'),
    'q0070': ('Clue "T-Rex lived in 2nd century AD!"', 'Pista "O T-rex viveu até o século II!"'),
    'q0080': ('Clue "I have superpowers"', 'Pista "Eu tenho poderes paranormais"'),
    'q0090': ('Clue "I actually have superpowers"', 'Pista "Eu é que sou o verdadeiro paranormal"'),
    'q0100': ('Clue "I\'ve got superpowers, for real"', 'Pista "Eu sou o verdadeiro paranormal, de verdade"'),
    'q0110': ('Clue "I\'ve got superpowers AND I can see ghosts"', 'Pista "Pacote sortido de superpoderes e mediunidade"'),
    'q0120': ('Clue "A girl with superpowers has descended!"', 'Pista "Surge uma garota com superpoderes"'),
    'q0130': ('Clue "Puppeteer"', 'Pista "O titereiro"'),
    'q0140': ('Clue "Wonder #1, Entrance to the Alternate World"', 'Pista "Mistério 1: a entrada para outra dimensão"'),
    'q0150': ('Clue "Wonder #2, Unopenable Door"', 'Pista "Mistério 2: a porta que não abre"'),
    'q0160': ('Clue "Wonder #3, Beethoven\'s Secret"', 'Pista "Mistério 3: o segredo de Beethoven"'),
    'q0170': ('Clue "Wonder #4, Ms. Hanako of the Toilet"', 'Pista "Mistério 4: Hanako do Banheiro"'),
    'q0180': ('Clue "Wonder #5, The Stairs of Terror!"', 'Pista "Mistério 5: A escada assombrada?!"'),
    'q0190': ('Clue "Wonder #6, Something Moving in the Lab!"', 'Pista "Mistério 6: Aquilo que anda no laboratório...?"'),
    'q0200': ('Clue "Wonder #7, Red Man"', 'Pista "Mistério 7: O homem vermelho"'),
    'q0210': ('Clue "Wonder #8, ???"', 'Pista "Mistério 8: ???"'),
}
# músicas: título EN do original -> PT (só os títulos que no japonês estão em japonês)
MUSICAS = {
    1: 'Brotar', 3: 'Botão de flor', 5: 'Anêmona', 6: 'Ipomeia', 7: 'Antúrio', 8: 'Cravo', 10: 'Margarida',
    12: 'Solo congelado', 13: 'Véu de noiva', 16: 'Viagem', 17: 'Flores dispersas', 18: 'Floresta profunda',
    19: 'Reino de ilusão', 20: 'Ceifa', 25: 'Mancha-negra', 26: 'Murchar', 32: 'Folhas ao vento', 33: 'Colheita',
    35: 'Fruto', 36: 'Cercosporiose', 44: 'Terra', 48: 'Além da escuridão', 49: 'Canção de amor', 50: 'Carta de amor',
    52: 'Canção da travessia', 55: 'Para você, que nunca mente', 57: 'Margarida orgel ver.',
    58: 'Sob esta árvore',  # この木の下で (só no EN)
}
CAMPOS = {'Composition:': 'Composição:', 'Arrangement:': 'Arranjo:', 'Lyrics:': 'Letra:', 'Vocals:': 'Vocal:'}

# créditos das músicas (inglês do original), em linhas: título | campos
_C = {'MR': 'Mizutsuki Ryou', 'OS': 'Orito Shinji', 'IM': 'Iuchi Maiko', 'HS': 'Hosoi Soushi', 'MJ': 'Maeda Jun',
      'MM': 'Miwa Manabu', 'AG': 'ANANT-GARDE EYES'}
def _l(t, *campos):
    out = [t]
    for c in campos:
        k, v = c.split('=', 1); out.append({'C': 'Composition:', 'A': 'Arrangement:', 'L': 'Lyrics:', 'V': 'Vocals:'}[k] + ' ' + _C.get(v, v))
    return out
BGM = {
 1: _l('Sprout', 'C=MR', 'A=MR'), 2: _l('Fertilizer', 'C=OS', 'A=IM'), 3: _l('Flower Bud', 'C=IM', 'A=IM'),
 4: _l('Raised bed', 'C=MR', 'A=MR'), 5: _l('Anemone', 'C=HS', 'A=HS'), 6: _l('Morning Glory', 'C=IM', 'A=IM'),
 7: _l('Anthurium', 'C=MR', 'A=MR'), 8: _l('Carnation', 'C=OS', 'A=IM'), 9: _l('Sunbright', 'C=OS', 'A=MintJam (TERRA)'),
 10: _l('Daisy', 'C=IM', 'A=IM'), 11: _l('Exploration', 'C=OS', 'A=OS'), 12: _l('Frozen Soil', 'C=HS', 'A=HS'),
 13: _l('Bridal Headdress', 'C=HS', 'A=HS'), 14: _l('Retribution', 'C=OS', 'A=OS'), 15: _l('Potted one', 'C=IM', 'A=IM'),
 16: _l('Journey', 'C=MJ', 'A=AG'), 17: _l('Scattered Flowers', 'C=MR', 'A=MR'), 18: _l('Deep Forest', 'C=IM', 'A=IM'),
 19: _l('Border of Illusion', 'C=MR', 'A=MR'), 20: _l('Shear', 'C=IM', 'A=IM'), 21: _l('Scene of carnage', 'C=IM', 'A=IM'),
 22: _l('Phobic', 'C=HS', 'A=HS'), 23: _l('Phobia', 'C=HS', 'A=HS'), 24: _l('Scene shifts there', 'C=MR', 'A=MR'),
 25: _l('Scab Disease', 'C=HS', 'A=HS'), 26: _l('Wither', 'C=HS', 'A=HS'), 27: _l('Finale', 'C=IM', 'A=IM'),
 28: _l('Reply', 'C=OS', 'A=MR'), 29: _l('Honesty', 'C=OS', 'A=IM'), 30: _l('YO-SHI-NO', 'C=OS', 'A=OS'),
 31: _l('Toxoplasma', 'C=HS', 'A=HS'), 32: _l('Swinging Leaves', 'C=OS', 'A=IM'), 33: _l('Ripen', 'C=MR', 'A=MR'),
 34: _l('DIS is a pain', 'C=OS', 'A=OS'), 35: _l('Fruit', 'C=MR', 'A=MR'), 36: _l('Cercospora', 'C=IM', 'A=IM'),
 37: _l('Sorrowless', 'C=OS', 'A=IM'), 38: _l('Eruptible', 'C=OS', 'A=OS'), 39: _l('Philosophy of ours', 'C=OS', 'A=MM'),
 40: _l('Exploration2 symphonic', 'C=OS', 'A=MM'), 41: _l('Philosophy of yours', 'C=OS', 'A=OS'),
 42: _l('Rewrite instrumental', 'C=YOFFY', 'A=Ooishi Kenichirou'), 43: _l('Remembrance', 'C=OS', 'A=MM'),
 44: _l('Earth', 'C=HS', 'A=HS'), 45: _l('Radiance', 'C=HS', 'A=HS'),
 46: _l('Philosophyz', 'L=Tonokawa Yuuto', 'C=OS', 'A=MintJam (a2c)', 'V=Mizutani Runa'),
 47: _l('Scene of carnage aggressiveness', 'C=IM', 'A=IM'),
 48: _l('Beyond the Darkness', 'L=Tsukagoshi Yuichiro', 'C=Tsukagoshi Yuichiro', 'A=Tsukagoshi Yuichiro', 'V=Mizutani Runa'),
 49: _l('Love Song', 'L=Tonokawa Yuuto', 'C=OS', 'A=MANYO', 'V=Yanagi Nagi'),
 50: _l('Love Letter', 'L=Tonokawa Yuuto', 'C=OS', 'A=MANYO', 'V=Yanagi Nagi'),
 52: _l('Song of Passage', 'L=MJ', 'C=MJ', 'A=AG', 'V=Tada Aoi'),
 53: _l('CANOE', 'L=Maeda Jun, Tanaka Romeo', 'C=MJ', 'A=AG', 'V=Tada Aoi'),
 54: _l('Rewrite', 'L=YOFFY', 'C=YOFFY', 'A=Ooishi Kenichirou', 'V=Psychic Lover'),
 55: _l('To You Who Never Lies', 'L=Ryukishi07 - 07th Expansion', 'C=OS', 'A=Morifuji Shouji', 'V=Yanagi Nagi'),
 56: _l('Philosophyz GT Ver.', 'C=OS', 'A=MintJam (a2c)'), 57: _l('Daisy orgel ver.', 'C=IM', 'A=Tonmaru'),
 # 58-60 só existem no EN (texto exatamente como na imagem, nomes em ordem ocidental)
 58: ['Under This Tree', 'Vocals: Aoi Tada', 'Lyrics: Kai', 'Composition: Ryo Mizutsuki', 'Arrangement: Hideki Higuchi'],
 59: ['Sunbright Vocal Ver.', 'Vocals: Ayaka Kitazawa', 'Lyrics: Ryukishi07/07th Expansion', 'Composition: Shinji Orito', 'Arrangement: MintJam TERRA'],
 60: ['“Innocence Eye”', 'Vocals: Runa Mizutani (NanosizeMir)', 'Lyrics: Ryo Mizutsuki', 'Composition: Maiko Iuchi', 'Arrangement: Donmaru'],
}
# nomes das 58-60 na ordem japonesa, como nas outras fichas
_JP = {'Aoi Tada': 'Tada Aoi', 'Ryo Mizutsuki': 'Mizutsuki Ryou', 'Hideki Higuchi': 'Higuchi Hideki', 'Ayaka Kitazawa': 'Kitazawa Ayaka',
       'Shinji Orito': 'Orito Shinji', 'Runa Mizutani': 'Mizutani Runa', 'Maiko Iuchi': 'Iuchi Maiko'}
def bgm_pt(k):
    ls = list(BGM[k]); ls[0] = MUSICAS.get(k, ls[0])
    for i in range(1, len(ls)):
        for a, b in CAMPOS.items(): ls[i] = ls[i].replace(a, b)
        if k >= 58:
            for a, b in _JP.items(): ls[i] = ls[i].replace(a, b)
    return ls

# Cartões de pista/conquista (mn_mmd_info_text_*): (título, [linha 2...], corpo) — corpo quebrado automaticamente
_P = lambda k: PISTAS[k][1][len('Pista '):]
def _inv(k): return 'Investigação da pista %s concluída' % _P(k)
CARTOES = {
 'q0010': (PISTAS['q0010'][1], [_inv('q0010')], 'Existem "superveteranos" na Academia Kazamatsuri!\n...Será mesmo? Até agora parece que eu vi uma miragem.'),
 'q0020': (PISTAS['q0020'][1], [_inv('q0020')], 'No fim, Tsuchinoko é quase sempre boato?! Mas talvez exista!\nCom certeza o Tsuchinoko existe dentro dos nossos corações.'),
 'q0030': (PISTAS['q0030'][1], [_inv('q0030')], 'Se os alienígenas viessem e vissem o estado deste planeta, o que diriam?\nDeixe a Terra limpa, como o seu quarto quando uma garota vem visitar!'),
 'q0040': (PISTAS['q0040'][1], [_inv('q0040')], 'Todas as coisas um dia se desgastam e desaparecem.\nDesta vez foi a lojinha de doces, mas nesta cidade há muitas outras coisas que desaparecem sem ninguém perceber.\nPerceber isso também é importante.'),
 'q0050': (PISTAS['q0050'][1], [_inv('q0050')], 'O que foi aquilo que eu vi, afinal?\nNo mínimo, as florestas de Kazamatsuri ainda escondem muitos mistérios!'),
 'q0060': (PISTAS['q0060'][1], [_inv('q0060')], 'Pesquisando "rancho da montanha", este país parece cheio de coisas inexplicáveis.\nO que fica envolto em mistério nunca mais tem sua verdade revelada.\nCom a história antiga é igual. Tudo o que podemos fazer é imaginar e analisar.'),
 'q0070': (PISTAS['q0070'][1], [_inv('q0070')], 'Ba-le-la! Mas, para uma balela, tem muita coisa suspeita.\nAcho que é até aqui que uma pessoa comum consegue chegar.\nMas a aventura ainda continua, viu?'),
 'q0080': (PISTAS['q0080'][1], [_inv('q0080')], 'Era um artista de altas habilidades.'),
 'q0090': (PISTAS['q0090'][1], [_inv('q0090')], 'Era um artista de altas habilidades, e ainda por cima falhou.'),
 'q0100': (PISTAS['q0100'][1], [_inv('q0100')], 'Era um artista de altas habilidades, com um truque batido que eu mesmo já fiz, então foi um fiasco.'),
 'q0110': (PISTAS['q0110'][1], [_inv('q0110')], 'Num número, o que vale não é a quantidade! É a qualidade!'),
 'q0120': (PISTAS['q0120'][1], [_inv('q0120')], 'A Kotori leva jeito com jardinagem. Vamos pensar assim.'),
 'q0130': (PISTAS['q0130'][1], [_inv('q0130')], 'Consegui fazer a Akane cuspir o leite de banana.'),
 'q0140': (PISTAS['q0140'][1], [_inv('q0140')], 'Resumindo tudo de novo... parece um conto policial. Que caso maneiro!'),
 'q0150': (PISTAS['q0150'][1], [_inv('q0150')], 'Pensando agora, se não fosse o encontro com as senhoras, a Kotori...\nNão, mesmo assim, dou esta investigação por encerrada.'),
 'q0160': (PISTAS['q0160'][1], [_inv('q0160')], 'Todo mundo adora uma bobagem.\nQuero ser o tipo de homem que leva essas coisas na risada.'),
 'q0170': (PISTAS['q0170'][1], [_inv('q0170')], 'A Kotori tem mediunidade e às vezes é possuída por várias coisas...\n...mas a pista não é essa.'),
 'q0180': (PISTAS['q0180'][1], [_inv('q0180')], 'Disparado, a pista mais besta dos Sete Mistérios.\nGuardem essa madeira direito!!!'),
 'q0190': (PISTAS['q0190'][1], [_inv('q0190')], 'Pensando bem, isso não é sobrenatural de verdade...?\nSó a presidente sabe a verdade. Os peitos estavam perto.'),
 'q0200': (PISTAS['q0200'][1], [_inv('q0200')], 'Mais que isso, o maior mistério é onde a Shizuru achou aquilo.'),
 'q0210': (PISTAS['q0210'][1], [_inv('q0210')], 'Parece que a presidente e a Inoue não se dão bem.\nAs duas têm um ar parecido; podiam ser amigas.\nMas, se essas duas se juntarem, a escola vai mergulhar nas trevas, então é mais pacífico que continuem se estranhando.'),
 'q0220': (None, ['Evento do prato da Lucia concluído'], 'Uma lembrança de amor (?) em torno de um beijo indireto com a Lucia.'),
 'q0230': (None, ['Orientação do Divino Erohim concluída'], 'A bênção do deus-sol gravada a fundo em nossas almas.\nAgora só resta o Ragnarok contra a Deusa das Trevas, a Mamãe.'),
 'q0240': (None, ['Envio do relatório à Inoue concluído'], 'Desperta a alma de jornalista, com o descontrole chamado juventude.'),
 'q0250': (None, ['Evento ~~zoando o~~ curtindo com o Yoshino concluído'], 'Sinto que entendi o Yoshino um pouco melhor,\nmas não há dúvida de que ele continua sendo meu rival.'),
 'q0260': (None, ['Pedido de semeadura da Kotori concluído'], 'Lembrança de amor: topei o pedido absurdo da Kotori (pela posição dos pontos).'),
 'q0270': (None, ['Evento de investigação de fim de semana concluído'], 'Kazamatsuri ainda deve ter muitos mistérios inexplicáveis.\nTalvez seja só uma etapa, mas fiz tudo o que estava ao meu alcance.'),
 'q0280': (None, ['Evento de apalpar os peitos da Akane (?) concluído'], 'Lembrança do fervor das almas dos cavalheiros que gritam "PEITOS!" no fundo do coração.'),
 'q0290': (None, ['Finais ruins concluídos'], 'No fundo, todo mundo é peixe pequeno.\nTítulo concedido a quem não conseguiu ser o protagonista.'),
 'q0300': (None, ['Desejo sincero "Fazer 100 amigos!" concluído', 'Alguns ali não dá bem para chamar de amigos, mas não ligo.'], 'Laços, sejam poucos e profundos ou muitos e rasos, são melhores do que nenhum.'),
 'q0310': (None, ['"Reescrever o destino" concluído'], 'Dá para reescrever qualquer coisa. Mesmo que seja o destino deste planeta.'),
}

# Fichas de personagem em imagem (mn_mmb_info_text_*): (título ou None = mantém, [], corpo)
_TOUKA = ('Professora recém-chegada à Academia Kazamatsuri, de jeito tranquilo e meio esquisita. Vive andando a esmo por aí, e poucos alunos sabem que matéria ela dá.\n'
          'Parece que conhece a Shizuru desde antes de vir para a escola, e a paparica tanto que, para a Shizuru, chega a ser um incômodo.')
_TOUKA2 = ('\nGuerreira de nível comandante da Guardian. Participa de vários incidentes no país e às vezes comanda pessoalmente as tropas de combate.\n'
           'Seu poder é um raio de luz, uma interpretação ampliada do arremesso do tipo caçador. Dizem que ela é a única que o aperfeiçoou a ponto de perseguir o inimigo.')
_TOUKA3 = ('\nNa verdade, quando jovem, ela se incomodava com o próprio olhar assustador e, apesar de gostar de crianças, não conseguia se aproximar delas. Tem um lado surpreendentemente fofo.\n'
           'Agora que superou isso, sonha em ser uma nova mãe para as crianças.')
FICHAS = {
 'f0100': (None, [], _TOUKA),
 'f0101': (None, [], _TOUKA + _TOUKA2),
 'f0102': (None, [], _TOUKA + _TOUKA2 + _TOUKA3),
 'f0280': (None, [], 'Editor talentoso da revista mensal Terra, a revista de estilo de vida da estação, que conecta você à sua região.'),
 'f0980': ('Ex-gerente da Liga Sombria do Ardor Extremo', [],
           'Chefão da lendária confraria dos amantes de pimenta. Conquistou todos os pratos superapimentados e era venerado como "Mano", mas foi derrotado pelo exército de cozinheiros do refeitório. Desde então, só lhe restou um capanga.\n'
           'Uma dupla problemática: fingem aguentar, juram que a comida "não está ardida!" e os donos, achando que falta pimenta, acabam estragando o próprio sabor.\n'
           'Mas a doceria deles tem boa fama... Será que doce não combina mais com eles?'),
}

# Monstros/familiares (mn_mmc_item_mNNNN), nomes como no roteiro traduzido
MONSTROS = {
 'm0010': ('Black Hound', 'Cachorro preto'), 'm0020': ('Red Hound', 'Cão vermelho'),
 'm0030': ('Eant (Quadruped)', 'Ent (quadrúpede)'), 'm0040': ('Eant (Humanoid)', 'Ent (humanoide)'), 'm0050': ('Eant (Giant)', 'Ent (gigante)'),
 'm0060': ('Worm', 'Verme'), 'm0070': ('Leaf Dragon', 'Dragão de folhas'), 'm0080': ('Earth Dragon', 'Dragão da Terra'),
 'm0090': ('Krivoy Rog', 'Krivoy Rog'), 'm0100': ('Kilimanjaro', 'Kilimanjaro'), 'm0110': ('Fuego', 'Fogo'),
 'm0120': ('Deinonychus', 'Deinonychus'), 'm0130': ('Sakuya', 'Sakuya'), 'm0140': ('Gil', 'Gil'), 'm0150': ('Pani', 'Pani'),
 'm0160': ('Chibimoth', 'Chibimoth'), 'm0170': ('Sakuya (Boosted)', 'Sakuya (superfortalecido)'), 'm0180': ('Golden Bird', 'Pássaro dourado'),
 'm0190': ('Pygmy Mammoth Army', 'Tropa de mamutes-pigmeus'), 'm0200': ('Leaf Bird', 'Pássaro-folha'), 'm0210': ('Epiphyte', 'Visco'),
 'm0220': ('Bread-like Food', 'Comida que parece pão'), 'm0230': ('Modified Crow Familiar (Failed)', 'Corvo modificado (fracassado)'),
 'm0240': ('Gazelle-based Familiar', 'Familiar baseado em gazela'), 'm0250': ('Alligator-type', 'Tipo crocodilo'),
 'm0260': ('Shimako Army', 'Tropa de Shimakos'), 'm0270': ('Gift Bear', 'Urso de lembrancinha'), 'm0280': ('Tsuchinoko', 'Tsuchinoko')}
