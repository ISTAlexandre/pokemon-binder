#!/usr/bin/env python3
"""
Onde vai a carta?

Escreve o nome de um Pokémon (ou o número da Pokédex) e o script diz em que
binder, folha, lado da folha e slot deves meter a carta. As cartas estão
ordenadas pelo número da Pokédex Nacional, a começar no slot 1 da frente da
folha 1 do binder 1.

Uso:
    python binder_pokemon.py              -> abre a janela com as cartas desenhadas
    python binder_pokemon.py --terminal   -> modo interativo só no terminal
    python binder_pokemon.py Charizard    -> uma pesquisa no terminal e sai
    python binder_pokemon.py 150          -> também aceita números
"""

import difflib
import os
import sys
import unicodedata

try:
    import tkinter as tk
except ImportError:          # Python sem Tk, usa-se só o terminal
    tk = None

# --------------------------------------------------------------------------
# Configuração dos binders (muda aqui se mudares de binder)
# --------------------------------------------------------------------------
NUM_BINDERS = 2
FOLHAS_POR_BINDER = 20
SLOTS_POR_PAGINA = 9       # grelha 3x3
COLUNAS = 3
PAGINAS_POR_FOLHA = 2      # 2 = folha com frente e verso | 1 = só um lado

SLOTS_POR_FOLHA = SLOTS_POR_PAGINA * PAGINAS_POR_FOLHA
SLOTS_POR_BINDER = SLOTS_POR_FOLHA * FOLHAS_POR_BINDER
PAGINAS_POR_BINDER = FOLHAS_POR_BINDER * PAGINAS_POR_FOLHA
CAPACIDADE = SLOTS_POR_BINDER * NUM_BINDERS

# --------------------------------------------------------------------------
# Pokédex Nacional (#1 Bulbasaur ... #1025 Pecharunt)
# --------------------------------------------------------------------------
NOMES = """
Bulbasaur, Ivysaur, Venusaur, Charmander, Charmeleon, Charizard, Squirtle, Wartortle, Blastoise,
Caterpie, Metapod, Butterfree, Weedle, Kakuna, Beedrill, Pidgey, Pidgeotto, Pidgeot, Rattata,
Raticate, Spearow, Fearow, Ekans, Arbok, Pikachu, Raichu, Sandshrew, Sandslash, Nidoran♀,
Nidorina, Nidoqueen, Nidoran♂, Nidorino, Nidoking, Clefairy, Clefable, Vulpix, Ninetales,
Jigglypuff, Wigglytuff, Zubat, Golbat, Oddish, Gloom, Vileplume, Paras, Parasect, Venonat,
Venomoth, Diglett, Dugtrio, Meowth, Persian, Psyduck, Golduck, Mankey, Primeape, Growlithe,
Arcanine, Poliwag, Poliwhirl, Poliwrath, Abra, Kadabra, Alakazam, Machop, Machoke, Machamp,
Bellsprout, Weepinbell, Victreebel, Tentacool, Tentacruel, Geodude, Graveler, Golem, Ponyta,
Rapidash, Slowpoke, Slowbro, Magnemite, Magneton, Farfetch'd, Doduo, Dodrio, Seel, Dewgong,
Grimer, Muk, Shellder, Cloyster, Gastly, Haunter, Gengar, Onix, Drowzee, Hypno, Krabby, Kingler,
Voltorb, Electrode, Exeggcute, Exeggutor, Cubone, Marowak, Hitmonlee, Hitmonchan, Lickitung,
Koffing, Weezing, Rhyhorn, Rhydon, Chansey, Tangela, Kangaskhan, Horsea, Seadra, Goldeen,
Seaking, Staryu, Starmie, Mr. Mime, Scyther, Jynx, Electabuzz, Magmar, Pinsir, Tauros, Magikarp,
Gyarados, Lapras, Ditto, Eevee, Vaporeon, Jolteon, Flareon, Porygon, Omanyte, Omastar, Kabuto,
Kabutops, Aerodactyl, Snorlax, Articuno, Zapdos, Moltres, Dratini, Dragonair, Dragonite, Mewtwo,
Mew, Chikorita, Bayleef, Meganium, Cyndaquil, Quilava, Typhlosion, Totodile, Croconaw,
Feraligatr, Sentret, Furret, Hoothoot, Noctowl, Ledyba, Ledian, Spinarak, Ariados, Crobat,
Chinchou, Lanturn, Pichu, Cleffa, Igglybuff, Togepi, Togetic, Natu, Xatu, Mareep, Flaaffy,
Ampharos, Bellossom, Marill, Azumarill, Sudowoodo, Politoed, Hoppip, Skiploom, Jumpluff, Aipom,
Sunkern, Sunflora, Yanma, Wooper, Quagsire, Espeon, Umbreon, Murkrow, Slowking, Misdreavus,
Unown, Wobbuffet, Girafarig, Pineco, Forretress, Dunsparce, Gligar, Steelix, Snubbull, Granbull,
Qwilfish, Scizor, Shuckle, Heracross, Sneasel, Teddiursa, Ursaring, Slugma, Magcargo, Swinub,
Piloswine, Corsola, Remoraid, Octillery, Delibird, Mantine, Skarmory, Houndour, Houndoom,
Kingdra, Phanpy, Donphan, Porygon2, Stantler, Smeargle, Tyrogue, Hitmontop, Smoochum, Elekid,
Magby, Miltank, Blissey, Raikou, Entei, Suicune, Larvitar, Pupitar, Tyranitar, Lugia, Ho-Oh,
Celebi, Treecko, Grovyle, Sceptile, Torchic, Combusken, Blaziken, Mudkip, Marshtomp, Swampert,
Poochyena, Mightyena, Zigzagoon, Linoone, Wurmple, Silcoon, Beautifly, Cascoon, Dustox, Lotad,
Lombre, Ludicolo, Seedot, Nuzleaf, Shiftry, Taillow, Swellow, Wingull, Pelipper, Ralts, Kirlia,
Gardevoir, Surskit, Masquerain, Shroomish, Breloom, Slakoth, Vigoroth, Slaking, Nincada,
Ninjask, Shedinja, Whismur, Loudred, Exploud, Makuhita, Hariyama, Azurill, Nosepass, Skitty,
Delcatty, Sableye, Mawile, Aron, Lairon, Aggron, Meditite, Medicham, Electrike, Manectric,
Plusle, Minun, Volbeat, Illumise, Roselia, Gulpin, Swalot, Carvanha, Sharpedo, Wailmer, Wailord,
Numel, Camerupt, Torkoal, Spoink, Grumpig, Spinda, Trapinch, Vibrava, Flygon, Cacnea, Cacturne,
Swablu, Altaria, Zangoose, Seviper, Lunatone, Solrock, Barboach, Whiscash, Corphish, Crawdaunt,
Baltoy, Claydol, Lileep, Cradily, Anorith, Armaldo, Feebas, Milotic, Castform, Kecleon, Shuppet,
Banette, Duskull, Dusclops, Tropius, Chimecho, Absol, Wynaut, Snorunt, Glalie, Spheal, Sealeo,
Walrein, Clamperl, Huntail, Gorebyss, Relicanth, Luvdisc, Bagon, Shelgon, Salamence, Beldum,
Metang, Metagross, Regirock, Regice, Registeel, Latias, Latios, Kyogre, Groudon, Rayquaza,
Jirachi, Deoxys, Turtwig, Grotle, Torterra, Chimchar, Monferno, Infernape, Piplup, Prinplup,
Empoleon, Starly, Staravia, Staraptor, Bidoof, Bibarel, Kricketot, Kricketune, Shinx, Luxio,
Luxray, Budew, Roserade, Cranidos, Rampardos, Shieldon, Bastiodon, Burmy, Wormadam, Mothim,
Combee, Vespiquen, Pachirisu, Buizel, Floatzel, Cherubi, Cherrim, Shellos, Gastrodon, Ambipom,
Drifloon, Drifblim, Buneary, Lopunny, Mismagius, Honchkrow, Glameow, Purugly, Chingling, Stunky,
Skuntank, Bronzor, Bronzong, Bonsly, Mime Jr., Happiny, Chatot, Spiritomb, Gible, Gabite,
Garchomp, Munchlax, Riolu, Lucario, Hippopotas, Hippowdon, Skorupi, Drapion, Croagunk,
Toxicroak, Carnivine, Finneon, Lumineon, Mantyke, Snover, Abomasnow, Weavile, Magnezone,
Lickilicky, Rhyperior, Tangrowth, Electivire, Magmortar, Togekiss, Yanmega, Leafeon, Glaceon,
Gliscor, Mamoswine, Porygon-Z, Gallade, Probopass, Dusknoir, Froslass, Rotom, Uxie, Mesprit,
Azelf, Dialga, Palkia, Heatran, Regigigas, Giratina, Cresselia, Phione, Manaphy, Darkrai,
Shaymin, Arceus, Victini, Snivy, Servine, Serperior, Tepig, Pignite, Emboar, Oshawott, Dewott,
Samurott, Patrat, Watchog, Lillipup, Herdier, Stoutland, Purrloin, Liepard, Pansage, Simisage,
Pansear, Simisear, Panpour, Simipour, Munna, Musharna, Pidove, Tranquill, Unfezant, Blitzle,
Zebstrika, Roggenrola, Boldore, Gigalith, Woobat, Swoobat, Drilbur, Excadrill, Audino, Timburr,
Gurdurr, Conkeldurr, Tympole, Palpitoad, Seismitoad, Throh, Sawk, Sewaddle, Swadloon, Leavanny,
Venipede, Whirlipede, Scolipede, Cottonee, Whimsicott, Petilil, Lilligant, Basculin, Sandile,
Krokorok, Krookodile, Darumaka, Darmanitan, Maractus, Dwebble, Crustle, Scraggy, Scrafty,
Sigilyph, Yamask, Cofagrigus, Tirtouga, Carracosta, Archen, Archeops, Trubbish, Garbodor, Zorua,
Zoroark, Minccino, Cinccino, Gothita, Gothorita, Gothitelle, Solosis, Duosion, Reuniclus,
Ducklett, Swanna, Vanillite, Vanillish, Vanilluxe, Deerling, Sawsbuck, Emolga, Karrablast,
Escavalier, Foongus, Amoonguss, Frillish, Jellicent, Alomomola, Joltik, Galvantula, Ferroseed,
Ferrothorn, Klink, Klang, Klinklang, Tynamo, Eelektrik, Eelektross, Elgyem, Beheeyem, Litwick,
Lampent, Chandelure, Axew, Fraxure, Haxorus, Cubchoo, Beartic, Cryogonal, Shelmet, Accelgor,
Stunfisk, Mienfoo, Mienshao, Druddigon, Golett, Golurk, Pawniard, Bisharp, Bouffalant, Rufflet,
Braviary, Vullaby, Mandibuzz, Heatmor, Durant, Deino, Zweilous, Hydreigon, Larvesta, Volcarona,
Cobalion, Terrakion, Virizion, Tornadus, Thundurus, Reshiram, Zekrom, Landorus, Kyurem, Keldeo,
Meloetta, Genesect, Chespin, Quilladin, Chesnaught, Fennekin, Braixen, Delphox, Froakie,
Frogadier, Greninja, Bunnelby, Diggersby, Fletchling, Fletchinder, Talonflame, Scatterbug,
Spewpa, Vivillon, Litleo, Pyroar, Flabébé, Floette, Florges, Skiddo, Gogoat, Pancham, Pangoro,
Furfrou, Espurr, Meowstic, Honedge, Doublade, Aegislash, Spritzee, Aromatisse, Swirlix,
Slurpuff, Inkay, Malamar, Binacle, Barbaracle, Skrelp, Dragalge, Clauncher, Clawitzer,
Helioptile, Heliolisk, Tyrunt, Tyrantrum, Amaura, Aurorus, Sylveon, Hawlucha, Dedenne, Carbink,
Goomy, Sliggoo, Goodra, Klefki, Phantump, Trevenant, Pumpkaboo, Gourgeist, Bergmite, Avalugg,
Noibat, Noivern, Xerneas, Yveltal, Zygarde, Diancie, Hoopa, Volcanion, Rowlet, Dartrix,
Decidueye, Litten, Torracat, Incineroar, Popplio, Brionne, Primarina, Pikipek, Trumbeak,
Toucannon, Yungoos, Gumshoos, Grubbin, Charjabug, Vikavolt, Crabrawler, Crabominable, Oricorio,
Cutiefly, Ribombee, Rockruff, Lycanroc, Wishiwashi, Mareanie, Toxapex, Mudbray, Mudsdale,
Dewpider, Araquanid, Fomantis, Lurantis, Morelull, Shiinotic, Salandit, Salazzle, Stufful,
Bewear, Bounsweet, Steenee, Tsareena, Comfey, Oranguru, Passimian, Wimpod, Golisopod, Sandygast,
Palossand, Pyukumuku, Type: Null, Silvally, Minior, Komala, Turtonator, Togedemaru, Mimikyu,
Bruxish, Drampa, Dhelmise, Jangmo-o, Hakamo-o, Kommo-o, Tapu Koko, Tapu Lele, Tapu Bulu, Tapu
Fini, Cosmog, Cosmoem, Solgaleo, Lunala, Nihilego, Buzzwole, Pheromosa, Xurkitree, Celesteela,
Kartana, Guzzlord, Necrozma, Magearna, Marshadow, Poipole, Naganadel, Stakataka, Blacephalon,
Zeraora, Meltan, Melmetal, Grookey, Thwackey, Rillaboom, Scorbunny, Raboot, Cinderace, Sobble,
Drizzile, Inteleon, Skwovet, Greedent, Rookidee, Corvisquire, Corviknight, Blipbug, Dottler,
Orbeetle, Nickit, Thievul, Gossifleur, Eldegoss, Wooloo, Dubwool, Chewtle, Drednaw, Yamper,
Boltund, Rolycoly, Carkol, Coalossal, Applin, Flapple, Appletun, Silicobra, Sandaconda,
Cramorant, Arrokuda, Barraskewda, Toxel, Toxtricity, Sizzlipede, Centiskorch, Clobbopus,
Grapploct, Sinistea, Polteageist, Hatenna, Hattrem, Hatterene, Impidimp, Morgrem, Grimmsnarl,
Obstagoon, Perrserker, Cursola, Sirfetch'd, Mr. Rime, Runerigus, Milcery, Alcremie, Falinks,
Pincurchin, Snom, Frosmoth, Stonjourner, Eiscue, Indeedee, Morpeko, Cufant, Copperajah,
Dracozolt, Arctozolt, Dracovish, Arctovish, Duraludon, Dreepy, Drakloak, Dragapult, Zacian,
Zamazenta, Eternatus, Kubfu, Urshifu, Zarude, Regieleki, Regidrago, Glastrier, Spectrier,
Calyrex, Wyrdeer, Kleavor, Ursaluna, Basculegion, Sneasler, Overqwil, Enamorus, Sprigatito,
Floragato, Meowscarada, Fuecoco, Crocalor, Skeledirge, Quaxly, Quaxwell, Quaquaval, Lechonk,
Oinkologne, Tarountula, Spidops, Nymble, Lokix, Pawmi, Pawmo, Pawmot, Tandemaus, Maushold,
Fidough, Dachsbun, Smoliv, Dolliv, Arboliva, Squawkabilly, Nacli, Naclstack, Garganacl,
Charcadet, Armarouge, Ceruledge, Tadbulb, Bellibolt, Wattrel, Kilowattrel, Maschiff, Mabosstiff,
Shroodle, Grafaiai, Bramblin, Brambleghast, Toedscool, Toedscruel, Klawf, Capsakid, Scovillain,
Rellor, Rabsca, Flittle, Espathra, Tinkatink, Tinkatuff, Tinkaton, Wiglett, Wugtrio, Bombirdier,
Finizen, Palafin, Varoom, Revavroom, Cyclizar, Orthworm, Glimmet, Glimmora, Greavard,
Houndstone, Flamigo, Cetoddle, Cetitan, Veluza, Dondozo, Tatsugiri, Annihilape, Clodsire,
Farigiraf, Dudunsparce, Kingambit, Great Tusk, Scream Tail, Brute Bonnet, Flutter Mane, Slither
Wing, Sandy Shocks, Iron Treads, Iron Bundle, Iron Hands, Iron Jugulis, Iron Moth, Iron Thorns,
Frigibax, Arctibax, Baxcalibur, Gimmighoul, Gholdengo, Wo-Chien, Chien-Pao, Ting-Lu, Chi-Yu,
Roaring Moon, Iron Valiant, Koraidon, Miraidon, Walking Wake, Iron Leaves, Dipplin,
Poltchageist, Sinistcha, Okidogi, Munkidori, Fezandipiti, Ogerpon, Archaludon, Hydrapple,
Gouging Fire, Raging Bolt, Iron Boulder, Iron Crown, Terapagos, Pecharunt
"""

POKEMON = [n.strip() for n in " ".join(NOMES.strip().splitlines()).split(",")]


def normalizar(texto):
    """Minúsculas, sem acentos, espaços nem pontuação ("Mr. Mime" -> "mrmime")."""
    texto = texto.replace("♀", "f").replace("♂", "m")
    texto = unicodedata.normalize("NFKD", texto)
    return "".join(c for c in texto if c.isascii() and c.isalnum()).lower()


INDICE = {normalizar(nome): num for num, nome in enumerate(POKEMON, start=1)}

# Formas alternativas de escrever alguns nomes
ALIASES = {
    "nidoranfemea": 29, "nidoranfemale": 29,
    "nidoranmacho": 32, "nidoranmale": 32,
    "farfetchd": 83, "sirfetchd": 865,
}


def encontrar(entrada):
    """Devolve (número, sugestões, nota). número é None se não encontrar."""
    texto = entrada.strip().lstrip("#")
    if texto.isdigit():
        num = int(texto)
        if 1 <= num <= len(POKEMON):
            return num, [], None
        return None, [], f"A Pokédex vai de 1 a {len(POKEMON)}."

    chave = normalizar(texto)
    if chave in ALIASES:
        return ALIASES[chave], [], None
    if chave in INDICE:
        return INDICE[chave], [], None

    # Pequenos erros de escrita ("charizar", "pikachuu")
    parecidos = difflib.get_close_matches(chave, INDICE.keys(), n=3, cutoff=0.6)
    if not parecidos:
        return None, [], None
    notas = [difflib.SequenceMatcher(None, chave, p).ratio() for p in parecidos]
    sem_empate = len(notas) == 1 or notas[0] - notas[1] > 0.05
    if notas[0] >= 0.85 and sem_empate:
        num = INDICE[parecidos[0]]
        return num, [], f"(Assumi que querias dizer {POKEMON[num - 1]}.)"
    return None, [POKEMON[INDICE[p] - 1] for p in parecidos], None


def posicao(num):
    """Calcula binder, folha, lado, página e slot para o número da Pokédex."""
    i = num - 1                                   # índice a começar em 0
    binder = i // SLOTS_POR_BINDER + 1
    resto = i % SLOTS_POR_BINDER
    pagina = resto // SLOTS_POR_PAGINA + 1        # página dentro do binder
    folha = resto // SLOTS_POR_FOLHA + 1
    lado = "frente" if (pagina - 1) % PAGINAS_POR_FOLHA == 0 else "verso"
    slot = resto % SLOTS_POR_PAGINA + 1
    linha = (slot - 1) // COLUNAS + 1
    coluna = (slot - 1) % COLUNAS + 1
    return binder, folha, lado, pagina, slot, linha, coluna


def cartas_da_pagina(num, slot):
    """Números da Pokédex das cartas dessa página (None nos slots que ficam vazios)."""
    primeiro = num - (slot - 1)
    ultimo = min(len(POKEMON), CAPACIDADE)
    return [n if n <= ultimo else None
            for n in range(primeiro, primeiro + SLOTS_POR_PAGINA)]


def resumo(num):
    """Texto com binder, folha, lado e slot, em partes."""
    binder, folha, lado, pagina, slot, linha, coluna = posicao(num)
    partes = [f"Binder {binder}", f"Folha {folha}"]
    if PAGINAS_POR_FOLHA == 2:
        sitio = "página da direita" if lado == "frente" else "página da esquerda"
        partes.append(f"{lado.capitalize()} ({sitio})")
    partes.append(f"Slot {slot} (linha {linha}, coluna {coluna})")
    return partes


# ==========================================================================
# Terminal: cartas desenhadas com caracteres
# ==========================================================================
def _cores_ativas():
    if os.environ.get("NO_COLOR") or not sys.stdout.isatty():
        return False
    if os.name == "nt":
        os.system("")            # liga as cores ANSI na consola do Windows
    return True


_COR = _cores_ativas()
AMARELO = "\033[1;30;43m" if _COR else ""     # texto preto em fundo amarelo
CINZA = "\033[90m" if _COR else ""
RESET = "\033[0m" if _COR else ""
LARG = 12                                     # largura interior de cada carta


def carta_terminal(n, slot, destaque):
    """Devolve as linhas de uma carta. A carta certa leva borda dupla e cor."""
    if destaque:
        h, v, cantos = "═", "║", "╔╗╚╝"
    else:
        h, v, cantos = "─", "│", "┌┐└┘"
    if n is None:
        miolo = ["", "", "(vazio)".center(LARG), "", "", ""]
    else:
        nome = POKEMON[n - 1]
        if len(nome) > LARG:
            nome = nome[:LARG - 1] + "…"
        rodape = ">> AQUI <<" if destaque else f"slot {slot}"
        miolo = [f" #{n:04d}", "", nome.center(LARG), "", "", rodape.center(LARG)]
    linhas = [cantos[0] + h * LARG + cantos[1]]
    linhas += [v + m.ljust(LARG) + v for m in miolo]
    linhas.append(cantos[2] + h * LARG + cantos[3])
    cor = AMARELO if destaque else CINZA
    return [cor + l + RESET for l in linhas]


def pagina_terminal(num, slot):
    cartas = cartas_da_pagina(num, slot)
    saida = []
    for l in range(0, SLOTS_POR_PAGINA, COLUNAS):
        fila = [carta_terminal(cartas[i], i + 1, i + 1 == slot)
                for i in range(l, l + COLUNAS)]
        for partes in zip(*fila):
            saida.append("    " + " ".join(partes))
    return "\n".join(saida)


def responder(entrada):
    num, sugestoes, nota = encontrar(entrada)
    if num is None:
        if sugestoes:
            print(f"  Não encontrei \"{entrada}\". Querias dizer {', '.join(sugestoes)}?")
        else:
            print(f"  Não encontrei \"{entrada}\". {nota or ''}".rstrip())
        return

    if nota:
        print(f"  {nota}")
    print(f"\n  #{num:04d} {POKEMON[num - 1]}")

    if num > CAPACIDADE:
        print(f"  Não cabe nos binders. Têm espaço para {CAPACIDADE} cartas "
              f"(até #{CAPACIDADE:04d} {POKEMON[CAPACIDADE - 1]}).\n")
        return

    pagina, slot = posicao(num)[3:5]
    partes = resumo(num)
    print("  " + " | ".join(partes[:-1]))
    print(f"  Página {pagina} de {PAGINAS_POR_BINDER} do binder")
    print(f"  {partes[-1]}\n")
    print(pagina_terminal(num, slot))
    print()


def modo_terminal():
    print(f"Binders: {NUM_BINDERS} x {FOLHAS_POR_BINDER} folhas x "
          f"{SLOTS_POR_FOLHA} slots = {CAPACIDADE} cartas")
    print("Escreve o nome ou número do Pokémon (Enter vazio ou 'sair' para terminar).\n")
    while True:
        try:
            entrada = input("Pokémon > ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not entrada or entrada.lower() in ("sair", "q", "exit"):
            break
        responder(entrada)


# ==========================================================================
# Janela: cartas desenhadas com tkinter (vem com o Python)
# ==========================================================================
FUNDO = "#F7F7F9"
CARTA = "#E9E9EE"
JANELA = "#DCDCE3"
BORDA = "#C4C4CE"
TEXTO = "#1F2430"
TEXTO_SUAVE = "#7A7F8C"
DESTAQUE = "#FFD23F"
JANELA_DESTAQUE = "#FFF3C4"
BORDA_DESTAQUE = "#E08A00"
ERRO = "#B42318"
FONTE = "Helvetica"


def retangulo_arredondado(canvas, x1, y1, x2, y2, r, **opcoes):
    pontos = [x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r, x2, y2 - r, x2, y2,
              x2 - r, y2, x1 + r, y2, x1, y2, x1, y2 - r, x1, y1 + r, x1, y1]
    return canvas.create_polygon(pontos, smooth=True, **opcoes)


class JanelaBinder:
    W, H = 112, 156          # tamanho de cada carta (proporção de uma carta real)
    GAP, PAD = 12, 16

    def __init__(self, raiz):
        self.raiz = raiz
        raiz.title("Onde vai a carta?")
        raiz.configure(bg=FUNDO)
        raiz.resizable(False, False)

        self.largura = 2 * self.PAD + COLUNAS * self.W + (COLUNAS - 1) * self.GAP
        filas = SLOTS_POR_PAGINA // COLUNAS
        altura = 2 * self.PAD + filas * self.H + (filas - 1) * self.GAP

        topo = tk.Frame(raiz, bg=FUNDO)
        topo.pack(fill="x", padx=self.PAD, pady=(self.PAD, 6))
        self.entrada = tk.Entry(topo, font=(FONTE, 14))
        self.entrada.pack(side="left", fill="x", expand=True, ipady=4)
        self.entrada.bind("<Return>", lambda e: self.procurar())
        tk.Button(topo, text="Procurar", command=self.procurar).pack(side="left", padx=(8, 0))

        self.titulo = tk.Label(raiz, text="Escreve o nome ou número de um Pokémon",
                               font=(FONTE, 17, "bold"), bg=FUNDO, fg=TEXTO)
        self.titulo.pack(padx=self.PAD, pady=(6, 0))
        self.detalhe = tk.Label(raiz, text="", font=(FONTE, 11), bg=FUNDO,
                                fg=TEXTO_SUAVE, wraplength=self.largura - 2 * self.PAD)
        self.detalhe.pack(padx=self.PAD)
        self.slot = tk.Label(raiz, text="", font=(FONTE, 14, "bold"), bg=FUNDO, fg=BORDA_DESTAQUE)
        self.slot.pack(padx=self.PAD)
        self.sugestoes = tk.Frame(raiz, bg=FUNDO)
        self.sugestoes.pack(pady=(2, 0))

        self.mapa = tk.Canvas(raiz, width=self.largura, height=74, bg=FUNDO, highlightthickness=0)
        self.mapa.pack(pady=(8, 0))
        self.pagina = tk.Canvas(raiz, width=self.largura, height=altura, bg=FUNDO,
                                highlightthickness=0)
        self.pagina.pack(pady=(0, 8))

        self.desenhar_mapa()
        self.desenhar_pagina()
        self.entrada.focus_set()

    # ---- pesquisa -------------------------------------------------------
    def procurar(self, texto=None):
        if texto is not None:
            self.entrada.delete(0, "end")
            self.entrada.insert(0, texto)
        texto = self.entrada.get().strip()
        for botao in self.sugestoes.winfo_children():
            botao.destroy()
        self.sugestoes.configure(height=1)       # encolhe a zona das sugestões
        if not texto:
            return

        num, sugestoes, nota = encontrar(texto)
        self.entrada.select_range(0, "end")      # escrever a seguir substitui o texto

        if num is None:
            self.titulo.config(text=f"Não encontrei \"{texto}\"", fg=ERRO)
            self.detalhe.config(text=nota or ("Querias dizer..." if sugestoes else ""))
            self.slot.config(text="")
            for s in sugestoes:
                tk.Button(self.sugestoes, text=s,
                          command=lambda s=s: self.procurar(s)).pack(side="left", padx=3)
            self.desenhar_mapa()
            self.desenhar_pagina()
            return

        self.titulo.config(text=f"#{num:04d} {POKEMON[num - 1]}", fg=TEXTO)
        if num > CAPACIDADE:
            self.detalhe.config(text=f"Não cabe nos binders. Há espaço até "
                                     f"#{CAPACIDADE:04d} {POKEMON[CAPACIDADE - 1]}.")
            self.slot.config(text="")
            self.desenhar_mapa()
            self.desenhar_pagina()
            return

        partes = resumo(num)
        self.detalhe.config(text=((nota + "\n") if nota else "") + "  ·  ".join(partes[:-1]))
        self.slot.config(text=partes[-1])
        binder, folha, lado = posicao(num)[:3]
        self.desenhar_mapa(binder, folha, lado)
        self.desenhar_pagina(num)

    # ---- binder, lado e folha ------------------------------------------
    def desenhar_mapa(self, binder=None, folha=None, lado=None):
        c = self.mapa
        c.delete("all")

        def pastilha(x, largura, texto, ativo):
            retangulo_arredondado(c, x, 4, x + largura, 30, 8,
                                  fill=DESTAQUE if ativo else CARTA,
                                  outline=BORDA_DESTAQUE if ativo else BORDA,
                                  width=2 if ativo else 1)
            c.create_text(x + largura / 2, 17, text=texto,
                          font=(FONTE, 10, "bold" if ativo else "normal"),
                          fill=TEXTO if ativo else TEXTO_SUAVE)

        x = self.PAD
        for b in range(1, NUM_BINDERS + 1):
            pastilha(x, 84, f"Binder {b}", b == binder)
            x += 92
        if PAGINAS_POR_FOLHA == 2:
            x = self.largura - self.PAD - 148
            pastilha(x, 70, "Frente", lado == "frente")
            pastilha(x + 78, 70, "Verso", lado == "verso")

        # uma barra com todas as folhas do binder
        util = self.largura - 2 * self.PAD
        espaco = 3
        fw = (util - (FOLHAS_POR_BINDER - 1) * espaco) / FOLHAS_POR_BINDER
        for f in range(1, FOLHAS_POR_BINDER + 1):
            x1 = self.PAD + (f - 1) * (fw + espaco)
            ativo = f == folha
            c.create_rectangle(x1, 40, x1 + fw, 70,
                               fill=DESTAQUE if ativo else CARTA,
                               outline=BORDA_DESTAQUE if ativo else BORDA,
                               width=2 if ativo else 1)
            c.create_text(x1 + fw / 2, 55, text=str(f),
                          font=(FONTE, 8, "bold" if ativo else "normal"),
                          fill=TEXTO if ativo else TEXTO_SUAVE)

    # ---- a página 3x3 -----------------------------------------------------
    def desenhar_pagina(self, num=None):
        c = self.pagina
        c.delete("all")
        if num is None:
            cartas, destaque = [None] * SLOTS_POR_PAGINA, None
        else:
            destaque = posicao(num)[4]
            cartas = cartas_da_pagina(num, destaque)
        for i, n in enumerate(cartas):
            fila, coluna = divmod(i, COLUNAS)
            x = self.PAD + coluna * (self.W + self.GAP)
            y = self.PAD + fila * (self.H + self.GAP)
            self.desenhar_carta(x, y, n, i + 1, i + 1 == destaque)

    def desenhar_carta(self, x, y, n, slot, destaque):
        c, W, H = self.pagina, self.W, self.H
        x2, y2, meio = x + W, y + H, x + W / 2

        if n is None:
            retangulo_arredondado(c, x, y, x2, y2, 10, fill=FUNDO, outline=BORDA, dash=(4, 3))
            c.create_text(meio, y + H / 2, text=f"slot {slot}", font=(FONTE, 10), fill=BORDA)
            return

        if destaque:
            retangulo_arredondado(c, x - 6, y - 6, x2 + 6, y2 + 6, 14,
                                  fill="", outline=BORDA_DESTAQUE, width=3)
            fundo, janela, borda, cor, peso = DESTAQUE, JANELA_DESTAQUE, BORDA_DESTAQUE, TEXTO, "bold"
        else:
            fundo, janela, borda, cor, peso = CARTA, JANELA, BORDA, TEXTO_SUAVE, "normal"

        retangulo_arredondado(c, x, y, x2, y2, 10, fill=fundo, outline=borda,
                              width=2 if destaque else 1)
        c.create_text(meio, y + 16, text=POKEMON[n - 1], width=W - 12,
                      font=(FONTE, 10, peso), fill=cor)
        c.create_rectangle(x + 9, y + 30, x2 - 9, y + 104, fill=janela, outline="")
        c.create_text(meio, y + 67, text=f"#{n:04d}",
                      font=(FONTE, 16 if destaque else 13, "bold"), fill=cor)
        c.create_text(meio, y2 - 20, text="AQUI" if destaque else f"slot {slot}",
                      font=(FONTE, 12 if destaque else 9, peso), fill=cor)


def abrir_janela():
    """Abre a janela. Devolve False se não houver Tk ou ecrã disponível."""
    if tk is None:
        return False
    try:
        raiz = tk.Tk()
    except tk.TclError:
        return False
    JanelaBinder(raiz)
    raiz.mainloop()
    return True


def main():
    args = [a for a in sys.argv[1:] if a not in ("--terminal", "-t")]
    forcar_terminal = len(args) != len(sys.argv) - 1
    if args:
        responder(" ".join(args))
        return
    if forcar_terminal or not abrir_janela():
        modo_terminal()


if __name__ == "__main__":
    main()
