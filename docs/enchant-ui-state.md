# Estado da UI de enchant

## Correção validada

O rAthena separa dois estados que antes eram confundidos:

- `state.enchant_ui_open` indica se a UI está aberta e é consultado por
  `pc_cant_act2`. Fechar a janela pelo X desmarca esse indicador, sem deixar
  movimento, interação com NPC ou uso de itens bloqueados.
- `state.item_enchant_index` preserva o luaIndex codificado do filtro quando
  `CZ_CLOSE_UI_ENCHANT` chega. A proxy reabre a UI ao trocar o filtro e a
  próxima abertura substitui o índice. O handler de close não envia
  `ZC_RESPONSE_ENCHANT`.

`clif_enchantwindow_open`, `clif_enchantwindow_result` e `pc_setpos`
atualizam o novo indicador.

## Validação

- Compilação Release x64 do fonte limpo verificada.
- Teste in-game validado: enchant na arma Glacier, reabrir a UI e fechar pelo X
  sem travamento.
- A recusa da box `GrayWolf_7_Ticket` no teste posterior foi causada pela
  montaria equipada, que bloqueia uso de itens e habilidades.

## Pendências

Aparência e posição do filtro, e troca de filtro sem fechar ou recriar a UI.
