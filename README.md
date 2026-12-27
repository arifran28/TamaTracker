# TamaTracker — PWA da sua coleção Tamagotchi

App instalável (PWA) para marcar os personagens obtidos em cada modelo de Tamagotchi, com **data de marcação**, busca, filtros, progresso e backup. Funciona **offline** com os ícones salvos localmente.

## Modelos incluídos

Smart, Uni, 4U, 4U+, Pix, iD L, iD, Paradise, P's e Rakuraku Dinokun — **1.149 personagens** no total, todos com ícone.

## Como usar

1. Sirva a pasta em um servidor local (necessário para Service Worker / instalação do PWA):
   ```bash
   python3 -m http.server 8000
   ```
   Depois abra `http://localhost:8000` no navegador.
   Para testar no celular na mesma rede, use o IP da máquina (`http://192.168.x.x:8000`).
   > Em HTTPS (ex.: GitHub Pages, Netlify) o botão **Instalar** aparece automaticamente no navegador.
2. Escolha o modelo no seletor e toque no card de um personagem para marcá-lo como obtido (data de hoje).
3. Toque na **data** (ou no botão `i`) para escolher outra data ou abrir os detalhes/link da Wiki.
4. Use a busca e os filtros *Todos / Obtidos / Faltando*; o progresso é salvo no `localStorage`.
5. Em **⚙** você exporta/importa um backup JSON e pode limpar marcações.
6. Em **Ícones** vê, para cada modelo, os links de onde obter os sprites.

## Arquivos

| Arquivo | Função |
|---|---|
| `index.html`, `styles.css`, `app.js` | Interface e lógica do app |
| `data/tamas.js` | Lista de modelos e personagens (gerada pela Wiki) |
| `<modelo>/*.png` (ex.: `smart/`, `uni/`) | Sprites locais dos personagens (offline) |
| `icons/icon-*.png` | Ícones do PWA |
| `manifest.json`, `sw.js` | Instalação e cache offline |
| `scripts/baixar_icones.py` | Atualiza/baixa os sprites da Tamagotchi Wiki e gera `data/tamas.js` |
| `scripts/gerar_icones_app.py` | Regera os ícones do próprio app |
| `GUIA-ICONES.md` | **Onde obter os ícones de cada Tamagotchi** (links e instruções) |

Veja [GUIA-ICONES.md](GUIA-ICONES.md) para os links de cada modelo (Smart, Uni, 4U, 4U+, Pix, iD L, iD, Paradise, P's e Rakuraku Dinokun).

## Como publicar uma atualização

Ao mudar o app, aumente a versão em dois lugares, com o mesmo número:

1. `APP_VERSION` em `app.js`
2. `"version"` em `version.json`
3. O `?v=` de `styles.css`, `data/tamas.js` e `app.js` no `index.html`, para o navegador buscar os arquivos novos

Quem já usa o app vê a faixa "Nova versão ... disponível" ao abrir ou voltar para a aba. O botão **Atualizar** limpa o cache e recarrega o app. As marcações ficam salvas no navegador e não são apagadas.

O botão **Verificar atualização** está em ⚙ (Backup e opções), junto com **Salvar coleção em PDF**. O PDF usa a caixa de impressão do navegador: escolha "Salvar como PDF" como destino.
# TamaTracker
