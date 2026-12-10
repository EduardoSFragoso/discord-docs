# Posts prontos para o #community-support

> Postar só depois de validado (parser 0x300 fechado em 2026-12-10).
> Post A: follow-up do thread de garment. Post B: reprodução do freeze
> do 480252 — versão final, SEM a alegação de "ícones inalcançáveis"
> (retratada: era bug do nosso parser; a árvore de ícones com nome
> coreano existe e é saudável — Red Potion/빨간포션 e Jellopy/젤로피
> shipam ícone, collection e drop).

## Post A — garment renderiza via robe path com ClassNum (963 chars)

Follow-up on the garment thread: the sprite\악세\ lookup is a ClassNum fallback, not how garments render.

Test: Costume Raguel's Wings (20578, ClassNum 56, every asset ships in data.grf) on my setup — Procmon shows icon → drop sprite → robe path (sprite\로브\wings_of_raguel\), zero 악세 requests, no errors, self and observer both render.

My custom item 30000 had ClassNum = 0 in its iteminfo entry (itemInfo_C.lua, CustomItemInfoLub). With ClassNum = 258 it now renders entirely through the robe path too — zero 악세 requests — and the 악세\<resourceName> sprite pair I used as a workaround is no longer needed at all. (Missing drop sprite 아이템\<res> still freezes the client on handling, that part stands.)

So: an equipped garment renders via the robe path for everyone, self-view included, as long as the iteminfo entry carries the robe's ClassNum. The 악세 request only happens when ClassNum doesn't point at a robe — worth knowing for anyone adding custom garments.

## Post B — freeze por drop sprite não shipada (final, <2000 chars)

Stock reproduction of the 480252 freeze, on the current 2026-12-04 build (WARPGATE 1.0.15, content date under CLIENT: December 4, 2026; data.grf [CONFIRMAR: passed launcher verification?]).

Finding: when an item's drop sprite isn't shipped in data.grf, a stock client gets stuck in an endless loop of "Spr:: Cannot Find File" popups — every OK click spawns another one, and the game stays unusable until the process is killed. Nothing named c_mystical_wing ships in the 12/04 data.grf under any name (my indexer now parses the 0x300 "Event Horizon" table correctly — 264,105 entries, matching GRF Editor).

The item itself: stock rAthena defines Costume Mystery Wing (480252) as a Costume_Garment with View 156, resource name C_Mystical_Wing — the server hands out an item whose files aren't in the shipped data.grf.

Steps, verified on a 100% fresh gate:

1. Brand-new WARP install of the 2025-07-16 client + game content from the catalog.
2. Recommended patches only (GRFsFromIni, DataFolderFirst, CustomItemInfoLub, TranslateClient).
3. No custom loose files, itemInfo_C.lua untouched (empty template).
4. A GM-group account (server-side groups.yml) that is NOT listed under `<admin>` in clientinfo.xml — stock groups.yml gives group 0 only @changedress/@resurrect, so a plain account can't run @item. (A groups.yml edit, a script, or a second account also works.)
5. @item 480252 and equip.

Result: "Spr:: Cannot Find File : sprite아이템\c_mystical_wing.spr" popup loop — every OK spawns a new popup, game unusable until killed.

Procmon trace as proof: the icon (item\c_mystical_wing.bmp) and drop sprite/act requests fail in both loose data\ and the GRF, repeating forever. The texture tree itself is healthy — ordinary items ship and render icon, collection and drop sprite fine (Red Potion, Jellopy), so this is specifically about the missing drop sprite, not broken textures.
