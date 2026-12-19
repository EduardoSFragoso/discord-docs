# Estado da UI de enchant

## Correção validada

O rAthena separa dois estados que antes eram confundidos:

- `state.enchant_ui_open` indica se a UI está aberta e é consultado por
  `pc_cant_act2`. Fechar a janela pelo X desmarca esse indicador, sem deixar
  movimento, interação com NPC ou uso de itens bloqueados.
- `state.item_enchant_index` preserva o luaIndex codificado do filtro quando
  `CZ_CLOSE_UI_ENCHANT` chega. A baseline `415cdd...` reabria a UI ao trocar o
  filtro; a candidata `6cc25a...` passou no caso perfeito sem reabertura. O
  handler de close não envia `ZC_RESPONSE_ENCHANT`.

`clif_enchantwindow_open`, `clif_enchantwindow_result` e `pc_setpos`
atualizam o novo indicador.

## Validação

- Compilação Release x64 do fonte limpo verificada.
- Teste in-game validado: enchant na arma Glacier, reabrir a UI e fechar pelo X
  sem travamento.
- A recusa da box `GrayWolf_7_Ticket` no teste posterior foi causada pela
  montaria equipada, que bloqueia uso de itens e habilidades.

## Validação runtime do filtro

- Pistoleiro (15) validado in-game pelo usuário no slot 2 perfeito da Graywolf.
- Ataque, Defesa e Size/Race/Element validados in-game; os falsos positivos
  de Reflection Reject, skills de classe e dano mágico genérico foram removidos.
- Rótulos em inglês validados in-game na DLL MD5
  `e31849d76574d585dc6d41d3a90f8d00`.
- Demais abas/grupos, Cast/Delay, aparência/posição e troca sem reabrir a UI
  foram validados in-game pelo usuário.
- Item **310510** (`Wolf_Orb_Mag_3`) teve os dois campos de nome alterados para
  `Wolf Orb(Mage) Lv 3`, substituindo o nome coreano CP949 por ASCII, como nos
  orbes 310504 e 310507. Nenhum arquivo foi convertido inteiro; a comparação
  byte a byte confirmou que somente esses dois campos mudaram. Validação
  in-game confirmada pelo usuário após restart do client.

## Pendências externas

- Classes/Karnos que não existem no servidor atual permanecem fora dos filtros
  de classe por decisão do usuário até estarem disponíveis para validação.
