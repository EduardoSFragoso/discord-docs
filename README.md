# discord-docs

Repo com duas metades:

1. **Docs/configs do bot Discord (YAGPDB)** — sistema de níveis, cargos,
   menu de reação e loja de mídia, com os templates prontos para colar no
   dashboard.
2. **Tooling de sprites Ragnarok Online (kRO)** — leitores de GRF/SPR/ACT,
   indexação de GRFs (inclusive repacks com tabela partida), e geradores
   de mídia: os 98 emoticons do jogo em GIF lossless e memes com sprites
   do próprio jogo.

Tudo roda com **Python 3.x** a partir da raiz do repo. Única dependência
externa (só para os emoticons): `pip install pillow numpy`.

---

## 1. Docs do bot (YAGPDB)

| Doc | Conteúdo |
|---|---|
| [yagpdb-leveling-setup.md](yagpdb-leveling-setup.md) | Comandos 1–7: sistema de níveis (XP, recompensas de cargo, leaderboard) com templates completos |
| [yagpdb-commands-8-14.md](yagpdb-commands-8-14.md) | Comandos 8–14: menu de reação (`-rolemenu`) e loja de mídia (`-gif`/`-image`) com templates |
| [yagpdb-roles-and-media-guide.md](yagpdb-roles-and-media-guide.md) | Guia operacional do dia a dia: ordem de cargos, escada de recompensas, publicar menu, regras de link para GIF |

Fluxo recomendado: colar os templates dos dois primeiros no dashboard do
YAGPDB e usar o terceiro como manual de operação.

## 2. Tools de sprites Ragnarok (`tools/`)

Índice técnico completo (com detalhes de formato e histórico): [tools/README.md](tools/README.md).
Aqui, o guia de uso.

### 2.1 Ler um GRF e extrair arquivos

```python
import sys; sys.path.insert(0, "tools")
from grf_extract import Grf

g = Grf("caminho/data.grf")          # aceita GRF clássico e repacks com
data = g.read(r'data\sprite\몬스터\baphomet.spr')   # tabela partida (fallback multi-snapshot)
```

Nomes de arquivo GRF são **cp949** (coreano). Nomes quebrados em tela são
mojibake — a legenda de pastas está em [HANGUL_LEGENDA.md](HANGUL_LEGENDA.md).

### 2.2 Indexar / reempacotar / catalogar GRFs

```bash
# índice leve (JSON: nome -> [offset, tamanhos, tipo])
python tools/grf_index.py build arquivo.grf saida.json

# índice COMPLETO, inclusive repacks com tabela partida em snapshots
python tools/grf_index_full.py arquivo.grf saida.json
#   saída padrão: tools/data/grf_index/<nome>.full.json
#   (versionado como .json.gz — depois de gerar, gzip -9 -k e remova o solto)

# catálogo unificado de todos os *.full.json[.gz] — sem caminho fixo:
python tools/grf_catalog.py --rebuild
#   escreve catalog.json.gz; os leitores (grf_catalog/pega) aceitam
#   .json e .json.gz via tools/json_idx.py
# resolver/extractor: diz de qual GRF da pasta veio cada arquivo
python tools/grf_catalog.py <pasta_com_os_grfs> data\sprite\몬스터\baphomet.spr

# reempacotar: payloads zlib copiados verbatim, header canônico kRO
python tools/grf_pack.py saida.grf base.json override.json   # último = primário
```

### 2.3 Pegar um arquivo do GRF (atalho do dia a dia)

```bash
# acha o arquivo no catálogo, extrai do GRF certo da pasta (com fallback
# entre GRFs e validação de magic) — sem precisar indexar nada de novo:
python tools/pega.py data\sprite\몬스터\baphomet.spr
python tools/pega.py <arquivo> [...] --pasta G:/Download --para tools/data/pega
python tools/pega.py --listar data\texture\프론테라   # procura por prefixo
```

### 2.3 Renderizar sprites (.spr/.act + paleta)

```bash
# um sprite -> PNG (com paleta externa opcional)
python tools/spr_reader.py in.spr out.png [paleta.pal]
```

```python
# frames do ACT via Python (mirror/escala/rotação/âncoras; sem CLI)
import sys; sys.path.insert(0, "tools")
from act_reader import read_act, render_frame, export_action
```

> Compondo corpo + capa/asa (`로브`)? O z-order depende da direção: **de
> frente** a capa vai **atrás** do corpo; **de costas** (`ai=4`) ela fica
> **na frente** (entre câmera e personagem). Detalhes em
> `tools/README.md` → "Composição com capa/robe e z-order".

### 2.4 Consertar nomes mojibake de pastas extraídas

```bash
python tools/fix_names.py <pasta>          # dry-run
python tools/fix_names.py <pasta> --apply  # aplica (cp1252 <-> euc-kr)
```

### 2.5 Gerar os emoticons (GIF lossless)

```bash
python tools/emotes_gift.py
```

Saída: `media/emotes/emote_XXX.gif` (regra: `emote_XXX.gif` = `/e(XXX+1)`),
folha de legenda e `manifest.json`. Requer Pillow + numpy e os
`emotion.spr/.act` em `tools/data/emotes/` (pasta gitignored — re-extraia
do seu data.grf antes de rodar). URLs prontas pro bot:
`media/emotes/bot_urls.txt`.

### 2.6 Gerar os memes

Meme "você está atrapalhando meu up" (High Priest caído + Baphomet):

```bash
# gerador universal: cabeça, cabelo e piso por linha de comando
python tools/render_meme_up_universal.py --listar
python tools/render_meme_up_universal.py --head 35 --hair 6 \
    --floor prtmaze --out media/meu-meme.png
#   --floor: v1 (procedural) | prtmaze | glast | caminho/para/textura.bmp

# variantes one-shot já aprovadas
python tools/render_meme_up.py          # v1 (piso procedural)
python tools/render_meme_up_v2.py       # 3 cenas v2 (bg/prtmaze/glast)
python tools/render_meme_up_prtmaze.py  # piso real do Prontera Maze
python tools/render_meme_up_glast.py    # piso de Glast Heim
python tools/render_meme_garra.py       # "cadê a garra?" (Freyja)
```

Saída aprovada: `media/baphomet-up*.png` e `media/freyja-garra.png`.
A costura cabeça-corpo usa as âncoras do ACT; as correções manuais por
cabeça (`HEAD_FIX` / `HEAD_FIX_FEM`) estão documentadas em
[tools/README.md](tools/README.md).

> Os geradores de meme leem sprites do **data.grf do Latam** (o GRF
> "Event Horizon" instalado do jogo) — a constante no topo de
> `render_meme_up.py` aponta para ele; ajuste para o seu data.grf.

### 2.7 Ajustar capa/asa deslocada (.act)

Capa/asa deslocada na montaria costuma nascer errada **de fábrica**: o
problema está nos OffsetX/OffsetY das layers do próprio `.act` autoral —
o cliente não espelha nem corrige nada, o que vem no arquivo é o que
aparece (as views espelhadas já vêm com flag de mirror e OffsetX
invertido no próprio arquivo, então empurrões horizontais têm sinal
oposto entre os lados).

Ferramentas:

- [`tools/corrige_act.py`](tools/corrige_act.py) — patch binário de
  OffsetX/OffsetY com deltas por ação, revalidando relendo o arquivo;
- [`tools/acteditor-corrigir-asa.cs`](tools/acteditor-corrigir-asa.cs) —
  o mesmo ajuste dentro do ActEditor (Script Runner);
- [acteditor-tutorial.md](acteditor-tutorial.md) — passo-a-passo do fluxo
  manual no editor, com a regra de sinal por direção.

Validação: por render de composição com `act_reader` (corpo + capa +
cabeça) e/ou teste in-game em server local.

## 3. Servidor de jogo (WarpGate + rAthena)

Setup em produção caseira: client `G:\WarpGate` (Ragexe 2025-07-16
patcheado com o perfil recomendado do WARP0716) contra rAthena local
(`C:\Users\<usuario>\Documents\Projects\rathena`, PACKETVER 20250716).

### Subir o servidor

1. **MariaDB**: serviço do Windows (`mysqld.exe`), precisa estar rodando
   antes de tudo (`Get-Service` / `services.msc`). O rAthena conecta nele
   com credenciais em `conf/inter_athena.conf` (nunca versionadas).
2. **rAthena**: duplo clique em `subir_servidor.bat` na raiz do rAthena —
   abre login (porta 6900), char (6121) e map em janelas próprias.
   Binários em `rathena/*.exe` já compilados (CMake; logs de build em
   `build_log*.txt`). Rodar de dentro da sessão do agente **não**:
   os processos morrem quando o app reinicia — use sempre o `.bat`.
3. **Client**: `G:\WarpGate\2025-07-16_Ragexe_175220998_clientinfo_patched.exe`.
   O `DATA.INI` aponta só para `data.grf`; customizações vão como arquivos
   soltos em `G:\WarpGate\data\` (o patch `DataFolderFirst` do WARP lê a
   pasta antes do GRF).

### Ordem de diagnóstico quando "não conecta"

`mysqld` rodando? → as 3 janelas do rAthena abertas e sem erro no console?
→ login na 6900 aceitou o char-server? (console do login mostra
"Connection of the char-server accepted"). O caso já visto: binários
recompilados e ninguém subiu os servers.

### Onde ficam as customizações do jogo

| O quê | Onde |
|---|---|
| Itens novos (server) | `rathena\db\import\item_db.yml` (gitignored) |
| Nomes/sprites de item (client) | `G:\WarpGate\SystemEN\itemInfo_C.lua` (`tbl_custom`) |
| Sprites/ícones soltos | `G:\WarpGate\data\` (nomes coreanos em **mojibake cp949→cp1252**) |
| Manifest de patches WARP | `G:\Download\WARP0716\Outputs\<exe>_patched.epi` |
| Sprites da asa custom | `G:\WarpGate\data\sprite\·Îºê\c_demi_freyja_wing\` (robe/char-select), `...\¾Ç¼®\c_demi_freyja_wing.spr/.act` (render in-game), `...\¾ÆÀÌÅÛ\` (sprite de drop) |

Detalhes, mecanismos descobertos e armadilhas: [handoff.md](handoff.md).


## 4. Scripts históricos

`tools/custom_v2_index.py`, `custom_v2_round2.py`, `idx_fresh_official.py`
e `cross_validate.py` são one-shot que geraram os índices commitados em
`tools/data/grf_index/` — são o registro de **como** nasceram e só rodam
de novo se os GRFs de referência existirem. Não fazem parte do fluxo
normal.

## 5. O que é re-extratável (e de onde)

- Os índices em `tools/data/grf_index/` são **commitados** e sobrevivem
  mesmo sem os GRFs: basta o payload do GRF (`seek(srcpos+0x2E)` →
  `saligned` bytes → zlib) para re-extrair qualquer arquivo.
- Os GRFs em si vivem na nuvem pessoal do dono do repo; o GRF "vivo" do
  jogo é o **data.grf do Latam** (o "Event Horizon" instalado). Os dados
  extraídos em `tools/data/` são **gitignored** e podem ser apagados e
  regerados a partir do GRF-fonte.
- Em outra máquina: use `grf_catalog.py` com os GRFs que você tiver
  (baixados da nuvem) e ajuste a constante do data.grf no topo dos
  geradores de meme — nenhuma tool depende de caminho fixo.

## 6. Referências

Tudo que o projeto usou de verdade ou se baseou. Links de consumo pontual
(item a item do divine-pride, etc.) ficam nos docs onde são usados.

### Formatos de arquivo RO

| Fonte | O quê | Onde entrou no projeto |
|---|---|---|
| [rdw-archive/RagnarokFileFormats](https://github.com/rdw-archive/RagnarokFileFormats) | Spec campo a campo dos formatos do client — o [ACT.MD](https://github.com/rdw-archive/RagnarokFileFormats/blob/master/ACT.MD) é a referência mais completa (layers, mirror no bit 0 de Flags, âncoras) | `act_reader.py`, [acteditor-tutorial.md](acteditor-tutorial.md) |
| [Ragnarok Research Lab](https://ragnarokresearchlab.github.io/) | Site de docs de formatos e funcionamento interno do jogo (mesmo autor, sucessor do repo acima) | referência de formatos |
| [RagLite](https://github.com/RagnarokResearchLab/RagLite) | Toolkit/implementação de referência dos formatos RO em C++, que valida as publicações do Research Lab | candidata a cross-validar nossos leitores (como o `cross_validate.py` fez com os clones em D) |
| [zhad3](https://github.com/zhad3) | `zextractor`/`zgrf` (leitor GRF/GPF em D) e `zrenderer` (render de sprites RO) | os clones de referência usados ao escrever o `grf_extract.py` (ver handoff) |
| [Hercules wiki — ACT](https://docs.herc.ws/client/act/) | Formato ACT, visão rápida | [acteditor-tutorial.md](acteditor-tutorial.md) |
| [RagnaToS — Act Editor and Anchors](https://ragnatos.blogspot.com/2016/10/Act-Editor-and-Anchors.html) | A costura de cabeça/acessório é em cadeia de âncoras | costura cabeça-corpo dos memes (`render_meme_up.py`) |
| [RaGEZONE — ACT Editor (2007)](https://forum.ragezone.com/threads/act-editor.295295/) | Tópico antigo sobre o ACTor, pré-ActEditor | só valor histórico |

### Ferramentas

| Fonte | O quê | Onde entrou no projeto |
|---|---|---|
| [ActEditor](https://github.com/Tokeiburu/ActEditor) (Tokeiburu) | Editor de ACT com Script Runner (C# embutido) | fluxo manual de capas — [acteditor-tutorial.md](acteditor-tutorial.md), `tools/acteditor-corrigir-asa.cs` |
| [Doc do ActEditor](https://github.com/Tokeiburu/ActEditor/tree/main/doc) | `Methods.html` e `ScriptGuide.html`, referência do Script Runner | idem |
| [WARPGATE](https://warp.legacygamers.net/) | Instalador/updater de client kRO: 5 mirrors em paralelo, manifest assinado, tradução EN (ROenglishRE) e patch set WARP0716 integrados | candidato a reaproveitar o ambiente de teste in-game (client kRO stock) |
| [WARP0716 (CrazyBebop)](https://github.com/CrazyBebop/WARP0716) | 280 patches para o client kRO 2025-07-16 (37 recomendados), com guias de conteúdo custom (Custom Jobs/Shields/Homunculi) e DataFolderFirst/multi-GRF; ativo, virará LGN-WARP | o patcher do client de teste no WarpGate |
| [Neo-Mind/WARP](https://github.com/Neo-Mind/WARP) | O motor original de patches (Qt + scripts JS) — **arquivo histórico**: sem updates há ~2 anos, mas é o motor que o WARP0716 usa hoje; será substituído pelo LGN-WARP no "Part 3" | precedente histórico do WARP0716 |

### Conteúdo e tradução

| Fonte | O quê | Onde entrou no projeto |
|---|---|---|
| [ROenglishRE — RO Translation Project](https://github.com/llchrisll/ROenglishRE/) | Tradução EN de kRO Renewal (e pre-re), com prioridade kRO → jRO → iRO → … → LatamRO | candidata a tradução/lubs do client de teste |
| [ROTPDocs — Custom Official GRFs](https://llchrisll.github.io/ROTPDocs/misc/custom_officials/) | Download de `official_data.grf` e `kro_data.grf`: recursos de todos os servers oficiais (jRO, iRO, bRO, twRO, LatamRO…) que não estão no data.grf do kRO | **fonte alternativa de sprites** para a dependência do data.grf do Latam e para os GRFs perdidos da nuvem |
| [Divine Pride](https://divine-pride.net/) | Banco de dados de itens/quests/npcs (kRO, jRO, iRO…) | conferência de itens nos docs do bot |
| [Notas de update oficiais do kRO](https://ro.gnjoy.com/news/update/View.asp?seq=269) | Patch notes oficiais da Gravity | referência de conteúdo nos docs do bot |

> Referências da metade do bot Discord (YAGPDB e docs da comunidade) não
> entram aqui — ficam nos docs onde são usadas (`yagpdb-*.md`).

### Diagnóstico

| Fonte | O quê | Onde entrou no projeto |
|---|---|---|
| [Procmon (Sysinternals)](https://learn.microsoft.com/sysinternals/downloads/procmon) | Trace de I/O de arquivos do client | descoberta do loader de robes in-game (handoff) |
| [procmon-parser (PyPI)](https://pypi.org/project/procmon-parser/) | Leitura de `.pml` do Procmon em Python | `tools/pml_filtra.py` |

### Avaliados, sem uso direto hoje

- [evo-lua/evo-runtime](https://github.com/evo-lua/evo-runtime) — runtime
  LuaJIT genérico do autor do RagLite; nada no pipeline Python do projeto
  o utiliza. Reavaliar só se algum dia for preciso rodar Lua de verdade
  (ex.: interpretar lubs além de ler bytecode).
- [RagnarokResearchLab/CommunityProjects](https://github.com/RagnarokResearchLab/CommunityProjects)
  — catálogo curado de projetos da comunidade (clients, servers, tools);
  bom ponto de partida para achar ferramentas novas.
