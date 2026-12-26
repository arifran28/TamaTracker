#!/usr/bin/env python3
"""Baixa os ícones dos personagens da Tamagotchi Wiki (Fandom) e gera data/tamas.js.

Uso:
    python3 scripts/baixar_icones.py            # baixa só o que falta
    python3 scripts/baixar_icones.py --forcar   # baixa tudo de novo

Fonte: https://tamagotchi.fandom.com (API MediaWiki + static.wikia.nocookie.net)
Requer: Python 3 + Pillow (pip install pillow)
"""

import argparse
import concurrent.futures
import io
import json
import os
import re
import sys
import time
import unicodedata
import urllib.parse
import urllib.request

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
API = "https://tamagotchi.fandom.com/api.php"
WIKI = "https://tamagotchi.fandom.com/wiki/"
UA = (
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/120.0 Safari/537.36"
)
HEADERS = {"User-Agent": UA, "Referer": "https://tamagotchi.fandom.com/"}

# (chave, nome de exibição, site oficial)
MODELOS = [
    ("smart", "Tamagotchi Smart",
     "https://tamagotchi-official.com/jp/series/original/"),
    ("uni", "Tamagotchi Uni",
     "https://tamagotchi-official.com/jp/series/uni/"),
    ("4u", "Tamagotchi 4U",
     "https://tamagotchi-official.com/jp/character/"),
    ("4up", "Tamagotchi 4U+",
     "https://tamagotchi-official.com/jp/character/"),
    ("pix", "Tamagotchi Pix",
     "https://tamagotchi-official.com/jp/character/"),
    ("idl", "Tamagotchi iD L",
     "https://tamagotchi-official.com/jp/character/"),
    ("id", "Tamagotchi iD",
     "https://tamagotchi-official.com/jp/character/"),
    ("paradise", "Tamagotchi Paradise",
     "https://tamagotchi-official.com/jp/character/"),
    ("ps", "Tamagotchi P's",
     "https://tamagotchi-official.com/jp/character/"),
    ("rakuraku", "Rakuraku Dinokun", ""),
]

# Página 'Character list' de cada modelo e página de DLCs/cartões na Tamagotchi Wiki
LISTAS_WIKI = {
    "uni": ("Tamagotchi Uni/Character list", WIKI + "Tamagotchi_Uni"),
    "4u": ("Tamagotchi 4U/Character list", WIKI + "Touch_4U_Card"),
    "4up": ("Tamagotchi 4U+/Character list", WIKI + "Tamagotchi_4U%2B"),
    "pix": ("Tamagotchi Pix/Character list", WIKI + "Tamagotchi_Pix"),
    "idl": ("Tamagotchi iD L/Character list", WIKI + "Tamagotchi_iD_L"),
    "id": ("Tamagotchi iD/Character list", WIKI + "Tamagotchi_iD"),
    "paradise": ("Tamagotchi Paradise/Character list", WIKI + "Tamagotchi_Paradise"),
    "ps": ("Tamagotchi P's/Character list", WIKI + "Tamagotchi_P%27s"),
}

ESTAGIOS = {
    "Baby": "Bebês (Baby)",
    "Child": "Crianças (Child)",
    "Kid": "Crianças (Kid)",
    "Teen": "Adolescentes (Teen)",
    "Young": "Jovens (Young)",
    "Adult": "Adultos (Adult)",
    "Personality": "Personalidade (Personality)",
}

VERSOES_WIKI = {
    "Standard & Conan Version": ("Standard e Conan", True),
    "Lovely Melody Version": ("Lovely Melody", False),
    "Land, Water and Sky Versions": ("Land, Water e Sky", True),
    "Jade Forest Version": ("Jade Forest", False),
    "Tropics and Glacier Versions": ("Tropics e Glacier", False),
    "Neon Planets Version": ("Neon Planets", False),
}

SECOES_EXCLUIDAS = {"Lab Tama Exclusive", "Non-Raisable Characters"}

# Personagens removidos da lista do app, por modelo
PERSONAGENS_EXCLUIDOS = {"paradise": {"Bbmarutchi"}}

# Arquivo da wiki escolhido à mão para personagens cuja imagem padrão da página não serve
ARQUIVOS_ESCOLHIDOS = {
    "ps": {"Maimaitchi": "Maimaitchi-p.png"},
    "idl": {
        "Choribotchi": "Choribotchi.png",
        "Kingyobotchi": "KingyobotchiIDL.png",
        "Otogitchi": "Otogitchi15th.png",
    },
}

SEXOS = {"Male": "Masculino", "Female": "Feminino"}

SMART_LISTA = "https://tamagotchi.fandom.com/wiki/Tamagotchi_Smart/Character_list"
SMART_CARDS = "https://tamagotchi.fandom.com/wiki/TamaSma_Card"

# Lista oficial de personagens do Smart: (seção, subgrupo, nomes, é_base)
SMART_SECOES = [
    ("Base", "Bebês (Baby) · Masculino", ["Puchiotchi"], True),
    ("Base", "Bebês (Baby) · Feminino", ["Puchikotchi"], True),
    ("Base", "Crianças (Child) · Masculino", ["Mofuwatchi", "Omuchutchi"], True),
    ("Base", "Crianças (Child) · Feminino", ["Chamekotchi", "Kurumaritchi"], True),
    ("Base", "Adolescentes (Teen) · Masculino", ["Achiatchi", "Gunchitchi", "Mokotsunotchi"], True),
    ("Base", "Adolescentes (Teen) · Feminino", ["Labilatchi", "Sacktchi", "Kyupitchi"], True),
    ("Base", "Adultos (Adult) · Masculino", ["Mametchi", "Weeptchi", "Kuchipatchi", "Wawatchi", "Karapatchi"], True),
    ("Base", "Adultos (Adult) · Feminino", ["Milktchi", "Poptchi", "Gaogaltchi", "Awamokotchi", "Tuyopitchi"], True),

    ("Character Card: 1996 Friends", "Masculino", ["Mametchi '96", "Ginjirotchi '96", "Nyorotchi '96", "Oyajitchi '96"], False),

    ("Character Card: Rainbow Friends", "Masculino", ["Unipegatchi", "Pikagorotchi"], False),
    ("Character Card: Rainbow Friends", "Feminino", ["Nijifuwatchi", "Watawatatchi"], False),

    ("Character Card: Sweets Friends", "Masculino", ["Hotcaketchi", "Mimipurutchi"], False),
    ("Character Card: Sweets Friends", "Feminino", ["Ichigotchi", "Makamokotchi"], False),

    ("Character Card: NIZOO Friends", "Feminino", ["Lakotchi", "Riyotchi", "Mayantchi", "Richutchi", "Kinatchi", "Anotchi", "Lucatchi", "Llanutchi", "Pyonpyontchi"], False),

    ("Character Card: Cosmetic Friends", "Feminino", ["Coffretchi", "Memetchi", "Makiko", "Pafuwatchi"], False),

    ("Character Card: Gourmet Friends", "Masculino", ["Omechuptchi", "Kappappatchi"], False),
    ("Character Card: Gourmet Friends", "Feminino", ["Ringotchi", "Koronetchi"], False),

    ("Character Card: Melody Friends", "Masculino", ["Orchestrotchi", "Chekeratchi"], False),
    ("Character Card: Melody Friends", "Feminino", ["Lovelitchi", "Melodytchi"], False),

    ("Character Card: Pastel Friends", "Masculino", ["Piyotamausatchi", "Purantatchi"], False),
    ("Character Card: Pastel Friends", "Feminino", ["Flowertchi", "Mimitchi"], False),

    ("Character Card: Anniversary Party Friends", "Masculino", ["Maskutchi", "Pochitchi", "Gozarutchi", "Kuromametchi", "Kikitchi", "Spacytchi", "Ginjirotchi"], False),
    ("Character Card: Anniversary Party Friends", "Feminino", ["Chamametchi", "Yumemitchi", "Kiraritchi"], False),

    ("Character Card: Kei-Tama Friends", "Masculino", ["Wooltchi", "Dorotchi", "Debatchi"], False),
    ("Character Card: Kei-Tama Friends", "Feminino", ["Ribotchi"], False),

    ("Character Card: En-Tama Friends", "Masculino", ["Togetchi", "Shimashimatchi", "Ura Mametchi"], False),
    ("Character Card: En-Tama Friends", "Feminino", ["Maidtchi"], False),

    ("Change Card: Sanrio Characters", "Masculino", ["Mame Kitty", "Little Weep", "Patchi Purin", "Sam Wawatchi", "Gudetama Karapa"], False),
    ("Change Card: Sanrio Characters", "Feminino", ["Cinnamon Milk", "Melody Pop", "Kuromi Gao", "Goro2Awamoko", "Badtz-Maru Tsuyomi"], False),

    ("Change Card: Marine Change", "Masculino", ["Mame Seahorse", "Jelly Weeptchi", "Clionepatchi", "Octopus Wawatchi", "Hermit Crab Karapatchi"], False),
    ("Change Card: Marine Change", "Feminino", ["Mermaid Milk", "Pop Otohimetchi", "Gaorukatchi", "Amemokofurashi", "Gomami-san"], False),

    ("Change Card: ONE PIECE Friends", "Masculino", ["Luffy Mametchi", "Robin Weeptchi", "Zoro Kuchipatchi", "Jinbei Wawatchi", "Uso Karapatchi"], False),
    ("Change Card: ONE PIECE Friends", "Feminino", ["Chopper Milktchi", "Nami Poptchi", "Fran Galtchi", "Brook Mokotchi", "Sanji Tsuyomi"], False),

    ("Change Card: PUI PUI Molcar Friends", "Masculino", ["Potato Mametchi", "Abbey Weep", "Shiromo Kuchipatchi", "Treasure Wow", "Sushi Karapatchi"], False),
    ("Change Card: PUI PUI Molcar Friends", "Feminino", ["Chocolate Milk", "DJ Poptchi", "Rose Gyao", "Kyukyu Awa", "Teddy Tsuyomi"], False),

    ("Change Card: Magical Change", "Masculino", ["Mameculatchi", "Weepdevitchi", "Transparentpatchi", "Wawa Fortune", "Karapa Franken"], False),
    ("Change Card: Magical Change", "Feminino", ["Milk Witchi", "Pop Pierrotchi", "Gao Fire", "Awamoko Ghost", "Ms. Tsuyomummy"], False),

    ("Change Card: PIXAR Friends", "Masculino", ["Woody Mametchi", "Nemo Weeptchi", "Buzz Kuchipatchi", "Joy Wawatchi", "Miguel Karapatchi"], False),
    ("Change Card: PIXAR Friends", "Feminino", ["Mei Milktchi", "Jessie Poptchi", "Merida Galtchi", "Sulley Mokotchi", "Mrs. Tsuyomi"], False),
]

# Nomes cujo arquivo de sprite na wiki não segue o nome do personagem
ARQUIVOS_SMART = {
    "Mametchi '96": "Mametchi_sprite_96Friends.png",
    "Ginjirotchi '96": "Ginjirotchi_sprite_96Friends.png",
    "Nyorotchi '96": "Nyorotchi_sprite_96Friends.png",
    "Oyajitchi '96": "Oyajitchi_sprite_96Friends.png",
    "Transparentpatchi": "TransparentKuchipatchiSprite.png",
    "Gomami-san": "Gomami-sanSprite.png",
    "Ms. Tsuyomummy": "TsuyomummySprite.png",
    "Robin Weeptchi": "RobiWeeptchiSprite.png",
    "Mrs. Tsuyomi": "MissTsuyomiIncrediblesSprite.png",
}


def slug(texto):
    """ID estável e nome de arquivo seguro a partir do nome do personagem."""
    texto = unicodedata.normalize("NFKD", texto)
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    texto = texto.lower().strip()
    texto = re.sub(r"[^a-z0-9]+", "_", texto).strip("_")
    return texto or "tama"


def norm(texto):
    return re.sub(r"[^a-z0-9]", "", texto.lower())


def api_get(params, tentativas=4):
    url = API + "?" + urllib.parse.urlencode({**params, "format": "json"})
    for tentativa in range(tentativas):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=30) as resp:
                return json.load(resp)
        except Exception as err:
            print(f"  API retry {tentativa + 1}: {err}", flush=True)
            time.sleep(1.5 * (tentativa + 1))
    raise RuntimeError("Falha ao consultar: " + url)


def imagens_da_pagina(nomes):
    """Imagem principal de cada página (seguindo redirecionamentos)."""
    resultado = {}
    for i in range(0, len(nomes), 50):
        lote = nomes[i:i + 50]
        data = api_get({
            "action": "query", "titles": "|".join(lote), "redirects": "1",
            "prop": "pageimages", "pithumbsize": "160",
        })
        q = data.get("query", {})
        normalizados = {x["from"]: x["to"] for x in q.get("normalized", [])}
        redirecionados = {x["from"]: x["to"] for x in q.get("redirects", [])}
        paginas = {p["title"]: p for p in q.get("pages", {}).values() if "missing" not in p}
        for nome in lote:
            titulo = normalizados.get(nome, nome)
            titulo = redirecionados.get(titulo, titulo)
            pagina = paginas.get(titulo)
            if pagina and pagina.get("thumbnail", {}).get("source"):
                resultado[nome] = (titulo, pagina["thumbnail"]["source"])
    return resultado


def arquivos_com_prefixo(nome):
    data = api_get({
        "action": "query", "list": "allimages",
        "aiprefix": re.sub(r"[^A-Za-z0-9]", "", nome), "ailimit": "500",
    })
    return [f["name"] for f in data.get("query", {}).get("allimages", [])]


def arquivo_sprite(nome, arquivos):
    chave = norm(nome)
    candidatos = [a for a in arquivos
                  if norm(a).startswith(chave) and ("sprite" in norm(a) or "smart" in norm(a))]
    return min(candidatos, key=len) if candidatos else None


def arquivo_artwork(nome, arquivos):
    chave = norm(nome)
    candidatos = [a for a in arquivos
                  if norm(a).startswith(chave) and ("artwork" in norm(a) or "scan" in norm(a))]
    return min(candidatos, key=len) if candidatos else None


def urls_de_arquivos(nomes_arquivos):
    """URL de miniatura de cada arquivo; a API troca '_' por espaço nos títulos."""
    urls = {}
    for i in range(0, len(nomes_arquivos), 50):
        lote = nomes_arquivos[i:i + 50]
        data = api_get({
            "action": "query", "titles": "|".join("File:" + a for a in lote),
            "prop": "imageinfo", "iiprop": "url", "iiurlwidth": "160",
        })
        for pg in data.get("query", {}).get("pages", {}).values():
            info = pg.get("imageinfo")
            if info:
                titulo = pg["title"][len("File:"):].replace(" ", "_")
                urls[titulo] = info[0].get("thumburl") or info[0].get("url")
    return urls


def personagens_smart():
    """Personagens do Smart com ícone (URL) e a fonte de onde saiu cada um."""
    entradas = []
    for secao, subgrupo, nomes, base in SMART_SECOES:
        sub, _, genero = subgrupo.rpartition(" · ")
        if genero not in ("Masculino", "Feminino"):
            sub, genero = subgrupo, None
        grupo = f"{secao} · {sub}" if sub else secao
        for nome in nomes:
            entradas.append({"name": nome, "group": grupo, "gender": genero, "base": base})

    paginas = imagens_da_pagina([e["name"] for e in entradas])

    escolhas = {}
    for e in entradas:
        nome = e["name"]
        if nome in ARQUIVOS_SMART:
            escolhas[nome] = ("arquivo", ARQUIVOS_SMART[nome])
            continue
        if not e["base"]:
            arquivos = arquivos_com_prefixo(nome)
            sprite = arquivo_sprite(nome, arquivos)
            if sprite:
                escolhas[nome] = ("arquivo", sprite)
                continue
        if nome in paginas:
            escolhas[nome] = ("página", paginas[nome][1])
            continue
        arquivos = arquivos_com_prefixo(nome)
        arte = arquivo_artwork(nome, arquivos)
        escolhas[nome] = ("arquivo", arte) if arte else (None, None)

    nomes_arquivos = [v for tipo, v in escolhas.values() if tipo == "arquivo"]
    urls = urls_de_arquivos(list(dict.fromkeys(nomes_arquivos)))

    resultado = []
    for e in entradas:
        nome = e["name"]
        tipo, valor = escolhas[nome]
        url, origem = None, None
        if tipo == "arquivo":
            url = urls.get(valor.replace(" ", "_"))
            origem = f"arquivo {valor}" if url else None
        if not url and nome in paginas:
            url = paginas[nome][1]
            origem = f"página {paginas[nome][0]}"
        titulo = paginas[nome][0] if nome in paginas else nome
        resultado.append({
            "name": nome,
            "group": e["group"],
            "gender": e["gender"],
            "url": url,
            "origem": origem,
            "wiki": WIKI + urllib.parse.quote(titulo.replace(" ", "_")),
        })
    return resultado


def ler_lista_wiki(titulo):
    """Linhas das tabelas de uma página 'Character list': seção, sexo, nome e arquivos."""
    data = api_get({"action": "parse", "page": titulo, "prop": "wikitext", "redirects": "1"})
    texto = data.get("parse", {}).get("wikitext", {}).get("*")
    if not texto:
        raise RuntimeError(f"Página não encontrada na wiki: {titulo}")

    secao, sexo_titulo, linhas, atual, em_tabela = [], None, [], None, False

    def fechar():
        nonlocal atual
        if atual:
            linhas.append((" > ".join(secao), sexo_titulo, atual))
        atual = None

    for bruto in texto.split("\n"):
        linha = bruto.strip()
        cabecalho = re.match(r"^(=+)\s*(.*?)\s*=+$", linha)
        if cabecalho and not linha.startswith("{|"):
            fechar()
            nivel, nome = len(cabecalho.group(1)), cabecalho.group(2)
            if nivel >= 3 and nome.lower() in ("male", "female"):
                sexo_titulo = SEXOS[nome.capitalize()]
            else:
                del secao[nivel - 2:]
                secao.append(nome)
                sexo_titulo = None
            continue
        if linha.startswith("{|"):
            em_tabela = True
        elif linha.startswith("|}"):
            fechar()
            em_tabela = False
        elif not em_tabela:
            continue
        elif linha.startswith("|-"):
            fechar()
            atual = []
        elif linha.startswith("!") or atual is None:
            continue
        elif linha.startswith("|"):
            atual.append(linha[1:].strip())
        elif linha:
            atual[-1] += " " + linha
    fechar()

    resultado = []
    for caminho, sexo, celulas in linhas:
        links = re.findall(r"\[\[([^\]|]+)(?:\|([^\]]+))?\]\]", celulas[0]) if celulas else []
        if not links:
            continue
        for celula in celulas:
            if celula.strip().capitalize() in SEXOS:
                sexo = SEXOS[celula.strip().capitalize()]
        alvo, exibicao = links[0]
        arquivos = re.findall(r"\[\[File:([^\]|]+)", " ".join(celulas))
        resultado.append({
            "caminho": caminho,
            "sexo": sexo,
            "nome": (exibicao or alvo.split("#")[-1]).strip(),
            "pagina": alvo.split("#")[0].strip(),
            "arquivos": [a.strip() for a in arquivos],
        })
    return resultado


def grupo_wiki(caminho):
    """Nome do grupo (igual ao formato do Smart) e se o grupo é base, a partir da seção da wiki."""
    partes = [re.sub(r"\s*\[\[.*?\]\]", "", p).strip() for p in caminho.split(" > ")]
    raiz = partes[0]
    sub = partes[1] if len(partes) > 1 else ""
    if raiz in VERSOES_WIKI:
        nome, base = VERSOES_WIKI[raiz]
        if sub.endswith(" Stage"):
            estagio = ESTAGIOS[sub[:-len(" Stage")]]
            return (f"Base · {estagio}" if base else f"Versão {nome} · {estagio}"), base
        if base:
            return f"Base · {nome}" + (f" · {sub}" if sub else ""), True
        return f"Versão {nome}" + (f" · {sub}" if sub else ""), False
    if raiz == "Tama Deco Pierce Exclusive":
        return f"Deco Pierce · {sub}", False
    if raiz == "Change Pierce Transformations":
        return f"Change Pierce · {sub}", False
    if raiz == "Tama Portal Characters":
        return f"Tama Verse Ticket: {sub}", False
    if raiz == "Downloadable Characters":
        if "Crossover" in sub:
            return "Touch Card: Crossover e promocionais", False
        return "Touch Card: Downloadable", False
    if raiz == "Tama Pets" or sub == "Tama Pets":
        return "Base · Tama Pets", True
    if raiz == "Base Characters":
        return "Base · " + ESTAGIOS[sub.replace(" Stage", "")], True
    if raiz.endswith(" Version"):
        estagio = ESTAGIOS[sub.replace(" Stage", "")]
        if raiz == "Original Version":
            return "Base · " + estagio, True
        return f"Versão {raiz[:-len(' Version')]} · {estagio}", False
    if raiz.endswith(" Stage"):
        estagio = ESTAGIOS[raiz.replace(" Stage", "")]
        if sub == "Party Version":
            return f"Versão Party · {estagio}", False
        return "Base · " + estagio, True
    raise ValueError(f"Seção desconhecida na wiki: {caminho}")


def personagens_lista(chave):
    """Personagens de um modelo (Uni, 4U, 4U+, Pix, iD L) com ícone e fonte de cada um."""
    pagina, _ = LISTAS_WIKI[chave]
    entradas, vistos = [], set()
    for linha in ler_lista_wiki(pagina):
        if linha["caminho"].split(" > ")[0] in SECOES_EXCLUIDAS:
            continue
        if linha["nome"] in PERSONAGENS_EXCLUIDOS.get(chave, set()):
            continue
        grupo, base = grupo_wiki(linha["caminho"])
        if (linha["nome"], grupo, linha["sexo"]) in vistos:
            continue
        vistos.add((linha["nome"], grupo, linha["sexo"]))
        entradas.append({"name": linha["nome"], "pagina": linha["pagina"], "group": grupo,
                         "gender": linha["sexo"], "base": base, "arquivos": linha["arquivos"]})

    contagem = {}
    for e in entradas:
        contagem[e["name"]] = contagem.get(e["name"], 0) + 1
    usados = set()
    for e in entradas:
        local = slug(e["name"] if contagem[e["name"]] == 1 else f"{e['name']} {e['group']} {e['gender'] or ''}")
        base_local, i = local, 2
        while local in usados:
            local = f"{base_local}_{i}"
            i += 1
        usados.add(local)
        e["local"] = local

    paginas = imagens_da_pagina(list(dict.fromkeys(e["name"] for e in entradas)))
    escolhas = []
    for e in entradas:
        nome = e["name"]
        sprite = ARQUIVOS_ESCOLHIDOS.get(chave, {}).get(nome) or next(
            (a for a in e["arquivos"] if "sprite" in a.lower() and "icon" not in a.lower()), None)
        if sprite:
            escolhas.append(("arquivo", sprite))
        elif nome in paginas:
            escolhas.append(("página", None))
        else:
            arquivos = arquivos_com_prefixo(nome)
            achado = arquivo_sprite(nome, arquivos) or arquivo_artwork(nome, arquivos)
            if not achado and e["arquivos"]:
                achado = e["arquivos"][0]
            escolhas.append(("arquivo", achado) if achado else (None, None))

    urls = urls_de_arquivos(list(dict.fromkeys(v for t, v in escolhas if t == "arquivo" and v)))

    resultado = []
    for e, (tipo, valor) in zip(entradas, escolhas):
        nome = e["name"]
        url, origem = None, None
        if tipo == "arquivo":
            url = urls.get(valor.replace(" ", "_"))
            origem = f"arquivo {valor}" if url else None
        if not url and nome in paginas:
            url = paginas[nome][1]
            origem = f"página {paginas[nome][0]}"
        titulo = paginas[nome][0] if nome in paginas else e["pagina"]
        resultado.append({
            "name": nome,
            "local": e["local"],
            "group": e["group"],
            "gender": e["gender"],
            "base": e["base"],
            "url": url,
            "origem": origem,
            "wiki": WIKI + urllib.parse.quote(titulo.replace(" ", "_")),
        })
    return resultado


RAKURAKU_WIKI = "https://virtual-pets.fandom.com/wiki/Dinkie_Dino"

# (grupo, nome, caixa no gráfico de crescimento da Virtual Pets Wiki: x0, y0, x1, y1)
RAKURAKU_RECORTES = [
    ("Base · Dinkie Dino", "Dinkie Dino", (25, 80, 52, 106)),
    ("Evolução · Carne e hambúrguer", "Forma da carne", (215, 6, 250, 40)),
    ("Evolução · Vegetais e frutas", "Forma dos vegetais", (215, 75, 254, 112)),
    ("Evolução · Massas e outros", "Forma das massas", (215, 150, 257, 184)),
]


def personagens_rakuraku():
    """Dinkie Dino (Rakuraku Dinokun): base e as três formas finais, recortadas do gráfico de crescimento."""
    req = urllib.request.Request(
        "https://virtual-pets.fandom.com/api.php?" + urllib.parse.urlencode({
            "action": "query", "titles": "File:DinkieDinoGrowthChart.png",
            "prop": "imageinfo", "iiprop": "url", "format": "json",
        }),
        headers={"User-Agent": UA, "Referer": "https://virtual-pets.fandom.com/"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        paginas = json.load(resp)["query"]["pages"]
    url = next(iter(paginas.values()))["imageinfo"][0]["url"]
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Referer": "https://virtual-pets.fandom.com/"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        grafico = Image.open(io.BytesIO(resp.read())).convert("RGBA")

    resultado = []
    for grupo, nome, caixa in RAKURAKU_RECORTES:
        local = slug(nome)
        arquivo = f"rakuraku/{local}.png"
        caminho = os.path.join(ROOT, arquivo)
        os.makedirs(os.path.dirname(caminho), exist_ok=True)
        largura, altura = (caixa[2] - caixa[0]) * 4, (caixa[3] - caixa[1]) * 4
        recorte = grafico.crop(caixa).resize((largura, altura), Image.Resampling.NEAREST)
        recortar_margens(recorte).save(caminho, "PNG", optimize=True)
        resultado.append({
            "id": f"rakuraku:{local}", "name": nome, "group": grupo, "gender": None,
            "icon": arquivo, "wiki": RAKURAKU_WIKI,
            "imageSource": "gráfico de crescimento (Virtual Pets Wiki)",
        })
    return resultado


def recortar_margens(im):
    """Remove as margens brancas/transparentes para o personagem ficar maior."""
    fundo = Image.new("RGBA", im.size, (255, 255, 255, 255))
    mascara = Image.alpha_composite(fundo, im).convert("L").point(lambda v: 255 if v < 235 else 0)
    bbox = mascara.getbbox()
    if not bbox:
        return im
    margem = 4
    x0, y0, x1, y1 = bbox
    return im.crop((max(0, x0 - margem), max(0, y0 - margem),
                    min(im.width, x1 + margem), min(im.height, y1 + margem)))


def baixar_icone(tarefa):
    caminho, url, recortar = tarefa
    if os.path.exists(caminho) and os.path.getsize(caminho) > 100:
        return "cached"
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    # Miniatura redimensionada; se o Fandom recusar, tenta a imagem original
    original = re.sub(r"/scale-to-width-down/\d+", "", url)
    candidatos = [url, original] if original != url else [url]
    for tentativa in range(4):
        try:
            fonte = candidatos[min(tentativa, len(candidatos) - 1)]
            req = urllib.request.Request(fonte, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=25) as resp:
                bruto = resp.read()
            with Image.open(io.BytesIO(bruto)) as im:
                im = im.convert("RGBA")
                if recortar:
                    im = recortar_margens(im)
                # Limita a 160x160 preservando proporção e transparência
                im.thumbnail((160, 160), Image.Resampling.LANCZOS)
                im.save(caminho, "PNG", optimize=True)
            time.sleep(0.15)
            return "ok"
        except Exception as err:
            if tentativa == 3:
                return f"erro: {err} ({url})"
            time.sleep(2 * (tentativa + 1))
    return "erro"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--forcar", action="store_true", help="redownload de todos os ícones")
    args = parser.parse_args()

    tarefas = []
    dados = {"models": [], "characters": {}}

    for key, nome, oficial in MODELOS:
        if key == "smart":
            print("[smart] resolvendo lista oficial do Smart ...", flush=True)
            personagens = []
            ids_vistos = set()
            for item in personagens_smart():
                cid = f"smart:{slug(item['name'])}"
                if cid in ids_vistos:
                    raise SystemExit(f"ID duplicado no Smart: {cid}")
                ids_vistos.add(cid)
                arquivo = f"smart/{slug(item['name'])}.png"
                caminho = os.path.join(ROOT, arquivo)
                if item["url"]:
                    tarefas.append((caminho, item["url"], True))
                personagens.append({
                    "id": cid,
                    "name": item["name"],
                    "group": item["group"],
                    "gender": item["gender"],
                    "icon": arquivo if (item["url"] or os.path.exists(caminho)) else None,
                    "wiki": item["wiki"],
                    "imageSource": item["origem"],
                })
            com_icone = sum(1 for p in personagens if p["icon"])
            print(f"  {len(personagens)} personagens ({com_icone} com ícone)", flush=True)
            dados["models"].append({
                "key": key, "name": nome, "category": "Lista oficial (TamaSma Card)",
                "wikiCategory": SMART_LISTA, "wikiCards": SMART_CARDS, "official": oficial,
            })
            dados["characters"][key] = personagens
            continue

        if key == "rakuraku":
            print("[rakuraku] recortando formas do gráfico de crescimento ...", flush=True)
            personagens = personagens_rakuraku()
            print(f"  {len(personagens)} formas", flush=True)
            dados["models"].append({
                "key": key, "name": nome, "category": "Gráfico de crescimento (Virtual Pets Wiki)",
                "wikiCategory": RAKURAKU_WIKI, "wikiLabel": "Dinkie Dino na Virtual Pets Wiki",
                "wikiCards": None, "official": None,
            })
            dados["characters"][key] = personagens
            continue

        pagina, dlcs = LISTAS_WIKI[key]
        print(f"[{key}] lendo {pagina} ...", flush=True)
        personagens = []
        for item in personagens_lista(key):
            cid = f"{key}:{item['local']}"
            arquivo = f"{key}/{item['local']}.png"
            caminho = os.path.join(ROOT, arquivo)
            if item["url"]:
                tarefas.append((caminho, item["url"], True))
            personagens.append({
                "id": cid,
                "name": item["name"],
                "group": item["group"],
                "gender": item["gender"],
                "icon": arquivo if (item["url"] or os.path.exists(caminho)) else None,
                "wiki": item["wiki"],
                "imageSource": item["origem"],
            })
        com_icone = sum(1 for p in personagens if p["icon"])
        print(f"  {len(personagens)} personagens ({com_icone} com ícone)", flush=True)
        dados["models"].append({
            "key": key, "name": nome, "category": "Lista da Tamagotchi Wiki (Character list)",
            "wikiCategory": WIKI + urllib.parse.quote(pagina.replace(" ", "_")),
            "wikiCards": dlcs, "official": oficial,
        })
        dados["characters"][key] = personagens

    print(f"\nBaixando {len(tarefas)} ícones...", flush=True)
    ok = cached = 0
    erros = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        for i, resultado in enumerate(pool.map(baixar_icone, tarefas), 1):
            if resultado == "ok":
                ok += 1
            elif resultado == "cached":
                cached += 1
            else:
                erros.append(resultado)
            if i % 200 == 0:
                print(f"  {i}/{len(tarefas)} concluídos", flush=True)

    # Remove ícones de personagens que deixaram de existir na lista
    for key, _, _ in MODELOS:
        esperados = {os.path.basename(c["icon"]) for c in dados["characters"][key] if c["icon"]}
        pasta = os.path.join(ROOT, key)
        if os.path.isdir(pasta):
            for arquivo in os.listdir(pasta):
                if arquivo not in esperados:
                    os.remove(os.path.join(pasta, arquivo))

    for key in dados["characters"]:
        ordem = {}
        for p in dados["characters"][key]:
            ordem.setdefault(p["group"], len(ordem))
        dados["characters"][key].sort(key=lambda p: ordem[p["group"]])

    os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
    js = (
        "// Gerado por scripts/baixar_icones.py a partir da Tamagotchi Wiki (Fandom)\n"
        "// Ícones salvos localmente em <modelo>/ para funcionamento offline do PWA.\n"
        "window.TAMA_DATA = " + json.dumps(dados, ensure_ascii=False, indent=2) + ";\n"
    )
    with open(os.path.join(ROOT, "data", "tamas.js"), "w", encoding="utf-8") as f:
        f.write(js)

    print(f"\nPronto: {ok} novos, {cached} já existentes, {len(erros)} erros.")
    for e in erros[:10]:
        print(" ", e)
    total = sum(len(v) for v in dados["characters"].values())
    print(f"data/tamas.js gerado com {total} personagens em {len(MODELOS)} modelos.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(1)
