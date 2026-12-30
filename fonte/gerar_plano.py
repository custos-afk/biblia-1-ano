#!/usr/bin/env python3
"""Gera e valida o plano cronológico "Minha Bíblia em 1 Ano".

1. Define os 66 livros (nomes da Tradução do Novo Mundo, número de capítulos e
   o endereço de cada livro na Bíblia de Estudo do JW.ORG).
2. Define a ordem histórica aproximada em "trechos" (livro, capítulo inicial,
   capítulo final, resumo curto, observação de posição aproximada).
3. Valida que cada um dos 1.189 capítulos aparece exatamente uma vez.
4. Divide a sequência em 365 dias de 3 ou 4 capítulos, escolhendo (por
   programação dinâmica) as quebras que menos cortam um acontecimento ao meio.
5. Grava plan.json e um relatório de validação.

Uso: python3 gerar_plano.py <pasta_de_saida>
"""
import json
import sys
from collections import Counter

# ---------------------------------------------------------------- livros
# (chave, nome TNM, capítulos, caminho do livro no JW.ORG)
BOOKS = [
    ("Gen", "Gênesis", 50, "G%C3%AAnesis"),
    ("Exo", "Êxodo", 40, "%C3%8Axodo"),
    ("Lev", "Levítico", 27, "Lev%C3%ADtico"),
    ("Num", "Números", 36, "N%C3%BAmeros"),
    ("Deu", "Deuteronômio", 34, "Deuteron%C3%B4mio"),
    ("Jos", "Josué", 24, "Josu%C3%A9"),
    ("Jdg", "Juízes", 21, "Ju%C3%ADzes"),
    ("Rut", "Rute", 4, "rute"),
    ("1Sa", "1 Samuel", 31, "1-samuel"),
    ("2Sa", "2 Samuel", 24, "2-samuel"),
    ("1Ki", "1 Reis", 22, "1-reis"),
    ("2Ki", "2 Reis", 25, "2-reis"),
    ("1Ch", "1 Crônicas", 29, "1-Cr%C3%B4nicas"),
    ("2Ch", "2 Crônicas", 36, "2-Cr%C3%B4nicas"),
    ("Ezr", "Esdras", 10, "esdras"),
    ("Neh", "Neemias", 13, "neemias"),
    ("Est", "Ester", 10, "ester"),
    ("Job", "Jó", 42, "J%C3%B3"),
    ("Psa", "Salmos", 150, "salmos"),
    ("Pro", "Provérbios", 31, "Prov%C3%A9rbios"),
    ("Ecc", "Eclesiastes", 12, "eclesiastes"),
    ("Son", "Cântico de Salomão", 8, "C%C3%A2ntico-de-Salom%C3%A3o"),
    ("Isa", "Isaías", 66, "Isa%C3%ADas"),
    ("Jer", "Jeremias", 52, "jeremias"),
    ("Lam", "Lamentações", 5, "Lamenta%C3%A7%C3%B5es"),
    ("Eze", "Ezequiel", 48, "ezequiel"),
    ("Dan", "Daniel", 12, "daniel"),
    ("Hos", "Oseias", 14, "oseias"),
    ("Joe", "Joel", 3, "joel"),
    ("Amo", "Amós", 9, "Am%C3%B3s"),
    ("Oba", "Obadias", 1, "obadias"),
    ("Jon", "Jonas", 4, "jonas"),
    ("Mic", "Miqueias", 7, "miqueias"),
    ("Nah", "Naum", 3, "naum"),
    ("Hab", "Habacuque", 3, "habacuque"),
    ("Zep", "Sofonias", 3, "sofonias"),
    ("Hag", "Ageu", 2, "ageu"),
    ("Zec", "Zacarias", 14, "zacarias"),
    ("Mal", "Malaquias", 4, "malaquias"),
    ("Mat", "Mateus", 28, "mateus"),
    ("Mar", "Marcos", 16, "marcos"),
    ("Luk", "Lucas", 24, "lucas"),
    ("Joh", "João", 21, "Jo%C3%A3o"),
    ("Act", "Atos", 28, "atos"),
    ("Rom", "Romanos", 16, "romanos"),
    ("1Co", "1 Coríntios", 16, "1-Cor%C3%ADntios"),
    ("2Co", "2 Coríntios", 13, "2-Cor%C3%ADntios"),
    ("Gal", "Gálatas", 6, "G%C3%A1latas"),
    ("Eph", "Efésios", 6, "Ef%C3%A9sios"),
    ("Php", "Filipenses", 4, "filipenses"),
    ("Col", "Colossenses", 4, "colossenses"),
    ("1Th", "1 Tessalonicenses", 5, "1-tessalonicenses"),
    ("2Th", "2 Tessalonicenses", 3, "2-tessalonicenses"),
    ("1Ti", "1 Timóteo", 6, "1-Tim%C3%B3teo"),
    ("2Ti", "2 Timóteo", 4, "2-Tim%C3%B3teo"),
    ("Tit", "Tito", 3, "tito"),
    ("Phm", "Filêmon", 1, "Fil%C3%AAmon"),
    ("Heb", "Hebreus", 13, "hebreus"),
    ("Jas", "Tiago", 5, "tiago"),
    ("1Pe", "1 Pedro", 5, "1-pedro"),
    ("2Pe", "2 Pedro", 3, "2-pedro"),
    ("1Jo", "1 João", 5, "1-Jo%C3%A3o"),
    ("2Jo", "2 João", 1, "2-Jo%C3%A3o"),
    ("3Jo", "3 João", 1, "3-Jo%C3%A3o"),
    ("Jud", "Judas", 1, "judas"),
    ("Rev", "Apocalipse", 22, "apocalipse"),
]
BOOK = {b[0]: b for b in BOOKS}

# ---------------------------------------------------------------- épocas
# As datas seguem, de forma aproximada, a cronologia usada nas publicações
# que acompanham a Tradução do Novo Mundo (AEC = antes da Era Comum).
ERAS = [
    ("criacao", "Criação e primeiros tempos", "Da criação até Babel",
     "Adão, Eva, Caim, Abel, Sete, Enoque, Noé",
     "O relato da criação, a rebelião no Éden, o Dilúvio dos dias de Noé (2370 AEC, aprox.) e a dispersão das nações em Babel."),
    ("patriarcas", "Época dos patriarcas", "c. 2018–1657 AEC",
     "Abraão, Sara, Isaque, Rebeca, Jacó, José",
     "Jeová chama Abrão, faz um pacto com ele e cumpre suas promessas por meio de Isaque, Jacó e José, até a família de Israel se estabelecer no Egito."),
    ("jo", "Jó", "Entre José e Moisés (aprox.)",
     "Jó, Elifaz, Bildade, Zofar, Eliú",
     "A integridade de Jó é provada; o livro é posicionado entre a morte de José e o Êxodo, época provável dos acontecimentos."),
    ("exodo", "Moisés, o Êxodo e o deserto", "1513–1473 AEC",
     "Moisés, Arão, Miriã, Josué, Calebe",
     "A libertação do Egito, o pacto da Lei no monte Sinai, o tabernáculo e os 40 anos no deserto até a entrada em Canaã."),
    ("conquista", "Conquista e período dos juízes", "1473–c. 1117 AEC",
     "Josué, Débora, Baraque, Gideão, Jefté, Sansão, Rute, Boaz",
     "Israel entra na Terra Prometida e depois passa por ciclos de infidelidade e livramento por meio dos juízes."),
    ("saul", "Samuel e o reinado de Saul", "c. 1117–1077 AEC",
     "Eli, Ana, Samuel, Saul, Jonatã, Davi",
     "Samuel serve como profeta e juiz; Israel pede um rei, Saul é escolhido e mais tarde rejeitado; o jovem Davi é ungido e perseguido."),
    ("davi", "Reinado de Davi", "1077–1037 AEC",
     "Davi, Natã, Joabe, Bate-Seba, Absalão",
     "Davi reina em Hebrom e Jerusalém, leva a Arca para Jerusalém, recebe o pacto do Reino e compõe muitos salmos."),
    ("salomao", "Reinado de Salomão", "1037–998 AEC",
     "Salomão, Rainha de Sabá",
     "Salomão recebe sabedoria, constrói o templo e escreve provérbios e cânticos; no fim da vida se desvia de Jeová."),
    ("dividido", "Reino dividido: Israel e Judá", "997–740 AEC",
     "Roboão, Jeroboão, Acabe, Jezabel, Elias, Eliseu, Josafá, Jeú, Jonas, Amós, Oseias, Isaías",
     "O reino se divide; profetas advertem Israel (dez tribos) e Judá, até a queda de Samaria."),
    ("juda", "Judá até a queda de Jerusalém", "740–607 AEC",
     "Ezequias, Isaías, Miqueias, Manassés, Josias, Jeremias, Sofonias, Habacuque, Zedequias",
     "Depois da queda de Samaria, Judá passa por reis fiéis e infiéis; profetas anunciam o julgamento por meio de Babilônia."),
    ("exilio", "Destruição de Jerusalém e exílio em Babilônia", "607–537 AEC",
     "Jeremias, Ezequiel, Daniel, Sadraque, Mesaque, Abednego, Nabucodonosor, Belsazar",
     "Jerusalém e o templo são destruídos; no exílio, Ezequiel e Daniel profetizam e Babilônia cai diante de Ciro."),
    ("retorno", "Retorno e reconstrução", "537–c. 443 AEC",
     "Ciro, Zorobabel, Josué (sumo sacerdote), Ageu, Zacarias, Ester, Mordecai, Esdras, Neemias, Malaquias",
     "Os judeus voltam, reconstroem o templo e as muralhas de Jerusalém e são exortados a servir a Jeová de todo o coração."),
    ("jesus", "Vida e ministério de Jesus", "2 AEC–33 EC",
     "Jesus, Maria, José, João Batista, os 12 apóstolos",
     "Os quatro Evangelhos lidos em paralelo, em ordem aproximada dos acontecimentos: nascimento, ministério, morte e ressurreição de Jesus."),
    ("congregacao", "A congregação cristã e as cartas", "33–c. 65 EC",
     "Pedro, Estêvão, Filipe, Paulo, Barnabé, Silas, Timóteo, Lucas, Tiago",
     "A congregação cristã começa no Pentecostes, as boas novas se espalham e as cartas são lidas no ponto aproximado em que foram escritas."),
    ("final", "Últimos escritos e o Apocalipse", "c. 65–98 EC",
     "João, Judas",
     "As últimas cartas e a revelação dada a João sobre o Reino de Deus e o futuro."),
]

A = "aprox"  # marca: posição aproximada

# Observações reutilizadas
N_SALMO_TIT = "Posição baseada no título (sobrescrito) do salmo."
N_SALMO_DAVI = "Salmos de Davi sem acontecimento definido; posição aproximada dentro do seu reinado."
N_GENEALOGIA = "Genealogias que vão de Adão até depois do exílio; posicionadas onde começa o relato paralelo de Crônicas."
N_EVANG = "Harmonia dos Evangelhos por capítulos; alguns capítulos contêm acontecimentos de épocas vizinhas."

# ---------------------------------------------------------------- ordem
# Cada trecho: (livro, de, até, resumo, observação_de_posição_aproximada | None)
# ("ERA", id) marca o início de uma época.
P = []


def era(e):
    P.append(("ERA", e))


def s(book, a, b, resumo, nota=None):
    P.append((book, list(range(a, b + 1)), resumo, nota))


def ps(lista, resumo, nota):
    """Um grupo de salmos avulsos, lidos na ordem dada."""
    P.append(("Psa", list(lista), resumo, nota))


era("criacao")
s("Gen", 1, 2, "Jeová cria os céus, a terra e a vida; o primeiro casal no jardim do Éden.")
s("Gen", 3, 5, "A rebelião no Éden, a primeira profecia, Caim e Abel e a linhagem de Adão até Noé.")
s("Gen", 6, 9, "A maldade na terra, a arca, o Dilúvio e o pacto de Deus com Noé.")
s("Gen", 10, 11, "A tabela das nações, a torre de Babel e a linhagem de Sem até Abrão.")

era("patriarcas")
s("Gen", 12, 14, "Abrão é chamado, vai para Canaã e o Egito, separa-se de Ló e encontra Melquisedeque.")
s("Gen", 15, 17, "O pacto com Abrão, o nascimento de Ismael e a mudança do nome para Abraão.")
s("Gen", 18, 20, "Visita dos anjos, destruição de Sodoma e Gomorra e Abraão em Gerar.")
s("Gen", 21, 24, "Nasce Isaque, Abraão é provado, morre Sara e Rebeca é escolhida como esposa de Isaque.")
s("Gen", 25, 27, "Esaú e Jacó; Esaú despreza a primogenitura e Jacó recebe a bênção.")
s("Gen", 28, 31, "Jacó vê a escada em Betel, trabalha para Labão e forma sua família.")
s("Gen", 32, 36, "Jacó luta com um anjo e passa a se chamar Israel, reencontra Esaú; descendentes de Esaú.")
s("Gen", 37, 41, "José é vendido pelos irmãos, é preso no Egito e chega a governante.")
s("Gen", 42, 46, "Os irmãos de José vão ao Egito; José se revela e Jacó desce ao Egito.")
s("Gen", 47, 50, "Israel no Egito, as bênçãos proféticas de Jacó e a morte de Jacó e de José.")

era("jo")
s("Job", 1, 3, "Satanás questiona a integridade de Jó; Jó perde bens, filhos e saúde.",
  "Livro posicionado na época provável dos acontecimentos, entre José e Moisés.")
s("Job", 4, 14, "Primeira rodada de conversas entre Jó e seus três companheiros.", "Época aproximada.")
s("Job", 15, 21, "Segunda rodada de conversas; Jó mantém sua inocência.", "Época aproximada.")
s("Job", 22, 31, "Terceira rodada e a defesa final de Jó.", "Época aproximada.")
s("Job", 32, 37, "Eliú fala e exalta a justiça de Deus.", "Época aproximada.")
s("Job", 38, 42, "Jeová responde a Jó do meio do vendaval e o abençoa.", "Época aproximada.")

era("exodo")
s("Exo", 1, 4, "Israel escravizado no Egito; o nascimento de Moisés e a sarça ardente.")
s("Exo", 5, 10, "Moisés diante de Faraó e as nove primeiras pragas.")
s("Exo", 11, 13, "A décima praga, a primeira Páscoa e a saída do Egito.")
s("Exo", 14, 18, "A travessia do mar Vermelho, o maná e a visita de Jetro.")
s("Exo", 19, 24, "No monte Sinai: os Dez Mandamentos e o pacto da Lei.")
s("Exo", 25, 31, "Instruções para o tabernáculo e o sacerdócio.")
s("Exo", 32, 34, "O bezerro de ouro e a renovação das tábuas da Lei.")
s("Exo", 35, 40, "A construção e a montagem do tabernáculo.")
s("Lev", 1, 7, "Leis sobre os diversos tipos de ofertas e sacrifícios.")
s("Lev", 8, 10, "Arão e seus filhos são instalados como sacerdotes; Nadabe e Abiú.")
s("Lev", 11, 15, "Leis sobre o que é puro e impuro.")
s("Lev", 16, 17, "O Dia da Expiação e a santidade do sangue.")
s("Lev", 18, 22, "Leis sobre conduta santa para o povo e os sacerdotes.")
s("Lev", 23, 27, "As festividades, o ano sabático e o Jubileu, bênçãos e maldições.")
s("Num", 1, 4, "O recenseamento no deserto e a organização do acampamento e dos levitas.")
s("Num", 5, 8, "Leis diversas, os nazireus e a inauguração do altar.")
s("Num", 9, 10, "A Páscoa no deserto e a partida do Sinai.")
s("Num", 11, 14, "Queixas no deserto, os 12 espias e a sentença de 40 anos.")
s("Psa", 90, 90, "Oração de Moisés sobre a brevidade da vida humana e a eternidade de Deus.", N_SALMO_TIT)
s("Psa", 91, 91, "Jeová como refúgio e fortaleza de quem confia nele.", "Autor e época incertos; colocado junto ao salmo de Moisés.")
s("Num", 15, 19, "Leis diversas, a rebelião de Corá e a vara de Arão que floresce.")
s("Num", 20, 21, "A água em Meribá, a morte de Arão e a serpente de cobre.")
s("Num", 22, 25, "Balaão tenta amaldiçoar Israel; o pecado em Baal de Peor.")
s("Num", 26, 30, "Novo recenseamento, Josué é designado sucessor e leis sobre ofertas e votos.")
s("Num", 31, 36, "A guerra contra Midiã, as tribos a leste do Jordão e as fronteiras da terra.")
s("Deu", 1, 4, "Moisés recapitula a viagem pelo deserto.")
s("Deu", 5, 11, "Os Dez Mandamentos repetidos e o chamado para amar a Jeová.")
s("Deu", 12, 26, "Leis para a vida na Terra Prometida.")
s("Deu", 27, 30, "Bênçãos e maldições e a renovação do pacto.")
s("Deu", 31, 34, "O cântico de Moisés, sua bênção às tribos e sua morte.")

era("conquista")
s("Jos", 1, 5, "Josué assume a liderança, Raabe esconde os espias e Israel atravessa o Jordão.")
s("Jos", 6, 8, "A queda de Jericó, o pecado de Acã e a conquista de Ai.")
s("Jos", 9, 12, "O pacto com os gibeonitas e a conquista do sul e do norte de Canaã.")
s("Jos", 13, 21, "A terra é dividida entre as tribos; cidades de refúgio e dos levitas.")
s("Jos", 22, 24, "O altar junto ao Jordão e as palavras finais de Josué.")
s("Jdg", 1, 3, "As tribos não expulsam todos os cananeus; Otniel, Eúde e Sangar.")
s("Jdg", 4, 5, "Débora e Baraque vencem Sísera; o cântico de vitória.")
s("Jdg", 6, 8, "Gideão e seus 300 homens vencem os midianitas.")
s("Jdg", 9, 12, "Abimeleque, Tola, Jair, Jefté e outros juízes.")
s("Jdg", 13, 16, "A vida de Sansão.")
s("Jdg", 17, 21, "A idolatria de Mica, os danitas e a guerra contra Benjamim.",
  "Estes relatos provavelmente aconteceram no início do período dos juízes; mantidos aqui, no fim do livro.")
s("Rut", 1, 4, "Rute permanece com Noemi e se casa com Boaz; ancestral de Davi.",
  "Aconteceu no tempo dos juízes; época exata incerta.")

era("saul")
s("1Sa", 1, 3, "Ana ora por um filho; o menino Samuel serve no tabernáculo.")
s("1Sa", 4, 8, "A Arca é capturada e devolvida; Israel pede um rei.")
s("1Sa", 9, 12, "Saul é ungido rei; Samuel se despede como juiz.")
s("1Sa", 13, 15, "Saul desobedece e é rejeitado como rei; a coragem de Jonatã.")
s("1Sa", 16, 17, "Davi é ungido e vence Golias.")
s("1Sa", 18, 20, "A amizade de Davi e Jonatã e o ciúme de Saul.")
s("Psa", 59, 59, "Davi pede proteção quando Saul manda vigiar sua casa.", N_SALMO_TIT)
s("1Sa", 21, 21, "Davi foge para Nobe e para Gate.")
s("Psa", 34, 34, "Davi louva a Jeová depois de escapar em Gate.", N_SALMO_TIT)
s("Psa", 56, 56, "Davi confia em Deus quando os filisteus o prendem em Gate.", N_SALMO_TIT)
s("1Sa", 22, 22, "Davi na caverna de Adulão; Saul manda matar os sacerdotes de Nobe.")
s("Psa", 52, 52, "Davi fala sobre Doegue, que traiu os sacerdotes.", N_SALMO_TIT)
s("Psa", 57, 57, "Oração de Davi na caverna, fugindo de Saul.", N_SALMO_TIT)
s("Psa", 142, 142, "Clamor de Davi na caverna.", N_SALMO_TIT)
s("1Sa", 23, 24, "Davi salva Queila, é traído pelos zifeus e poupa Saul em En-Gedi.")
s("Psa", 54, 54, "Oração de Davi quando os zifeus revelam onde ele está.", N_SALMO_TIT)
s("Psa", 63, 63, "Davi anseia por Deus no deserto de Judá.", "Título indica o deserto de Judá; época aproximada.")
s("1Sa", 25, 27, "Abigail e Nabal; Davi poupa Saul de novo e vai para Ziclague.")
ps([7, 11, 17, 35, 64, 140, 141], "Salmos de Davi pedindo socorro contra inimigos e perseguidores.",
   "Salmos de Davi sobre perseguição; posição aproximada.")
s("1Sa", 28, 31, "Saul consulta a médium de En-Dor; Saul e Jonatã morrem.")
s("1Ch", 1, 9, "Genealogias de Adão a Israel, das tribos e dos que voltaram do exílio.", N_GENEALOGIA)
s("1Ch", 10, 10, "A morte de Saul (relato paralelo).")

era("davi")
s("2Sa", 1, 4, "Davi lamenta Saul e Jonatã e reina em Hebrom; guerra com a casa de Saul.")
s("1Ch", 11, 12, "Davi é ungido rei sobre todo o Israel; seus homens valentes.")
s("2Sa", 5, 6, "Davi conquista Jerusalém e leva a Arca para a cidade.")
s("1Ch", 13, 16, "A Arca chega a Jerusalém; o cântico de agradecimento de Davi.")
ps([15, 24, 68], "Salmos sobre quem pode estar na presença de Deus e sobre a entrada do Rei glorioso.",
   "Ligação provável com a chegada da Arca a Jerusalém; posição aproximada.")
ps([96, 105, 106], "Louvor a Jeová e lembrança de seus feitos para com Israel.",
   "Trechos destes salmos aparecem no cântico de 1 Crônicas 16; posição aproximada.")
s("2Sa", 7, 7, "Jeová faz com Davi o pacto de um reino eterno.")
s("1Ch", 17, 17, "O pacto com Davi (relato paralelo).")
ps([2, 110], "Salmos sobre o Rei ungido por Jeová.", "Salmos de Davi; posição aproximada, junto ao pacto do Reino.")
ps([1, 5, 6, 8, 9, 10], "Salmos sobre o caminho do justo, oração e a grandeza de Jeová.", N_SALMO_DAVI)
s("2Sa", 8, 10, "As vitórias de Davi e a bondade com Mefibosete.")
s("1Ch", 18, 20, "As vitórias de Davi (relato paralelo).")
s("Psa", 60, 60, "Davi pede ajuda a Deus na guerra contra Arã e Edom.", N_SALMO_TIT)
ps([108, 20, 21], "Salmos sobre confiança em Deus na batalha e as vitórias do rei.",
   "Posição aproximada, junto às guerras de Davi.")
ps([12, 13, 14, 16, 19], "Salmos sobre a fidelidade de Deus, a criação e a Lei de Jeová.", N_SALMO_DAVI)
s("2Sa", 11, 12, "Davi peca com Bate-Seba; Natã o repreende.")
s("Psa", 51, 51, "A oração de arrependimento de Davi depois que Natã o repreende.", N_SALMO_TIT)
ps([32, 33], "A felicidade de quem é perdoado; louvor ao Criador.", "Posição aproximada, junto ao arrependimento de Davi.")
ps([22, 23, 25, 26, 27], "Salmos sobre aflição, o cuidado de Jeová como pastor e confiança nele.", N_SALMO_DAVI)
s("2Sa", 13, 15, "Amnom e Tamar, Absalão se revolta e Davi foge de Jerusalém.")
s("Psa", 3, 3, "Oração de Davi quando fugia de seu filho Absalão.", N_SALMO_TIT)
s("Psa", 4, 4, "Oração de Davi à noite, com confiança em Deus.", "Posição aproximada, junto ao salmo 3.")
s("2Sa", 16, 18, "Simei amaldiçoa Davi; Absalão é derrotado e morre.")
ps([55, 41, 61, 62], "Salmos de Davi sobre traição, angústia e confiança em Deus.",
   "Posição aproximada, junto à revolta de Absalão.")
s("2Sa", 19, 21, "Davi volta a Jerusalém; revolta de Seba e outros acontecimentos.")
ps([28, 29, 31, 36, 37], "Salmos sobre refúgio em Jeová e o futuro dos justos e dos maus.", N_SALMO_DAVI)
s("2Sa", 22, 22, "O cântico de Davi depois de ser liberto de todos os seus inimigos.")
s("Psa", 18, 18, "O mesmo cântico de livramento, preservado em Salmos.", N_SALMO_TIT)
ps([38, 39, 40, 53, 58], "Salmos sobre aflição, a brevidade da vida e a justiça de Deus.", N_SALMO_DAVI)
s("2Sa", 23, 24, "As últimas palavras de Davi, seus valentes e o recenseamento.")
s("1Ch", 21, 21, "O recenseamento e o lugar do futuro templo (relato paralelo).")
s("Psa", 30, 30, "Cântico de Davi para a inauguração da casa.", "Título fala da inauguração da casa; posição aproximada.")
s("1Ch", 22, 27, "Davi prepara materiais para o templo e organiza levitas, sacerdotes e cantores.")
ps([65, 69, 70, 86, 101], "Salmos de louvor e de pedidos de socorro.", N_SALMO_DAVI)
ps([103, 104, 109, 138, 139, 143, 144, 145], "Louvor a Jeová pela sua misericórdia, criação e conhecimento profundo de seus servos.",
   "Salmos de Davi (o 104 sem título) sem acontecimento definido; posição aproximada.")
s("1Ki", 1, 1, "Davi idoso; Adonias tenta reinar e Salomão é ungido.")
s("Psa", 71, 71, "Oração de quem confia em Deus desde a juventude até a velhice.", "Posição aproximada, na velhice de Davi.")
s("1Ch", 28, 29, "Davi entrega a Salomão os planos do templo e morre.")
s("1Ki", 2, 2, "As instruções finais de Davi e a morte dele; Salomão firma o reino.")

era("salomao")
s("Psa", 72, 72, "Salmo sobre o reinado justo e pacífico do rei.", "Título liga o salmo a Salomão.")
s("1Ki", 3, 4, "Salomão pede sabedoria; o julgamento das duas mulheres e a organização do reino.")
s("2Ch", 1, 1, "Salomão pede sabedoria (relato paralelo).")
s("Pro", 1, 9, "Conselhos de um pai ao filho e o convite da sabedoria.", "Provérbios de Salomão; época aproximada.")
s("Pro", 10, 24, "Provérbios de Salomão e as palavras dos sábios.", "Época aproximada.")
s("1Ki", 5, 8, "A construção do templo e do palácio; a dedicação do templo.")
s("2Ch", 2, 7, "A construção e a dedicação do templo (relato paralelo).")
ps([92, 93, 94, 95, 97, 98, 99, 100], "Salmos de louvor a Jeová como Rei, para a adoração em seu santuário.",
   "Autoria e época incertas (Hebreus 4:7 atribui o 95 a Davi); posição aproximada junto ao templo.")
ps([42, 43, 45, 49, 50, 73, 78, 84, 87, 88],
   "Salmos dos filhos de Corá, de Asafe e de Hemã: anseio pela casa de Deus, sabedoria e história de Israel.",
   "Escritores ligados aos cantores do templo; posição aproximada.")
s("Son", 1, 8, "O amor leal entre a sulamita e o pastor.", "Escrito por Salomão; época aproximada.")
s("1Ki", 9, 10, "Jeová aparece a Salomão; a visita da rainha de Sabá.")
s("2Ch", 8, 9, "As obras de Salomão, a rainha de Sabá e a morte do rei (relato paralelo).")
s("Ecc", 1, 12, "O congregador reflete sobre o sentido da vida e conclui: tema a Deus.",
  "Escrito por Salomão, provavelmente mais tarde no seu reinado.")
s("1Ki", 11, 11, "Salomão se desvia por causa de suas esposas; Jeroboão; morte de Salomão.")

era("dividido")
s("1Ki", 12, 14, "O reino se divide: Roboão em Judá e Jeroboão em Israel.")
s("2Ch", 10, 12, "Roboão e a divisão do reino (relato paralelo).")
s("1Ki", 15, 16, "Abias e Asa em Judá; vários reis em Israel até Acabe.")
s("2Ch", 13, 16, "Abias e Asa, reis de Judá.")
s("1Ki", 17, 19, "Elias, a seca, o desafio no monte Carmelo e a fuga para Horebe.")
s("2Ch", 17, 17, "O início do reinado de Josafá.")
s("1Ki", 20, 21, "Guerras de Acabe contra a Síria e a vinha de Nabote.")
s("1Ki", 22, 22, "Acabe e Josafá contra Ramote-Gileade; a morte de Acabe.")
s("2Ch", 18, 20, "Josafá, Acabe e a vitória de Judá contra a coalizão inimiga.")
ps([83, 47], "Oração contra a coalizão de nações inimigas e louvor ao Rei de toda a terra.",
   "Posição aproximada, junto à vitória de Josafá.")
s("2Ki", 1, 2, "Elias é levado no vendaval; Eliseu o sucede.")
s("2Ki", 3, 8, "Os milagres de Eliseu: o azeite da viúva, Naamã e o cerco de Samaria.")
s("2Ch", 21, 21, "Jeorão, rei de Judá.")
s("2Ki", 9, 10, "Jeú é ungido e elimina a casa de Acabe e o culto a Baal.")
s("2Ki", 11, 12, "Atalia usurpa o trono; o menino Jeoás reina e o templo é reparado.")
s("2Ch", 22, 24, "Acazias, Atalia e Jeoás (relato paralelo).")
s("Joe", 1, 3, "A praga de gafanhotos, o dia de Jeová e a promessa do espírito.",
  "A data de Joel é incerta; posição aproximada.")
s("2Ki", 13, 13, "Jeoacaz e Jeoás, reis de Israel; a morte de Eliseu.")
s("2Ki", 14, 14, "Amazias de Judá e Jeroboão II de Israel.")
s("2Ch", 25, 25, "Amazias, rei de Judá.")
s("Jon", 1, 4, "Jonas foge, é engolido por um grande peixe e prega em Nínive.",
  "2 Reis 14:25 situa Jonas no tempo de Jeroboão II.")
s("Amo", 1, 9, "Amós anuncia julgamento contra Israel e as nações.",
  "Amós 1:1 situa o livro nos dias de Uzias e de Jeroboão II.")
s("2Ki", 15, 15, "Uzias (Azarias) em Judá e uma sucessão de reis em Israel.")
s("2Ch", 26, 26, "Uzias, rei de Judá, e seu orgulho.")
s("Isa", 1, 6, "Isaías denuncia a infidelidade de Judá e recebe sua missão no ano em que Uzias morre.",
  "Época aproximada (dias de Uzias e Jotão).")
s("2Ch", 27, 27, "Jotão, rei de Judá.")
s("Hos", 1, 14, "Oseias e Gômer ilustram a infidelidade de Israel e a misericórdia de Jeová.",
  "Oseias profetizou dos dias de Uzias aos de Ezequias; posição aproximada.")
s("2Ki", 16, 16, "Acaz, rei de Judá, busca ajuda da Assíria.")
s("2Ch", 28, 28, "Acaz, rei de Judá (relato paralelo).")
s("Isa", 7, 12, "Isaías fala a Acaz: o sinal de Emanuel e a promessa do renovo de Jessé.",
  "Época aproximada (reinado de Acaz).")
s("Mic", 1, 7, "Miqueias denuncia Samaria e Jerusalém e anuncia o governante de Belém.",
  "Miqueias profetizou nos dias de Jotão, Acaz e Ezequias; posição aproximada.")
s("2Ki", 17, 17, "Samaria cai diante da Assíria e as dez tribos vão para o exílio.")
ps([77, 80, 81, 82], "Salmos de Asafe pedindo que Deus restaure Israel e lembrando seus feitos.",
   "Posição aproximada, perto da queda de Samaria.")

era("juda")
s("2Ki", 18, 18, "Ezequias reina em Judá; a Assíria ameaça Jerusalém.")
s("2Ch", 29, 31, "Ezequias purifica o templo e celebra a Páscoa.")
s("Isa", 13, 23, "Mensagens de julgamento contra Babilônia e outras nações.", "Época aproximada.")
s("Isa", 24, 27, "Julgamento da terra e cânticos de livramento.", "Época aproximada.")
s("Isa", 28, 35, "Advertências a Efraim e Judá e promessas de restauração.", "Época aproximada.")
s("Pro", 25, 29, "Provérbios de Salomão copiados pelos homens de Ezequias.",
  "Provérbios 25:1 diz que foram copiados nos dias de Ezequias.")
s("Pro", 30, 31, "As palavras de Agur e do rei Lemuel; a esposa capaz.",
  "Data incerta; colocados junto à compilação do livro no tempo de Ezequias.")
s("2Ki", 19, 19, "Ezequias ora e Jeová livra Jerusalém do exército de Senaqueribe.")
s("2Ch", 32, 32, "A invasão de Senaqueribe e a doença de Ezequias (relato paralelo).")
s("Isa", 36, 37, "A ameaça assíria e o livramento de Jerusalém (relato de Isaías).")
ps([46, 48, 76, 66, 67, 75], "Salmos que celebram a proteção de Deus sobre Sião e seu julgamento justo.",
   "Posição aproximada, junto ao livramento de Jerusalém.")
s("2Ki", 20, 20, "A doença e a cura de Ezequias; os mensageiros de Babilônia.")
s("Isa", 38, 39, "O cântico de Ezequias e o aviso sobre Babilônia.")
s("Isa", 40, 48, "Consolo para Sião; Jeová, o único Deus verdadeiro, e a profecia sobre Ciro.",
  "Profecias de Isaías sobre o futuro retorno do exílio; lidas no tempo em que ele viveu.")
s("Isa", 49, 57, "O servo de Jeová, seu sofrimento e a restauração de Sião.", "Época aproximada.")
s("Isa", 58, 66, "Adoração verdadeira, a glória de Sião e os novos céus e a nova terra.", "Época aproximada.")
s("2Ki", 21, 21, "Os reinados de Manassés e Amom.")
s("2Ch", 33, 33, "Manassés se arrepende; Amom (relato paralelo).")
s("Nah", 1, 3, "Naum anuncia a queda de Nínive.", "Data incerta; antes da queda de Nínive.")
s("2Ki", 22, 22, "Josias reina e o livro da Lei é encontrado no templo.")
s("2Ch", 34, 34, "As reformas de Josias (relato paralelo).")
s("Zep", 1, 3, "Sofonias anuncia o dia de Jeová e incentiva a buscar mansidão.",
  "Sofonias 1:1 situa o livro nos dias de Josias.")
s("Jer", 1, 6, "Jeremias é chamado e denuncia a infidelidade de Judá.",
  "Jeremias 1:2 situa o início do livro no 13.º ano de Josias.")
s("Jer", 11, 12, "Judá viola o pacto; Jeremias enfrenta ameaças.", "Época aproximada.")
s("2Ki", 23, 23, "As reformas e a morte de Josias; Jeoacaz e Jeoiaquim.")
s("2Ch", 35, 35, "A Páscoa de Josias e sua morte em Megido.")
s("Hab", 1, 3, "Habacuque pergunta por que o mal continua; o justo viverá pela fé.",
  "Data incerta; antes da invasão babilônica.")
s("Jer", 26, 26, "No início do reinado de Jeoiaquim, Jeremias é ameaçado de morte.", "Jeremias 26:1 indica a época.")
s("Jer", 7, 10, "A mensagem no portão do templo e o contraste entre Jeová e os ídolos.",
  "Provavelmente o mesmo discurso de Jeremias 26; posição aproximada.")
s("Jer", 25, 25, "No 4.º ano de Jeoiaquim: os 70 anos de servidão a Babilônia.", "Jeremias 25:1 indica a época.")
s("Jer", 46, 49, "Mensagens contra o Egito e outras nações.",
  "Jeremias 46:2 indica o 4.º ano de Jeoiaquim; os demais capítulos têm época aproximada.")
s("Jer", 35, 36, "A lealdade dos recabitas; Jeoiaquim queima o rolo de Jeremias.", "Jeremias 35:1 e 36:1 indicam a época.")
s("Jer", 45, 45, "Mensagem de Jeová a Baruque.", "Jeremias 45:1 indica o 4.º ano de Jeoiaquim.")
s("Jer", 13, 20, "Ilustrações do cinto e do oleiro; Jeremias é preso no tronco.", "Época aproximada.")
s("Jer", 22, 23, "Mensagens aos reis de Judá e a promessa do Renovo justo.", "Época aproximada.")
s("2Ki", 24, 24, "Jeoiaquim e Joaquim; o primeiro grande exílio; Zedequias se torna rei.")
s("Dan", 1, 2, "Daniel e seus companheiros em Babilônia; o sonho da imagem.",
  "Início da vida de Daniel em Babilônia; posição aproximada.")
s("Jer", 24, 24, "Os figos bons e os figos ruins.", "Jeremias 24:1 indica o tempo depois do exílio de Joaquim.")
s("Jer", 27, 29, "O jugo de Babilônia, o falso profeta Hananias e a carta aos exilados.",
  "Começo do reinado de Zedequias.")
s("Jer", 50, 51, "Profecia sobre a queda de Babilônia.", "Jeremias 51:59 menciona o 4.º ano de Zedequias.")

era("exilio")
s("Eze", 1, 3, "Ezequiel, entre os exilados, vê a visão do carro celestial e é designado vigia.",
  "Ezequiel 1:2 indica o 5.º ano do exílio de Joaquim.")
s("Eze", 4, 11, "Encenações do cerco de Jerusalém e a visão da idolatria no templo.")
s("Eze", 12, 19, "Mais avisos sobre a queda de Jerusalém e sobre a responsabilidade pessoal.")
s("Eze", 20, 24, "A história de infidelidade de Israel e o início do cerco de Jerusalém.")
s("Jer", 21, 21, "Zedequias consulta Jeremias durante o cerco.", "Época do cerco babilônico.")
s("Jer", 34, 34, "Aviso a Zedequias e a quebra do pacto de libertar os escravos.", "Época do cerco babilônico.")
s("Jer", 37, 38, "Jeremias é preso e jogado numa cisterna; Ebede-Meleque o resgata.")
s("Jer", 30, 33, "Promessas de restauração e do novo pacto; Jeremias compra um campo.",
  "Jeremias 32:1 indica o 10.º ano de Zedequias; os capítulos 30 e 31 têm época aproximada.")
s("2Ki", 25, 25, "Jerusalém e o templo são destruídos pelos babilônios.")
s("Jer", 39, 39, "A queda de Jerusalém (relato de Jeremias).")
s("Jer", 52, 52, "Resumo histórico da queda de Jerusalém.")
s("2Ch", 36, 36, "Os últimos reis de Judá, a destruição de Jerusalém e o decreto de Ciro.")
s("Lam", 1, 5, "Lamentos sobre a destruição de Jerusalém, com esperança na misericórdia de Jeová.")
s("Oba", 1, 1, "Julgamento contra Edom por se alegrar com a queda de Judá.",
  "A data de Obadias é debatida; colocado junto à queda de Jerusalém.")
ps([137, 74, 79], "Lamentos pela destruição do templo e de Jerusalém.",
   "Assunto indica o tempo depois da destruição de Jerusalém; posição aproximada.")
s("Jer", 40, 44, "Gedalias governa, é assassinado e um grupo foge para o Egito levando Jeremias.")
s("Eze", 25, 32, "Mensagens contra as nações vizinhas, Tiro e Egito.", "Datas variadas; posição aproximada.")
s("Eze", 33, 39, "A notícia da queda de Jerusalém, o pastor prometido e a visão dos ossos secos.")
s("Dan", 3, 4, "A estátua de ouro e a fornalha; o sonho da árvore e a humilhação de Nabucodonosor.",
  "Época aproximada.")
s("Eze", 40, 48, "A visão do templo, da adoração restaurada e da terra repartida.",
  "Ezequiel 40:1 indica o 25.º ano do exílio.")
ps([44, 89, 102], "Orações de quem sofre longe de Sião e pede que Deus se lembre do pacto com Davi.",
   "Assunto sugere o tempo do exílio; posição aproximada.")
s("Dan", 7, 8, "Visões dos quatro animais, do Filho do homem e do carneiro e do bode.",
  "Daniel 7:1 e 8:1 indicam o reinado de Belsazar.")
s("Dan", 5, 5, "A escrita na parede e a queda de Babilônia.")
s("Dan", 6, 6, "Daniel na cova dos leões.")
s("Dan", 9, 9, "A oração de Daniel e a profecia das 70 semanas.", "Daniel 9:1 indica o 1.º ano de Dario.")

era("retorno")
s("Ezr", 1, 3, "Ciro decreta o retorno; os judeus voltam, erguem o altar e lançam o alicerce do templo.")
ps([126, 85, 107], "Alegria pelo retorno dos cativos e louvor a Jeová por ajuntar seu povo.",
   "Assunto sugere o retorno do exílio; posição aproximada.")
s("Dan", 10, 12, "A visão do rei do norte e do rei do sul.", "Daniel 10:1 indica o 3.º ano de Ciro.")
s("Ezr", 4, 4, "A oposição à reconstrução.",
  "Parte do capítulo resume oposição de épocas posteriores; posição aproximada.")
s("Hag", 1, 2, "Ageu incentiva o povo a terminar o templo.", "Ageu 1:1 indica o 2.º ano de Dario.")
s("Zec", 1, 8, "As visões noturnas de Zacarias e o incentivo a reconstruir.", "Zacarias 1:1 e 7:1 indicam a época.")
s("Ezr", 5, 6, "A obra recomeça, o templo é concluído e a Páscoa é celebrada.")
ps([111, 112, 113, 114, 115, 116, 117, 118], "Salmos de aleluia e de louvor pelos feitos de Jeová.",
   "Época incerta; colocados junto à Páscoa do templo reconstruído.")
s("Zec", 9, 14, "Profecias sobre o Rei humilde, o pastor rejeitado e o dia de Jeová.",
  "Provavelmente escritos mais tarde; posição aproximada.")
s("Est", 1, 10, "Ester se torna rainha e, com Mordecai, salva os judeus da trama de Hamã.",
  "Reinado de Assuero, entre a conclusão do templo e a chegada de Esdras.")
s("Ezr", 7, 10, "Esdras chega a Jerusalém e trata dos casamentos com estrangeiras.")
ps([n for n in range(120, 135) if n != 126], "Cânticos das subidas, cantados por quem subia a Jerusalém para adorar.",
   "Coleção de várias épocas (alguns de Davi e um de Salomão; o 126 foi lido junto ao retorno); posição aproximada.")
s("Neh", 1, 7, "Neemias volta a Jerusalém e reconstrói as muralhas apesar da oposição.")
s("Neh", 8, 10, "A Lei é lida ao povo, a Festividade das Barracas e o compromisso renovado.")
s("Psa", 119, 119, "Salmo sobre o amor à palavra e às leis de Jeová.",
  "Autor e época incertos; colocado junto à leitura da Lei.")
s("Neh", 11, 12, "Jerusalém é repovoada e as muralhas são inauguradas.")
ps([135, 136, 146, 147, 148, 149, 150], "Salmos de louvor: Jeová reconstrói Jerusalém; tudo o que respira louve a Jah.",
   "Época incerta; colocados junto à inauguração das muralhas.")
s("Neh", 13, 13, "As reformas finais de Neemias.")
s("Mal", 1, 4, "Malaquias corrige sacerdotes e povo e anuncia o mensageiro que viria.",
  "Provavelmente depois de Neemias 13; posição aproximada.")

era("jesus")
s("Luk", 1, 1, "Os nascimentos de João Batista e de Jesus são anunciados.", N_EVANG)
s("Mat", 1, 1, "A genealogia de Jesus e o anjo fala com José.", N_EVANG)
s("Luk", 2, 2, "O nascimento de Jesus em Belém e Jesus aos 12 anos no templo.", N_EVANG)
s("Mat", 2, 2, "Os astrólogos, a fuga para o Egito e a volta a Nazaré.", N_EVANG)
s("Mat", 3, 3, "João Batista prega e batiza Jesus.", N_EVANG)
s("Luk", 3, 3, "O ministério de João, o batismo de Jesus e sua genealogia.", N_EVANG)
s("Mat", 4, 4, "Jesus é tentado pelo Diabo e começa a pregar.", N_EVANG)
s("Joh", 1, 4, "A Palavra; os primeiros discípulos, o casamento em Caná, Nicodemos e a samaritana.", N_EVANG)
s("Luk", 4, 4, "A tentação; Jesus é rejeitado em Nazaré e cura em Cafarnaum.", N_EVANG)
s("Mar", 1, 1, "O início do ministério na Galileia e os primeiros milagres.", N_EVANG)
s("Luk", 5, 5, "A pesca milagrosa, a cura de um leproso e o chamado de Levi.", N_EVANG)
s("Mar", 2, 2, "A cura do paralítico e perguntas sobre o sábado.", N_EVANG)
s("Joh", 5, 5, "Uma cura no sábado em Jerusalém e a autoridade do Filho.", N_EVANG)
s("Mar", 3, 3, "Jesus escolhe os 12 apóstolos.", N_EVANG)
s("Luk", 6, 6, "A escolha dos apóstolos e o sermão na planície.", N_EVANG)
s("Mat", 5, 7, "O Sermão do Monte.", N_EVANG)
s("Mat", 8, 8, "Curas e o poder de Jesus sobre o vento e os demônios.", N_EVANG)
s("Luk", 7, 7, "O servo do oficial, a ressurreição em Naim e a mulher que unge os pés de Jesus.", N_EVANG)
s("Mat", 11, 12, "A pergunta de João Batista, o descanso oferecido por Jesus e controvérsias com os fariseus.", N_EVANG)
s("Luk", 8, 8, "Mulheres que acompanham Jesus, ilustrações e milagres.", N_EVANG)
s("Mar", 4, 4, "Ilustrações do Reino e a calmaria da tempestade.", N_EVANG)
s("Mat", 13, 13, "Ilustrações do Reino.", N_EVANG)
s("Mar", 5, 5, "O homem endemoninhado, a mulher curada e a filha de Jairo.", N_EVANG)
s("Mat", 9, 10, "Mais curas e o envio dos 12 apóstolos para pregar.", N_EVANG)
s("Mat", 14, 14, "A morte de João Batista, a alimentação de 5 mil e Jesus anda sobre a água.", N_EVANG)
s("Mar", 6, 6, "Rejeição em Nazaré, o envio dos 12 e a alimentação de 5 mil.", N_EVANG)
s("Joh", 6, 6, "O pão da vida; muitos discípulos deixam Jesus.", N_EVANG)
s("Mat", 15, 15, "Tradições humanas e a fé da mulher fenícia.", N_EVANG)
s("Mar", 7, 7, "O que torna alguém impuro e curas na região de Tiro e Decápolis.", N_EVANG)
s("Mat", 16, 16, "Pedro reconhece Jesus como o Cristo; Jesus fala de sua morte.", N_EVANG)
s("Mar", 8, 8, "A alimentação de 4 mil e a confissão de Pedro.", N_EVANG)
s("Luk", 9, 9, "O envio dos 12, a transfiguração e o custo de seguir Jesus.", N_EVANG)
s("Mat", 17, 17, "A transfiguração e a cura do menino.", N_EVANG)
s("Mar", 9, 9, "A transfiguração e quem é o maior.", N_EVANG)
s("Mat", 18, 18, "Humildade, a ovelha perdida e o perdão.", N_EVANG)
s("Joh", 7, 10, "Jesus na Festividade das Barracas, a cura do cego e o bom pastor.", N_EVANG)
s("Luk", 10, 13, "O envio dos 70, o bom samaritano, a oração-modelo e avisos sobre a ganância.", N_EVANG)
s("Luk", 14, 17, "Ilustrações do banquete, da ovelha e do filho perdidos e do rico e Lázaro.", N_EVANG)
s("Joh", 11, 11, "A ressurreição de Lázaro.", N_EVANG)
s("Luk", 18, 18, "A viúva persistente, o fariseu e o cobrador de impostos e o jovem rico.", N_EVANG)
s("Mat", 19, 20, "Ensinos sobre casamento, o jovem rico e os trabalhadores na vinha.", N_EVANG)
s("Mar", 10, 10, "Casamento, o jovem rico e a cura de Bartimeu.", N_EVANG)
s("Luk", 19, 19, "Zaqueu, a ilustração das minas e a entrada em Jerusalém.", N_EVANG)
s("Joh", 12, 12, "Maria unge Jesus e a entrada triunfal em Jerusalém.", N_EVANG)
s("Mat", 21, 21, "A entrada em Jerusalém e a purificação do templo.", N_EVANG)
s("Mar", 11, 11, "A entrada em Jerusalém e a figueira amaldiçoada.", N_EVANG)
s("Mat", 22, 22, "O banquete de casamento e as perguntas que tentam pegar Jesus.", N_EVANG)
s("Mar", 12, 12, "Os lavradores maus, o maior mandamento e a oferta da viúva.", N_EVANG)
s("Luk", 20, 20, "A autoridade de Jesus é questionada no templo.", N_EVANG)
s("Mat", 23, 23, "Ais contra os escribas e fariseus.", N_EVANG)
s("Mat", 24, 25, "O sinal da presença de Cristo e as ilustrações das virgens, dos talentos e das ovelhas e cabritos.", N_EVANG)
s("Mar", 13, 13, "O sinal da conclusão do sistema (relato de Marcos).", N_EVANG)
s("Luk", 21, 21, "A oferta da viúva e o sinal dos últimos dias (relato de Lucas).", N_EVANG)
s("Mat", 26, 26, "A última Páscoa, a Ceia do Senhor, o Getsêmani e a prisão de Jesus.", N_EVANG)
s("Mar", 14, 14, "A Ceia do Senhor, a prisão e o julgamento diante do Sinédrio.", N_EVANG)
s("Luk", 22, 22, "A última noite com os apóstolos e a prisão de Jesus.", N_EVANG)
s("Joh", 13, 17, "Jesus lava os pés dos apóstolos, suas últimas instruções e sua oração.", N_EVANG)
s("Mat", 27, 27, "O julgamento diante de Pilatos, a morte e o sepultamento de Jesus.", N_EVANG)
s("Mar", 15, 15, "A morte de Jesus (relato de Marcos).", N_EVANG)
s("Luk", 23, 23, "A morte de Jesus (relato de Lucas).", N_EVANG)
s("Joh", 18, 19, "A prisão, o julgamento e a morte de Jesus (relato de João).", N_EVANG)
s("Mat", 28, 28, "A ressurreição e a ordem de fazer discípulos.", N_EVANG)
s("Mar", 16, 16, "A ressurreição (relato de Marcos).", N_EVANG)
s("Luk", 24, 24, "A ressurreição e a ascensão (relato de Lucas).", N_EVANG)
s("Joh", 20, 21, "Jesus ressuscitado aparece aos discípulos; ‘Apascenta as minhas ovelhinhas’.", N_EVANG)

era("congregacao")
s("Act", 1, 2, "A ascensão de Jesus e o espírito santo derramado no Pentecostes de 33 EC.")
s("Act", 3, 5, "Pedro e João curam um homem e continuam pregando apesar da perseguição.")
s("Act", 6, 8, "Estêvão é morto; Filipe prega em Samaria e ao eunuco etíope.")
s("Act", 9, 9, "Saulo se converte no caminho para Damasco.")
s("Act", 10, 12, "Cornélio, o primeiro gentio; Antioquia; Pedro liberto da prisão.")
s("Act", 13, 14, "A primeira viagem missionária de Paulo e Barnabé.")
s("Act", 15, 15, "A reunião em Jerusalém sobre a circuncisão.")
s("Jas", 1, 5, "Tiago escreve sobre fé com obras, provações e o uso da língua.",
  "Data aproximada; antes de 62 EC.")
s("Gal", 1, 6, "Paulo defende a liberdade cristã em relação à Lei.", "Data aproximada (c. 50–52 EC).")
s("Act", 16, 17, "A segunda viagem: Filipos, Tessalônica, Bereia e Atenas.")
s("Act", 18, 18, "Paulo em Corinto e o início da terceira viagem.")
s("1Th", 1, 5, "Incentivo e a esperança da ressurreição.", "Escrita de Corinto (c. 50 EC).")
s("2Th", 1, 3, "O homem que é contra a lei e o dia de Jeová.", "Escrita de Corinto (c. 51 EC).")
s("Act", 19, 19, "Paulo em Éfeso.")
s("1Co", 1, 16, "Paulo corrige divisões e problemas em Corinto; o amor e a ressurreição.",
  "Escrita de Éfeso (c. 55 EC).")
s("Act", 20, 20, "Paulo na Macedônia e na Grécia; despedida dos anciãos de Éfeso.")
s("2Co", 1, 13, "Paulo defende seu ministério e fala sobre consolo e generosidade.",
  "Escrita da Macedônia (c. 55 EC).")
s("Rom", 1, 16, "Todos pecaram; a declaração de justos pela fé e a vida cristã.",
  "Escrita de Corinto (c. 56 EC).")
s("Act", 21, 23, "Paulo é preso em Jerusalém e levado a Cesareia.")
s("Act", 24, 26, "Paulo se defende diante de Félix, Festo e Agripa e apela a César.")
s("Act", 27, 28, "O naufrágio e a chegada de Paulo a Roma.")
s("Eph", 1, 6, "Unidade em Cristo e a armadura de Deus.", "Escrita na prisão em Roma (c. 60–61 EC).")
s("Php", 1, 4, "Alegria e humildade; a paz de Deus.", "Escrita na prisão em Roma (c. 60–61 EC).")
s("Col", 1, 4, "A superioridade de Cristo e a nova personalidade.", "Escrita na prisão em Roma (c. 60–61 EC).")
s("Phm", 1, 1, "Paulo pede a Filêmon que receba de volta Onésimo.", "Escrita na prisão em Roma (c. 60–61 EC).")
s("Heb", 1, 13, "Cristo, o sumo sacerdote superior; a fé dos servos de Deus do passado.",
  "Data aproximada (c. 61 EC).")
s("1Ti", 1, 6, "Instruções a Timóteo sobre a congregação e os anciãos.", "Data aproximada (c. 61–64 EC).")
s("Tit", 1, 3, "Instruções a Tito em Creta.", "Data aproximada (c. 61–64 EC).")
s("1Pe", 1, 5, "Pedro incentiva a perseverar no sofrimento.", "Data aproximada (c. 62–64 EC).")
s("2Pe", 1, 3, "Aviso contra falsos instrutores e os novos céus e nova terra.", "Data aproximada (c. 64 EC).")
s("2Ti", 1, 4, "A última carta de Paulo antes de morrer.", "Data aproximada (c. 65 EC).")

era("final")
s("Jud", 1, 1, "Judas pede que se lute arduamente pela fé.", "Data aproximada (c. 65 EC).")
s("Rev", 1, 3, "João vê o Cristo glorificado e recebe mensagens às sete congregações.",
  "Escrito c. 96 EC; mantido no fim, como pedido.")
s("Rev", 4, 11, "O trono de Deus, o rolo selado, os sete selos e as trombetas.", "Escrito c. 96 EC.")
s("Rev", 12, 16, "A guerra no céu, as feras e as sete taças.", "Escrito c. 96 EC.")
s("Rev", 17, 19, "Babilônia, a Grande, é julgada; o casamento do Cordeiro.", "Escrito c. 96 EC.")
s("1Jo", 1, 5, "Andar na luz e amar uns aos outros.",
  "Escrita c. 98 EC, depois do Apocalipse; lida aqui, antes dos capítulos finais do Apocalipse.")
s("2Jo", 1, 1, "Aviso contra enganadores.", "Escrita c. 98 EC.")
s("3Jo", 1, 1, "Elogio à hospitalidade de Gaio.", "Escrita c. 98 EC.")
s("Rev", 20, 22, "O Reino de mil anos, o julgamento final e a Nova Jerusalém.", "Escrito c. 96 EC; o plano termina com ele.")

# ---------------------------------------------------------------- linha do tempo
# (título, período, personagens, livros, referência principal "livro:cap", época)
TIMELINE = [
    ("A criação", "Antes de 4026 AEC", "Adão, Eva", "Gênesis", "Gen:1", "criacao"),
    ("A rebelião no Éden", "Depois de 4026 AEC", "Adão, Eva, Caim, Abel", "Gênesis", "Gen:3", "criacao"),
    ("O Dilúvio", "2370 AEC", "Noé e sua família", "Gênesis", "Gen:7", "criacao"),
    ("A torre de Babel", "Depois de 2370 AEC", "Ninrode", "Gênesis", "Gen:11", "criacao"),
    ("Abrão é chamado e vai para Canaã", "1943 AEC", "Abraão, Sara, Ló", "Gênesis", "Gen:12", "patriarcas"),
    ("Nascimento de Isaque", "1918 AEC", "Abraão, Sara, Isaque", "Gênesis", "Gen:21", "patriarcas"),
    ("Jacó e seus 12 filhos", "c. 1781–1750 AEC", "Jacó, Raquel, Lia", "Gênesis", "Gen:29", "patriarcas"),
    ("José no Egito", "c. 1750–1657 AEC", "José", "Gênesis", "Gen:37", "patriarcas"),
    ("A prova de Jó", "Entre 1657 e 1473 AEC (aprox.)", "Jó", "Jó", "Job:1", "jo"),
    ("O Êxodo e a primeira Páscoa", "1513 AEC", "Moisés, Arão", "Êxodo", "Exo:12", "exodo"),
    ("O pacto da Lei no Sinai", "1513 AEC", "Moisés", "Êxodo, Levítico", "Exo:20", "exodo"),
    ("Os 40 anos no deserto", "1513–1473 AEC", "Moisés, Josué, Calebe", "Números, Deuteronômio", "Num:14", "exodo"),
    ("Entrada na Terra Prometida", "1473 AEC", "Josué, Raabe", "Josué", "Jos:3", "conquista"),
    ("Os juízes", "c. 1450–1117 AEC", "Débora, Gideão, Jefté, Sansão", "Juízes, Rute", "Jdg:4", "conquista"),
    ("Saul é ungido rei", "1117 AEC", "Samuel, Saul", "1 Samuel", "1Sa:10", "saul"),
    ("Davi vence Golias", "Reinado de Saul (aprox.)", "Davi, Golias", "1 Samuel, Salmos", "1Sa:17", "saul"),
    ("Davi se torna rei", "1077 AEC", "Davi", "2 Samuel, 1 Crônicas", "2Sa:2", "davi"),
    ("O pacto do Reino com Davi", "Reinado de Davi", "Davi, Natã", "2 Samuel, 1 Crônicas, Salmos", "2Sa:7", "davi"),
    ("Salomão dedica o templo", "1026 AEC", "Salomão", "1 Reis, 2 Crônicas", "1Ki:8", "salomao"),
    ("O reino se divide", "997 AEC", "Roboão, Jeroboão", "1 Reis, 2 Crônicas", "1Ki:12", "dividido"),
    ("Elias no monte Carmelo", "Reinado de Acabe", "Elias, Acabe, Jezabel", "1 Reis", "1Ki:18", "dividido"),
    ("Eliseu sucede Elias", "Século 10 AEC", "Eliseu", "2 Reis", "2Ki:2", "dividido"),
    ("Jonas em Nínive", "Reinado de Jeroboão II", "Jonas", "Jonas", "Jon:3", "dividido"),
    ("A queda de Samaria", "740 AEC", "Oseias (rei)", "2 Reis", "2Ki:17", "dividido"),
    ("Livramento de Jerusalém", "732 AEC", "Ezequias, Isaías, Senaqueribe", "2 Reis, Isaías", "2Ki:19", "juda"),
    ("As reformas de Josias", "c. 642 AEC", "Josias, Jeremias", "2 Reis, 2 Crônicas", "2Ki:22", "juda"),
    ("Daniel levado para Babilônia", "617 AEC", "Daniel, Nabucodonosor", "Daniel", "Dan:1", "juda"),
    ("Destruição de Jerusalém", "607 AEC", "Zedequias, Jeremias", "2 Reis, Jeremias, Lamentações", "2Ki:25", "exilio"),
    ("Ezequiel no exílio", "613–591 AEC", "Ezequiel", "Ezequiel", "Eze:1", "exilio"),
    ("A queda de Babilônia", "539 AEC", "Daniel, Belsazar, Ciro", "Daniel", "Dan:5", "exilio"),
    ("O retorno dos judeus", "537 AEC", "Zorobabel, Josué", "Esdras", "Ezr:1", "retorno"),
    ("O templo é reconstruído", "515 AEC", "Ageu, Zacarias", "Esdras, Ageu, Zacarias", "Ezr:6", "retorno"),
    ("Ester salva seu povo", "Reinado de Assuero", "Ester, Mordecai, Hamã", "Ester", "Est:4", "retorno"),
    ("As muralhas são reconstruídas", "455 AEC", "Neemias, Esdras", "Neemias", "Neh:6", "retorno"),
    ("Nascimento de Jesus", "2 AEC", "Jesus, Maria, José", "Mateus, Lucas", "Luk:2", "jesus"),
    ("Batismo de Jesus", "29 EC", "Jesus, João Batista", "Os quatro Evangelhos", "Mat:3", "jesus"),
    ("O Sermão do Monte", "31 EC (aprox.)", "Jesus, discípulos", "Mateus", "Mat:5", "jesus"),
    ("Morte e ressurreição de Jesus", "33 EC", "Jesus, apóstolos", "Os quatro Evangelhos", "Mat:27", "jesus"),
    ("Pentecostes e a congregação cristã", "33 EC", "Pedro, apóstolos", "Atos", "Act:2", "congregacao"),
    ("Conversão de Saulo", "c. 34 EC", "Saulo (Paulo), Ananias", "Atos", "Act:9", "congregacao"),
    ("Viagens missionárias de Paulo", "c. 47–56 EC", "Paulo, Barnabé, Silas, Timóteo", "Atos e cartas", "Act:13", "congregacao"),
    ("Paulo em Roma", "c. 59–61 EC", "Paulo, Lucas", "Atos, cartas da prisão", "Act:28", "congregacao"),
    ("O Apocalipse dado a João", "c. 96 EC", "João", "Apocalipse", "Rev:1", "final"),
]

# ---------------------------------------------------------------- montagem


def chapters_in_order():
    seq = []  # (book, chap, seg_index, era)
    segs = []
    cur_era = None
    for item in P:
        if item[0] == "ERA":
            cur_era = item[1]
            continue
        book, cs, resumo, nota = item
        if book not in BOOK:
            raise SystemExit(f"Livro desconhecido: {book}")
        if not cs or not all(1 <= c <= BOOK[book][2] for c in cs):
            raise SystemExit(f"Intervalo inválido: {book} {cs}")
        idx = len(segs)
        segs.append({"b": book, "cs": cs, "t": resumo, "n": nota, "e": cur_era})
        for c in cs:
            seq.append((book, c, idx, cur_era))
    return seq, segs


def validate(seq):
    expected = {(k, c) for k, _, n, _ in BOOKS for c in range(1, n + 1)}
    counts = Counter((b, c) for b, c, _, _ in seq)
    dup = sorted(k for k, v in counts.items() if v > 1)
    missing = sorted(expected - set(counts))
    extra = sorted(set(counts) - expected)
    return {
        "esperados": len(expected),
        "no_plano": len(seq),
        "distintos": len(counts),
        "repetidos": [f"{BOOK[b][1]} {c}" for b, c in dup],
        "faltando": [f"{BOOK[b][1]} {c}" for b, c in missing],
        "invalidos": [f"{b} {c}" for b, c in extra],
    }


def split_days(seq, days=365, sizes=(3, 4)):
    """Programação dinâmica: divide seq em `days` dias com tamanhos em `sizes`,
    minimizando o custo de cortar trechos ao meio (cortes em trechos curtos
    custam mais) e de misturar épocas no mesmo dia."""
    n = len(seq)
    seg_len = Counter(s for _, _, s, _ in seq)

    def cut_cost(i):  # custo de um dia terminar logo antes de seq[i]
        if i == 0 or i == n:
            return 0
        prev, cur = seq[i - 1], seq[i]
        if prev[2] != cur[2]:
            return 0  # quebra natural entre trechos
        L = seg_len[cur[2]]
        return 1 + 6 / L  # cortar trecho curto é pior

    def day_cost(i, j):  # dia com seq[i:j]
        eras = {seq[k][3] for k in range(i, j)}
        return 0.8 * (len(eras) - 1)

    INF = float("inf")
    # best[d][i] = custo mínimo para cobrir seq[:i] em d dias
    best = [[INF] * (n + 1) for _ in range(days + 1)]
    prev = [[-1] * (n + 1) for _ in range(days + 1)]
    best[0][0] = 0
    for d in range(1, days + 1):
        lo = d * min(sizes)
        hi = min(n, d * max(sizes))
        for i in range(lo, hi + 1):
            cc = cut_cost(i)
            for sz in sizes:
                j = i - sz
                if j < 0 or best[d - 1][j] == INF:
                    continue
                v = best[d - 1][j] + cc + day_cost(j, i)
                if v < best[d][i]:
                    best[d][i] = v
                    prev[d][i] = j
    if best[days][n] == INF:
        raise SystemExit("Não foi possível dividir em dias de 3–4 capítulos.")
    bounds = []
    i = n
    for d in range(days, 0, -1):
        j = prev[d][i]
        bounds.append((j, i))
        i = j
    bounds.reverse()
    return bounds, best[days][n]


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    seq, segs = chapters_in_order()
    rep = validate(seq)
    ok = (rep["no_plano"] == 1189 and rep["distintos"] == 1189 and not rep["repetidos"]
          and not rep["faltando"] and not rep["invalidos"])
    if not ok:
        print(json.dumps(rep, ensure_ascii=False, indent=2))
        raise SystemExit("Validação falhou.")

    bounds, cost = split_days(seq)
    days = []
    for d, (i, j) in enumerate(bounds, start=1):
        days.append({"d": d, "c": [[seq[k][0], seq[k][1], seq[k][2]] for k in range(i, j)]})

    # validação da divisão em dias
    flat = [(b, c) for day in days for b, c, _ in day["c"]]
    assert flat == [(b, c) for b, c, _, _ in seq]
    sizes = Counter(len(day["c"]) for day in days)
    assert len(days) == 365 and set(sizes) <= {3, 4}

    # timeline: dia em que cada acontecimento é lido
    pos = {}
    for day in days:
        for b, c, _ in day["c"]:
            pos[(b, c)] = day["d"]
    timeline = []
    for t, per, pers, livros, ref, e in TIMELINE:
        b, c = ref.split(":")
        c = int(c)
        if (b, c) not in pos:
            raise SystemExit(f"Referência da linha do tempo inválida: {ref}")
        timeline.append({"t": t, "p": per, "pe": pers, "l": livros, "b": b, "c": c, "d": pos[(b, c)], "e": e})

    cut_inside = sum(1 for (i, j) in bounds[:-1] if j < len(seq) and seq[j - 1][2] == seq[j][2])
    approx_ch = sum(1 for b, c, s_, _ in seq if segs[s_]["n"])

    plan = {
        "books": [{"k": k, "n": nm, "ch": ch, "u": u} for k, nm, ch, u in BOOKS],
        "eras": [{"id": i, "t": t, "p": p, "pe": pe, "r": r} for i, t, p, pe, r in ERAS],
        "segs": segs,
        "days": days,
        "timeline": timeline,
    }
    with open(f"{out}/plan.json", "w", encoding="utf-8") as f:
        json.dump(plan, f, ensure_ascii=False, separators=(",", ":"))

    per_book = Counter(b for b, _, _, _ in seq)
    lines = [
        "# Validação do plano Minha Bíblia em 1 Ano",
        "",
        f"- Livros: {len(BOOKS)} (Antigo Testamento 39, Escrituras Gregas 27)",
        f"- Capítulos esperados: {rep['esperados']}",
        f"- Capítulos no plano: {rep['no_plano']} (distintos: {rep['distintos']})",
        f"- Repetidos: {len(rep['repetidos'])} · Faltando: {len(rep['faltando'])} · Inválidos: {len(rep['invalidos'])}",
        f"- Dias: {len(days)} · dias com 3 capítulos: {sizes[3]} · dias com 4 capítulos: {sizes[4]}",
        f"- Trechos (acontecimentos) na ordem histórica: {len(segs)}",
        f"- Capítulos em posição marcada como aproximada: {approx_ch}",
        f"- Dias que começam no meio de um trecho de vários capítulos: {cut_inside}",
        f"- Custo da divisão (quanto menor, menos cortes): {cost:.1f}",
        "",
        "## Capítulos por livro (conferidos com o total de cada livro)",
        "",
    ]
    for k, nm, ch, _ in BOOKS:
        lines.append(f"- {nm}: {per_book[k]}/{ch} {'OK' if per_book[k] == ch else 'ERRO'}")
    with open(f"{out}/VALIDACAO.md", "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines[:11]))


if __name__ == "__main__":
    main()
