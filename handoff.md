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
  calibrados para o renderizador do bot.** Deltas por direção sobre o
  original LatamRO (tabela no histórico do git — o act buildado não fica
  versionado; regenera com [`tools/corrige_act.py`](tools/corrige_act.py)).
  **Atenção:** esses offsets não batem com o in-game, onde o act original
  renderiza certo (ver seção da asa in-game abaixo). Regra de Z no
  renderizador do bot: asa **na frente do corpo** em todas as direções,
  **exceto na frente (a0), onde fica atrás** (o corpo montado é 1 sprite
  único rider+montaria; asa atrás de frente = pontas aparecendo no
  rabo/lombo; na frente cobriria o peito do rider). Cabeça sempre por cima
  da asa (`head_pos = anchor_corpo − anchor_cabeça + xy_layer`).
  Ferramentas: [`tools/corrige_act.py`](tools/corrige_act.py) (patcher de
  offsets) e [`tools/acteditor-corrigir-asa.cs`](tools/acteditor-corrigir-asa.cs)
  (Script Runner do ActEditor; tutorial:
  [acteditor-tutorial.md](acteditor-tutorial.md)). Pendente aplicar a mesma
  lógica nas outras capas (bloody, flower, ice) se precisarem.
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

## Asa custom in-game (kRO 2022 + rAthena local) — baseline aprovado

> Teste no **client kRO stock 2022** (com NEMO) contra rAthena + MariaDB
> locais. **Baseline aprovado em 2026-06**: a asa Demi Freyja (act
> original) renderiza in-game em todas as rotações, montada e desmontada,
> e no char-select/Alt+Q.
>
> **Testar a variante corrigida (deltas do act-editor) in-game foi
> considerado desnecessário** — o
> baseline in-game já prova a cadeia de carregamento, e o ajuste fino de
> offsets é validado por render (bot). Passo futuro registrado: sprite
> de montaria em que a asa não apareça renderizada por trás da montaria
> (hoje, no riding, as pontas aparecem no rabo/lombo quando a asa fica
> atrás do corpo).

- **Pasta `data/` funciona** com NEMO patch 35 (Read Data Folder First) +
  **patch 44 (Translate Client) DESMARCADO**. Caminhos coreanos precisam
  estar em **mojibake** (cp949→cp1252), pastas E arquivos: `로브`→`·Îºê`,
  `여`→`¿©`, `남`→`³²`. Arquivo com nome coreano verdadeiro dentro de
  pasta mojibake = NAME_NOT_FOUND **silencioso**.
- **Loaders assimétricos — a descoberta que destravou tudo:**
  - char-select/Alt+Q: usa spr+act da **subpasta** (`¿©\`).
  - **In-game: usa `<robe>.spr` do NÍVEL DA PASTA + act da SUBPASTA.**
    Sem o `<pasta>.spr`, o client tenta abri-lo a cada frame (~17 ms,
    NO_SUCH_FILE no Procmon) e não renderiza nada.
  - Par misturado (spr de uma fonte + act de outra) = render deslocado +
    **crash 0xc0000005 no login** (frame index fora do range do spr).
- **Cadeia de resolução:**
  - char-select: `char.robe` do banco (258) → `spriterobename.lub` →
    `data\sprite\·Îºê\c_demi_freyja_wing\¿©\` (spr+act Demi Freyja fem).
  - in-game: **View do item equipado** (`item_db.yml` 2501 Hood,
    View: 56) → `data\sprite\·Îºê\wings_of_raguel\` — spr de nível de
    pasta = spr Demi Freyja (290323 B); subpasta `¿©\` com os 4 arq fem;
    `³²\` com o stock WoR masculino.
  - O **sex do char no banco importa**: com `sex='M'` o client consultava
    os sprites `³²\` masculinos; trocado para `F`.
- **Viewid 258 fora do range 1..128 não renderiza in-game** no client
  2022, mesmo com arquivos carregando OK (o override `spriterobename.lub`
  na pasta data é lido como fonte Lua e funciona no char-select).
  Suspeita para item com id próprio: patch NEMO AddCLSRobe + lubs em
  `lua files\cls\` — **não testado**, passo futuro. **No client 2025 isso
  caiu por terra: 258 é id oficial e renderiza nativamente** (ver seção
  seguinte).

## Client 2025 (WarpGate) — asa Demi Freyja nativa via robe 258 (fechado)

> Setup: client local (Ragexe 2025-07-16, patcheado com o perfil
> recomendado do WARP0716) contra rAthena com PACKETVER 20250716.
> **Aprovado em 2026-12**: asa Demi Freyja renderiza in-game e no
> char-select com o robe **258** (`ROBE_C_Demi_Freyja_Wing`).

- **Sprite errado no char (raposa dourada / corpo de outro job) = look de
  GM do client.** A conta estava em `<admin>` no `clientinfo.xml`; o
  client 2025 desenha o "GM look" no lugar do sprite do job (char-select
  e NPCs ficam certos, só os chars da conta erram — @job também parece
  "não pegar"). Remover o `<admin>` do `clientinfo.xml` resolve. Os
  comandos `@` continuam funcionando porque permissão de GM é server-side
  (group_id no rAthena); o `<admin>` só muda o desenho.
- **A "asa dourada" que motivou a investigação era a montaria oficial**
  (`elemetal_master_riding_여`, a Demi Freyja de 9 caudas) desenhada pelo
  look de GM — não era nossa asa custom.
- **Robe 258 é oficial no client 2025**, mas o `data.grf` do WarpGate
  shipou o LUB sem os sprites (LUB mais novo que os arquivos): a tabela
  tem `ROBE_C_Demi_Freyja_Wing`, a pasta `c_demi_freyja_wing` não existe
  no GRF. A pasta oficial completa (708 arquivos, todos os jobs, `남`/`여`,
  com `_riding`) está no `official_decoded.grf`.
- **Solução aplicada**: extrair `data\sprite\로브\c_demi_freyja_wing\`
  inteira do `official_decoded.grf` para a pasta `data\` do client e apontar o
  item de teste (Hood, id 2501 no `db/import/item_db.yml` do rAthena —
  gitignored) para `View: 258`. Nada sobrescreve mais o Raguel 56; o
  `DATA.INI` voltou a ser só `1=data.grf` e o `asa_teste.grf` ficou
  encostado (só fazia sentido no client 2022).
- **Mojibake CP949 continua sendo a regra no client 2025** (WARP0716):
  arquivos soltos em `data\` só são achados se os nomes de pasta/arquivo
  coreanos estiverem em mojibake (`로브`→`·Îºê`, `여`→`¿©`, `남`→`³²`) —
  o client abre pela API ANSI do Windows. Nome coreano Unicode de verdade
  = "Cannot find File" (desta vez com popup de erro, melhor que o
  silencioso do 2022). Mesmo comportamento dentro do GRF: os paths da
  tabela têm que estar em cp949 (nosso `grf_pack.py` já faz isso).
- **Manifest do WARP**: fica na pasta do WARP0716
  (`Outputs/<exe>_patched.epi`), separada da pasta do jogo — é a prova
  real de quais patches ficaram ativos (WARP reporta sucesso mesmo sem
  aplicar). Confirmado no nosso exe: `GRFsFromIni` + `DataFolderFirst`
  ativos; `CustomJobs` **não** aplicado. Dúvidas de comportamento do
  Warp/WARP0716: o LGN Bot deles responde com precisão (inclusive achou
  a armadilha do mojibake e o guia em
  `https://legacygamers.net/paste/e1a6fbf30cbc`).
- **Índices do client 2025**: `tools/client_ids.py` gerou
  `tools/data/grf_index/ids_{jobs,headgears,armas,robes,npcs_mobs,itens,pets}_client2025.json`
  (jobs 3945 com `nome` do pcjobname, headgears 2944, armas 103, robes 342
  — incluindo o 258 —, npcs 5757, **itens 27408** do
  `SystemEN\LuaFiles514\itemInfo.lua` (fonte ROenglishRE, cp949 — o banco
  real do client, mais novo que o `iteminfo.lub` do GRF; com
  `--pasta-jogo` o tool usa ele + `itemInfo_C.lua` automaticamente) e
  pets 136 do `petinfo.lub` solto). **O iteminfo.lub do GRF sozinho mente
  sobre ids livres** (29001, ex., é o "Neev of INT" no itemInfo.lua).
  Não existem tabelas de id para homunculus/mercenary/elementals nem
  montarias (montaria = variante `_riding` do job); `shadowtable.lub` é
  `ShadowFactorTable` (fator visual), não ids. Hat effects
  (`hateffectinfo\*.lub`) não extraídos — passo futuro.
- **Item custom (parte 2, FECHADO)**: item próprio **30000** (livre no
  client e no rAthena; 29001 colidia com o kRO), AegisName
  `Asa_Demi_Freyja`, **`Costume_Garment: true`** + View 258 no
  `db/import/item_db.yml` do rAthena (gitignored) → equipa na aba
  **Costume**. Lado client: `SystemEN\itemInfo_C.lua`
  (`tbl_custom[30000]`, `costume = true` — patch `CustomItemInfoLub`)
  e, soltos na pasta `data\` do client:
  `texture\À¯ÀúÀÎÅÍÆäÀÌ½º\item\`+`collection\c_demi_freyja_wing.bmp`
  (ícone), `sprite\¾ÆÀÌÅÛ\c_demi_freyja_wing.spr/.act` (drop, extraído
  do official) e `sprite\¾Ç¼®\c_demi_freyja_wing.spr/.act` (render
  in-game — spr do nível da pasta da robe + act `elemetal_master_¿©`).
  Equips sem entrada no iteminfo mostram nome de outro item e **crasham
  ao equipar**.
- **Como o client 2025 renderiza garment equipado (fechado em 2026-12-09
  com observador + Procmon)**: usa o **caminho de robe** (`·Îºê`) para
  TODO MUNDO — observador e self-view — desde que a entrada do item no
  iteminfo tenha o **ClassNum da robe**. O lookup
  `sprite\¾Ç¼®\<identifiedResourceName>` é um **fallback pra item cujo
  ClassNum não aponta pra robe** (nosso 30000 tinha `ClassNum = 0` na
  `tbl_custom`; oficial 20578/Raguel tem 56 e nunca pede `¾Ç¼®`).
  Correção aplicada: `ClassNum = 258` no `itemInfo_C.lua` → 30000
  renderiza 100% via robe, popup sumiu, e o par `¾Ç¼®\c_demi_freyja_wing.*`
  ficou obsoleto (removido; backup em `data\_teste_observador\`).
  Evidência: equipar 20578 oficial = só ícone → drop → `·Îºê\wings_of_raguel\`,
  zero `¾Ç¼®` no trace; 30000 com ClassNum 258 idem. LGN Bot confirmou
  que o rAthena stock não manda nada apontando pra `¾Ç¼®` (canal de robe
  só carrega o View). Headgears oficiais moram em `¾Ç¼®»ç¸®\³²|¿©\` com
  prefixo de gênero — forma de caminho diferente.
- **Ativos faltando = loop de popup, não retry silencioso**: faltando
  ícone (`item\<res>.bmp`) ou drop (`¾ÆÀÌÅÛ\<res>.spr/.act`), o client
  entra em **loop infinito de popup** `Spr:: Cannot Find File` (cada OK
  gera outro; caminho no dialog sai SEM a barra) e o jogo fica inutilizável
  até matar o processo — confirmado em gate 100% fresco com 480252
  (trace3). Robe faltando no char-select dá o mesmo loop (char com robe
  sem sprites no grf não loga). **Recuperação via DB** (char offline):
  `UPDATE inventory SET equip = 0 WHERE nameid = X;` /
  `DELETE FROM inventory WHERE nameid IN (...);` e **também**
  `UPDATE `char` SET robe = 0 WHERE ...` (o look da robe fica salvo na
  tabela `char` e o char-server reenvia no char-select mesmo sem item).
- **Armadilha do mojibake no data.grf (atualizado 2026-12-09)**: o grf
  shipa a árvore de texturas com nome corrompido (`¯ÀúÀÎÅÍÆäÀÌ½º\` na
  raiz, primeiro byte descartado + `0x73` anexado; 28.981 entradas) —
  ícones/collections inalcançáveis. **No grf atual do catálogo
  (2026-12-04) a situação piorou**: não existe árvore com nome bom
  (`texture\유저인터페이스\item\` = 0 arquivos no grf e nada no conteúdo
  solto) e drops básicos (jellopy) também não estão alcançáveis —
  conteúdo 04/12 reconhecidamente incompleto (Discord deles). Solução
  dos ícones segue a mesma: extrair do `official_decoded.grf` e soltar
  em `data\texture\À¯ÀúÀÎÅÍÆäÀÌ½ós\` (mojibake correto). **O launcher
  só serve o grf 04/12** (download completo de 3,9 GB como
  `data.grf.wgpart`) e **atualiza o `data.grf` in-place sozinho** (o
  WarpGate foi atualizado dessa forma em 09/12 07:53); não há canal
  estável — o "16/07/25" do catálogo é client + game content, o grf vem
  sempre o mais novo. Gate fresco de teste: instalar, patchear
  Recommended, e pausar o download do update se quiser congelar o grf
  de instalação; `data.grf.wgpart` só vira GRF quando o download
  completa (ledger de 58 segmentos).
- **Operação do servidor**: MariaDB = serviço do Windows; rAthena sobe
  com `subir_servidor.bat` (3 janelas: login 6900, char 6121, map).
  **Nunca subir os servers de dentro da sessão do agente** — morrem
  quando o app reinicia. Servers "caídos" após recompilação = só subir
  de novo.
- **PENDÊNCIA ATIVA — suporte a GRF 0x300 ("Event Horizon") no
  `tools/grf_extract.py`**: o data.grf do catálogo atual (2026-12-04)
  usa o formato 0x300 do GRF Editor (magic `Event Horizon`, compacto que
  15 bytes) e nosso leitor não parseia — cai no fallback de snapshots,
  que mistura tabelas velhas de delta e gera entradas-fantasma (foi daí
  a contagem errada de "28.981 entradas corrompidas" e "zero ícones com
  nome bom"; in-game Red Potion tem ícone/collection normais e o LGN Bot
  vê ~10.600 arquivos em `data\texture\유저인터페이스\item\`). Layout
  0x300 (fonte: LGN Bot, paste `7a31e4e7a404`, baseado no grfls.py PR
  #334 e no GRF Editor):
  - Header: 46 bytes. 0..15 signature NUL-terminada (comparar só até o
    NUL); 15..30 key (sem uso); 30..38 **table offset u64 LE relativo ao
    fim do header (+46)**; 38..42 file count u32 **verbatim** (não é
    count - seed - 7 como no 0x200); 42..46 version = 0x300.
  - Em table_offset + 46: u32 key_block_length (novo em 0x300), u32
    table compressed size, u32 table real size, ... tabela zlib, ...
    key block (key_block_length bytes) logo após o zlib, se nonzero.
  - Entrada: `nome\0` + 21 bytes: u32 compressed, u32 compressed_aligned,
    u32 real, u8 flags, **u64 offset (+46)**.
  - Mis-tagged: se o high dword do offset `>> 8` != 0, é um 0x200
    etiquetado de 0x300 → parsear como 0x200 (heurística do GRF Editor;
    com header "Master of Magic", 0x300 usa header 0x200).
  - Flag 0x80 ("protected"): dados decodificados com o key block do fim;
    nomes são texto puro — indexador de paths não precisa decriptar.
  - Tipo 0 com compressed == real: arquivo stored, não diretório.
  - Validação: comparar contagem de entradas com o GRF Editor; checar
    que `data\texture\유저인터페이스\item\red_potion.bmp` existe (~10.600
    bmps nessa pasta) e que a leitura de um bmp (magic `BM`) funciona.
    `grf_extract.Grf.read()/list_prefix` são os métodos usados pelos
    demais tools (grf_catalog, pega, lub_reader).
  - Pós-fix: reescrever o **Post B** pro #community-support sem a
    alegação de "ícones inalcançáveis" (retratação: era o nosso parser);
    o achado que fica é "client stock entra em loop infinito de popup
    quando o drop sprite do item não é shipado" (480252 em gate fresco,
    trace3) + resposta do bot no paste `7a31e4e7a404` (parte 3). Post A
    (ClassNum/robe, 963 chars) já está pronto pra postar.
- **Pendência do client 2025**: distorção no zoom (afeta NPCs também) —
  possível suavização/bilinear do client novo; sem patch testado.
  Fonte pequena também pendente (patch de fonte do WARP0716).
- **Diagnóstico**: Procmon gravando `.pml` + [`tools/pml_filtra.py`](tools/pml_filtra.py)
  (precisa `pip install procmon-parser`; `log.date()` é método). Os
  one-shots da sessão viraram tools: `pml_filtra.py` (traces) e
  [`tools/lub_reader.py`](tools/lub_reader.py) (bytecode Lua dos lubs,
  incl. busca de viewid por nome de pasta).
- **Checklist de item custom (atualizado com o que funcionou de fato):**
  1. Server: item no `db/import/item_db.yml` (costume →
     `Costume_Garment: true`; `View` mantém o robe id pra compat, mas o
     client 2025 não o usa no render in-game).
  2. Ícones: `texture\À¯ÀúÀÎÅÍÆäÀÌ½º\item\<res>.bmp` +
     `collection\<res>.bmp` soltos (se não existirem no data.grf).
  3. Sprite de drop: `sprite\¾ÆÀÌÅÛ\<res>.spr/.act` soltos — **sem eles
     o jogo trava** (loop por frame), não dá só erro.
  4. Render in-game: `sprite\¾Ç¼®\<res>.spr` (pode ser o spr de nível da
     pasta da robe) + `.act` soltos.
  5. Char-select (robe): pasta completa `sprite\·Îºê\<res>\` com
     `<res>.spr` de nível de pasta + subpastas `¿©`/`³²`.
  6. iteminfo: `SystemEN\itemInfo_C.lua` `tbl_custom[id]` (nome, res,
     `costume`). Restart do client pra reler.
  Tudo com nomes coreanos em mojibake. Id novo: conferir livre no
  `ids_itens_client2025.json.gz` (itemInfo.lua, não o lub do GRF) e no
  item_db do rAthena. Não precisa de `cls\`/AddCLSRobe nem de lubs de
  robe — o client 2025 não usa o caminho de robe para itens equipados.

## Como regenerar cada entregável

| Entregável | Como |
|---|---|
| Emoticons GIF | `python tools/emotes_gift.py` (precisa `tools/data/emotes/emotion.spr/.act`; Pillow+numpy) |
| Meme "up" (qualquer variante) | `python tools/render_meme_up_universal.py --head N --hair C --floor v1\|prtmaze\|glast\|<bmp> --out x.png` |
| Memes aprovados (v1/v2) | `render_meme_up.py`, `render_meme_up_v2.py`, `render_meme_up_prtmaze.py`, `render_meme_up_glast.py` |
| Meme "garra" (Freyja) | `render_meme_garra.py` (usa a pasta `advs_tex` do Latam p/ piso) |
| Jobs completos (referência) | `tools/render_all_jobs.py` (307/307 ok no último run) |

Todos os geradores de meme leem sprites do **data.grf do Latam**
("Event Horizon" custom, 4.5 GB) — a constante no topo de cada gerador
aponta para ele; ajuste para o seu data.grf. Em outro clone: baixar os
GRFs da nuvem e usar `tools/grf_catalog.py` — nenhuma tool de leitura
depende de caminho fixo.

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
- RO stock: root do MariaDB local sem login (recuperação via
  `--skip-grant-tables`, pendente); senha do user `rathena` rotacionada.
  **Nunca ler arquivos de credenciais.**
- Item custom com id/view próprio (>128) in-game: depende de testar
  AddCLSRobe + lubs de classe (ver seção acima).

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
