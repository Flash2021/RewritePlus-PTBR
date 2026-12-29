# Cartões dos monstros/familiares (mn_mmc_info_text_mNNNN), traduzidos do JAPONÊS.
# m0181: o inglês repetiu o texto do m0180; aqui vai o texto próprio do japonês (base = cartão japonês, mais alto).
import textos_img as T
N = {k: v[1] for k, v in T.MONSTROS.items()}
C = {
 'm0010': 'Cão de caça, também chamado de tipo hound. O familiar mais comum da Gaia.\n'
          'Tem uma forma pensada para uso dentro das cidades, mas sua capacidade de combate supera de longe a de um cão militar.\n'
          'Serve de parâmetro para medir a capacidade de combate.',
 'm0020': 'Versão fortalecida do cão de caça. Parece que, por ter comido gente, a energia absorvida pelo corpo transborda e o deixa mais forte.\n'
          'Cães de caça comuns não têm essa habilidade. Uma criatura que exala o gosto doentio dos assassinos.',
 'm0030': 'Familiar feito a partir de uma árvore.\n'
          'Familiares do tipo planta têm um limite baixo de capacidade motora, calculado pelo metabolismo e outras funções, e poucos se movem com agilidade.\n'
          'Este é um ent do tipo pseudoanimal, que compensa essa fraqueza até certo ponto.\n'
          'Mesmo assim, perde para o cão de caça em combate, mas ganha em consumo de energia e em produtividade.',
 'm0040': 'Outro familiar feito a partir de plantas.\n'
          'Também chamado de homem de madeira; não é usado em combate, e sim, principalmente, em trabalho braçal.',
 'm0050': 'Tipo que compensa a lentidão com o corpo enorme e a força, mas a agilidade é baixíssima, a ponto de até um ser humano comum conseguir desviar dele. Mais do que um tanque, é um familiar parecido com uma máquina pesada.\n'
          'É excelente como muralha móvel ou camuflagem.',
 'm0060': 'Familiar feito de folhas enroladas como um novelo. Às vezes é usado para assassinatos.\n'
          'Tem estrutura simples e é fácil de criar.\n'
          'Ao cravar a probóscide e injetar uma substância química que impede a coagulação, causa morte por perda de sangue de origem desconhecida.\n'
          'Mas, como a morte é sem dúvida suspeita e o truque já é conhecido (pela Guardian e outros), o uso indiscriminado foi desencorajado recentemente.',
 'm0070': 'Um poderoso familiar do céu.\n'
          'Tem estrutura parecida com a de um balão ou de uma aeronave e é leve, pesando só uns 20~25 quilos.\n'
          'Por isso, para um familiar de porte médio a grande, exige pouco do invocador.\n'
          'Pode ser dobrado até caber no porta-malas, então também é fácil de levar.\n'
          'Foi inspirado na planta-jarro: cria gás de flutuação a partir do suco digestivo do corpo e consegue flutuar.\n'
          'Compensa a lentidão típica dos familiares do tipo planta com as correntes de ar, os galhos, os jatos de gás etc.\n'
          'Tem na cabeça uma probóscide em forma de agulha, que dispara com o gás do corpo para atacar.\n'
          'Mesmo levando um golpe no tronco, é muito resistente a dano, porque é dividido em incontáveis câmaras.\n'
          'É uma das obras-primas entre os familiares; existe em pouca quantidade, mas é produzido em série.',
 'm0080': 'Um familiar antigo. Tipo dinossauro de grande porte. É a divindade protetora das forças da Gaia no país e símbolo do seu poder.\n'
          'Antigamente era um objeto de culto (deus-dragão) que atraía fé, e, de tanto continuar em atividade por muito tempo, acabou tendo uma espécie de pseudoalma.\n'
          'É um familiar poderoso, mas gasta muita energia; sem vários invocadores juntos, nem consegue se mover direito.\n'
          'Domina artes marciais em estilo dinossauro.\n'
          'Tem uma personalidade tranquila. Dá valor ao seu tempo livre.',
 'm0090': 'Uma mistura de minério de ferro com tarântula, e também polvo e mais algumas coisas. Parece que foi criado há muito tempo, ficou enterrado no chão e foi desenterrado depois.\n'
          'Pela aparência, se alguém o tivesse visto, não seria estranho tratarem como um monstro de mito.\n'
          'Diferente dos outros familiares gigantes, é obediente e se dá bem com o Tenma. Nem gasta tanta energia assim.\n'
          'Pelo que senti lutando, é do tipo aço, então, se levar um ataque nuclear, aguenta o impacto, mas acho que o calor acaba com ele.',
 'm0100': 'Familiar criado combinando criaturas marinhas antigas com asas de insetos e outras coisas. Reflete e amplifica a luz dentro das asas e dispara um laser (luz coerente).\n'
          'Dos três irmãos Kibo, Shira e Mawenzi, este é o caçula. Eu acho.\n'
          'É um familiar poderosíssimo, mas, além de teimoso, tem pouca defesa: é para invocadores avançados.',
 'm0110': 'Familiar nascido de dentro da lava. Na verdade, é um aglomerado de centenas de milhões de indivíduos microscópicos.\n'
          'Tem as mesmas propriedades do silício e consegue até se cristalizar. Superprático.\n'
          'O Midow o divide, o arremessa e até usa para esquentar água de lámen instantâneo: vive explorado.',
 'm0120': 'Um familiar poderoso projetado pela própria Kashima Sakura.\n'
          'É uma espécie superior ao cão de caça e se destaca pela agilidade e pelo poder de matar. Consegue agir até na escuridão.\n'
          'Foi criado a partir de fósseis de dinossauro.\n'
          'Existem variações, como indivíduos suicidas e indivíduos de contaminação.\n'
          'Diferente do cão de caça, não foi pensado para uso nas cidades: é feito exclusivamente para o terrorismo.',
 'm0130': 'O "familiar mais forte da Gaia", controlado pela Chihaya. A encarnação de uma velha cerejeira.',
 'm0131': 'O "familiar mais forte da Gaia", controlado pela Chihaya. A encarnação de uma velha cerejeira.\n'
          'Parece que antes era humano, e é o que restou de um usuário de Rewrite. Ele se arrepende de não ter conseguido proteger a pessoa amada e de ter encontrado a ruína no passado, e é movido por essa obsessão.\n'
          'Mas o poder dele não é Aurora: ele manipula um tecido feito de energia. Usar isso em forma de pétalas é metido a besta e irrita. Mas é forte.',
 'm0140': 'Um "resto" da pesquisa de familiares. No laboratório onde ele estava antes, criavam familiares de forma experimental, com o objetivo de um familiar que se movesse com vontade própria, como o Dragão da Terra, mas o experimento fracassou.\n'
          'Como o lixo daqueles experimentos absorveu os pesquisadores e começou a sair do controle, a instalação inteira foi lacrada, e lá dentro nasceram o Gil e a Pani.\n'
          '...Mesmo assim, ele tem várias habilidades que não dá para explicar; é mesmo uma criatura misteriosa.\n'
          'Em nível de combate, deve ter só uns 0,001 Yoshino.',
 'm0150': 'Um "resto" da pesquisa de familiares. No laboratório onde ela estava antes, criavam familiares de forma experimental, com o objetivo de um familiar que se movesse com vontade própria, como o Dragão da Terra, mas o experimento fracassou.\n'
          'Como o lixo daqueles experimentos absorveu os pesquisadores e começou a sair do controle, a instalação inteira foi lacrada, e lá dentro nasceram o Gil e a Pani.\n'
          'Só de olhar, dá para ver que é mais forte que o Gil. Deve ter 1 Yoshino.\n'
          'Aliás, esses dois têm uma força vital absurda e não parecem que vão morrer tão cedo.',
 'm0160': 'Familiar projetado e criado pela Kotori com base nos segredos dos druidas.\n'
          'Compacto, mas potente. E econômico.\n'
          'É mais forte que o cão de caça, mas nem tanto a ponto de ser invencível.\n'
          'Os druidas se destacam no uso dos recursos da floresta, mas têm pouco know-how com familiares do tipo animal.\n'
          'Nem a Kotori conseguiu criar um indivíduo melhor que este.\n'
          'Mas tem certa inteligência e é útil demais fora do combate.\n'
          'Tem uma aparência bem suspeita, mas faz quem o vê pensar num cachorro.',
 'm0170': 'Chegou ao limite dos familiares. Parece que enfiaram nele materiais de tudo quanto é familiar, e ele acabou com características absurdas.\n'
          'Em troca do poder enorme, se gaba de um consumo de energia que nenhum humano daria conta. Se ele lutar a sério, acho que ninguém ganha.\n'
          'Pelo menos dá para derrotá-lo com amor e coragem.',
 'm0180': 'Um passarinho que, desde algum momento, por algum motivo, começou a andar atrás de mim.\n'
          'Parece um familiar, mas não sei de onde vem.\n'
          'Sinto uma espécie de saudade, de afeição.\n'
          'Por quê?',
 'm0181': 'Pensando bem, a Kanbe Kotori sempre cuidou de mim.\n'
          'Desde muito tempo atrás.\n'
          'Só fomos completos estranhos bem no começo, por pouco tempo.\n'
          'Completos estranhos. De certa forma, uma relação tranquila.\n'
          'Ficar próximos sem compromisso, gostar, às vezes se afastar.\n'
          'Essa relação comum, nós já não conseguimos construir.\n'
          'Porque a minha vida agora está intimamente ligada à da Kotori.\n'
          'Gratidão seria leve demais. Pedir desculpas não é permitido.\n'
          'Juntos até o último instante. Aceito isso e sigo vivendo.',
 'm0190': 'Familiares pequenos do tipo mamute.\n'
          'São quatro: Dima, Ruba, Beryozovka e Woolly.\n'
          'Na base também foi usada carne de javali e de outros bichos.\n'
          'Têm um desempenho de Chibimoth produzido em série.\n'
          'São econômicos, têm funções de luta automática e de cruzeiro que usam o instinto de luta dos materiais e, ao mesmo tempo, são fáceis de controlar.',
 'm0200': 'Familiar do tipo pássaro usado para levar mensagens.\n'
          'É criado a partir de folhas.\n'
          'Muitas vezes é feito por invocadores inexperientes, para aprender.\n'
          'Quase não exige nada para ser usado e nem precisa ficar refrigerado. Dá para dobrar.\n'
          'É o familiar que todo invocador deveria levar escondido junto ao peito, como amuleto. Uma questão de boas maneiras, por assim dizer.\n'
          'Tem pouca capacidade de combate, mas existem muitas variações com habilidades extras.',
 'm0201': 'Familiar do tipo pássaro usado para levar mensagens.\n'
          'É criado a partir de folhas.\n'
          'Muitas vezes é feito por invocadores inexperientes, para aprender.\n'
          'Quase não exige nada para ser usado e nem precisa ficar refrigerado. Dá para dobrar.\n'
          'É o familiar que todo invocador deveria levar escondido junto ao peito, como amuleto. Uma questão de boas maneiras, por assim dizer.\n'
          'Tem pouca capacidade de combate, mas existem muitas variações com habilidades extras.\n'
          'O pássaro-vigia da Akane, que faz a ligação entre indivíduos do mesmo tipo, e o pássaro de corda, que causa interferência eletromagnética, também são tipos de pássaro-folha.',
 'm0210': 'Familiar do tipo planta. A escritura sagrada dos druidas.\n'
          'Os druidas não passam suas técnicas por palavras nem por escrita: escolhem quem tem aptidão, fazem um contrato e assim transmitem os segredos.\n'
          'Não tem nenhuma capacidade de locomoção e se espalha pelos meios normais de reprodução.\n'
          'Para quem não tem o dom, não passa de mato.\n'
          'A força vital vem das árvores e plantas onde ele se hospeda, que ele suga.',
 'm0220': 'Comida feita pela Kotori... Não dá para dizer que não seja, mas, sei lá...\n'
          'Tem um leve gostinho de familiar.',
 'm0230': 'Um corvo que a Kotori não conseguiu criar direito.\n'
          'Na floresta, há cadáveres de todo tipo de criatura.\n'
          'Talvez a Kotori quisesse salvá-los.',
 'm0240': 'Nome desconhecido. "Djinn" é a palavra local para isso mesmo: familiar.\n'
          'Como a Gaia é de um país desenvolvido, o processo de criar familiares foi sistematizado, mas, em países em desenvolvimento, eles ainda são objeto de fé.\n'
          'Também é comum os poderosos se aproveitarem disso para o mal.\n'
          'O tipo gazela parece ser um indivíduo com explosão e poder de ataque fora do comum.',
 'm0250': 'Nome desconhecido. Um djinn. Eu queria dar o nome do lugar de onde ele vem, mas isso também é desconhecido.\n'
          'Nesta classe, fica difícil para um invocador sozinho controlar.\n'
          'O uso prolongado pode até cortar a vida pela metade.',
 'm0260': 'Não é, de jeito nenhum, uma gangue de lolicons. É uma tropa de mascotes.',
 'm0270': 'Meu servo adorado. O protetor das pousadas de águas termais.\n'
          'Mas não pôde fazer nada contra a tropa de mascotes da Shimako.',
 'm0280': 'Um familiar sem pé nem cabeça.\n'
          'O que é isso? Será que a senhora Tsukuno fez por conta própria...?\n'
          'Não consigo pensar em nenhum uso que não seja bagunçar a sociedade.',
}
D = {k: (N[k[:4] + '0'] if k[:4] + '0' in N else N[k], [], c) for k, c in C.items()}
