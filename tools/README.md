# Tools — caixa de ferramentas do wrestling com GRF de ragnarok (kRO)

> Guia de uso geral de todas as tools (com exemplos e pipelines): veja o
> [README na raiz](../README.md). Este aqui é o índice técnico.

Tudo roda com Python 3.x, a partir da raiz do repo. Só `emotes_gift.py`
precisa de extras: `pip install pillow numpy`.

## Leitores (biblioteca, reutilizáveis)

| Tool | O quê | Uso |
|---|---|---|
| [`grf_extract.py`](grf_extract.py) | Leitor `.grf` v1xx/v2xx/v3xx + 0x300 "Event Horizon" (kRO incluso, com obfuscação de tabela e fallback multi-snapshot p/ GRFs repackados) | `from grf_extract import Grf; g = Grf(path); g.read(r'data\sprite\...')` |
| [`grf_index.py`](grf_index.py) | Indexa um GRF em JSON (`nome → [srcpos, srclen, saligned, declen, ftype]`) com nomes cp949 corretos; também extrai por prefixo | `python tools/grf_index.py build <arquivo.grf> <saida.json> [--prefix data\palette]` · `sample` · `extract` |
| [`grf_pack.py`](grf_pack.py) | Reempacota GRFs num único GRF com nomes corretos: payloads zlib copiados verbatim, dedup por md5, header no layout canônico kRO (o que o GRF Editor aceita sem pedir senha) | `python tools/grf_pack.py <saida.grf> <base.json> [override.json ...]` — o **último** JSON é o primário |
| [`grf_index_full.py`](grf_index_full.py) | Index completo de qualquer GRF, inclusive repacks com tabela partida: por arquivo salva `[srcpos, srclen, saligned, declen, ftype, [snapshots]]` + stats por extensão/pasta. Saída em `tools/data/grf_index/<nome>.full.json` | `python tools/grf_index_full.py <arquivo.grf> <saida.json>` |
| [`grf_catalog.py`](grf_catalog.py) | Catálogo unificado de todos os `*.full.json` (sem caminho fixo): mapeia cada arquivo → GRFs que o têm, com ordem de prioridade e fallback automático quando um GRF tem o arquivo corrompido | `python tools/grf_catalog.py --rebuild` · `python tools/grf_catalog.py <pasta_dos_grfs> <arquivo> [...]` (resolve e mostra de qual GRF veio) |
| [`pega.py`](pega.py) | Atalho do dia a dia: dado um caminho dentro do GRF, extrai do GRF certo (via catálogo, com fallback e validação de magic) sem precisar saber de onde veio | `python tools/pega.py data\sprite\몬스터\baphomet.spr [--pasta <pasta_dos_grfs>] [--para <dir>]` · `--listar data\texture\프론테라` |
| [`robe_ids.py`](robe_ids.py) | Extrai a tabela oficial de robes de um data.grf (`spriterobeid` + `spriterobename` → viewid, constante e pasta) para JSON; referência p/ escolher viewids válidos (no client 2022 a tabela vai só até 127; no 2025 oficial vai além — ex.: 258 = ROBE_C_Demi_Freyja_Wing) | `python tools/robe_ids.py <data.grf> <saida.json>` · saídas: `data/grf_index/robe_ids_client2022.json`, `robe_ids_client2025.json` |
| [`client_ids.py`](client_ids.py) | Extrator geral de tabelas de ids visuais de um data.grf. Para os lubs simples de pares (jobs, headgears, armas, robes, npcs) usa um interpretador de registradores que agrupa por `SETGLOBAL`; para o `iteminfo.lub` (tabela aninhada grande) usa um mini-VM de construtores de tabela (`constroi_tabelas`) que resolve `tbl[id] = {...}` com sub-tabelas e arrays (`SETLIST`) | `python tools/client_ids.py <data.grf> <pasta_saida>` · saídas: `data/grf_index/ids_{jobs,headgears,armas,robes,npcs_mobs,itens,pets}_<tag>.json` |
| ↳ overrides soltos | Com `--pasta-jogo <client>`, substitui o `iteminfo.lub` do GRF pelo `SystemEN\LuaFiles514\itemInfo.lua` em fonte (o banco real do client, ROenglishRE, ~27k itens em cp949 — 29001, ex., é o "Neev of INT", não livre!), mergeia `SystemEN\itemInfo_C.lua` (`tbl_override` sobrescreve, `tbl_custom` só acrescenta) e extrai `petinfo.lub`/`pcjobname.lub` soltos (`data\luafiles514\lua files\datainfo\`): `ids_pets` (PetNameTable via consts jobtbl) e campo `nome` nos jobs (PCJobNameTable via JOBID) | `python tools/client_ids.py <data.grf> <pasta_saida> --pasta-jogo <pasta_do_client>` |
| [`spr_reader.py`](spr_reader.py) | Leitor `.spr` v1.2/v2.0 → imagens paletadas (index 0 = transparente); suporta paleta externa | `from spr_reader import read_spr` · CLI: `python tools/spr_reader.py <in.spr> <out.png> [external.pal]` |
| [`act_reader.py`](act_reader.py) | Leitor `.act` (todas as versões 2.x, incl. a cauda v2.4/+ das sprites de player) + composição/render de frames e contact sheets | `from act_reader import read_act, render_frame, export_action` |
| [`fix_names.py`](fix_names.py) | Conserta nomes mojibake de pastas extraídas (cp1252 ↔ euc-kr roundtrip) | `python tools/fix_names.py <pasta>` (dry-run) · `--apply` |
| [`lub_reader.py`](lub_reader.py) | Leitor de bytecode Lua 5.1 dos `.lub` do client (constantes decodificadas de cp949, disassembly, busca de viewid de robe por nome de pasta via `--pares`) — le de dentro do GRF ou de arquivo solto; parser recursivo que pula a debug info (protos aninhados) | `python tools/lub_reader.py 'data\luafiles514\lua files\datainfo\spriterobename.lub' --grf <data.grf do client kRO> --pares --procurar raguel` · `--procurar` · `--disasm` |
| [`pml_filtra.py`](pml_filtra.py) | Filtro de trace do Procmon (`.pml`): eventos de arquivo por processo e palavras-chave no caminho, com dedup e modo panorama — foi assim que se descobriu o loader assimétrico de robes in-game (spr de nível de pasta + act de subpasta). Precisa `pip install procmon-parser` | `python tools/pml_filtra.py trace.PML --processo ragexe --contem wings_of_raguel --dedup` · `--panorama` |
| [`corrige_act.py`](corrige_act.py) | Patch binário de OffsetX/OffsetY em `.act` (deltas por ação, p/ corrigir capa de asa deslocada na montaria); revalida relendo o arquivo | `python tools/corrige_act.py entrada.act saida.act --acoes 0,1,3 dx dy` (sem `--acoes` aplica em tudo; DY+ desce) |
| [`acteditor-corrigir-asa.cs`](acteditor-corrigir-asa.cs) | O mesmo ajuste, mas dentro do ActEditor (Script Runner) — fluxo manual no [acteditor-tutorial.md](../acteditor-tutorial.md) | Colar no `Scripts > Script Runner` do ActEditor |

## Geradores

| Tool | O quê | Uso |
|---|---|---|
| [`emotes_gift.py`](emotes_gift.py) | 98 emoticons do kRO (`emotion.spr/.act`) → GIF **lossless** (paleta global exata, timing do campo `speed` do ACT). Saída em `media/emotes/` + legenda | `python tools/emotes_gift.py` |
| [`../tools/render_meme_up_universal.py`](../tools/render_meme_up_universal.py) | Gerador universal do meme do Baphomet ("você está atrapalhando meu up"): cabeça, cor de cabelo e piso configuráveis por linha de comando; cada combinação gera um PNG novo sem tocar nos existentes | `python tools/render_meme_up_universal.py --listar` · `--head 13..42 --hair 0..7 --floor v1\|prtmaze\|glast\|<caminho.bmp> --out media/x.png` |

Variantes prontas do mesmo meme (geradores one-shot em `tools/`):
`render_meme_up.py` (v1, piso procedural), `render_meme_up_v2.py` (v2 das 3
cenas, cabeça 35/cabelo 6), `render_meme_up_prtmaze.py` (piso real do
Prontera Maze) e `render_meme_up_glast.py` (piso de Glast Heim resgatado).
O `render_meme_garra.py` é o gerador do meme "cadê a garra?" (Freyja).

### Costura cabeça-corpo (`render_meme_up.py`)

- O lock do jogo é o par de âncoras do ACT: `head_pos = anchor_corpo −
  anchor_cabeça + xy_layer`. Na pose em pé, TODAS as cabeças encaixam
  com o lock puro — validado para masculino (16 cabeças × 9 paletas) e
  feminino (15 × 9); o registro visual dos testes ficou no histórico do
  git (commits `0396fff`).
- Na **pose morta deitada** (action 64+6) os offsets de camada do repack
  divergem por cabeça (foram calibrados em épocas diferentes). A referência
  visual é a cabeça 28; cabeças fora dela recebem correção de duas formas:
  heurística (alinha borda direita + centro vertical do conteúdo vs. a 28)
  ou as tabelas manuais calibradas no olho, que têm prioridade:
  - `HEAD_FIX` (masculino): 35 (+2,+1) · 38 (+3,−2) · 39 (+3,−3) ·
    41 (0,+1) · 42 (+3,+0.5)
  - `HEAD_FIX_FEM` (feminino): 30 (−1.5,0) · 31 (+2,−5) · 32 (+2,−5) ·
    37 (+0.5,−1.5) · 38 (+2.5,+0.5) · 39 (+2.5,+1) · 40 (+1.5,−0.5)
  - `render_person(..., head_no=N, gender="f")` seleciona corpo/referência
    femininos (o padrão é masculino, que os geradores usam).
  - Armadilhas registradas: a 32 feminina tem ACT de geração trocada
    (âncora estilo masculino) e a 41 masculina tem cabelo que passa da
    borda direita do conteúdo — ambas quebram a heurística, por isso têm
    valor manual.

### Composição com capa/robe (`로브`) e z-order

- Jobs 3rd/4th (ex. `elemetal_master`, com typo no GRF) seguem a estrutura
  clássica: corpo em `data\sprite\인간족\몸통\{남|여}\{job}_{gen}.spr`,
  paletas de roupa em `data\palette\몸\{job}_{gen}_{0..7}.pal` e cabeça em
  `data\sprite\인간족\머리통\{남|여}\{N}_{gen}.spr` + `palette\머리\...`.
  A pasta nomeada do job (`인간족\{job}\`) guarda só as variantes POR ARMA
  (`{job}_{gen}_{item_id|arma}.spr` — 책 livro, 롯드 cajado, etc.), que são
  um actor a mais sobre o mesmo anchor, não o corpo.
- Capas/asas ficam em `data\sprite\로브\{capa}\{남|여}\{job}_{gen}.spr/.act`
  (o act da capa tem as mesmas 104 actions do corpo; desenha-se com o
  mesmo `ai/fi` e o mesmo anchor). Nem toda capa tem variante por job.
- **Z-order (validado visualmente):** a capa acompanha as costas do
  personagem, então a ordem de desenho depende da direção:
  - **De frente** (câmera vê a face — idle `ai=0`): capa **atrás** do
    corpo — ordem capa → corpo → arma → cabeça. Desenhar por cima
    "veste" a capa no personagem e cobre o corpo (errado).
  - **De costas** (câmera vê o verso — idle `ai=4`): capa **na frente** do
    corpo (entre câmera e personagem) — ordem corpo → arma → cabeça →
    capa. É ela que mostra o selo/verso da capa e cobre o corpo.
  - Vistas laterais (`ai=2`/`ai=6`) ficam certas com a capa atrás.
- Direções do idle: `ai` 0–7 = 8 direções (0 = frente/sul, 4 = costas/
  norte, 2 e 6 = lados). O frame 0 de cada action pode ser vazio
  (`spr_index=-1`): use o primeiro frame com sprite real.

## Utilitários de enchant e encoding

Estes utilitários aceitam a pasta raiz do rAthena por argumento e não dependem
de paths fixos de máquina. Os geradores compartilham `enchant_db_common.py`.

| Tool | Uso |
|---|---|
| [`scan_npc_encodings.py`](scan_npc_encodings.py) | Escaneia uma pasta em busca de padrões em UTF-8/UTF-16: `python tools/scan_npc_encodings.py <pasta> --pattern booster --pattern valkyrie` |
| [`enchant_db_ranges.py`](enchant_db_ranges.py) | Resume alvos e materiais de `item_enchant.yml`: `python tools/enchant_db_ranges.py <pasta-rathena>` |
| [`gen_lista_itens_compacta.py`](gen_lista_itens_compacta.py) | Gera comandos `@item` consolidados: `python tools/gen_lista_itens_compacta.py <pasta-rathena> --groups 1-5,26-30 --output itens.txt` |
| [`gen_lista_itens_teste.py`](gen_lista_itens_teste.py) | Gera Markdown com alvos, materiais e totais: `python tools/gen_lista_itens_teste.py <pasta-rathena> --groups 31 --output lista.md` |

Sem `--groups`, os geradores processam todos os entries. Para executar os testes:
`python -m unittest discover -s tools/tests`.

## Scripts históricos (one-shot — os GRFs de Downloads foram apagados)

São o registro de **como** os JSONs de `tools/data/grf_index/` nasceram;
só rodam de novo se você recriar os GRFs/pastas de referência.

| Tool | O quê |
|---|---|
| [`custom_v2_index.py`](custom_v2_index.py) | Higienizou os 30.2k nomes quebrados do custom_decoded (match por sufixo de nome + md5 de payload) → `custom_v2.json` |
| [`custom_v2_round2.py`](custom_v2_round2.py) | Rodada 2: reparou prefixos de pasta via árvore de parent-paths (custom v1 + classic) |
| [`idx_fresh_official.py`](idx_fresh_official.py) | Regenerou o `official_fresh.json` do GRF oficial re-baixado |
| [`cross_validate.py`](cross_validate.py) | Provou que offsets do índice leem os mesmos bytes da extração do GRF Editor (amostra de 300) |

## Convenções do ecossistema

- **Índices** (`tools/data/grf_index/`, commitados com `-f`, incluindo os
  `.full.json.gz` e o `catalog.json.gz` — gzip -9; leitura sempre por
  [`json_idx.py`](json_idx.py), que aceita `.json` e `.json.gz`):
  leves: `nome cp949 unicode → [srcpos, srclen, saligned, declen, ftype]`;
  full: mesmo registro + snapshots de tabela e stats por extensão/pasta;
  payload = `seek(srcpos + 0x2E) → saligned bytes → zlib → declen`.
  São a única sobrevivência dos GRFs originais apagados.
- **Header canônico do `grf_pack.py`** (por que o GRF Editor aceita): bytes
  `0x0F-0x1D` = `00 01 02 … 0E`; `0x1E` = offset da tabela relativo a `0x2E`
  (nosso layout = `0`); `0x22` seed = 0; `0x26` = n+7; `0x2A` = versão 0x200.
  GRF Editor pedindo senha 99% das vezes = header em offset errado.
- **Nomes de arquivo GRF** são bytes cp949 (coreano). Mojibake em tela:
  GRF Editor → Settings → Display encoding → Korean (949). Em código,
  `nome.encode('cp1252').decode('euc-kr')` volta do mojibake.
- **Dados extraídos: fonte re-extratável, mas SÓ na máquina original.** No
  ambiente original, os `.spr/.pal` extraídos e os GRFs decodificados
  podiam ser apagados porque o GRF-fonte vivo, o **data.grf do Latam**
  (Event Horizon custom, 4.5 GB), cobre tudo. **Em outra máquina/clon**
  esse GRF não existe: o que sobra de re-extrair os dados originais
  são os índices commitados e os GRFs na nuvem pessoal do dono do repo.
