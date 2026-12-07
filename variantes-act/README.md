# Variantes do .act da capa de asa (demi freyja)

**✅ Estado final:** o act aprovado está em [`act-editor-fix/`](act-editor-fix/) —
frente `(1,-50)`, SW `(15,-72)`, W `(19,-60)`, NW `(-9,-69)`, costas `(1,-68)`,
NE `(10,-69,mirror)`, E `(-19,-60,mirror)`, SE `(-19,-72,mirror)`. O `.spr`
não foi alterado (é o original de fábrica).

O problema (asa deslocada em cima da montaria) estava nos OffsetX/OffsetY
das layers do próprio `.act` autoral — o cliente não espelha nada, os
offsets já vem "errados" de fábrica. Cada direção precisou de um delta
próprio (tabela original → final no
[acteditor-passo-a-passo.md](acteditor-passo-a-passo.md)).

**Não há teste in-game** (sem server próprio; editar a GRF do jogo oficial =
risco de ban). A validação é por render: composição corpo riding + asa +
cabeça via [`tools/act_reader.py`](../tools/act_reader.py), com a regra de Z
do renderizador do bot: **asa na frente do corpo em todas as direções,
exceto na frente (a0), onde fica atrás** (pontas aparecendo no rabo/lombo da
montaria).

Para recalibrar a partir do original, use
[`tools/corrige_act.py`](../tools/corrige_act.py) (deltas por ação) ou o
script do ActEditor [`tools/acteditor-corrigir-asa.cs`](../tools/acteditor-corrigir-asa.cs).
