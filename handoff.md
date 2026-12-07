# Handoff — discord-docs

> Estado do projeto em 2026-06. Leia o [README.md](README.md) primeiro:
> ele tem o guia de uso de todas as tools; isto aqui é o contexto de
> manutenção — onde estamos, por que as coisas são do jeito que são, e
> o que fica pendente.

## O que o projeto é

1. **Config/docs do bot Discord (YAGPDB)**: sistema de níveis (comandos
   1–7), menu de reação (8–10) e loja de mídia `-gif`/`-image` (11–14).
   Templates completos nos docs `yagpdb-*.md` — prontos para colar no
   dashboard. Os comandos estão no ar no servidor.
2. **Tooling de sprites Ragnarok (kRO)** em `tools/`: leitor GRF próprio
   (lê inclusive repacks com tabela partida), leitores SPR/ACT, índices,
   catálogo multi-GRF, e geradores de mídia.
3. **Mídia gerada e commitada**: os 98 emoticons do jogo em GIF lossless
   (`media/emotes/`, URLs prontas em `bot_urls.txt`), memes com sprites
   do jogo (`media/baphomet-up*.png`, `media/freyja-garra.png`).

## Onde estamos (validações fechadas)

- **Capa de asa Demi Freyja na Elemental Master fem montada: offsets
  corrigidos e aprovados.** Act final em
  [`variantes-act/act-editor-fix/`](variantes-act/act-editor-fix/) — 8
  direções com delta próprio sobre o original LatamRO (frente `(1,-50)`,
  resto na tabela do
  [acteditor-passo-a-passo.md](variantes-act/acteditor-passo-a-passo.md)).
  Regra de Z no renderizador do bot: asa **na frente do corpo** em todas as
  direções, **exceto na frente (a0), onde fica atrás** (o corpo montado é 1
  sprite único rider+montaria; asa atrás de frente = pontas aparecendo no
  rabo/lombo; na frente cobriria o peito do rider). Cabeça sempre por cima
  da asa (`head_pos = anchor_corpo − anchor_cabeça + xy_layer`).
  Ferramentas: [`tools/corrige_act.py`](tools/corrige_act.py) (patcher de
  offsets) e [`tools/acteditor-corrigir-asa.cs`](tools/acteditor-corrigir-asa.cs)
  (Script Runner do ActEditor). Pendente aplicar a mesma lógica nas outras
  capas (bloody, flower, ice) se precisarem.
- **Costura cabeça-corpo por âncoras de ACT: resolvida e validada.**
  Fórmula: `head_pos = anchor_corpo − anchor_cabeça + xy_layer`.
  - Pose em pé: TODAS as cabeças (masc. 13/28–42 × paleta 0–8 e fem.
    20/28–40 × 0–8) encaixam só com o lock — validado pixel a pixel.
  - Pose morta deitada (action 64+6): offsets de camada do repack
    divergem por cabeça (calibradas em épocas diferentes). Referência
    visual = cabeça 28. Correções: heurística (borda direita + centro
    vertical vs. a 28) e as tabelas manuais `HEAD_FIX` / `HEAD_FIX_FEM`
    no `render_meme_up.py` (valores no [tools/README.md](tools/README.md)).
  - Armadilhas conhecidas: cabeça 32 feminina tem ACT de geração trocada
    (âncora estilo masculino); cabeça 41 masculina tem cabelo que passa
    da borda direita do conteúdo — ambas quebram a heurística e por isso
    têm valor manual calibrado no olho.
- **Emoticons**: 98 GIFs lossless (paleta global exata, timing do campo
  `speed` do ACT). Regra `emote_XXX.gif` = `/e(XXX+1)` confirmada contra
  balões renderizados.
- **Índices GRF**: `tools/data/grf_index/*.json` commitados; são a única
  sobrevivência dos GRFs originais (os arquivos em si foram apagados do
  disco e vivem em nuvem pessoal). Payload re-extratável com
  `seek(srcpos+0x2E) → saligned → zlib`.

## Como regenerar cada entregável

| Entregável | Como |
|---|---|
| Emoticons GIF | `python tools/emotes_gift.py` (precisa `tools/data/emotes/emotion.spr/.act`; Pillow+numpy) |
| Meme "up" (qualquer variante) | `python tools/render_meme_up_universal.py --head N --hair C --floor v1\|prtmaze\|glast\|<bmp> --out x.png` |
| Memes aprovados (v1/v2) | `render_meme_up.py`, `render_meme_up_v2.py`, `render_meme_up_prtmaze.py`, `render_meme_up_glast.py` |
| Meme "garra" (Freyja) | `render_meme_garra.py` (usa `G:/advs_tex` da instalação do jogo p/ piso) |
| Jobs completos (referência) | `tools/render_all_jobs.py` (307/307 ok no último run) |

Todos os geradores de meme leem sprites de `G:\Ragnarok\data.grf` —
**caminho exclusivo desta máquina** (Event Horizon custom, 4.5 GB). Em
outro clone: baixar os GRFs da nuvem e usar `tools/grf_catalog.py` —
nenhuma tool de leitura depende de caminho fixo.

## Descobertas técnicas que valem ouro (detalhes em tools/README.md)

- GRF oficial 2020 (2.6 GB, "Master of Magic" 0x200): tabela partida em
  snapshots zlib — o `grf_extract.py` faz fallback multi-snapshot e lê
  praticamente tudo (amostra de 300: 297 ok).
- GRF do Latam instalado ("Event Horizon", b64+CSV próprio): só via GRF
  Editor (extração em `Downloads\sprite\`, já apagada desta máquina).
- Header canônico do `grf_pack.py` (o que faz o GRF Editor aceitar sem
  pedir senha): bytes `0x0F–0x1D` = `00 01 … 0E`; `0x1E` = offset da
  tabela rel. a `0x2E` (= 0 no nosso layout); `0x26` = n+7; `0x2A` =
  0x200.
- SPR v2.1+ (RGBA zlib/TGA) nunca apareceu em amostra — parser não
  suporta até aparecer.
- Nomes GRF = cp949. Mojibake: `s.encode('cp1252').decode('euc-kr')`
  desfaz. Legenda de pastas: [HANGUL_LEGENDA.md](HANGUL_LEGENDA.md).

## Pendências / conhecidos (nada bloqueante)

- 3 `.pal` do GRF 2020 não batem com o header de paleta assumido
  (falso negativo provável — não investigado).
- `render_meme_up_universal.py` e os one-shot extraem os sprites de
  que precisam para `tools/data/meme_src/` (gitignored) a cada run —
  regenerável, não commitar.
- O meme v1 original (`media/baphomet-up-legacy.png`) foi feito com sheets
  antigas; os novos (`baphomet-up-bg.png` e v2) usam o pipeline atual.
- `media/gifs/` tem 1 GIF legendado avulso (fonte YouTube); não há
  pipeline para ele.
- Preview local dos batches: `python -m http.server 8734` com cwd
  `tools/data` (`/jobs.html`, `/candidatos.html`).

## Limpeza de 2026-06 (o que saiu e por quê)

> Reestruturação do mesmo dia: os scripts viraram tool e hoje moram em
> `tools/` (incluindo os geradores de meme, antes em `media/_src`);
> tudo que as tools precisam (dados extraídos, índices, specs) ficou em
> `tools/data/` (gitignored, exceto `grf_index/` que é commitado). O
> `media/` sobrou só com a mídia publicada (PNGs/GIFs/URLs).

- Removidos do repo: pastas de teste de costura (`media/anchor-teste*`,
  `media/dead-teste-fem`, `media/universal-teste`) — o registro fica no
  histórico do git (commit `0396fff`).
- Removidos (estavam em `media/_src/`, hoje seria `tools/data/`): 33
  scripts de debug/probe
  one-shot (`dbg_*`, `probe*`, `idx_probe`, `run_idx*`, `check_*`,
  `badnames*`, `patch_*`, `validate_pack`, `verify_*`, `cmp_v2`,
  `clean_names_analysis`, `extract_html_text`), os clones de referência
  em D (`zextractor/`, `zgrf/` — recuperáveis do GitHub upstream), o
  material de vídeo (`yt/`) e os `__pycache__`.
- Mantidos de propósito, agora em `tools/`: os renderers utilitários
  (`render_all_jobs`, `render_dead`, `render_full`, `sheets`,
  `segment`, `pal_oracle`, `pal_ab_vs_rgba`, `rende_jobs`). Em
  `tools/data/`: `act_spec.md`, `candidatos.html`, `debug_head_4.png`
  (prova visual do fix de âncoras) e as pastas de dados (`jobs/`,
  `dead/`, `parts*`, `salvage/`, `meme_src/`, `grf_index/`, `emotes/`,
  `ko_event/`).
