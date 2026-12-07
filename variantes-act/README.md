# Variantes do .act da capa de asa (demi freyja) pra comparação por render

O problema (asa deslocada pra baixo/trás em cima da montaria) está nos
OffsetX/OffsetY das layers do próprio .act autoral — o cliente não espelha
nada, os offsets já vem "errados" de fábrica. Estas variantes somam
dy = +8 / +12 / +16 px (dx = 0) em TODAS as camadas de TODOS os actions.

**Não há teste in-game** (sem server próprio; editar a GRF do jogo oficial =
risco de ban). A validação é por render: eu componho corpo riding + asa com
cada variante e gero painéis PNG pra escolha visual.

Arquivos (só o .act; o .spr continua o mesmo):

- `demi-freyja-riding__dy+8.act`
- `demi-freyja-riding__dy+12.act`
- `demi-freyja-riding__dy+16.act`

## Fluxo

1. Me peça o painel de comparação das variantes (frente + lado + costas).
2. Você escolhe o dy vencedor (ou pede um valor intermediário).
3. O act vencedor vira o arquivo final; os renders do bot passam a usá-lo.

Se a vista de LADO continuar deslocada pra frente/trás depois de achar o dy,
eu corrijo só as direções laterais/diagonais com dx (o patcher aceita
`--acoes 2,3,4,10,11,12 dx dy` etc. — W e E têm sinais opostos porque as
direções do act são autorais).
