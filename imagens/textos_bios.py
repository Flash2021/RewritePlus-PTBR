# Fichas do álbum de personagens (mn_mmb_info_text_fNNNN): corpo traduzido do JP. Título (nome) fica como no original.
# Fichas com estágios (f0010, f0011, f0012...) acumulam parágrafos.
B = {}
# títulos: usar textos_img.NOMES (mesmo texto do álbum de nomes), pela chave da ficha base (f00X0)
def fichas(base, *partes):
    acc = ''
    for i, p in enumerate(partes):
        if p is None: continue
        acc = (acc + '\n' + p) if acc else p
        B['f%04d' % (base + i)] = acc
CLUBE = 'Uma companheira preciosa do Clube do Oculto.'
CLUBEM = 'Um companheiro precioso do Clube do Oculto.'
fichas(10,
 'Amiga de infância e colega de classe. Uma típica "mori girl", de jeito tranquilo.\n'
 'É do tipo que se contenta com pequenas alegrias e não resiste a moedinhas e promoções.\n'
 'Tem um jeito tão acolhedor que acalma até quem ela acabou de socar.\n'
 'É ótima em cultivar plantas e criar animais.',
 'Invocadora com poderes de druida, de um ramo derivado do gaianismo.\n'
 'Originalmente, "druida" eram os líderes da sociedade celta, mas o nome pegou por causa de pontos em comum, como o culto às plantas.\n'
 'A Kotori virou druida para proteger as pessoas próximas, mas parece sofrer muito estresse com esse modo de vida antinatural.',
 CLUBE)
fichas(20,
 'Aluna transferida e colega de classe. Força descomunal, desastrada, comilona e sem noção de como o mundo funciona. Parece que já conhecia a presidente do Clube do Oculto e faz parte do clube.\n'
 'Tem até uma espécie de mordomo, como uma moça rica, mas não deixa isso transparecer. Do doce ao salgado, se tiver nome de guloseima, ela encara.',
 'Uma das invocadoras mais talentosas da Gaia. Domina de nascença a técnica avançada de extrair o potencial latente dos familiares e incorporá-lo a si mesma.\n'
 'Tem contrato com vários familiares, mas na prática quase só usa um.\n'
 'Por ser avoada por natureza e não querer pensar em coisas complicadas, foi deixada de fora do núcleo da Gaia.',
 CLUBE)
fichas(30,
 'Presidente do Clube do Oculto da Academia Kazamatsuri. Mesmo assim, não acredita em fenômenos sobrenaturais.\n'
 'Dizem que está no terceiro ano, mas nunca a vi assistindo a uma aula. Uma NEET carismática.\n'
 'Tem vários contatos suspeitos e até fez da sala do clube um espaço para morar.\n'
 'Mimada, arrogante e do contra!',
 'Candidata a Santa da Associação Martel do Japão; serva da Santa.\n'
 'Suas habilidades de invocadora não são grande coisa.',
 CLUBE)
fichas(40,
 'Aluna mais nova de aparência marcante. Às vezes leva ao pé da letra o que os outros dizem, mas no fundo é uma pessoa direita e boa.\n'
 'Faz parte do Comitê de Disciplina, mas nunca vi os outros membros do comitê trabalhando de verdade.\n'
 'Adora sardinha, e só de vê-la comendo a gente já fica em paz.',
 'Como guerreira da Guardian, tem um poder de combate fora do comum até entre os super-humanos: produz no próprio corpo substâncias com a habilidade chamada "fábrica interna".\n'
 'Ninguém se compara a ela nessa habilidade de usos tão amplos, como cura e contaminação, nem no poder de combate reforçado por substâncias parecidas com esteroides.\n'
 'Combate na linha de frente, reforço de aliados, cura, enfraquecimento e bloqueio: uma heroína que faz tudo sozinha.\n'
 'Também pode manipular memórias, mas, para a Sizuru, isso só traz coisas ruins.',
 CLUBE)
fichas(50,
 'Representante de classe do tipo violento, que não hesita em usar o punho de ferro em nome da justiça. Parece ter uma mania extrema de limpeza e sempre usa luvas.\n'
 'Dizem que é fã de comida apimentada muito além do normal. Só de ouvir isso, dá vontade de testar os limites dela.\n'
 'E ainda tem peitos gigantes. Se peitos são justiça, ela é a justiça do mundo.',
 'Agente de combate e sabotagem da Guardian, especialista em destruição com uma espada de supervibração. Por causa do corpo supervibratório, corre o risco de quebrar armas de fogo, o que é fatal para um combatente.\n'
 'Também tem a habilidade adquirida de gerar veneno, com a qual contamina e até assassina por contato físico. Por isso, seu papel é mais de ninja do que de guerreira.\n'
 'Esse veneno acabou gerando um miasma que envolve a cidade inteira.\n'
 'Seu nome verdadeiro é Asahi Haruka.',
 CLUBE)
fichas(60,
 'Um fantasma misterioso. Tenho a impressão de que ele está me perseguindo. Para com isso!\n'
 'A Kagari é a encarnação do planeta. Ainda bem, não é fantasma.\n'
 'A existência da Lua deu possibilidades à humanidade.\n'
 'A Aurora tem um papel enorme no surgimento e na evolução da vida. Além disso, quando a área da superfície de um planeta é pequena, a concentração de Aurora fica alta demais e o mundo se multiplica em vários.\n'
 '※Comentário da Kagari-chan: Que explicação mais tosca (>_<)\n'
 'Pelo jeito, esse modelo conceitual se parece com uma árvore de galhos estendidos.\n'
 'Basta um dos galhos chegar até o futuro para a vida continuar existindo. A maioria dos galhos vai afinando até sumir, mas, como dizem, quem atira muito uma hora acerta.\n'
 'Isso não foi planejado pela Kagari; é uma característica que a Aurora já tem por natureza.\n'
 'Talvez não haja amor nisso, mas é uma estrutura gentil.\n'
 'Foi graças à Lua estar ali que nós conseguimos ter esperança.')
B['f0070'] = ('※Este item é um superspoiler, e de muito mau gosto. Talvez seja melhor não ler.\n'
 '    Talvez valha mais ligar os pontos na sua própria cabeça.\n'
 'Toda vida, qualquer que seja, carrega um pouquinho de Aurora. A Aurora tem a propriedade de se unir à matéria e adora recursos virgens, onde nunca houve Aurora.\n'
 'Quando a vida chega a outra estrela (seja de foguete, de meteorito, tanto faz), encontra muitos recursos intocados, e a Aurora se espalha de forma explosiva, como bactérias ou mofo. Quanto mais ela se espalha, mais fácil é surgir vida. Pense na vida como pólen que fica fácil de entender. Ou seja, isso é a reprodução das estrelas.\n'
 'Na Terra também a vida brotou assim, um dia. Com o tempo, a humanidade surgiu normalmente. Mas ela se extinguiu sem conseguir explorar o espaço, e houve uma nova evolução. Só que, nessa época, a Terra já estava quase esgotada, então a Aurora dissolvida correu para a Lua, que ainda tinha recursos intocados. Foi assim que nasceu a Civilização do Jardim.\n'
 'Por um tempo, isso funcionou, mas aí foi a Lua que se esgotou. Nessa época, o ambiente da Terra tinha se recuperado um pouco, a ponto de dar para evoluir mais uma vez. Então a Aurora correu de novo para a Terra. É o ciclo da vida.\n'
 'Na agricultura também se deixa a terra descansar. É parecido.\n'
 'Aliás, a Kagari da Terra ainda não foi capturada pela Gaia, então anda viajando pelos países e adquirindo conhecimento.')
fichas(80,
 'Meu parça. O parça dos parças. Só que ele rejeita a minha amizade.\n'
 'O único fora da lei da escola (e o único mesmo). Vive no mundo da velocidade Mach.\n'
 'Tem vários socos, como o Mach Knuckle, o Slug Shot e o Anjo Caído da Expiação.',
 'Gosta de pera. E é muito apegado à mãe.',
 'Talvez o que esse cara me ensinou sem palavras seja justamente a verdade que eu devo buscar.\n'
 'Meu rival do destino, o mais Mach que existe.')
fichas(90,
 'O homem que acompanha a Chihaya; não dá para saber se é da família ou mordomo. Não se esforça nem um pouco para lembrar o nome dos outros.\n'
 'Além das próprias habilidades, tem contatos suspeitos. O número um da lista de homens que você não quer ter como inimigo.',
 'Ex-usuário do poder de Rewrite. Uma das muralhas da humanidade.',
 'Finalmente te superei por completo. Fiz o que você não conseguiu fazer.')
fichas(110,
 'Assassino criado pela ala linha-dura da Gaia. Incorporou o potencial latente do familiar que controla, o Fogo, e tem uma resistência ao calor muito maior que a normal: manipula lava com uma única luva de kevlar.\n'
 'E aí, quando foi que a gente virou amigo...?',
 'Quando pequeno, foi pego por um conflito e perdeu a família inteira; sobreviveu desesperadamente como órfão. Seu talento de invocador foi descoberto e ele entrou para a Gaia, mas ali também perdeu tudo numa batalha contra a Guardian. Gravemente ferido, mudou-se para Kazamatsuri, fez o contrato com o Fogo no laboratório e escapou da morte por um fio.\n'
 'Cheio de ódio por tudo, invadiu à força uma instalação da Guardian, massacrou os super-humanos que estavam lá e destruiu a instalação.\n'
 'Para ele, que vivia como assassino, talvez nada além da própria morte pudesse parar seu descontrole.',
 'Recebi, Midow.')
fichas(120,
 'Dono da loja de antiguidades "Forest".\n'
 'Um senhor de meia-idade bem bacana. Mas é meio excêntrico.',
 'Super-humano da Guardian.\n'
 'Líder dos Cavaleiros da Espada Verde da Baviera, uma unidade de instrução tática de linhagem tradicional.\n'
 'Na prática, comanda as forças da Guardian na cidade de Kazamatsuri.\n'
 'Super-humano do tipo cortador: com técnica e habilidade sólidas e uma espada corta-ferro, não deixa o adversário fazer nenhuma "defesa".\n'
 'Parece confiante no próprio senso de humor afiado, mas quem está em volta vê aquilo como humor surreal.\n'
 '\n'
 'O mestre da minha vida.')
fichas(130,
 'Um amigo divertido da floresta (também conhecido como cachorro de rua). Tem um ar de mamute. Dá-se bem com a Kotori.\n'
 'Segundo a Kotori, tem a força de 3 Yoshinos, mas, com força total, não seria estranho chegar a 100 Yoshinos.',
 'Um familiar que a Kotori criou com a técnica secreta dos druidas. Pequeno e de alto desempenho.\n'
 'Mesmo sendo claramente chamativo, é tratado como cachorro porque tem uma leve habilidade de confundir a percepção.\n'
 'Nada a ver, mas imaginar 100 Yoshinos sendo lançados longe por essa coisa me fez rir.')
fichas(140,
 'Secretária particular da Akane. Cheia de mistérios.',
 'Ex-super-humana da Guardian, Nagai. Mas tinha pouca habilidade e era instável emocionalmente, então desistiu no meio do caminho.\n'
 'Foi liberada depois de passar pela manipulação de memória da organização, mas mais tarde se deixou levar pelo gaianismo e virou invocadora.\n'
 'Mudou o nome para Tsukuno e vive como outra pessoa.\n'
 'Com a mudança de natureza, já perdeu as habilidades de super-humana.')
fichas(150,
 'Uma garota repórter do Clube de Jornalismo da Academia Kazamatsuri. O apelido é Inoway.\n'
 'A comida favorita é miojo de copinho. Dizem que foi influenciada pelos registros jornalísticos do Caso do Chalé Asama (1972), em que os policiais da tropa de choque comiam miojo de copinho ao ar livre. Uma esquisita de respeito.')
fichas(160,
 'Um boa-vida da cidade. Lê-se "Imamiya Arata".\n'
 'Tenta parecer mais novo, mas a pele já está ficando áspera: sinais de que está virando tiozão.\n'
 'Há pouco tempo, entrou em pânico e começou a usar tônico facial.\n'
 'Tem paladar de criança: adora junk food e lámen. Curry e hambúrguer de prato também são paixões dele.',
 'Super-humano da Guardian. Um dos "Relva" (agentes de inteligência) posicionados na cidade de Kazamatsuri.\n'
 'É da mesma turma que eu, o Nishikujou e a Tsukuno (antiga Nagai), entre outros.\n'
 'Super-humano do tipo caçador. Tem pouca capacidade de combate, mas é ótimo em armar armadilhas e tem faro para perceber até a menor mudança ao redor.')
fichas(170,
 'O pai da Kotori. Sempre um cavalheiro frio, mas um paizão muito amoroso.\n'
 'Até hoje às vezes se apaixona de novo à primeira vista pela esposa.\n'
 'Faz parte da associação de caça e ajuda a eliminar animais nocivos.',
 'Morreu quando a Kotori era pequena e foi transformado em familiar.\n'
 'Que descanse em paz.')
fichas(180,
 'A mãe da Kotori. Tem um ar nobre que a envolve, não se sabe bem de onde.\n'
 'Ex-tsundere. Superapaixonada pelo marido.',
 'Morreu quando a Kotori era pequena e foi transformada em familiar.\n'
 'Que descanse em paz.')
fichas(190,
 'Ex-vice-chefe do antigo Projeto da Humanidade da Próxima Geração. Uma cientista louca que atua nas profundezas da Guardian. Sob o pretexto de salvar a humanidade, parece pesquisar meios de destruir o mundo e tecnologias para que só eles sobrevivam ao mundo destruído.\n'
 'A principal responsável pela modificação do corpo da Lucia quando pequena. Não vou perdoar.\n'
 'E foi por isso que a Lucia ficou com peitos gigantes? Então eu perdoo.')
fichas(200,
 'Ex-coronel da Força Terrestre de Autodefesa. Um dos pesos-pesados da Associação Martel do Japão.\n'
 'Começou uma reforma da organização com pensamento moderno e trouxe grandes resultados.\n'
 'Foi guarda-costas e namorado da Kashima Sakura, de quem era bem mais velho, mas depois os dois se separaram.\n'
 'Quase não tem habilidade de invocador e nunca chegou a sentir a essência do gaianismo.')
fichas(210,
 'Dono de uma barraca de lámen que monta em vários lugares de Kazamatsuri. Parece se dar bem com a Sizuru e às vezes paga um lámen para ela.\n'
 'É musculoso, e os braços também parecem fortes. Se você perguntar sobre isso, ele fala sem parar. Também sabe muita coisa sobre a cidade.',
 'Ex-vice-líder dos Cavaleiros da Espada Verde da Baviera. Desenvolveu técnicas de corpo a corpo usando a habilidade do tipo contaminação, antes considerada inútil em combate.\n'
 'Um profissional da luta que, no passado, percorreu várias zonas de conflito com o Esaka. Tem um estilo de luta próprio com machado. Na verdade, é de origem russa, e o nome verdadeiro é Gennady Eduardovich Kawachieva.')
fichas(220,
 'Cliente fiel da barraca do seu Gen. Um homem elegante, que fica bem com um cigarro.',
 'Ex-membro dos Cavaleiros da Espada Verde da Baviera. Ex-mercenário; não chega ao nível do Esaka e do seu Gen, mas é um guerreiro veterano, com muita experiência de combate.\n'
 'Tem habilidade do tipo contaminação e manipula substâncias nocivas que emitem calor intenso como energia.\n'
 'Por causa disso, tem um passado em que acabou matando as pessoas ao seu redor.')
fichas(230,
 'Cliente fiel da barraca do seu Gen. Um homem comum, quase de meia-idade, sem nada de especial. É o mais novo do grupo.',
 'Ex-membro dos Cavaleiros da Espada Verde da Baviera. Entrou na mesma época que o Sekime e os dois se dão bem. No passado, havia outros membros, e ele tinha um relacionamento com uma integrante, mas ela morreu em combate.\n'
 'Normalmente não deixa nada disso transparecer; tem um jeito leve. É do tipo caçador, com a habilidade de reforçar e disparar armas que já existem. Com um lança-chamas, consegue até voar.')
fichas(240,
 'Um sujeito braçal, com uma bandana amarrada na cabeça. É artesão e tem mão boa, mas o defeito é viver mergulhado na bebida. Quando fica bêbado, começa a cantar.',
 'Ex-membro dos Cavaleiros da Espada Verde da Baviera. Antigamente era magro e bonitão. Usuário de habilidade do tipo cortador, maneja uma espada enorme.\n'
 'Despertou o poder cedo e andava com uma gangue quando foi recrutado pelo Esaka. Parece que era o único capaz de enfrentar o Esaka no auge na espada.')
fichas(250,
 'Um velho misterioso. A Sizuru me contou que já o viu na varanda, sem mexer um músculo, tomando chá desde a hora em que ela saiu para a escola até a hora em que voltou.',
 'Ex-membro dos Cavaleiros da Espada Verde da Baviera. Do tipo caçador, tem técnicas para armar todo tipo de armadilha.\n'
 'Até o Imamiya foi aprendiz dele, e dizem que é uma lenda viva dentro da Guardian.')
fichas(260,
 'Um homem que tem uma loja de jardinagem na cidade. Trabalha com capricho e é simpático com todo mundo, mas a fama geral é que ele é "meio suspeito".',
 'Ex-membro dos Cavaleiros da Espada Verde da Baviera. Trabalhava como agente contratado pelo governo, mas falhou numa missão e, quando estava prestes a ser apagado, foi salvo pelo Gennady.\n'
 'Talvez o diziam suspeito porque ainda resta nele o ar daquela época.')
fichas(270,
 'Morador da favela. É novo, mas tem cara de velho.\n'
 'Fica todo feliz quando alguém o chama de "Winter Fang".')
fichas(290,
 'A professora responsável pela nossa turma. Uma pessoa cheia de carinho.\n'
 'Nas confraternizações, tende a explodir em reclamações.')
fichas(300,
 'Invocadora da Gaia. Faz parte da Ordem da Santa.\n'
 'Para uma invocadora de alto nível, é relativamente sociável.\n'
 'Por natureza, é ruim em controlar as emoções. Viveu reprimindo a si mesma e despertou o talento de invocadora.')
fichas(310,
 'Invocadora da Gaia. Faz parte da Ordem da Santa. Serva da Santa.\n'
 'Uma garota fria que não fala uma palavra.\n'
 'Como é típico da Gaia, detesta gente que se acha.')
B['f0311'] = B['f0310'] + ('\nSer serva da Santa significa ser uma criança sem coração, encarregada de suceder a Santa.\n'
 'Quem não tem vontade própria é mais fácil de sobrescrever.\n'
 'Como invocadora, tem um talento tão alto quanto o da Kashima Sakura.')
fichas(320,
 'Representante do orfanato "Casa Enishi".\n'
 'Tem olhos fininhos e parece estar sempre sorrindo, mas muitas vezes não está sorrindo de verdade.')
fichas(330,
 'Instrutor de treinamento da Guardian.\n'
 'Tem a aparência de quem condensou a imagem de um professor de educação física. Moreno e machão.\n'
 'Oficialmente, é instrutor de esportes.\n'
 'É mais novo que o Esaka na organização e tem grande habilidade. Muitas vezes vai a campo a pedido dele.\n'
 'Super-humano do tipo cortador. Dizem que consegue derrubar uma árvore com um soco.')
fichas(340,
 'Um super-humano genial da mesma turma que eu, o Imamiya, o Nishikujou e outros. Do tipo caçador.\n'
 'Tem todas as qualidades de alguém da Guardian, então é arrogante, hipócrita, preconceituoso e orgulhoso.\n'
 'É do tipo caçador e manuseia muito bem equipamentos de caça, mas, além disso, tem um senso apurado para captar o vento e a resistência do ar sobre os objetos, e consegue dar movimentos complexos às armas que arremessa.\n'
 'Morreu como um peixe miúdo, sem realizar suas ambições. Por mais forte que alguém seja, a morte sempre chega sem cerimônia.')
fichas(350,
 'Meu melhor amigo. Posso dizer isso de cabeça erguida.\n'
 'Super-humano do tipo caçador, vindo do Brasil. Sua arma preferida é a lança de arremesso.\n'
 'Sua precisão e alcance eram tantos que derrubava até bombas lançadas de grande altitude.\n'
 'Se ele estivesse vivo, acho que o meu trabalho seria bem mais fácil.')
fichas(360,
 'Uma garota pobre, sem pais nem irmãos.\n'
 'É invocadora, mas não tem ligação com as organizações gaianistas.\n'
 'Mais tarde, passa a liderar uma organização criada com um certo objetivo.')
fichas(370,
 'O símbolo da Associação Martel do Japão.\n'
 'Hoje está afastada da linha de frente e quase não aparece em público.',
 'Uma figura carismática da Gaia.\n'
 'Além do poder como invocadora, tem um olhar fora do comum, capaz de enxergar as más intenções das pessoas; na ativa, era quase venerada como uma divindade.\n'
 'Como a Santa herda memórias de geração em geração, conhece a verdade de todas as coisas.\n'
 'Já teve um romance com o Suzaki, mas ninguém sabe se era sincero ou se era fingimento.')
B['f0372'] = B['f0371'] + ('\nSó a Kashima Sakura chegou sozinha aos segredos do mundo.\n'
 'Isso já não se explica só por genialidade: é um resultado em que se sente uma espécie de obsessão negativa.\n'
 'Diziam que a Kashima lia as más intenções das pessoas; se for verdade, não seria estranho ela ter perdido a esperança não só na humanidade, mas em toda a vida.\n'
 'Por ter tocado o segredo, em troca teve o espírito destruído, e até a capacidade de herdar a Santa (contágio) ficou falha. Mesmo assim, deixou uma última armadilha para arrancar as possibilidades da vida.')
fichas(380,
 'Uma cópia do Sakuya extraída na colina das margaridas, num outro mundo.\n'
 'Dizem que humanos e bonobos são geneticamente próximos, mas até 98% das informações que compõem o Sakuya e o Sakuya PP são idênticas.\n'
 'E, mesmo assim, ele é desse jeito.\n'
 'Que estranho.\n'
 'Aliás, a extração projeta o papel que cada pessoa cumpriu em cada mundo de possibilidade.\n'
 'O papel na colina das margaridas também é definido pelos papéis cumpridos nos mundos de possibilidade (o atual).\n'
 'Se houver alguém que esmagou a esperança em todos os mundos de possibilidade, sem exceção, neste mundo também cumprirá o papel de obstáculo absoluto.\n'
 'Dá para deduzir disso o significado da existência que sou eu (Tennouji Kotarou).')
fichas(390,
 'Dois homens que arriscam a vida pela dança do bambu.\n'
 'Como eles se sustentam é um mistério, mas, de qualquer forma, são incríveis.\n'
 'Mais misterioso ainda é por que o Sakuya tem ligação com gente assim.')
fichas(400,
 'Assassino da Gaia. Atua junto com o Midow. Controla um familiar poderoso chamado Kilimanjaro.\n'
 'Dos três, é o mais apagado, porque não fala nada.',
 'Na verdade, esse cara é careca!')
fichas(410,
 'Assassino da Gaia. Atua junto com o Midow. Controla um familiar poderoso chamado Krivoy Rog.\n'
 'O jeito pomposo de falar, cheio de "...assim é!", dá vontade de imitar sem querer.\n'
 'Na verdade, é prestativo, e parece que sofre tentando segurar o Midow, que faz tudo o que quer.')
fichas(420,
 'Secretário do Suzaki. Ex-membro das Forças de Autodefesa.\n'
 'É invocador, mas a habilidade fica um pouco abaixo da média.\n'
 'Por ter praticado judô, tem as orelhas deformadas, e fica furioso fácil quando alguém aponta isso.\n'
 'Comida que detesta: guioza.\n'
 'Tanto faz, mas... é meu amigo... ou não...?')
fichas(430,
 'O meu pai.\n'
 'Era uma pessoa fraca, mas não é que a gente se odiasse.\n'
 'Eu não fui rejeitado. Só saí do ninho mais cedo que os outros.\n'
 'Hoje, resolvi pensar assim.')
fichas(440,
 'Minha mãe.\n'
 'Acho que ela não sabia lidar com a distância certa entre mãe e filho.\n'
 'Muita coisa aconteceu quando eu era criança, mas, a esta altura, não guardo nenhum rancor em especial.\n'
 'Devíamos ter conversado mais. É o que eu acho.')
# Gil e Pani: a versão inglesa trocou o texto; aqui segue o japonês
fichas(450,
 'Uma criatura misteriosa. Não dá para entender direito, mas tem a personalidade de um pirralho folgado.\n'
 'Um NEET livre, que passa os dias inventando coisas inúteis para fazer. Mas parece que quer ser útil para os outros.')
fichas(460,
 'Uma criatura misteriosa. Tem uma personalidade sensata; acho que, se estivesse sozinha, seria bem mais valorizada.\n'
 'Uma NEET em estado grave, que passa os dias fazendo coisas de nerd.')
fichas(470,
 'Shikigami. Gente boa, que se importava comigo.',
 'Na verdade, os shikigami são familiares.\n'
 'Em todos os sentidos, são feitos com técnicas diferentes das da linhagem Martel.\n'
 'Nesse ponto, a Akane não enxerga nada.')
fichas(480, 'Shikigami. Gente boa, que se importava comigo II.')
fichas(490, 'Shikigami. Gente boa, que se importava comigo III ~E vira lenda~.')
fichas(500, 'Shikigami. Gente boa, que se importava comigo, mas deu chabu.')
fichas(510, 'Shikigami. O sonho é ter sete filhos quando se casar. Um time de beisebol só com a família!')
fichas(520, 'Shikigami. Esconde um poder alto até entre os shikigami.')
fichas(530, 'Suzuki, meu colega de classe. Conhece todo mundo.')
fichas(540, 'Aluno mais novo do Suzuki. Parece ser um rapaz sincero e bom.')
fichas(550, 'Aluno mais novo do Suzuki. Quando os Suzukis conversam entre si, todos se chamam pelo sobrenome, mas, não se sabe como, eles conseguem se entender.')
fichas(560, 'Aluna mais nova do Suzuki. A única garota entre os Suzukis da Academia Kazamatsuri.')
fichas(570,
 'Presidente do Clube do Oculto na época em que a Academia Kazamatsuri ainda era um colégio feminino. Parece que antigamente o clube era bem mais ativo do que hoje.\n'
 'Ultimamente anda preocupada com uns quilinhos a mais. A aparência não é ruim, mas, por falta de oportunidade, continua solteira.')
fichas(580,
 'Uma das tias que comandam o refeitório. Dá-se bem com os alunos. Para quem come muito, ela capricha; para quem come pouco, serve um pouco menos, sem ninguém perceber.')
fichas(590,
 'Uma das bicicletarias mais tradicionais da cidade de Kazamatsuri. Teve uma vida comum, mas viu com os próprios olhos a cidade mudar.')
fichas(600, 'Com isso, dá para ficar tranquilo mesmo numa emergência.')
fichas(610, 'Grupo da máfia oficialmente reconhecido. Acabou registrado nos meus contatos porque eu liguei para eles...')
fichas(620,
 'Aluno do primeiro ano da Academia Kazamatsuri. Um típico viciado em internet que quer ser chamado de Net-Hércules. Vê se sai na rua de vez em quando.')
fichas(630,
 'Parece que é quem faz essa tal de "salvamento automático", mas é um ser que ninguém entende direito.\n'
 'Mesmo sem essa pessoa, o salvamento automático funciona direitinho, então fique tranquilo.\n'
 'Mas... é um amigo... ou não?')
fichas(640,
 'Aparece do nada. Uma presença que você nunca esquece.\n'
 'Um tiozão que não presta, que ganha uns trocados com mágica, mas tem gente que, por incrível que pareça, se convence e paga.')
fichas(650,
 'Um cara niilista.\n'
 'Mas, sabe-se lá por quê, escreve e-mails de patricinha.')
fichas(660,
 'Um ídolo no mundo dos colecionadores de revistas eróticas. Mas, sendo o mundo o que é, não tem nenhuma fã.')
fichas(670, 'Um rapaz sem sal. Parece que ganhou um apelido e agora vive feliz todos os dias.')
fichas(680,
 'Não conheço direito...\n'
 'Bom, é um cara da mesma escola.')
fichas(690,
 'O rei solitário que governa o prédio da escola à noite. Na verdade, é um aluno comum, como qualquer outro.\n'
 'Como castigo por sujar o banheiro, foi nomeado membro permanente do Comitê de Limpeza dos Banheiros, e parece que queria empurrar o serviço para os outros.\n'
 'Ou seja, no minijogo de pesca, havia a chance de fisgar aquela coisa que as crianças do primário adoram.\n'
 'Vamos lá dar uns socos nele?')
fichas(700,
 'Superpoder... ou melhor, usuário de habilidade da turma 1-B.\n'
 'Nome da habilidade: metamorfose.\n'
 'Consegue caber inteirinho numa mala de viagem.')
fichas(710,
 'Usuária de habilidade da turma 1-A.\n'
 'Nome da habilidade: corpo superflexível.\n'
 'Garantia que conseguia passar pelo aro de uma raquete de tênis, mas falhou.')
fichas(720,
 'Usuário de habilidade da turma 1-C.\n'
 'Nome da habilidade: destruição de matéria.\n'
 'Leva mais ou menos um minuto para rasgar uma lista telefônica ou um gibi.')
fichas(730,
 'Aluno do primeiro ano.\n'
 'Nome da habilidade: entortar colher. Mas é truque.')
fichas(740,
 'Aluno do primeiro ano.\n'
 'Nome da habilidade: atravessar uma nota com uma caneta sem deixar furo~. Mas é mágica.')
fichas(750,
 'Aluna do terceiro ano.\n'
 'Consegue perceber o olhar dos espíritos. Mas é neurótica.')
fichas(760,
 'Aluno do segundo ano. Usuário de habilidade.\n'
 'Nome da habilidade: comer gelo-seco em alta velocidade.')
fichas(770,
 'Aluna do primeiro ano.\n'
 'É garota, mas os hobbies são trens, luta livre e mexer com máquinas.')
fichas(780,
 'Aluno do segundo ano.\n'
 'Garante que tem memórias de uma vida passada.')
fichas(790,
 'Usuário de habilidade da turma 1-B.\n'
 'Nome da habilidade: manipular bonecos.\n'
 'Usa algum truque avançado para mover bonecos à vontade.',
 'Opa, esse cara é invocador! (E dos que nem sabem disso.)')
fichas(800,
 'Usuário de habilidade da turma 1-C.\n'
 'Nome da habilidade: manipular bonecos.\n'
 'Consegue mover à vontade um manequim de anatomia.',
 'E-esse aí também é invocador! Tem bastante gente assim!')
fichas(810,
 'Um gato antipático que mora num parque da cidade de Kazamatsuri.\n'
 'Deve ter passado por maus bocados, mas, para sobreviver, precisa se aproximar das pessoas: com certeza vive esse dilema.\n'
 'Sei lá por quê, sinto pena dele.')
fichas(820,
 'O cachorro que a Kotori criou quando era pequena.\n'
 'Um cachorro coitado, que ficou com a personalidade deformada depois de sofrer maus-tratos.\n'
 'A Kotori sofreu muito depois de adotá-lo, mas acho que ela aprendeu algo muito importante com isso.')
fichas(830,
 'Ficou meio daquele jeito, sabe, perturbado. O caminho para ser um verdadeiro lutador se fechou, mas, em troca, parece que o mundo worldwide da internet está à espera dele.\n'
 'Tem braço de lutador e também senso de design; talvez, na verdade, seja um cara de especificações bem altas. Se for para dar o golpe do baú ao contrário, é ele!')
fichas(840,
 'Um garoto misterioso que conheci na escola, à noite.\n'
 'O Sukumon que usa é o Besourão, do tipo besouro.',
 'Na verdade, era uma garota.\n'
 'E ainda por cima a flag dela está ativada.')
fichas(850,
 'Chifrafanhoto. Um gafanhoto com chifres. Bem maior que um gafanhoto comum.\n'
 'É bom na tática de arranhar sem parar em supervelocidade.',
 'O outro é o Gigassauro. Um Sukumon lendário do tipo dinossauro.\n'
 'Pela imagem, pode parecer gigante, mas aquilo é efeito de cena.\n'
 '...Bom, deixa eu falar como alguém que já foi invocador.\n'
 'Inseto continua vivendo bastante tempo mesmo com o corpo partido em mil pedaços. Na mesma pegada, os do tipo inseto continuam se mexendo por muito tempo, mesmo com um fiapo de vida. Talvez seja isso.\n'
 'Como é de treino, deve ter ficado com muito do instinto.\n'
 'Se fosse do tipo animal, gastaria muita energia e pararia logo sem o dono por perto.\n'
 'Como é um familiar simples, qualquer um com um mínimo de talento provavelmente fecharia o contrato no instante em que tocasse nele.')
fichas(860,
 'Um criador de Sukumon do fundamental II, o primeiro adversário que enfrentei.\n'
 'O Sukumon que usa é o Lucanão.')
fichas(870,
 'Um dos criadores de Sukumon que vieram atrás do Sukumon lendário.\n'
 'Usa o Borbolecéu, Sukumon do tipo borboleta.\n'
 'O golpe especial, "Pó Perigoso", tem efeito alucinógeno e é perigoso até para humanos.\n'
 'Pensando bem, o pessoal da floresta estava estranhamente animado...?')
fichas(880,
 'Uma criadora mirim. Anda acompanhada da mãe.\n'
 'Ainda fala tudo enrolado.')
fichas(890,
 'Correnteza, é?\n'
 'De qualquer forma, um criador de Sukumon com uma personalidade bem marcante.\n'
 'Dizem que, na escola, fala normalmente.\n'
 'Coisa de jovem de hoje, né?')
fichas(900,
 'Um criador de Sukumon que, por acaso, é um garoto bonito.\n'
 'O Sukumon que usa é o Besouro Kaiser (dourado), do tipo besouro-rinoceronte. Um dos Sukumon lendários.')
fichas(910,
 'Antes, queria ser campeão japonês de luta olímpica amadora, mas se aposentou por causa de uma lesão. Sem conseguir desistir da luta, entrou para o submundo e lá conheceu o amor da sua vida e se regenerou.\n'
 'Mas a maldição da luta clandestina continuou atrás dele, e a pessoa amada foi sequestrada em Nova York. Ele invadiu a organização sozinho e salvou a amada.\n'
 'Logo depois, veio a tragédia: a amada deu à luz uma filha e, ao mesmo tempo, partiu deste mundo. Enquanto ele chorava a perda, veio a notícia de que a filha tinha sido sequestrada.\n'
 'A organização de luta clandestina tinha renascido como uma organização de luta das sombras e queria obrigá-lo a se submeter. Mais uma vez, ele vestiu o uniforme de luta e, depois de uma batalha mortal contra a organização, acertou as contas com o chefe da luta das sombras, seu inimigo de destino.\n'
 'Hoje é uma pessoa comum, que esgotou suas forças naquela época. Vive feliz com a filha pequena como lutador da região.\n'
 'Essa é a história dele.')
fichas(920,
 'Um rapaz sem sal. Tem tão pouca presença que às vezes quase desaparece num mundo eterno.')
fichas(930,
 'Uma gótica lolita de 29 anos. Pela idade e pela vida, está numa encruzilhada.\n'
 'A existência dela é crua demais.\n'
 'Virar adulto é bem difícil, né?\n'
 'Aliás, cantil é aquela garrafinha para levar bebida. Depois dos vinte, dá vontade de ter uma pelo menos uma vez. Um item desses de principiante.')
fichas(940,
 'Uma garota baixinha, de cabelo chanel, do tamanho da Sizuru. Do lado da Sizuru, parece que você foi parar numa escola primária.\n'
 'A líder das alunas do primeiro ano no Clube de Teatro. A própria imagem da alegria e da animação; tem muito senso de responsabilidade, mas o defeito é não enxergar o que está em volta.\n'
 'Parece que a Umeda vive cobrindo as falhas dela. O brilho do sorriso dela faz mal à vista de alguém meio do lado sombrio como eu.')
fichas(950,
 'Uma garota alta, de cabelo preto comprido e uma fita marcante. Do lado dela, eu me sinto baixo.\n'
 'Parceira da Tsukamoto e vice-líder. Especialista em apoio, que repara em tudo ao redor. Quanto mais se ouve, mais parece que as duas foram feitas uma para a outra.\n'
 'Parece que, na sala, ela cuida bastante da Sizuru também. Um pouco avoada.')
fichas(960,
 'Um compositor de música digital de mão cheia. Tem o talento de transformar, com técnica divina e num instante, o improviso de um dublador num anime em música de nível comercial.\n'
 'Pela rapidez do trabalho e pela identidade desconhecida, o tal Chacky virou uma lenda urbana.\n'
 'Para falar a verdade, nem eu o conheço direito e, como a amizade é pela internet, também não sei como é o rosto dele.\n'
 'O senso dele para vídeos é bem fantástico, e pouca gente entende; os vídeos dele vivem recebendo comentários como "precisava mesmo da ilustração?".')
fichas(970,
 'A vovó que cuida há muitos anos de uma lojinha de doces em Kazamatsuri.\n'
 'Desde que perdeu o marido, deve ter passado por muita coisa difícil. Muito obrigado por tudo, de verdade.')
fichas(990,
 'O capanga do Chefe. Um cara simples de coração, que idolatra o Chefe de verdade.\n'
 'Até que aguenta bem comida apimentada; outro dia, comprou uma caixa inteira de salgadinho de habanero na loja de conveniência.')
fichas(1000,
 'Não estamos recrutando nem nada, então pode ignorar. Mas, Kagari-chan, estou esperando um pouquinho, viu?')
fichas(1010,
 'Aluna do primeiro ano. Anda cansada de tanto estudar. Uma garota de óculos e cabelo curto.\n'
 'Como não ouvi mais falar dela, parece que voltou a ter uma vida de estudante tranquila.')
fichas(1020,
 'Ficou no mesmo quarto que eu no hospital (caminhoneiro de 32 anos).\n'
 'Quando a gente sair daqui, vamos trocar as nossas revistas eróticas...')
fichas(1030,
 'Na pasta de colegas de classe, tem um monte de nomes.\n'
 'Cada um deles é meu amigo.',
 'Mesmo que eu tenha me sacrificado para tecer a história de uma pessoa, não quero que neguem o tempo que passei com esse pessoal.\n'
 'Tem muita gente boa, e isso é importante de verdade, sabe?')
fichas(1040,
 'Colega da mesma turma na Guardian. Tinha o talento de "Olho" e era muito requisitado.\n'
 'Sinto que, de verdade, eu poderia ter sido amigo desse cara. Dói.')
fichas(1050,
 'Como o número é outro, é outra ficha. Na verdade, entre mim e ela há uns dez anos de diferença.\n'
 'Oba, uma esposa de infância! Viva! ...Bem que podia ser. Que idiota eu sou.\n'
 'Superdotada? Presente de Deus? Uma criança precoce e inteligente, do tipo que chamam assim.\n'
 'Talvez por isso sofria bullying na escola, e a Kotori dessa época tem um temperamento espinhoso.')
fichas(1060,
 'Como o número é outro, é outra ficha. Na verdade, é mais nova que eu... Uma menina antipática, com um estalo de língua bem fofo.\n'
 'O poder da Santa é o de sobrescrever a consciência humana. É possível que transforme em familiar as células cerebrais que perderam função.\n'
 'Claro, é melhor ter a cabeça vazia, e é por isso que escolhem alguém como a Shimako. Parece que a Akane também era assim; conforme tinha contato com a Kashima, a sobrescrita avançava, e foi assim que se formou a personalidade de hoje.\n'
 'Talvez seja por isso que a Akane de hoje tem conhecimento, mas é meio cabeça-dura e não sabe nada da vida.')
fichas(1070,
 'O deus-sol que todo garoto na adolescência venera no fundo do coração.\n'
 'Desde a era dos mitos, trava uma batalha épica contra a deusa das trevas, Mamãe.\n'
 'No sistema mitológico, também existem deuses como Erofoto, deus da Lua, e Erovídeo, deus das Estrelas.')
fichas(1080,
 'Ex-secretária da Akane. Também é aluna, e fazia parte do Clube do Oculto como membro fantasma.\n'
 'A Akane tem várias secretárias, mas só ela era aluna, então me marcou um pouco.\n'
 'Aliás, foi ela quem foi jogar fora a cafeteira. Parece que se dedica de corpo e alma a ficar nas sombras, e a aparência também é bem apagada.\n'
 'Talvez seja por ter as qualidades de alguém da Gaia.')
