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
- **Inventário de visuais do grf kRO (2026-12-04) + teste in-game:
  fechado.** Cruza o iteminfo do client 2025 (2.944 headgears + 342
  robes) com assets reais nos dois GRFs (`_visuais_scan.py` em
  `tools/data/grf_index/`). Números: robes 215 no kRO / 102 só no
  official_decoded / 25 em nenhum; headgears 1.031 no kRO (todos
  ClassNum < 2000 — zero `C_*` moderno shipa no kRO; 953 clássicos
  aposentados) / 418 só no complemento / 1.495 em nenhum; 4 com sprite
  de um gênero só (420, 1237, 1317, 1470). Casar pastas de robe
  **ignorando case** (198 só batem em minúsculas). In-game validado com
  3 cobaias do kRO, todos renderizaram sem popup: `@item 19578`
  (C_Goggle, ClassNum 1 → `악세사리\남\남_고글`), `@item 20765`
  (C_Archangel_Wing, View 1 → `로브\천사날개\`), `@item 20525`
  (C_Bloody_Wing, View 33 → `로브\c_bloody_wing\`). Visuais só no
  official_decoded seguem o esquema do complemento já validado (caso
  480252). Entregáveis (gitignored, regeneráveis):
  `visuais_kRO_20261204.json`, `classnum_index_client2025.csv` (3.286
  ClassNums, UTF-8 BOM), `visuais_disponiveis_kRO_20261204.md`.
- **Vazamento de estado login/slot entre o cliente de teste e o Latam:
  resolvido e validado (2026-12-10).** Causa: os dois clientes usam as
  mesmas chaves de registro — `HKLM\SOFTWARE\WOW6432Node\Gravity
  Soft\Ragnarok` (valores `ID`, `CURSLOT`, `CHECKSAVE`, `PASSWORD`,
  `PROVIDERNAME`, posições de UI) e `HKCU\Software\Gravity\RagnarokOnline\RagPath`.
  Diagnóstico: traces de Procmon **executados pelo usuário** e parseados
  offline com `pip install procmon-parser` (o agente NÃO executa o
  Procmon — ver AGENTS.md). Paths de registro nos traces usam prefixo
  `HKCU\`/`HKLM\`.
  - Fix: hex-patch no exe patched (strings únicas no binário, mesmo
    tamanho): `Software\Gravity Soft\Ragnarok` → `Software\Gravity
    Test\Ragnarok` (30 B) e `Software\Gravity\RagnarokOnline` →
    `Software\Gravity\Ragnarok-Teste` (31 B). Para reverter, basta
    trocar de volta.
  - **Pré-requisito**: a chave `HKLM\SOFTWARE\WOW6432Node\Gravity
    Test\Ragnarok` precisa existir (vazia) antes do primeiro login —
    importar [tools/criar_chave_gravity_test.reg](tools/criar_chave_gravity_test.reg).
    Sem ela o cliente **não abre**: processo sobe (~130 MB) sem janela
    e pendurado (no fluxo oficial quem cria a chave é o instalador).
  - Validado: 1º login do teste veio com ID vazio e gravou só em
    `Gravity Test`; o `Gravity Soft` manteve o ID do Latam intacto; o
    Latam continua preenchendo o próprio ID.
  - Armadilhas relacionadas: cliente pendurado sem janela deixa processo
    vivo que bloqueia novas instâncias (finalizar no Gerenciador de
    Tarefas); clientes do Latam rodando seguram o limite de instâncias
    do GameGuard; ambos rodam elevados (por isso gravam em HKLM).
  - Pacote do amigo (`WarpGate_cliente_teste.zip`, regenerado em
    2026-12-10): exe com o patch de registro + itemInfo das pedras +
    `criar_chave_gravity_test.reg` + `LEIA-ME.txt` com os 3 passos
    (extrair, importar o `.reg`, primeiro login com ID vazio). As
    cópias de conveniência na raiz do zip (`data/clientinfo.xml`,
    `data/sclientinfo.xml`, `SystemEN/itemInfo_C.lua`) foram
    preservadas/atualizadas — lembrar delas em futuras regenerações.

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
  `tbl_custom`; oficial 20578/Raguel tem 56 e nunca pede `¾Ç¼®`). Esse fallback roda **só no self-view de quem equipa**. No observador
  o **resultado** foi validado (com os arquivos de 악세 fora do
  caminho, a asa renderizou pra ele — ele não usa o caminho de
  acessório; protocolarmente o client dele só recebe LOOK_ROBE, sem
  identifiedResourceName), mas os **pedidos exatos não foram
  traçados** (sem Procmon no client do observador) — é inferência,
  não observação. E vale só pra View **mapeado** na tabela de robes:
  pra View sem entrada (150 do 480252, 156), ninguém tem de onde
  desenhar — nem o observador.
  Correção aplicada: `ClassNum = 258` no `itemInfo_C.lua` → 30000
  renderiza 100% via robe, popup sumiu, e o par `¾Ç¼®\c_demi_freyja_wing.*`
  ficou obsoleto (removido; backup em `data\_teste_observador\`).
  Evidência: equipar 20578 oficial = só ícone → drop → `·Îºê\wings_of_raguel\`,
  zero `¾Ç¼®` no trace; 30000 com ClassNum 258 idem. LGN Bot confirmou
  que o rAthena stock não manda nada apontando pra `¾Ç¼®` (canal de robe
  só carrega o View). Headgears oficiais moram em `¾Ç¼®»ç¸®\³²|¿©\` com
  prefixo de gênero — forma de caminho diferente.
- **Ativos faltando = loop de popup, não retry silencioso**: o client
  entra em **loop infinito de popup** `Spr:: Cannot Find File` (cada OK
  gera outro; caminho no dialog sai SEM a barra) e o jogo fica
  inutilizável até matar o processo — confirmado em gate 100% fresco com
  480252 (trace3), onde ícone e drop sprite faltavam juntos; o gatilho
  confirmado do loop é o **drop sprite não shipada** (framing do Post B;
  ícone faltando sozinho não foi testado isolado). Robe faltando no char-select dá o mesmo loop (char com robe
  sem sprites no grf não loga). **Recuperação via DB** (char offline):
  `UPDATE inventory SET equip = 0 WHERE nameid = X;` /
  `DELETE FROM inventory WHERE nameid IN (...);` e **também**
  `UPDATE `char` SET robe = 0 WHERE ...` (o look da robe fica salvo na
  tabela `char` e o char-server reenvia no char-select mesmo sem item).
- **Mojibake CP949 continua sendo a regra no client 2025** (WARP0716):
  arquivos soltos em `data\` só são achados se os nomes de pasta/arquivo
  coreanos estiverem em mojibake (`로브`→`·Îºê`, `여`→`¿©`, `남`→`³²`) —
  o client abre pela API ANSI do Windows. Nome coreano Unicode de verdade
  = "Cannot find File" (desta vez com popup de erro, melhor que o
  silencioso do 2022). Dentro do GRF os paths da tabela têm que estar em
  cp949 (o `grf_pack.py` já faz isso). **O grf 04/12 (0x300) shipa a
  árvore de ícones com nome coreano bom** (`texture\유저인터페이스\item\`,
  10.597 bmps) — a "árvore corrompida `¯ÀúÀÎÅÍÆäÀÌ½º`" era real só no grf
  antigo de 4,49 GB (pre-1.0.15); no 04/12 era fantasma do parser velho.
  O conteúdo 04/12 tem furos reais, mas de sprites: ex. 480252 não tem
  ícone/drop/act sob nenhum nome (viral no Post B). **O launcher só serve
  o grf mais novo** (download completo de 3,9 GB como `data.grf.wgpart`)
  e **atualiza o `data.grf` in-place sozinho** (o WarpGate foi atualizado
  dessa forma em 09/12 07:53); não há canal estável — o "16/07/25" do
  catálogo é client + game content, o grf vem sempre o mais novo. Gate
  fresco de teste: instalar, patchear Recommended, e pausar o download do
  update se quiser congelar o grf de instalação; `data.grf.wgpart` só
  vira GRF quando o download completa (ledger de 58 segmentos).
- **Operação do servidor**: MariaDB = serviço do Windows; rAthena sobe
  com `subir_servidor.bat` (3 janelas: login 6900, char 6121, map).
  **Nunca subir os servers de dentro da sessão do agente** — morrem
  quando o app reinicia. Servers "caídos" após recompilação = só subir
  de novo.
- **Suporte a GRF 0x300 ("Event Horizon") no `tools/grf_extract.py` —
  FECHADO (2026-12-10)**: o `Grf` parseia o formato nativo (layout
  documentado no docstring do módulo; fonte: paste do LGN Bot
  `7a31e4e7a404`, baseado no grfls.py PR #334 e no GRF Editor). Inclui a
  heurística de 0x200 mal-etiquetado (high dword do primeiro offset,
  `>> 8`, != 0 → reparsa como 0x200), header "Master of Magic" + 0x300 →
  header 0x200 (rsu patcher), tipo 0 com compressed == real = arquivo
  stored, e flag 0x80 "protected" indexada mas não decifrada (read()
  levanta NotImplementedError; nomes são texto puro). Validação no
  data.grf WARP 04/12 (pasta `WarpTeste` do drive de jogos,
  <ip> B):
  **264.105 entradas** (= count verbatim do header; bate com o ~264 mil
  do GRF Editor; tabela consumida byte a byte, resto zero; 264.075 zlib
  + 30 stored, zero diretórios); `texture\유저인터페이스\item\` tem
  **10.598 arquivos (10.597 bmps)** — o ~10.600 do bot; leituras com
  magic certo (bmp→`BM`, spr→`SP`, act→`AC`); amostra 230/230 ok.
  **Retratação completa das alegações antigas**: a árvore de ícones com
  nome coreano bom existe e é saudável — Red Potion shipa tudo
  (`item\빨간포션.bmp`, `collection\빨간포션.bmp`,
  `아이템\빨간포션.spr/.act`; o resource name do client 2025 é coreano,
  `red_potion` não existe no grf e está tudo bem), Jellopy idem
  (`젤로피`). Os "28.981 corrompidos" do grf 04/12 e o "zero ícones com
  nome bom" eram **fantasmas do fallback de snapshots** (que unia blobs
  zlib de deltas velhos); no grf ANTIGO de 4,49 GB (pre-1.0.15) a árvore
  corrompida era real, com prova de bytes crus. `c_mystical_wing` não
  shipa sob nenhum nome no 04/12 (16 hits de "mystical", nenhum dele) —
  base do Post B. O por quê foi fechado em 2026-12-10: o Divine-Pride
  lista o 480252 em todos os servers regionais (bRO, dpRO, iRO, LATAM,
  kROZ etc.) — menos no kRO — o item nunca entrou no item DB do kRO,
  então o grf baseado em kRO nunca teve razão de ter os assets dele
  (evidência de item DB, não de conteúdo de arquivo). Ressalva (2026-12-10): o
  `official_decoded.grf` — o complemento do kRO: tudo que
  não está no kRO. Validado com o próprio 480252 — ele tem lá os
  4 tipos de asset: a pasta de robe completa `sprite\로브\c_mystical_wing\`
  (712 arquivos, todos os jobs, 남/여, `_riding`), o par de drop
  `sprite\아이템\c_mystical_wing.spr/.act` e ícone + collection em
  `texture\유저인터페이스\` — todos lendo com magic certo (`SP`/`AC`/`BM`).
  É a fonte pra assets de itens regionais (não-kRO) que o data.grf
  do WARP não shipa. `grf_catalog.py` ganhou fix pré-existente (extrair()
  lia o `catalog.json` cru; agora usa `json_idx.carregar` no `.gz`);
  `pega.py` validado; regressão no `official_decoded.grf` (0x200,
  186.507 entradas, spr de 290.323 B com magic `SP`) ok. Posts A e B enviados ao #community-support em 2026-12-10; os textos
  ficam no histórico do git (arquivo `posts-discord.md` removido após
  a publicação).
- **GRF do Latam instalado** (formato "Event Horizon", com b64+CSV
  próprio): só abre via GRF Editor — extraiu direitinho, o destino da
  extração fica a critério de quem for extrair.
- **Pendência do client 2025**: distorção no zoom (afeta NPCs também) —
  possível suavização/bilinear do client novo; sem patch testado. O
  catálogo do WARP0716 não tem patch contra isso (os de "zoom" são só
  alcance de câmera). **Fonte: RESOLVIDA** — receita final validada
  in-game: WARP0716, exe de entrada = o original do gate
  (`2025-07-16_Ragexe_175220998_clientinfo.exe`, 16 MB, não o
  `_patched`), Recommended **+ FONT CUSTOMIZATION → Font Height
  [Offset] +3 + Customize Font name = Tahoma**. Iteração: +2 melhorou,
  +3 bem melhor; trocar a face pra Tahoma resolveu a legibilidade sobre
  backgrounds (fonte de sistema rasteriza nítido; glifo faltante cai em
  fallback do Windows). Os três patches de altura são mutuamente
  exclusivos; o de nome é combinável. Nome e offset são knobs
  independentes — dá pra ajustar um sem o outro.
- **Test server aberto por túnel (Tailscale)**: IP fixo <IP-TAILSCALE>;
  `conf/import/char_conf.txt` (`char_ip`), `conf/import/map_conf.txt`
  (`map_ip`) e `subnet_athena.conf` (rede <ip>/10) anunciam o IP
  do túnel; conexões internas seguem <ip>. `new_account: yes`
  (conta `_M`/`_F`). Pacote pro amigo: `WarpGate_cliente_teste.zip`
  (4,06 GB — cópia integral da pasta WarpGate com
  `clientinfo/sclientinfo` → <IP-TAILSCALE>, display "Teste"; a pasta
  original não é tocada). Discord não aceita o tamanho — compartilhar
  por nuvem.
- **Todos os atcommands pro grupo 0 (Player)**: lista **explícita de
  313 comandos** gerada do fonte (`_grupos_allcmds.py` no
  `tools/data/grf_index/`) — validado in-game. Armadilhas: (a) o parser
  do groups.yml **não aceita `all: true`** (pc_groups.cpp exige comando
  existente); (b) `Inherit: Admin` cria ciclo
  Player→Admin→Support→Super Player→Player — não derruba o server (o
  loader só reclama), mas evite; (c) extrair a tabela **inteira**
  (`AtCommandInfo atcommand_base[] = {`), não a partir de um comando
  qualquer — `mapmove`/`jobchange` vêm antes de `item` no array.
- **Laphine/reform do Fides: tudo já vem no rAthena stock.** Os
  consumíveis `Pontifex_Courage/Wisdom/Tenacity/Belief` (100650–100653,
  `item_db_usable.yml`, DelayConsume + `laphine_upgrade()`) têm entradas
  em `laphine_upgrade.yml` com `RandomOptionGroup: PONTIFEX_*` e alvos
  `Adulter_F_*`; grupos em `item_randomopt_group.yml`. Fluxo in-game:
  equipar a arma Fides → usar o Pontifex → UI oficial aplica opções
  random. Validado in-game (Adulter_F_T_Sword + Pontifex_Wisdom gerou
  MATK+4%, MATK vs Medium +3%). Antes eu achei que não existia: grep
  por "fides" não casa com "Pontifex".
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
     `<res>.spr` de nível de pasta (o 2025 pede exatamente esse par in-game
     — observado nos traces do 30000 (trace2) e do 20578 via GRF
     (trace1): `sprite\·Îºê\c_demi_freyja_wing\c_demi_freyja_wing.spr`
     (nível de pasta) + `sprite\·Îºê\c_demi_freyja_wing\¿©\elemetal_master_riding_¿©.act` (subpasta de gênero);
     a **obrigatoriedade** do spr de nível não foi testada — a pasta
     oficial da 258 shipa com ele) + subpastas `¿©`/`³²`. Prova extra do char-select no 2025: o popup do gate fresco pedia
     `sprite\·Îºê\c_demi_freyja_wing\¿©\elemetal_master_¿©.spr` (outro
     arquivo, mesmo padrão de subpasta por gênero).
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
| Itens completos id+nome (db+client) | `python tools/data/grf_index/_itens_completos.py` (PyYAML; lê o item_db do rAthena + `ids_itens_client2025.json.gz` + nomes pt-BR do `<caminhoabs>` do bRO 2022 (cp1252); gera só o `itens_completos_id_nome.csv` com colunas id, nome, nome_pt, origem, tipo, local, slots, aegisname) |
| Meme "up" (qualquer variante) | `python tools/render_meme_up_universal.py --head N --hair C --floor v1\|prtmaze\|glast\|<bmp> --out x.png` |
| Memes aprovados (v1/v2) | `render_meme_up.py`, `render_meme_up_v2.py`, `render_meme_up_prtmaze.py`, `render_meme_up_glast.py` |
| Meme "garra" (Freyja) | `render_meme_garra.py` (usa a pasta `advs_tex` do Latam p/ piso) |
| Jobs completos (referência) | `tools/render_all_jobs.py` (307/307 ok no último run) |
| Inventário de visuais | `python tools/data/grf_index/_visuais_scan.py` (lê os 2 GRFs locais, caminhos passados na execução) e `python tools/data/grf_index/_classnum_csv.py` + `_visuais_md.py` para CSV/MD |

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

- **Comparar Hercules vs rAthena: FEITO (2026-12-10)** — relatório em
  [tools/hercules-vs-rathena.md](tools/hercules-vs-rathena.md). Clone
  completo de Hercules em `<pasta-de-projetos>/hercules`
  (v2026.10+3, 22.021 commits). Veredito: rAthena é a base certa — as
  três dependências do projeto (client 2025-07-16, pedras de laphine,
  random options kRO 2018+) **só existem nele**; Hercules para em
  packets de 2022, não tem laphine nem random options (só o sistema
  antigo de item options), e fica em paridade apenas em Item Reform e
  Enchant Grade.

- **Pedras de enchant custom (laphine) pros grupos só-drop**: 8
  consumíveis novos no rathena (`db/import/item_db.yml` +
  `db/import/laphine_upgrade.yml`, IDs 31990-31997, commit local
  4c7da3d — sem push, como o resto do rathena). Um por tabela de random
  option que no stock só nasce no drop: Scarlet (Group_5, 13 armas),
  Lava Leather (MAGMA3, 9 peças — inclui as 3 que já tinham
  `Magma_Essence`), Sinister I-V (AS_WEAPON_1-5, por tipo de arma) e
  Arma Antiga (AS_WEAPON_2: Bow of Storm, Contabass, Gigantic Bow,
  Gymnastics Ribbon, Ukulele of Newoz, Floral Mic of Igu). Padrão
  Pontifex: `Type: DelayConsume` + `Script: laphine_upgrade();`.
  **db/import é gitignored upstream** — versionado aqui com `git add
  -f`. Pendências: validar in-game (`@item 31990` etc.).
- **iteminfo das pedras**: entradas adicionadas no
  `SystemEN\itemInfo_C.lua` da pasta do cliente de teste (WarpGate;
  `tbl_custom`, pipeline ROenglishRE já existente — o mesmo da Asa da
  Demi Freyja). Nomes em ASCII, sprites **reaproveitados de itens
  oficiais com asset completo no data.grf** (gemstone_red/blue/yl,
  flame_stone_4th, earth_stone_4th, etel_stone, etel_violet/dark_red_jewel).
  Backup pré-edição em `data\_backup_itemInfo_C.lua.antes_pedras`.
  O `iteminfo.lub` compilado do GRF não precisa ser tocado (o
  itemInfo_C faz merge por cima). Cuidado: no data.grf a pasta de
  ícones fica gravada como `¯ÀúÀÎÅÍÆäÀÌ½º` (cp949), sem prefixo
  `data\texture\` — filtrar por basename.
  Relatório completo dos 1.126 itens com random options:
  `tools/data/grf_index/randopt_rathena.md` (gitignored).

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

## Fonte do client 2025 / langtype 12 (encerrado parcialmente, 2026-12-13)

> Estado final aceito pelo usuário: langtype **12** no
> `<pasta-do-client>\data\clientinfo.xml` + pasta
> `data\luafiles514\lua files\service_brazil\` (`ExternalSettings_br.lub`
> e `ExternalSettings_br_sak.lub`, cópias renomeadas de service_korea).
> Resultado: login OK, acentos in-game OK (NPC "Visual Stones" correto).
> Resíduos cosméticos aceitos: fonte do combobox "Select Service"
> levemente estranha e HUD com "Base Lv." sobre a barra de exp e números
> de HP/SP/AP estourando as barras.

- **RE do exe (achados):** tabela langtype→fonte em .data @`0xdd5ed0`
  (stride 4, ≥24 entradas; strings em .rdata @`0xbd460c`, stride 8).
  Langtype 12 (brazil) usa **굴림/Gulim** (@`0xfd5e48`), 18 (france) e 1
  (america) usam Arial, 5/11/17/23 Tahoma. Array de charsets logo após
  (@`0xdd5f30`).
- **Tentado sem efeito (patch de fonte do langtype 12 → Arial em
  `0xdd5f00`, revertido para Gulim):** HUD continua igual. Backups do exe
  em `<pasta-do-client>\`: `.antes_gulim` e `.antes_fontlang12`.
- **Tentado sem efeito:** override de DPI alto (Compatibilidade →
  Aplicativo) — HUD igual. Se um dia voltar à carga: hipóteses restantes
  são NEMO/WARP (diffs de fonte; `https://gitlab.com/4144/Nemo`,
  `https://github.com/Neo-Mind/WARP`) ou os `.eot` kRO via GDI+ (strings
  `t2embed`/`TTLoadEmbeddedFont` @`0xc4c758`/`0xc4c77c` no exe).
- Tópico rathena 117647 ("Fixing Small Font...") bloqueia acesso
  automatizado; FAQ do ROTPDocs só diz "mude o langtype".
- **Pendência:** regenerar o `WarpGate_cliente_teste.zip` do amigo com o
  estado atual (clientinfo langtype 12 + service_brazil; lembrar das
  cópias de conveniência na raiz do zip — ver seção acima).

## EULA e fonte do client (estado validado, 2026-12-20)

Objetivo: abrir o client direto no login, sem o clique no "agree" da EULA,
para facilitar o teste in-game dos **encantamentos das armas Glacier** (UI de
enchant, grupos 31/47 — NPC "Visual Stones", já funcional).

**Estado validado atual:** o exe deployado em `<pasta-do-client>` tem MD5
`6cb2191cbf3bec51363d02065534b505`. Ele preserva o fix de um byte do EULA e
restaura a chamada original de `CreateFontA` em VA `0x544c64` (file
`0x144066–0x144069`: `11 da 71 01` → `14 11 fc 00`), desativando o hook
FONTAIN herdado do WARP0716 que aplicava `Tahoma` e soma `3` à altura. Teste do
usuário: **EULA ausente, login correto e UI “quase perfeita”**, apenas com a
fonte um pouco pequena para legibilidade.

- O exe anterior `1bc217d7fcbe2cef50b16abb99c5f129`, com o hook de fonte do
  WARP, foi preservado com MD5 validado em `<pasta-rathena>\backup_sakray`;
  o exe `d3b6a58dff5d2be15ab6781c9e052120` também permanece preservado.
- Testes descartados: altura `+1` com nome de fonte original
  (`c7125f9412b4101cba4bc44201b5ce96`) quebrou o layout; Tahoma sem offset de
  altura (`9a5b2f5e62d6d968b2d2aa71fce804ef`) teve comportamento similar.
  Redimensionar a UI inteira não foi escolhido: exigiria RE e ajuste de
  coordenadas de muitas telas, com risco alto de regressão.
- `clientinfo.xml` continua `langtype 12` / `servicetype korea` /
  `servertype primary`; `sclientinfo.xml` continua `langtype 0`. Os arquivos de
  serviço Brazil/Korea e os artefatos validados de DLL, `EnchantList_f.lub` e
  `itemInfo.lua` conferem com as cópias preservadas.
- Para referência, o hook WARP usava o IAT de `CreateFontA` em `0xfc1114` e um
  stub em `0x171da15`; o exe atual chama diretamente o IAT original.

### Arquitetura mapeada (VA; .text file = VA − 0x400C00)
- Update da intro `0xd27560`: a cada frame zera buffer de eventos `0x15e8198`
  (64KB); **sem tecla pressionada** (`0xc14720`) envia `SendMsg(1,0,0,0,0)` ao
  objeto `0x121333c` **todo frame** (é o que mantém a EULA); se
  `[0x159c030]==1` consome evento (`0xc14780(buf,4,1)`), zera a flag e sai;
  senão `0xc147d0` drena a fila de eventos para o buffer e o loop grande
  processa (dispatch por `word [0x15e819a]`, jump table `0xd29168`, 0..4).
- Handler 1 (`0xd24382`, msg 1): cria a janela EULA (`0xa39340` estilo 0x10,
  0x190x0x12c centralizada), botões disagree `0xc9` e agree `0xda`
  (`dialog->vtbl+0x94(0,0x55,id,"btn_agree"/"btn_disagree",0,0)` — retorno em
  eax **não é** o botão, crashou), loader `0xa71420` + settext (cmd 0x1a, id
  `0x35` se `[0x159b810]==6`, senão `0x3a`), ctrl `0x2722`/0x50; termina em
  `jmp 0xd26781` @VA `0xd2449A` (5 bytes redirecionáveis). No fim do handler 1,
  `edi` = objeto da janela EULA.
- Handler 22 (`0xd26732`, msg 22; 79 bytes até `0xd26780`): sintetiza tecla
  `0x841` = struct `{word 0x841, byte [0x15f8262], byte vetor[edi+0x6f68][0]}`
  → `0xc14d60`(mgr)→esi, `0xc14d60`, `push 0x841`, `0xc14460`(keymap→type),
  `lea ecx,[ebp-0x6d0]`, push, push, `0xc14920`(post). `0xc14920` XORa a word
  com random (salvo em `[0x1602344]`). **Sem licence.txt no disco**, o texto
  EULA é o fallback `"No EULA text file. (licence.txt)"`.
- Clique real no agree (callback `0x8c7638`, ebx=botão): debounce
  (`[0x15ff834]`/timeGetTime/0x12c) → `SendMsg(0x16,[ebx+0xcc],0xda,0,0)` no
  `[0x121333c]` → `button->vtbl+0x94(0,0x20,0,0,0,0)` → `[ebx+0xd4]=1`.
- Handler 5 (msg 5) = **conectar**: `[0x159c030]=1`, posta tecla **0x65** com
  struct grande (dados de login de `0x15fb9a4/244/248/23c`) e cria a janela de
  login (resource 0x7a). Por isso remap[1]=5 deu "Failed to Connect".
- Epílogo comum dos handlers = `0xd26781` (faz `pop ecx/edi/esi` do esp EXATO
  do prólogo e `mov esp,ebx` — **nunca clobber ebx nem mexer no esp** dentro
  dos handlers; os dois crashes que tivemos foram por isso).

### O que foi tentado e falhou
1. Matar o remetente da msg 1 (`0xd275c4` `75 15`→`EB 15`): EULA some, tela
   parada (a EULA reaparece por outro caminho — a msg 1 chega todo frame).
2. `remap[1]`=default/5: tela parada / Failed to Connect.
3. `remap[1]`=22 (pular o handler 1): crash — o vetor `[edi+0x6f68]` fica
   nulo (só é preenchido com o handler 1 rodando).
4. Post sintetizado do evento 0x841 (one-shot, guard em `[0x15ff834]`), com
   handler 1 intacto e b2 ∈ {0, 'N'}: **EULA aparece e fica parada** — o
   evento de tecla sozinho NÃO avança.
5. Comando do botão (`vtbl+0x94(0,0x20,...)` + `[ebx+0xd4]=1`) num objeto
   capturado do retorno da criação: **crash** — log mostrou falha em
   `0xd26b7b` (`movups [esi+0x6efc]`, esi=0) numa **thread de startup**
   (`0xdbd288→0xdb9f0e→0xa756e0`, init da janela login `0x1213338`), i.e. o
   objeto capturado não era o botão e/ou o comando bagunçou estado
   compartilhado com essa thread.

### Próximos passos atuais
- Manter o exe sem hook como baseline; qualquer ajuste de legibilidade deve ser
  isolado por elemento, sem alterar a altura global nem redimensionar a UI
  inteira.
- Preservar o fix validado de um byte do startup; não reaplicar o stub
  experimental da intro nem o candidate de fonte sem validação isolada.
- Registrar no handoff e nos docs de RE qualquer patch futuro, com MD5, diff e
  validação do usuário.

## UI de enchant (grupos combinados 200/201 + navegador de famílias, 2026-12-13)

A janela de enchant 2021+ é alimentada por
`data/luafiles514/lua files/Enchant/EnchantList.lub` (texto editável;
`EnchantList_f.lub` é o functional com as validações) indexado por
`Table[N]`, N = Id do `item_enchant.yml`.

Restrições duras do client (violar qualquer uma quebra TODAS as UIs de
enchant via `LoadFailed`):
- Alvo já usado em outro grupo precisa `AddTargetItem_Duplicate` (o
  `AddTargetItem` consulta `GlobalTargetItemTbl` global).
- O client exige `slotNum >= slotCount` do item para todo slot da
  `SetSlotOrder` — por isso grupo combinado é dividido por classe de slot:
  **Id 200** (Order 3,2,1): 435 alvos com 0–1 slot; **Id 201** (Order 3,2):
  223 alvos com 2 slots; slotCount 4 é impossível.
- Conteúdo: todos os orbes do yml como PerfectEnchants (slots 3/2/1 =
  464/741/504), nomes filtrados pela whitelist do lub e **custo real
  extraído do próprio EnchantList.lub** (AddPerfectEnchant/SetRequire,
  primeira ocorrência vence; conferido orbe a orbe yml==lub).
- Limitações: a lista de orbes é por grupo/slot, não por item (todo alvo
  da tabela mostra os mesmos orbes); com custo real, orbe sem material no
  inventário não aparece na lista.
- Server: `rathena/db/import/item_enchant.yml` (gitignore — só local).
- Client: blocos `Table[200]`/`Table[201]` no fim do `EnchantList.lub`;
  backup `EnchantList.lub.bak_pre_todos` na mesma pasta.
- NPC `teste_pedras_visuais.txt`: case 7 aceita Id até 201; case 8
  (rathena `44391b2`) **enchanta o que está no inventário** — mapeia
  item id → grupo (658 alvos do yml, embutido em setarray), lista os
  equips do inventário pelo nome de exibição (getitemname, dedupe por
  item id) e abre a UI do grupo certo: sem Ids no menu, só os orbes do
  item escolhido, custo original. Case 8 por família/prefixo (`fb0c0c0`)
  foi descartado por continuar difícil de navegar. Grupos com pools de
  orbes diferentes NÃO são fundidos (ex.: Gray_W armadura/manteau/botas
  têm orbes distintos no kRO — e a lista de orbes da janela é por grupo,
  não por item). Grupos 200/201 acessíveis pelo case 7. Restart do client
  só quando o lub mudar; mudança de NPC/yml basta reload do map-server.

### Filtro de orbes DENTRO da janela oficial (2026-12-13, pseudo-orbes)

Problema: grupos grandes (200/201) mostram 464+ orbes por slot na janela
oficial, sem filtro. A janela é nativa (controle de filtro exigiria DLL
+ hook de UI DirectX — descartado). O exe NUNCA chama `GetEnchantInfo`:
quem popula tudo é `LoadAllData` (Lua→Lua), UMA vez no load do client;
a janela só lê o modelo pré-construído por índice. Fato mapeado por RE
(0x6527a0-0x652a00: o exe registra os `C_*` no Lua, carrega
EnchantList_f.lub + EnchantList.lub e chama `CheckFile`/`LoadAllData`;
`GetEnchantInfo` não existe como string no exe).

Mecanismo (índice encodado + pseudo-orbes):
- `indice = filtro*1000000 + grupo` (filtro 0 = sem filtro).
- Client, no load: `LoadAllData` chama `GetEnchantInfo(grupo)` e, para
  grupos com ≥ 12 orbes num slot, também as 6 variantes
  `filtro*1000000+grupo` → modelos pré-construídos (29 grupos, 174
  variantes — barato).
- `GetEnchantInfo(filtro==0)` adiciona 6 pseudo-orbes no TOPO da lista
  de perfeitos; nas variantes (filtro>0), 1 pseudo-orbe "TODOS".
- Pseudo-orbes = itens-âncora REAIS fora de qualquer pool:
  Weapon_Ore_1..4 (1000419-22), Acc_Ore_1/2 (1000426/27),
  Weapon_Stone_1 (1000430). Renomeados para "FILTRO: ..." via
  `tbl_override` em `<pasta-do-client>\SystemEN\itemInfo_C.lua` (o merge do
  rotp_f com state=true sobrescreve; `tbl_custom` NÃO sobrescreve).
  Resolução AegisName→id vem do `ItemDB_To_ItemID` do
  `itemdbnametbl.lub` (GRF; 5573 pares extraídos — só itens novos;
  clássicos tipo Jellopy NÃO estão lá).
- Usuário seleciona o pseudo-orbe → confirmar (custo 0) → client manda
  CZ_REQUEST_PERFECT_ENCHANT com p->ITID = id-âncora → `clif.cpp`
  `enchantwindow_filter_orb` intercepta e reabre com
  `clif_enchantwindow_open(sd, filtro*1000000 + grupo)`. Janela reabre
  já filtrada, sem NPC no meio.
- Server: `script.cpp` valida `exists(indice % 1000000)` e ecoa o valor
  codificado; os 4 handlers (general/perfect/upgrade/reset) fazem
  `find(p->enchant_group % 1000000)`; comparação
  `sd->state.item_enchant_index != p->enchant_group` intacta (ambos
  codificados). rathena commits `8273d4c` + `7f92286`.

Filtro (Lua): casamento por PALAVRA-CHAVE com fronteira de palavra
(`EnchantFilterHasWord`, `string.find` plain + checagem de letra antes/
depois — `string.find` com "str|agi|..." NÃO é alternation em Lua!) —
contra o TEXTO EXIBIDO do orbe (identifiedDisplayName +
identifiedDescriptionName do global `tbl` do iteminfo, resolvido via
`ItemDB_To_ItemID[AegisName]`), porque os AegisNames
("Glacier_F_Orb_98") não revelam o efeito. Sem iteminfo/id, cai pro
AegisName e mantém o orbe visível. A decisão original era deixar a lista
aleatória (EnchantRateTbl) SEM filtrar; o teste Graywolf posterior mostrou que
isso não atende ao requisito atual, que agora também inclui a lista aleatória
(ver seção 16 de `docs/re-janela-enchant.md`).

Categorias (`EnchantFilterWords`): 1 Status (str/agi/vit/int/dex/luk/
crt/pow/sta/wis/spl); 2 Ataque (atk/matk/critical/hit/damage/physical/
magic); 3 Defesa (def/mdef/mres/reflect/tolerance/resistance); 4
Cast/Delay (cast/delay/fixed/casttime); 5 HP/SP (hp/sp/heal/recover/
drain); 6 Tam/Raça/Elem (size/race/element/property/ghost/boss/...).
Casamento por descrição gera alguns falso-positivos (orbe entra em 2
categorias) — preferível a esconder orbe válido. Qualidade conferida
em simulação Lua (lupa, lub real + iteminfo real): grupo 200 slot 3:
464 → 183 no Status, com STR/CRT/ATK coerentes.

Filtros de CLASSE (2026-12-14, linhas 7-16): além das 6 categorias,
10 linhas de classe selecionáveis por pseudo-orbe. 7 Espadachim
(Armor_Stone_1/1000434); 8 Mercador (Armor_Stone_2/35); 9 Gatuno
(Armor_Stone_3/36); 10 Arqueiro (Armor_Stone_4/37); 11 Mago
(Acc_Stone_1/38); 12 Clerigo/Monge (Acc_Stone_2/39); 13 Taekwon/Solar
(Acc_Stone_3/40); 14 Ninja/Kagerou (Acc_Stone_4/41); 15 Pistoleiro
(Weapon_Stone_2/31); 16 Invocador (Weapon_Stone_3/32).
- Mapa orbe→linhas `EnchantOrbClasses` (674 orbes) gerado OFFLINE
  (script no scratchpad da sessão `gera_orb_classes.py`; saída
  `%TEMP%\orb_classes.json`): skillinfolist.lub do client (SKID→nome
  legível, 1744 skills) + `db/re/skill_tree.yml` do rathena (skill→job
  via `Name:` e `Inherit:`; linha do job por regex, `Baby_` strip e
  variante de montaria `*2` strip) casados por FRONTEIRA DE PALAVRA
  contra nome+descrição do iteminfo. Cobertura parcial ACEITA: ~1100
  orbes sem classe ficam de fora dos filtros de classe (stat/race
  genéricos — correto; ou desc coreana/vazia — Wolf Orbs não têm desc
  no itemInfo traduzido nem no iteminfo.lub compilado disponível).
  `Professor` (Sage trans) é a linha Mago.
- `EnchantFilterMatch`: filtro ≥ 7 → só orbe presente em
  `EnchantOrbClasses` com a linha (orbe sem classe = escondido).
  `LoadAllData` constrói variantes para filtro 1..16; `clif.cpp`
  `enchantwindow_filter_orb` decodifica os 10 ids novos (commit
  rathena `2072cb7`); `itemInfo_C.lua` ganhou 10 entradas
  "FILTRO: <Linha>" em `tbl_override` (backup `.bak_pre_classes` nos
  dois arquivos).
- Validação (lupa, lub real + iteminfo real): 0 MessageBox;
  CheckFile/LoadAllData OK; 172 grupos; 23 grupos × 16 variantes
  pré-construídas; grupo 200 slot 3: sem filtro 464 reais + 16
  pseudo; variante 7000200 (Espadachim) 37 orbes sem violação;
  11000200 (Mago) 26 orbes incluindo Glacier_F_Orb_98.

Arquivos client (fora de repo; restart do client obrigatório):
- `<pasta-do-client>\data\luafiles514\lua files\Enchant\EnchantList_f.lub` —
  decode + `EnchantFilterWords`/`HasWord`/`Match` + pseudo-orbes +
  `LoadAllData` construindo variantes; backup `.bak_pre_filtro`.
- `<pasta-do-client>\SystemEN\itemInfo_C.lua` — 7 entradas em `tbl_override`
  ("FILTRO: Status/Ataque/Defesa/Cast-Delay/HP-SP/Tam-Raca-Elemento/
  Todos"). ItemInfo_C não tem backup próprio desta edição; para
  reverter, remover as entradas [1000419-22, 26, 27, 1000430].
- NPC `teste_pedras_visuais.txt` case 8: SEM submenu — abre
  `item_enchant(grupo)` puro; o filtro é escolhido na janela.
- Validação local: simulação Lua (pip lupa) executando os dois lubs com
  mocks dos `C_*`, `tbl` real e `ItemDB_To_ItemID` extraído do GRF
  (pares em `%TEMP%\itemdb_pairs.json`).

## Proxy binkw32: dropdown de filtro + causa raiz do "janela travada" (2026-12-14)

A troca de filtro por pseudo-orbe dentro da janela travava o mouse (só ESC
fechava). Causa raiz encontrada no client (exe sem ASLR, base 0x400000):

- Rota do mouse: `0xa46380` (UIRoot::ProcessInput) → hit-test `0xa336d0`
  (thiscall root,x,y), que itera a lista ativa `root+0x17c` do fim pro
  começo chamando o HitTest virtual de cada janela (`vtable+0xc8` →
  `0xa23220`). Primeiro gate do HitTest: `vtable+0x24` → IsInputEnabled
  (`0x9c1cb0`), que retorna `[mgr+0x30]==0` com `mgr=[0x12550d4]`. Se
  `mgr+0x30 != 0`, HitTest falha antes do rect → janela inteira sem mouse.
- O fluxo natural de abertura (`0x652a00`: CreateWindow→Setup→
  `[mgr+0x30]=0`) sempre zera o flag. O fluxo da proxy (fechar/recriar via
  `0xa2e770` + `0xa39340` + `Setup 0x9c07e0`) não zerava.

Fix na proxy (`enchant-filter-dll/dllmain.cpp`, troca em 2 fases):
fase 2, após `Setup` + `SetTopWindow (0xa4ba80)`, zerar também
`[wnd+0x58]` (flag de ativação que SetTopWindow seta) e
`*(unsigned long*)([0x12550d4]+0x30) = 0`. Confirmado in-game: dropdown
funciona, troca de categorias OK, janela fecha no X.

Decisões de UI (aprovadas pelo usuário):
- Dropdown Win32 (overlay GDI, hook WH_GETMESSAGE) é o mecanismo de filtro.
- Clique na pseudo-orbe de filtro dentro da janela TRAVA de novo (reabre a
  janela pela rota do servidor e deixa `mgr+0x30` setado). O rAthena agora
  IGNORA esse clique (`clif.cpp` `enchantwindow_filter_orb` → clique em
  pseudo-orbe retorna sem ação; commit `c62d615` no rAthena).
- NPC de teste movido de prontera 158,188 para prontera 150,330
  (`npc/custom/teste_pedras_visuais.txt`), registrado em
  `npc/scripts_custom.conf`.

Estado da proxy: diagnósticos de depuração removidos; restam só o fix
(+0x58 e mgr+0x30) e logs enxutos em `enchant_proxy.log` (no diretório do
exe). Build: `enchant-filter-dll/compilar.bat` (cl x86; copiar
`binkw32.dll` para `<pasta-do-client>\` com o jogo FECHADO). Intermediários
(.obj/.lib/.exp) agora no `.gitignore`.

Endereços-chave (exe, base 0x400000):
- WndProc do jogo `0xdb8100`; input snapshot `0x5fd760`; dispatch
  `0xa46380`; hit-test root `0xa336d0`; HitTest janela `0xa23220`
  (vtable+0xc8); gate IsInputEnabled `0x9c1cb0` (vtable+0x24, lê
  `[mgr+0x30]`, mgr `[0x12550d4]`).
- Abertura natural `0x652a00` (weight>=70 e janela aberta → só fecha);
  CreateWindow `0xa39340`; Setup `0x9c07e0`; fechar `0xa2e770`;
  SetTopWindow `0xa4ba80`; FindWindow `0xa47b90`; root UI `0x131f4e8`
  (lista ativa +0x17c, fila de destruição +0x184, top +0x4f0f4).
- Janela enchant: id `0x2716` (+0x2c); rect pos +0x14/+0x18, size
  +0x1c/+0x20; luaIndex +0xf8/+0xfc; container +0x100; flag ativação +0x58;
  vtable `0x1042ab4`.

### Pseudo-orbes removidos do client (2026-12-14, decisão do usuário)

O mecanismo de filtro é EXCLUSIVAMENTE o dropdown da proxy. As pseudo-orbes
(FILTRO: ...) foram removidas do client:
- `EnchantList_f.lub`: removidos os defs `EnchantFilterOrbs`/`OrbsAll`, o
  bloco `if tem_filtro` no `GetEnchantInfo` (inserção das pedras) e o
  cálculo `maior`/`tem_filtro` dele. Mantidos `EnchantFilterMatch`,
  `EnchantFilterWords`, `EnchantOrbClasses` e o `LoadAllData` que pré-constrói
  as variantes filtro*1000000+grupo (o dropdown depende disso). Backup
  `.bak_pre_removeorbs`.
- `itemInfo_C.lua`: `tbl_override` esvaziado (só tinha as 17 entradas FILTRO).
  Backup `.bak_pre_removeorbs`. Restart do client obrigatório.
- Validação: simulação lupa Lua 5.1 (o client embute Lua 5.0; o `_f` usa
  `arg` vararg) com `Table` sintética: `LoadAllData` OK; sem filtro 21 orbes
  / 0 pseudo; Status 20 (ATK fora); Espadachim 0. No servidor, o ignore de
  clique em pseudo-orbe (`clif.cpp`, commit `c62d615`) fica como rede de
  segurança — não há mais como clicar numa pedra, mas o decode não faz mal.

### Filtro NATIVO v2 na proxy (2026-12-14, re-Setup ao vivo)

O dropdown Win32 (overlay) continuava com defeitos de integração (cursor
Windows sobre o dropdown, janela sem interação pós-troca em alguns ciclos,
latência de 2 fases). O usuário pediu para abandonar os micro-ajustes e ir
de RE: função nativa de filtro + aba nativa na UI. RE completa documentada
em `docs/re-janela-enchant.md` **seção 7** (ler antes de mexer). Resumo:

- **Causa da duplicação no Setup ao vivo:** `0x9c07e0` limpa os controles do
  renderer (`0x9a70a0`, lista em `[wnd+0xf4]+0xd0`) mas NÃO limpa a
  `std::list` de nós de display do page em `[wnd+0xe0]+0xd4` — só insere.
- **Filtro nativo (implementado no dllmain.cpp):** na troca, executar na
  thread do jogo (hook WH_GETMESSAGE):
  `0x7936c0(page+0xd4, sentinela)` (cdecl; libera nós de dados com dtors),
  sentinela self-linked (`[+0]=sentinela`, `[+4]=sentinela`),
  `[page+0xd8]=0` (_Mysize), `0x9b51e0(page)` (thiscall; destrói
  CUITargetItems do vector `[page+0xc8..0xcc]`), depois
  `0x9c07e0(wnd, lo, hi)` na janela VIVA. Sem fechar/recriar: nada de
  `[mgr+0x30]`, `+0x58`, janela zombie ou latência.
- O caminho antigo (fechar `0xa2e770` + recriar `0xa39340` em 2 fases) foi
  REMOVIDO do dllmain.cpp, junto com os typedefs/estado (`g_phase` etc.).
- O dropdown segue como gatilho VISUAL temporário; meta final é a aba
  nativa (RE mapeado na seção 7.5 do doc: botões Random/Confirm criados
  em `0x9bae00` — alloc 0x1c8, ctor `0x9b2990`, SetSize 0x26×0x14,
  SetButtonImages `0x9a6600`, clique = vtable+0x3c; PENDENTE achar o
  dispatch genérico de clique e a init dos ctors intermediários inlined).
- As 3 tabs atuais (Common/Upgrade/Reset) nascem de bytecode Lua EMBUTIDO
  no exe (não dá para editar por arquivo); as imagens ficam em
  `data\texture\유저인터페이스\EnchantUI\`.
- **Aguardando teste in-game** (uma etapa por mensagem): abrir janela,
  trocar filtro, conferir sem duplicação, sem trava, sem reabrir.

## Proxy binkw32 — FECHADO: filtro nativo funcional (reabertura 2 fases + fix no servidor, 2026-12-14)

A seção acima (dropdown + Setup ao vivo) está **superada** — o Setup ao vivo
duplicava a arma e o sync de sub-páginas (0x9bf510) só funcionava na 1ª
troca. Estado final, **validado in-game** (igual ao client oficial: filtro
troca N vezes, arma selecionável, sem Unknown Items, apply funciona, janela
fecha e reabre pelo NPC):

- **Proxy (v13, `enchant-filter-dll/dllmain.cpp`):** troca de filtro =
  fechar (`0xa2e770`) e reabrir (`0xa39340` + Setup `0x9c07e0` com
  `filtro*1000000+grupo` + zerar `[mgr+0x30]`) em **2 fases adiadas** via
  hook WH_GETMESSAGE (no mesmo callback trava a UI). Detalhes completos em
  `docs/re-janela-enchant.md` **seções 10–11** (a seção 7 tem a correção do
  clear — NUNCA usar ClearTargetItems no re-Setup).
- **Servidor (rAthena, `src/map/clif.cpp`):** (1) os 4 guards dos handlers
  de enchant normalizam com `% 1000000` (o client envia o índice sintético
  `filtro*1000000+grupo`); (2) `clif_parse_enchantwindow_close` NÃO zera
  `item_enchant_index` (a reabertura emite CZ_CLOSE_UI_ENCHANT e zerava o
  state antes do apply → UI travada).
- **v11/v12 foram revertidas** (crash EIP=0x927de — guerra de escrita nas
  sub-páginas). O índice sintético é o estado da janela; quem normaliza é
  o servidor.
- **Pegadinha de deploy:** conferir hash do `binkw32.dll` deployado vs
  build (`md5sum`) — uma rodada de teste foi perdida com DLL velho; o log
  `enchant_proxy.log` (no dir do exe do jogo) denuncia a versão.
- **Compilar map-server:** MSBuild em `src/map/map-server.vcxproj`
  (Release x64) com `-p:SolutionDir` apontando para a raiz do rAthena
  (`-t:map-server` na .sln não funciona; sem SolutionDir faltam includes).
  Fechar o servidor antes (LNK1104 com o exe em uso).

Meta 2 (aba nativa na linha de tabs) segue PENDENTE: RE do dispatch de
clique (vtable+0x3c, thunks 0xa1d200–0xa1d310) na seção 7.5 do doc.

## Repo do server de teste (2026-12-14)

O server de teste tem repositório próprio agora:
**github.com/EduardoSFragoso/rathena-testserver** (privado), criado a
partir de um snapshot limpo do clone local `rathena` (que mantém os 18
commits de desenvolvimento e NÃO recebe push — o upstream segue em
origin). Um commit inicial com a árvore atual + `subir_servidor.bat` e os
wrappers `.bat` + overrides `db/import` e `conf/import`.

- **Sanitizado no snapshot:** senha do MariaDB (`conf/import/inter_conf.txt`
  — nunca commitada, só no disco) e IP Tailscale (`conf/subnet_athena.conf`,
  `char_conf.txt`, `map_conf.txt`) viraram placeholders `<senha-do-banco>` /
  `<ip-do-server>`. Preencher após clonar (instruções no `TESTSERVER.md` do
  repo).
- **`conf/import/` e `db/import/` foram force-added** (o .gitignore do
  upstream os ignora) para o clone ser funcional.
- Fluxo de trabalho: desenvolver no clone local `rathena`; para levar
  mudanças ao repo remoto, replicar a mudança (ou exportar via
  `git format-patch` / diff) no clone do `rathena-testserver`.
- `enchant_debug.log` apagado (lixo de diagnóstico, sem valor).

## UI de enchant — destrave do X (RE do fechamento, 2026-12-16)

Sintoma: fechar a janela de enchant pelo **X** deixa o client em estado
"Please finish your current action (NPC dialog, crafting, etc.)" — não anda,
não clica em NPC. Fechar **pós-encantamento** funciona.

Cadeia de RE (exe 2025-07-16, x86):

- `CZ_CLOSE_UI_ENCHANT` = **0x0ba0** (rAthena `packets_struct.hpp`). O client
  envia esse pacote **no destrutor** do controller da janela:
  destrutor 0x9b1cf0 → 0x9be400 → send 0x6517a0 (que seta
  `[sessão+0x30] = 1`).
- Objeto-sessão global: **[0x12550d4]** (0x38 bytes, ctor 0x64eda0).
  O byte **+0x30 é o gate de input** da UI (gate da janela 0x9c1cb0 retorna
  `+0x30==0`; ver `docs/re-janela-enchant.md` e scratchpad
  `re-enchant-input.md`).
- **Quem desbloqueia:** só o caminho do resultado — função 0x653280 (callback
  registrado, sem callers diretos: ponte Lua) faz Close da janela 0x2716 +
  `[+0x30] = 0`. As pontes do ZC_RESPONSE (0x652a60..0x652f20, handlers em
  0x9be9xx–0x9becxx) setam `+0x30 = 1` durante o processamento.
- A função de abertura (~0x652a20) só desbloqueia no caminho Create (0xa39340)
  + Setup (0x9c07e0); se a janela já existe, só fecha **sem** desbloquear.

Consequência: no X, `+0x30` fica em 1 e ninguém zera → travado até relogar.
O server oficial deve responder o `CZ_CLOSE_UI_ENCHANT`; o rAthena não
respondia nada.

**Fix aplicado no rathena — REVERTIDO (2026-12-18):** responder o close com
`PACKET_ZC_RESPONSE_ENCHANT` **causou o freeze**. Teste A/B com builds reais:
com o handler modificado (timer + diag + response) travava com FAILED,
SUCCESS, ITID 0 e ITID válido; com o handler original upstream (commit
`1c33058`, só `item_enchant_index = 0`, sem enviar response) **não travou**.
Conclusão: o **envio do `ZC_RESPONSE_ENCHANT` no close é o gatilho do freeze** —
a hipótese de "falta de unlock sem response" estava errada. Handler revertido
ao original upstream; timer (`clif_enchantwindow_close_dialog`), diag e response
removidos do fonte.

**Fix no NPC de teste (`npc/custom/teste_pedras_visuais.txt`):** todos os 4
`item_enchant(...)` (casos 2, 6, 7, 8) agora usam `mes` + `close2` antes — o
diálogo fecha de verdade no clique e a UI abre sem diálogo vivo atrás (o
client restaura um "diálogo fantasma" quando a UI abre com diálogo ativo).

**Estado:** map-server recompilado com o fix; **teste in-game do destrave
PENDENTE** (usuário interrompeu pra mover jogos pro G: — ver
`Downloads\instalar-jogos-em-outro-disco.md`). Se o "Enchant failed" toast
incomodar, procurar msgId alternativo ou refinar o caminho de unlock.

## Procmon: workflow de captura + análise (trace de 2025-12-18)

**Quem executa:** o usuário (regra do projeto). **Quem parseia:** a sessão
(com Python + bib `procmon-parser`, instalada via pip).

1. Se a captura estiver rodando, parar (Ctrl+E); aplicar o filtro
   `Process Name is <exe>` → Include → OK; limpar eventos antigos (Ctrl+X).
2. Captura: Ctrl+E. Abrir o client, logar, fazer as ações roteirizadas.
3. Parar: Ctrl+E → File → Save (formato .PML).
4. Análise: `python tools/procmon_analyze.py <arquivo.pml>` (agrega por
   processo/operação/caminho), `python tools/procmon_stacktrace.py` (eventos
   de escrita/registro/rede com stack resolvido p/ funções do catálogo),
   `python tools/procmon_network.py` (eventos de rede com Length).
   Saídas em `tools/data/*.json` (gitignored — contêm dados pessoais).

**Armadilhas conhecidas (procmon-parser 0.4.0, PML v9):**
- O filtro de processo funciona; o trace de 2025-12-18 veio misturado
  porque o Procmon **já estava gravando antes** do filtro ser aplicado.
  Ordem correta: parar a captura (Ctrl+E), aplicar o filtro, **limpar os
  eventos antigos (Ctrl+X)**, só então iniciar a captura (Ctrl+E).
- Crash do parser em detalhes de alguns eventos de filesystem
  (`extra_detail_io` None) → iterar por `events_offsets` com try/except por
  evento (pula 4 de 2,5M).
- Ops de rede nomeadas `Connect/Send/Receive/Reconnect/Disconnect`
  (não `TcpConnect` etc.).
- Payload dos pacotes NÃO é decodificado (só `Length`, timing, connid) →
  bytes dos pacotes vêm dos logs do proxy, não do Procmon.
- Stack de eventos de rede vem só com frames de kernel.

**Descobertas do trace (2025-12-18, sessao login+map+enchant):**
- Registro do client (função → valor): `0xD61500` grava `RagPath`
  (caminho de instalação); `0x889AB0` grava `ID`, `CHECKSAVE=1`,
  `BITWISE=1` a cada login/troca de server; `0x887990` grava
  `NUMACCOUNT`/`NUMSERVER`; `0xD2509E` grava `NeoCash\CASH`.
  Chave: `HKLM\SOFTWARE\WOW6432Node\Gravity Test\Ragnarok` (32-bit).
- `enchant_debug.log` na pasta do client com linhas `LOAD OK`/`LOAD START`
  **NÃO é nativo do client**: é instrumentação do projeto
  `enchant-filter-dll`, injetada no exe patched. O writer `0x525CA0` (e a
  chain `0xDB9060` → ... → `0x525CA0`) pertence ao código injetado, não ao
  client original — a chain mostra o ponto de hook na sequência de init.
- Rede: login :6900, char :6121, map :5121 (rAthena local); heartbeats
  len=6 a cada ~12s no map; vários `Reconnect` na porta **8888**
  (origem a identificar — não é o rAthena).
- Candidato ao fluxo de enchant: `Send len=2` → `Receive len=10`
  (16:32:02 no trace) — a confirmar cruzando com os timestamps dos
  `enchant_proxy.log`.
- Pendência: cruzar timestamps do proxy log × Procmon para identificar
  os pacotes pelo conteúdo (CZ_CLOSE_UI_ENCHANT = 2 bytes).

## Cruzamento Procmon × rAthena (trace2, 2025-12-18 16:44 UTC) — CONFIRMADO

Trace limpo: `<caminhoabs>` (82MB, 160.846
eventos — filtro aplicado na ordem correta: parar → filtrar → Ctrl+X →
iniciar). Console do map-server mostrou 3x `[diag] CZ_CLOSE_UI_ENCHANT`.

**Mapa de packets confirmado pelo tamanho:**
- `Send len=2` = `CZ_CLOSE_UI_ENCHANT` (0x0ba0, sem corpo).
- `Receive len=10` = `ZC_RESPONSE_ENCHANT` (0x0b9f): int16 type + int32
  msgId + uint32 ITID = 10 bytes (`packets_struct.hpp:5716`). Resposta do
  fix em `clif_parse_enchantwindow_close`.

**Sequência observada (2 ciclos capturados):**
1. 16:44:24.116 `Send len=2` → 16:44:24.116 `Receive len=10` (close 1 +
   resposta). Depois o client envia len=5+7, len=5, len=3 e em 16:44:27.566
   o **Disconnect do :5121** — foi desconexão **manual** do usuário,
   não crash (correção do usuário).
2. 16:44:37.766 `Send len=2` → `Receive len=10` (close 2 + resposta).
   Segue com len=5, len=6 (→ Receive 106), len=5; conexão **permanece
   aberta** até o fim da captura (heartbeats len=6).

**Conclusões:**
- O client ENVIA o close no X e o rAthena RESPONDE — a resposta de 10
  bytes CHEGA no client. O travamento não é falta de resposta: é o
  processamento client-side do `ZC_RESPONSE_ENCHANT` (0x0b9f) — a RE
  apontou o unlock em 0x653280 nesse caminho; próximo passo de RE: ver por
  que o handler não alcança esse unlock.
- Discrepância honesta: console mostrou 3 diags, Procmon capturou 2 pares
  close+resposta — o 3o close pode ter ocorrido após a captura ser
  encerrada ou em instância de processo não capturada.
- `Send len=2` → `Receive len=2` logo após entrar no map (16:44:06.363,
  16:44:31.377) foi clique acidental do usuário na **Kafra** (correção do
  usuário) — não é enchant.

## RE do handler ZC_RESPONSE_ENCHANT (0x0b9f) — cadeia e anomalia

**Despachante:** o handler é método de **vtable** (observer), não lookup por
id: `0x9BE910` está no slot `.rdata 0x010439A4`; irmão `0x9BEA00` no slot
`.rdata 0x010438B0` (vizinhos no mesmo region de vtables de classes UI).

**Cadeia:**
1. Handler `0x9BE910` (size 226): garante sessão `[0x12550d4]` (cria se
   nula: new(0x38) + ctor `0x64eda0`), lê campos do contexto do pacote
   (+0x84/+0xa8/+0xac/+0xb0), chama helper `0x9a55d0` e a **ponte A
   `0x652A60`** (irmão 0x9BEA00 chama ponte B 0x652B50).
2. Ponte A `0x652A60`: checagem `imul eax,[0x15fbaa0],100; idiv
   [0x15fba9c]; cmp eax,0x46; jl normal` — quociente >= 70 desvía para
   registrar pacote 0xefd + chamada UIROOT (pula o caminho normal).
   Caminho normal: constrói pacote **0x0b9c**, serializa (0xc14d60/
   0xc14460/0xc14920), guarda na sessão (+0x18/+0x28) e faz
   **`mov byte ptr [ecx+0x30], 1` = TRAVA o gate**.
3. **Unlock existe ONLY na cadeia `0xD0BC00` → `0x653010`**: wrapper
   `0xD0BC00` garante sessão e chama `0x653010`, que em `0x65329C` faz
   `Close(UIROOT, 0x2716)` + **`mov byte ptr [esi+0x30], 0` = UNLOCK**.

**CORREÇÃO (apurada com exe original):** o wrapper `0xD0BC00` É chamado —
em `0xCA9F29`, dentro da função gigante `0xCA1803` (16KB, dispatcher com
cases que leem um struct global em BSS 0x15e8198-0x15e819f e chamam handlers
diferentes). A varredura anterior falhou porque (a) o call e relativo (E8
rel32, nao dword absoluto) e (b) o call graph da passada 1 perdeu a funcao.
Original e patched sao IDENTICOS nessa cadeia (0 diffs) — o patch nao toca
nessa area; o maior bloco do patch e 1055 bytes na secao custom `.xdiff`.

**Mapa correto do gate (+0x30 da sessao [0x12550d4]), por escrita de byte
(encontradas por scan de padrao C6 ModRM 0x30 imm):**
- TRAVA (=1): ctor da sessao `0x64EE2C`; send-close `0x6517D5`; TODAS as
  seis pontes A-F `0x652B2C`, `0x652C16`, `0x652D05`, `0x652E03`,
  `0x652EFD`, `0x652FED`.
- DESTRAVA (=0): `0x652A56` — funcao `0x652A00` (abrir UI): caminho
  CreateWindow `0xa39340` + Setup `0x9c07e0` destrava; se a janela ja
  existe, so fecha sem destravar. E `0x6532AB` — cadeia `0xD0BC00` →
  `0x653010`: Close(0x2716) + destrava, chamada pelo case `0xCA9F29` do
  dispatcher `0xCA1803`.

**Pendências da RE:**
- Identificar o que o dispatcher `0xCA1803` faz switch (variavel/estado)
  e qual caso chega em `0xCA9F29` (unlock) — o congelamento provavelmente
  e o estado nunca alcancar esse caso.
- Identificar globals `0x15fbaa0`/`0x15fba9c` (condicao do desvio de erro
  da ponte A) e o struct global 0x15e8198-0x15e819f do dispatcher.

## Família de packets enchant (passada 2) + teoria do congelamento

Tabela de registro do exe (passada 2):
- 0x0B9C = CZ_REQUEST_PERFECT_ENCHANT (16 bytes)
- 0x0B9D = CZ_REQUEST_UPGRADE_ENCHANT (14 bytes)
- 0x0B9E = CZ_REQUEST_RESET_ENCHANT
- 0x0B9F = ZC_RESPONSE_ENCHANT (10 = type+msgId+ITID) — chega no Procmon
- 0x0BA0 = CZ_CLOSE_UI_ENCHANT (2 bytes) — sai no Procmon

Fluxo Correto: o user executa acao de enchant -> a ponte correspondente (A-F)
constroi o CZ_request (0x0b9c/0x0b9d/...) e TRAVA o gate (=1) enquanto aguarda;
o server responde ZC_RESPONSE_ENCHANT (0x0b9f) com msgId (SUCCESS/FAILED) +
ITID; o handler (vtable 0x9BE910) processa e o unlock acontece via callback
(0xD0BC00 -> 0x653010: Close 0x2716 + gate=0) ou reabrindo a UI
(Create+Setup, 0x652A56).

CONCLUSÃO DO CONGELAMENTO (X) — 2026-12-18 (teste A/B com builds reais): a
hipótese de conteúdo da response estava ERRADA. FAILED, SUCCESS, ITID 0 e
ITID válido travam todos. O handler ORIGINAL upstream (só zera o índice, sem
enviar ZC_RESPONSE_ENCHANT) NÃO trava. Causa: o ENVIO da response no close é
que trava — as mods não commitadas do projeto no handler de close foram a
causa. Handler revertido ao original upstream.

DISPATCHER 0xC9DF00 (RE em andamento): funcao com frame de 18KB (chkstk
0x47d8), limpa buffer global de 64KB em 0x15e8198, usa GetTickCount
(IAT 0xfc17b0) com magic division (0x95217cb1, shr 0x15) — parece loop de
update/pump de packets. Ha `cmp [ebp-0x46f4], 0x06666666; je 0xCAA2D3` e uma
jump table em ~0xCAA2E3 com entradas para 0xC9E1DD (tail para o qual os
cases de 0xCA9Exx saltam), 0xC9E499, 0xCA0ED9, 0xC9E4E1... A linear sweep
desincroniza no meio — recursive descent tbm segue para dados em
0xCAA2D3. RE do dispatcher nao concluida; pular para o teste de msgId eh
mais direto.

RESULTADO DOS TESTES (2026-12-18): os testes de conteúdo da response foram
executados — SUCCESS com ITID 0 e SUCCESS com ITID válido (último card
encicado) — e **todos travaram**. O teste decisivo foi o A/B com o handler
original upstream: **não travou**. Logo a causa não é o conteúdo da response,
é o fato de enviar a response no close.

## Estado final validado — separação do estado da UI de enchant

As notas anteriores sobre o freeze do X ficam superadas pela correção atual no
rAthena. Ela separa dois estados que antes eram usados como sinônimos:

- `state.enchant_ui_open` indica se a UI está aberta e é o estado consultado
  por `pc_cant_act2`. Fechar a janela pelo X desmarca esse indicador, sem
  deixar movimento, interação com NPC ou uso de itens bloqueados.
- `state.item_enchant_index` continua guardando o luaIndex codificado do
  filtro. `clif_parse_enchantwindow_close` preserva esse índice porque a
  proxy fecha e reabre a UI ao trocar o filtro; a próxima abertura o
  sobrescreve. O close não envia `ZC_RESPONSE_ENCHANT`.

`clif_enchantwindow_open`, `clif_enchantwindow_result` e `pc_setpos`
atualizam o novo indicador. A compilação Release x64 foi verificada e o teste
in-game validou enchant na arma Glacier, reabrir a UI e fechar pelo X sem
travamento.

A recusa da box `GrayWolf_7_Ticket` no teste posterior foi causada pela
montaria equipada, que bloqueia uso de itens e habilidades; não foi um defeito
na box ou na armadura.

A instrumentação temporária em `enchant_trace.log` não faz parte do commit.
Permanecem pendentes os ajustes de aparência e posição do filtro e a troca de
filtro sem recriar a UI de encantamento.

## Combo nativo experimental na proxy (pendente de validação)

- Decisão do usuário: combo nativo `CUIComboBox<CUIComboItem, std::string>` com
  os 17 filtros; o overlay Win32 foi desativado no fonte experimental.
- O baseline validado da proxy v13 (reabertura em duas fases + normalização no
  servidor) foi preservado; os detalhes do combo estão na seção 13 de
  `docs/re-janela-enchant.md`.
- `enchant-filter-dll/dllmain.cpp` está modificado experimentalmente. As builds
  `e3451c...`, `60ea33...`, `89b1ff...` e `415cdd...` foram deployadas; a build
  `89b1ff...` revelou filtros parciais e um crash, e a `415cdd...` funcionou para
  todos os filtros sem crash. O fonte atual corresponde à `415cdd...`. Não
  commitar binários, backups ou artefatos temporários.

### Primeiro teste do combo experimental

- O log confirmou carga da DLL e três criações de combo com `sel=-1`, mas sem
  renderização. Depois de corrigir a inicialização e o `SetPos` (`0xa23450`),
  o combo apareceu com ícone, mas a lista permaneceu vazia. O preenchimento
  manual incrementava `list+0xd8`, mas bypassava a insertion nativa e terminava
  a cadeia com próximo nulo. A build de diagnóstico MD5
  `c2881036175945a1ae6fe628bba4c68e` mostrou `count=17`, `dims=162,16`,
  `vec=2`, mas só “Sem filtro”. A build MD5 `1e7adc860ebd833133802e23f38ece0c`
  percorreu a cadeia dos nós; deployment/teste pendentes. Detalhes na seção
  13.5 do RE.
- RE estático novo: `0x9ebf70` é `CUIComboBox<CUIComboItem,std::string>::AddItem`;
  recebe `this=combo`, `const std::string*` e flag de update. Os nós corretos
  têm 0x20 bytes e o último nó aponta para a sentinela. A fonte experimental foi
  alterada para chamar essa API com strings temporárias. Build MD5
  `e3451c73c0f0f693b0ddb68945f06ac0` deployada com cliente fechado e hash
  verificado; backup `binkw32.dll.bak_pre_additem_20261218_235713`. O teste
  ainda mostrou só “Sem filtro”; o log confirmou `count=17` e a cadeia correta,
  mas `vec=2` e seleção inicial `0` disparou reabertura.
- A fonte foi alterada para criar o `CUIGroupSkin` nativo (`0x9ea0d0` +
  `0x9dcfd0(owner,0,0)`), preservar seus callbacks e desanexar o combo do owner
  antes de anexá-lo à enchant. A seleção inicial automática agora é ignorada
  uma vez. O log ganhou `cb134` e texto dos controles visíveis. Build MD5
  `60ea33d62f09b57f2baf04c95d103dd1` deployada com cliente fechado e hash
  verificado; backup `binkw32.dll.bak_pre_groupowner_20261219_082345`. A lista
  ainda mostrava só “Sem filtro” com `vec=2`; a fonte passou a usar
  `0x9e3570(list,w,17*itemHeight)` e o log passou a ler os ponteiros reais do
  vetor e o texto do filho. Build MD5 `89b1ff31889c6448b37775cfc8a99891`
  deployada com hash verificado; backup
  `binkw32.dll.bak_pre_listsetsize_20261219_083450`. No teste runtime os 17
  filtros apareceram (`count=17`, `vec=18`); alguns funcionaram, alguns
  mantiveram o filtro anterior e uma seleção causou crash. Callbacks e ciclo
  de vida do owner continuam como pendências da seção 13 do RE.

### Crash e validação estática recente

- Build deployada `89b1ff31889c6448b37775cfc8a99891`: crash `0xc0000005`, EIP
  `0x004e5353`, `eax=edx=0xf5ffffff`. O frame lê `byte ptr [eax]` no construtor
  de `std::string`; a chamada vem de `0xa9f030` e da routine iniciada em
  `0x7ea710`, na família `CBmpObjWnd`/`C3DCooRendering` (RTTI das vtables
  `0x1025408`/`0x10255b8`), não em `CUIGroupSkin`. O report não identifica
  sozinho o filtro nem prova que o lambda1 seja a causa.
- `ClearStdFunction(combo+0xa0)` e `g_nativeComboSerial` foram compilados na
  candidata `415cdd...` e deployados. O layout de
  `ClearStdFunction` foi confirmado estaticamente no cleanup nativo
  (`stdfunc+0x24`, `vft+0x10`, `freeIt = functor != stdfunc`); `DetachChild`
  também foi confirmado contra `BaseCtor`/`Attach` (sentinela em `+0x50`,
  contador em `+0x54`, nós de `0xC`, filho em `+8`, parent em `+0x10`).
- A DLL local antiga não deployada tem MD5 `1216f6795483a3e352aa33a2a14ac7a2`;
  a build anterior era `89b1ff31889c6448b37775cfc8a99891`. A candidata compilada
  para arquivo temporário tem MD5 `415cdd524ebcc3a05368ca1ed354c003`, PE x86 e
  as mesmas 73 exportações da build anterior. Com autorização do usuário e
  cliente confirmado fechado, foi feito backup
  `binkw32.dll.bak_pre_clearlambda_20261219_085209` (MD5 anterior verificado) e a
  candidata foi deployada.
- Resultado runtime da build `415cdd...`: **todos os filtros funcionaram e não
  houve crash**. A UI reabriu na troca porque `GameMsgHook` ainda executa
  `Game_CloseWindow` e recria a janela na fase 2. A funcionalidade de filtro está
  validada; eliminar a reabertura continua pendente e não deve ser feito por um
  `Setup` ao vivo sem resolver as duplicações/crashes já documentados.
- **Baseline de rollback:** `binkw32.dll.bak_baseline_415cdd_20261219_085900`,
  com o mesmo MD5 `415cdd524ebcc3a05368ca1ed354c003` da DLL funcional. O usuário
  autorizou iniciar RE para eliminar a reabertura, mantendo esta baseline para
  rollback. O trabalho atual é somente estático; não deployar experimental sem
  nova autorização e cliente fechado.
- RE estático independente (Setup e subpáginas) convergiu: erase da lista +
  `Setup` remove a duplicação, mas não propaga o grupo às subpáginas;
  `ClearTargetItems` não tem chamador nativo e não deve ser usado ao vivo.
  O callback nativo exige um `CUITargetItem` válido (`+0xe8 → CUIGameItem`);
  `0x9bf510(wnd,wnd,0)` lê o objeto errado e altera `wnd+0x58`. As abas reais são
  `CUINormal`, `CUIUpgrade` e `CUIReset`; só o caminho de `CUIReset` tem cadeia
  completa dirigida pelo container encontrada. Erase puro + `Setup` preserva o
  vector e a seleção; uma candidata de sync usa o `CUITargetItem` selecionado com
  `+0xe8 != 0` como `arg1`.
- A build experimental MD5 `6cc25a8ec637282838009886a825701d` foi deployada com
  autorização após backup `binkw32.dll.bak_pre_live_candidate_20261219_095005`.
  **Resultado runtime no encantamento perfeito (grupo 47):** a UI não reabriu, o
  filtro mudou e não houve crash ou travamento de input. O rollback
  `binkw32.dll.bak_baseline_415cdd_20261219_085900` continua intacto.
- **Graywolf com opção aleatória (grupo 1):** o filtro não mudou a lista. O log
  mostra `orig lo=1` e as chamadas `7000001`, `1000001` e `1`, sem crash nos
  trechos inspecionados. No Lua, somente `PerfectECTbl` é filtrado;
  `EnchantRateTbl` é enviado inteiro para `C_SetEnchant`. A decisão anterior de
  deixar a lista aleatória sem filtrar precisa ser revista para atender ao novo
  requisito, sem alterar o resultado aleatório do servidor. Detalhes na seção 16
  de `docs/re-janela-enchant.md`.
- Revisão estática independente: `CheckFile` valida soma `100000` antes de
  `LoadAllData`; a correção deve ser não destrutiva e criada apenas na chamada
  `C_SetEnchant`. A bridge é `0x6569f0` → nativa `0x653400`, sem comparação de
  soma no corpo inspecionado. O request aleatório `0x0B9B` não leva a tabela nem
  o orbe: o filtro muda o modelo local, mas não restringe o sorteio do servidor.
  Simulação offline com os lubs reais reduziu as 114 entradas aleatórias do
  grupo 1 para 30 (Status), 0 (Ataque), 10 (Defesa), 1 (Cast/Delay), 0 (HP/SP)
  e 6 (Espadachim), sem alterar os casos perfeitos do grupo 47; runtime ainda
  não validado. Decisão do usuário: filtro somente na lista da UI, sem mudar o
  sorteio ou o banco do servidor.
- Alteração autorizada e aplicada no cliente: `EnchantList_f.lub` agora cria
  `filteredRateTbl` local para `C_SetEnchant`, sem mutar a tabela original.
  Backup `EnchantList_f.lub.bak_pre_random_filter_20261219_101618` (MD5
  `d45c0b3a9a498d218a6f2d8e36eda79b`); novo MD5
  `0416f26dd0f5c81749a2071e10279916`. Não foi recompilada nem deployada DLL.
  A comparação offline contra o backup passou para grupos base, listas
  perfeitas e contagens aleatórias; `CheckFile` global falhou igualmente nos
  dois no ambiente com mocks, então o load e o filtro ainda precisam ser
  validados in-game.
- Runtime após a alteração: Status/atributo e Defesa funcionaram na Graywolf;
  Ataque esvaziou a lista aleatória. A simulação offline já previra Ataque=0;
  investigar o casamento de `Wolf_Orb_Ran/War/Mag` etc. com
  `EnchantFilterWords[2]`, preservando Status/Defesa.
- Foi aplicada instrumentação temporária no Lua para registrar, no filtro
  Ataque, `id`, `type(tbl)`, `type(ItemDB_To_ItemID)` e existência de `info`
  dos orbes Graywolf. Backup da versão anterior:
  `EnchantList_f.lub.bak_pre_item_debug_20261219_102507` (MD5
  `0416f26dd0f5c81749a2071e10279916`); diagnóstico MD5
  `603eab039dceb01ede26b79ba5486c04`. Teste runtime pendente.
- Log confirmou causa raiz: durante `LoadAllData`, `tbl`,
  `ItemDB_To_ItemID` e `id` estavam `nil`; o fallback AegisName não reconhece
  Ataque (`Ran/War/Mag`). Foi aplicada `EnsureFilterData` no início de
  `LoadAllData` (somente client), carregando `SystemEN/iteminfo.lua` e
  `LuaFiles514/Lua Files/ItemDBNameTbl.lub` via `pcall` se necessário.
  Backup `EnchantList_f.lub.bak_pre_loadfix_20261219_102719` (MD5
  `603eab039dceb01ede26b79ba5486c04`); nova MD5
  `7b27d02c141ad855a730867a33ca73b3`. Simulação com dados reais passou;
  `dofile` no cliente ainda está pendente de validação.
- O `dofile` de `ItemDBNameTbl.lub` falhou no cliente. A candidata atual usa
  `ItemDBNameTbl` se existir ou reconstrói nome→ID do `tbl` carregado, com
  menor ID em duplicidades. Backup
  `EnchantList_f.lub.bak_pre_reverse_map_20261219_103200` (MD5
  `7b27d02c141ad855a730867a33ca73b3`); nova MD5
  `3a468058218b6bc17878cbc0e2233e2f`. Offline: Ataque=89, sem itens extras;
  `Skill_52/53/54` ficam de fora por nomes de recurso inconsistentes no
  `itemInfo` solto. Runtime pendente.
- Runtime intermediário mostrou falsos-positivos em Status/Ataque. Causas:
  `EnchantFilterHasWord` usava `"%%a"` (busca por substring) e o fallback
  reverso escolhia IDs errados em duplicidades. Correção atual: a fronteira
  passou a usar `"%a"`; 2.365 IDs oficiais de todos os itens de enchant em
  `EnchantFilterIdOverrides`, e fallback reverso somente para nomes únicos.
  Backups: `EnchantList_f.lub.bak_pre_official_wolf_20261219_103756` (MD5
  `3a468058218b6bc17878cbc0e2233e2f`) e
  `EnchantList_f.lub.bak_pre_all_enchant_ids_20261219_103846` (MD5
  `1906ca98b123153d01760bfcf8310d57`). MD5 antes da patch de Ataque/classe
  `eec1eda29452990c4e09035f8585b782`. Offline, todos os conjuntos testados
  igualam a referência oficial; runtime pendente.
- Runtime atual: Status correto e Ataque com overlap legitimado pelas
  descrições no +11 (`Str_2/3` dano físico, `Dex_2/3` dano à distância,
  `Int_2/3` dano mágico, `Luk_2/3` crítico e `Agi_2/3` HIT). A regra atual de
  qualquer palavra-chave inclui essas orbes em Attack e Status.
  **Decisão do usuário: manter o overlap**, sem prioridade de Status nem
  categorias exclusivas.
- Validação runtime adicional: **Defesa está correta**. Status, Ataque e
  Defesa foram validados in-game com o overlap mantido; Pistoleiro,
  Size/Race/Element e as demais abas/grupos foram validados depois, conforme a
  consolidação abaixo.
- Cast/Delay não foi confirmado como falha: o primeiro slot tinha uma pedra
  compatível e o enchant seguinte, com o mesmo filtro, já mostrava outras.
- Issue de encoding do item **310510** (`Wolf_Orb_Mag_3`) — correção pontual
  aplicada e validada em runtime: os dois campos de nome em
  `SystemEN/LuaFiles514/itemInfo.lua` tinham o nome coreano CP949 (`마도사`).
  Foram substituídos por `Wolf Orb(Mage) Lv 3`, em ASCII, como nos orbes 310504
  e 310507. Não houve conversão do arquivo misto inteiro. Backup
  `itemInfo.lua.bak_pre_mage_name_20261219_175913` (MD5
  `cbc2184b387f223367cafaea8aec350a`); MD5 atual
  `c0a5bb8ca8146634005716a8c601d47b`. A comparação byte a byte confirmou que
  somente os dois nomes mudaram. Validação in-game confirmada pelo usuário após restart.
- Filtro de classe (Graywolf slot 2 perfeito): o Pistoleiro (15) incluía
  `Wolf_Orb_Skill_24` (310539, Diamond Grave → Sorcerer/linha 11) e
  `Wolf_Orb_Skill_53` (314275, Gust Hail → Karnos/`JT_KARNOS`, sem filtro
  7–16). As entradas 43/44/45 são GS/RL e permanecem em 15. Correção aplicada no Lua: 24 → `{ 11 }`; 53 sem classe. Backup:
  `EnchantList_f.lub.bak_pre_attack_class_fix_20261219_173928` (MD5
  `eec1eda29452990c4e09035f8585b782`); MD5 antes do filtro Size/Race/Element `96bf844cd00e2469800301e84974ea5b`.
- Ataque: a patch exclui orbes de classe/`_Skill_`, `damage taken` e
  `increases damage of`; Defesa ganhou `reflected`/`damage taken`. Reflection
  Reject sai de Ataque e entra em Defesa; overlap de status preservado.
  Offline `CheckFile`/`LoadAllData` passaram no atual e no backup. Runtime
  confirmado pelo usuário: Ataque/Defesa corretos.
- Dropdown em inglês: os rótulos de `g_nativeNames`/`g_filters` foram
  traduzidos, sem mudar os códigos 0–16. DLL deployada MD5
  `e31849d76574d585dc6d41d3a90f8d00`; backup `binkw32.dll.bak_pre_english_filter_20261219_174227`.
  Comparação normalizada do `.text` sem diferenças de instruções e 73
  exportações idênticas. Validação runtime confirmada pelo usuário: rótulos
  em inglês.
- Filtro Size/Race/Element: skills e dano mágico genérico foram excluídos,
  preservando `Bless_*`, `Above`, `M_F` e `P_F`. Backup
  `EnchantList_f.lub.bak_pre_size_race_fix_20261219_174923`; MD5 atual
  `57177bb2dbe8cdf852f280a1e8057617`. Offline passou; runtime validado pelo usuário.
- Validação runtime consolidada (usuário): Pistoleiro, demais abas/grupos,
  Cast/Delay, aparência/posição e troca sem reabrir foram confirmados como
  funcionando. Item 310510 teve os dois nomes alterados para
  `Wolf Orb(Mage) Lv 3`; nome validado in-game pelo usuário após restart.
  Classes/Karnos ausentes no servidor permanecem fora dos filtros
  até estarem disponíveis para validação.
- Revisão de langtype (somente leitura): `data/clientinfo.xml` está com
  `langtype 12` e `servicetype korea`; as cópias `service_brazil` existem e
  são idênticas às `service_korea` por MD5. O handoff anterior já registra
  resíduos cosméticos de fonte/HUD como aceitos. Nenhum arquivo foi alterado;
  o alinhamento de letras/números fica como revisão separada.
- Revisão do EULA/fonte (2026-12-20): o exe deployado atual tem MD5
  `6cb2191cbf3bec51363d02065534b505`, com o fix validado de um byte no startup
  e a chamada original de `CreateFontA` restaurada. O usuário confirmou EULA
  ausente, login correto e UI “quase perfeita”, com fonte um pouco pequena.
  Os exes `1bc217...` e `d3b6a58...` foram preservados com MD5 validado em
  `<pasta-rathena>\backup_sakray`; o backup pré-EULA limpo continua
  `38b1063e5591c7f1c47324bb555fc1e3`.

### Limitação estrutural do combo experimental

- A vtable `0x1047104` é `CUIGroupSkin`; o `OnCreate` (`0x9dcfd0`) cria o combo
  e configura callbacks com capture desse owner. O combo não é genérico para a
  janela de enchant, então o caminho experimental não deve ser corrigido por
  patches isolados. Decisão do usuário: continuar no combo; o próximo RE deve
  mapear o embedding em `CUIGroupSkin` antes de novas builds. O baseline v13
  continua preservado. Fallback aprovado: se esse RE não permitir um embedding
  funcional, seguir a aba nativa da seção 14 do RE.

## Plano de aba nativa recomendado pelo RE (pendente)

- **Ponto futuro solicitado pelo usuário:** depois de resolver a lista, a
  seleção e os demais problemas do combo/proxy, integrar o filtro como parte
  nativa da UI, com aparência e comportamento nativos. Não priorizar essa
  integração antes dessas correções.
- O subagente `native_embed_plan` recomendou uma aba nativa real na strip
  principal `[wnd+0xe4]`, usando o ciclo de vida e o clique nativos; a troca do
  filtro deve continuar no mecanismo v13 de duas fases.
- O WIP v14–v21 não é baseline segura; a tentativa de combo da seção 13 do RE
  continua experimental e a lista nativa fica como segundo incremento.
- Todos os endereços, o contrato validador/observer/`btn+0x198`, os riscos e o
  RE mínimo estão listados na seção 14 de `docs/re-janela-enchant.md`.
- A análise foi estática e somente leitura; nenhuma validação em runtime foi
  feita pelo subagente.

## Regra de atualização dos docs de RE

A cada passo de RE, implementação ou teste relacionado ao exe/UI de enchant,
atualizar os docs afetados:

- `docs/re-exe-catalog.md` e as views correspondentes em `tools/data/`;
- `docs/re-janela-enchant.md`;
- este `handoff.md`.

Registrar fatos estáticos, validações em runtime e pendências separadamente.
Não marcar um achado como validado sem evidência de teste.

## Publicação limpa — estado da UI de enchant

A correção atual separa `state.enchant_ui_open` do luaIndex codificado do
filtro. O fechamento pela X não mantém o bloqueio de ação, e o índice do
filtro é preservado até a próxima abertura da UI. Detalhes e validação estão
em [docs/enchant-ui-state.md](docs/enchant-ui-state.md).

## Organização local de limpeza e backups (2026-12-19)

- `<pasta-rathena>\backup_sakray` é local, sem commit ou push, e concentra
  artefatos validados e de rollback. O executável validado do map-server foi
  preservado lá; `build-test` e logs/backups experimentais foram removidos.
- Cópias validadas preservadas: DLL `e31849d76574d585dc6d41d3a90f8d00`,
  `EnchantList_f.lub` `57177bb2dbe8cdf852f280a1e8057617`, `itemInfo.lua`
  `c0a5bb8ca8146634005716a8c601d47b` e map-server `28a4556ba12dc51a80cd856a15715eb6`.
- O backup pré-EULA foi restaurado com MD5 `38b1063e5591c7f1c47324bb555fc1e3`.
  A baseline da DLL `415cdd524ebcc3a05368ca1ed354c003` não foi recuperada;
  usar a DLL validada acima como rollback atual.
- Em 2026-12-20, o exe `1bc217d7fcbe2cef50b16abb99c5f129` (com o hook de
  fonte do WARP) foi preservado como `.bak_pre_no_warp_font_...`; o exe sem
  hook `6cb2191cbf3bec51363d02065534b505` foi deployado como principal e também
  permanece em `<pasta-rathena>\backup_sakray`. O exe `d3b6a58...` continua
  preservado.
- `rathena-testserver/arquivos_sakray` reserva artefatos específicos do jogo;
  o NPC principal é replicado no caminho normal `npc/custom` do fork.

## Limpeza de tools e preservação da proxy (2026-12-20)

- `scan_npc_encodings.py`, `enchant_db_ranges.py`, `gen_lista_itens_compacta.py`
  e `gen_lista_itens_teste.py` foram generalizados com CLI, funções
  reutilizáveis em `enchant_db_common.py` e testes em `tools/tests/`.
  A lógica de cálculo foi comparada com a original em todos os 138 entries de
  `item_enchant.yml`; os 6 testes unitários passam.
- As tools one-off de episódio, registro/TestGate e reescrita de docs foram
  removidas. `encantos_arma_glacier.md` também foi removido. O mapa validado
  `pedras-visuais-ids.md` foi movido para `docs/` após conferir 67 IDs no índice
  do client/rAthena e 63 pares ID/Aegis no banco do rAthena.
- `enchant-filter-dll/dllmain.cpp` foi preservado no commit como snapshot do
  fonte associado à DLL validada `e31849d76574d585dc6d41d3a90f8d00` e ao
  `compilar.bat`. A revisão estática não encontrou erro óbvio de sintaxe/tipo,
  paths absolutos ou segredos; pendências de ciclo de vida, reentrância e
  fallback permanecem documentadas. Nenhum build ou deploy novo foi feito na
  limpeza.
