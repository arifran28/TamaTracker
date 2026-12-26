# Onde obter os ícones dos personagens

O app já vem com **1.149 personagens** e os sprites salvos em `<modelo>/` (por exemplo `smart/`), para funcionar offline.
Modelos: **Smart, Uni, 4U, 4U+, Pix, iD L, iD, Paradise, P's e Rakuraku Dinokun**.

Para atualizar ou baixar de novo: `python3 scripts/baixar_icones.py` (use `--forcar` para baixar tudo de novo).
Requer `pip install pillow`.

---

## 1. Fonte principal: Tamagotchi Wiki (Fandom)

Cada modelo tem uma página "Character list" com todos os personagens, o sexo, o estágio e o sprite.
O script lê essas tabelas e monta as listas, com os grupos (Base, Tama Verse Tickets, Touch Cards, versões).

| Modelo | Lista de personagens (wiki) | DLCs / cartões (wiki) | Personagens | Com ícone |
|---|---|---|---|---|
| **Smart** | [Tamagotchi_Smart/Character_list](https://tamagotchi.fandom.com/wiki/Tamagotchi_Smart/Character_list) | [TamaSma Card](https://tamagotchi.fandom.com/wiki/TamaSma_Card) | 137 | 137 |
| **Uni** | [Tamagotchi_Uni/Character_list](https://tamagotchi.fandom.com/wiki/Tamagotchi_Uni/Character_list) | [Tamagotchi Uni](https://tamagotchi.fandom.com/wiki/Tamagotchi_Uni) | 135 | 135 |
| **4U** | [Tamagotchi_4U/Character_list](https://tamagotchi.fandom.com/wiki/Tamagotchi_4U/Character_list) | [Touch 4U Card](https://tamagotchi.fandom.com/wiki/Touch_4U_Card) | 102 | 102 |
| **4U+** | [Tamagotchi_4U+/Character_list](https://tamagotchi.fandom.com/wiki/Tamagotchi_4U%2B/Character_list) | [Tamagotchi 4U+](https://tamagotchi.fandom.com/wiki/Tamagotchi_4U%2B) | 106 | 106 |
| **Pix** | [Tamagotchi_Pix/Character_list](https://tamagotchi.fandom.com/wiki/Tamagotchi_Pix/Character_list) | [Tamagotchi Pix](https://tamagotchi.fandom.com/wiki/Tamagotchi_Pix) | 62 | 62 |
| **iD L** | [Tamagotchi_iD_L/Character_list](https://tamagotchi.fandom.com/wiki/Tamagotchi_iD_L/Character_list) | [Tamagotchi iD L](https://tamagotchi.fandom.com/wiki/Tamagotchi_iD_L) | 155 | 155 |
| **iD** | [Tamagotchi_iD/Character_list](https://tamagotchi.fandom.com/wiki/Tamagotchi_iD/Character_list) | [Tamagotchi iD](https://tamagotchi.fandom.com/wiki/Tamagotchi_iD) | 44 | 44 |
| **Paradise** | [Tamagotchi_Paradise/Character_list](https://tamagotchi.fandom.com/wiki/Tamagotchi_Paradise/Character_list) | [Tamagotchi Paradise](https://tamagotchi.fandom.com/wiki/Tamagotchi_Paradise) | 253 | 253 |
| **P's** | [Tamagotchi_P's/Character_list](https://tamagotchi.fandom.com/wiki/Tamagotchi_P%27s/Character_list) | [Tamagotchi P's](https://tamagotchi.fandom.com/wiki/Tamagotchi_P%27s) | 151 | 151 |

### Como o script monta os grupos

- **Base:** Bebês, Crianças, Adolescentes, Adultos (e Personalidade no 4U/4U+). Masculinos e femininos do mesmo estágio ficam no mesmo grupo, e o sexo aparece ao lado do nome do card (♂/♀). Tama Pets também entram no base.
- **Uni — Tama Verse Tickets:** cada área da wiki (Very Berry Land, LoveMelo ♪ Concert, Sanrio Characters, Angel Festival, Monster Carnival e as outras) vira um grupo.
- **4U / 4U+ — Touch Card:** personagens baixáveis (Downloadable) e de crossover/promocionais.
- **Pix — Versão Party:** a versão Party do Pix.
- **iD L — versões:** Original (base), 15th Anniversary e Princess Spacy.
- **iD — versões:** Standard e Conan (base), Color Change Forms e Lovely Melody.
- **Paradise — versões:** Land, Water e Sky (base); Jade Forest, Tropics e Glacier e Neon Planets. Cada versão separa Bebês, Crianças (Kid), Jovens (Young) e Adultos. Lab Tama Exclusive e Non-Raisable Characters ficam de fora.
- **P's — extras:** Deco Pierce Exclusive e Change Pierce Transformations viram grupos próprios, fora do base.
- **Rakuraku Dinokun:** não tem lista na Tamagotchi Wiki. Os dados vêm da [página Dinkie Dino na Virtual Pets Wiki](https://virtual-pets.fandom.com/wiki/Dinkie_Dino), e os ícones são recortes do [gráfico de crescimento](https://virtual-pets.fandom.com/wiki/Dinkie_Dino): o Dinkie Dino base e as três formas finais, nomeadas pelo tipo de comida (carne, vegetais, massas). As formas não têm nome oficial.

### Ícone de cada personagem

O script usa, nesta ordem:
1. O arquivo de sprite na própria linha da tabela da wiki.
2. A imagem principal da página do personagem.
3. Um arquivo de sprite com o nome do personagem, ou artwork.

Nomes que a wiki grafa de outro jeito estão em `ARQUIVOS_SMART` (Smart) dentro de `scripts/baixar_icones.py`.

---

## 2. Smart: lista por TamaSma Card

A lista do Smart segue os personagens base (Bebês, Crianças, Adolescentes e Adultos) e os 17 TamaSma Cards:
Character Cards (1996 Friends, Rainbow, Sweets, NIZOO, Cosmetic, Gourmet, Melody, Pastel, Anniversary Party, Kei-Tama, En-Tama)
e Change Cards (Sanrio, Marine, ONE PIECE, PUI PUI Molcar, Magical, PIXAR).

Nomes que a wiki grafa de outro jeito, usados como fonte alternativa:
- **Robin Weeptchi** → `RobiWeeptchiSprite.png` (a wiki chama de "Robi Weeptchi (Smart)")
- **Mrs. Tsuyomi** → `MissTsuyomiIncrediblesSprite.png` (versão Os Incríveis, da PIXAR)
- **Ms. Tsuyomummy** → `TsuyomummySprite.png`

Outra fonte encontrada: [The Spriters Resource — Tamagotchi Smart](https://www.spriters-resource.com/lcd_handhelds/tamagotchismart/),
que tem folhas com os frames de cada personagem. Ela não foi usada automaticamente:
o site bloqueia downloads diretos e as folhas têm todos os frames de animação, então é preciso recortar cada ícone à mão.

---

## 3. Trocar um ícone manualmente

Salve o PNG em `<modelo>/<nome_em_minusculas>.png`, sem espaços nem acentos.
Exemplos: `smart/robin_weeptchi.png`, `uni/yooyutchi.png`.
Depois rode o script de novo: ele usa o arquivo que você colocou.

---

## 4. Observações

- Alguns sprites da wiki são pequenos (pixel art de 11×12 px, por exemplo). No app aparecem ampliados, com pixel art.
- O item "Hello Kitty Harapp" da Uni tem na wiki uma imagem de placeholder "NO ARTWORK".
- Os sprites pertencem à Bandai/NAMCO e são publicados pela comunidade na Tamagotchi Wiki. Use para coleção pessoal.
