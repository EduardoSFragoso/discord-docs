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

## Post B  freeze por drop sprite não shipada (versão do usuário, revisada 2026-12-10)

Stock reproduction of the 480252 freeze, on the current 2026-12-04 build (WARPGATE 1.0.15, content date under CLIENT: December 4, 2026; data.grf verified: yes, 2026-12-04 per WARPGATE's clientgrf manifest)

Server: rAthena 1c33058 (2026-12-02), Renewal, no source changes other than PACKETVER 20250716 in src/custom/defines_pre.hpp

Account: 2000000, in a server-side GM group (needed for @item). The stock clientinfo.xml lists it as <admin>2000000</admin>, and I removed that line. Disable GM sprite was not ticked (Recommended profile only). LANG: Renewal 2025-07-16 from warpgate

Steps, verified on a 100% fresh gate:

* Brand-new WARP install of the 2025-07-16 client + game content from the catalog.
* Recommended patches only (GRFsFromIni, DataFolderFirst, CustomItemInfoLub, TranslateClient).
* No custom loose files, itemInfo_C.lua untouched (empty template).
* @item 480252 - the item lands in the inventory and the client logs a complaint in chat (Procmon: the icon request item\c_mystical_wing.bmp fails in both loose data\ and the GRF), but no popup yet.
* Equip it from the inventory - the popup loop starts: "Spr:: Cannot Find File : sprite아이템\c_mystical_wing.spr" (path printed as shown, no separator), every OK click spawns another popup, and the game stays unusable until the process is killed. Procmon: the drop sprite/act requests repeat with every popup.

Finding: nothing named c_mystical_wing ships in the 12/04 data.grf under any name (my 0x300 parser now lists 264,105 entries, matching GRF Editor). The texture tree itself is healthy - ordinary items ship and render icon, collection and drop sprite fine (Red Potion, Jellopy). So this is not broken textures: a stock client gets stuck in an endless "Spr:: Cannot Find File" popup loop when an item's drop sprite simply isn't shipped - stock rAthena hands out Costume Mystery Wing (480252, Costume_Garment, View 156, resource name C_Mystical_Wing) whose files don't exist in the shipped archive.
