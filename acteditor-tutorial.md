# ActEditor: ajustando offsets de capa/asa (.act)

Tutorial do fluxo manual no [ActEditor](https://github.com/Tokeiburu/ActEditor)
(Tokeiburu) para corrigir capa/asa deslocada: o problema costuma estar nos
**OffsetX/OffsetY das layers do próprio `.act`** — o cliente não corrige nem
espelha nada, o que vem no arquivo é o que aparece no jogo.

Os valores calibrados para a asa Demi Freyja não estão aqui (não batiam com
o in-game); estão no histórico do git, e o ajuste programático equivalente é
o [`tools/corrige_act.py`](tools/corrige_act.py).

## 0. O que você vai precisar

1. **ActEditor** (Tokeiburu): https://github.com/Tokeiburu/ActEditor
2. O `.act` e o `.spr` da capa, extraídos do GRF
   (ex.: `sprite/로브/<capa>/여/…`) — **na mesma pasta**, porque o editor
   carrega o `.spr` para desenhar as camadas.
3. Referência de formato (o que é cada campo do `.act`):
   https://docs.herc.ws/client/act/

> Faça uma cópia do `.act` original antes de salvar por cima.

## 1. Entendendo o arquivo

O act de capa riding tem **104 actions = 13 animações × 8 direções**,
24 frames por action. A direção dentro de cada bloco de 8:

| índice mod 8 | direção           |
|--------------|-------------------|
| 0            | frente (S)        |
| 2            | lado esquerdo (W) |
| 4            | costas (N)        |
| 6            | lado direito (E)  |

Cada frame tem camadas; cada camada tem um **OffsetX/OffsetY**.

**Armadilha importante:** as direções do act são *autorais* — a vista E
(índice 6) não é espelhada pelo cliente, ela já vem espelhada no próprio
arquivo: a layer tem o flag de espelho (bit 0 do campo Flags, ver
[ACT.MD](https://github.com/rdw-archive/RagnarokFileFormats/blob/master/ACT.MD))
e um OffsetX já invertido. Um empurrão horizontal tem portanto **sinal
oposto** entre os lados: o que sobe o X de um lado **desce** o do outro.

## 2. Abrir e testar no editor

1. `File > Open` no `.act` da capa (com o `.spr` do lado).
2. Selecione o action da direção que quer avaliar. Em capas com efeito de
   pulsação, os frames de uma action só variam o **brilho** — a posição da
   layer é a mesma em todos, então **1 frame por direção basta**.

> **O que você vê no editor:** só a capa. O `.act` dela não contém
> personagem nem montaria (cada um é outro `.act`/`.spr`), então não dá
> para julgar a posição composta dentro do editor — só conferir os números
> dos offsets e validar fora (seção 5).

### Opção A — ajuste via Script Runner

O Script Runner (`Scripts > Script Runner`) roda um mini-programa (C#)
dentro do editor. O
[`tools/acteditor-corrigir-asa.cs`](tools/acteditor-corrigir-asa.cs)
faz uma única coisa: **soma um valor de X e um de Y no offset de todas as
camadas** do arquivo — um "empurrão" que você aplica e mede fora.

1. Cole o script **inteiro** na caixa (comandos soltos — o runner já fornece
   as variáveis; não envolva em `Execute(...)`, isso é só para scripts de
   arquivo) e dê Run.
2. Os valores ficam no topo do script — **um par por direção** (DY positivo
   desce). Ajuste o par da direção desejada, rode, `Save As`.
3. Sempre rode a partir do act **original**: os empurrões se somam, e o undo
   do runner pode não reverter. Rodou duas vezes por engano? Reabra o
   original antes de testar outro valor.

### Opção B — ajuste fino direto nas camadas

Selecione a camada e edite o offset no painel de propriedades (ou arraste
com o mouse). Serve para calibrar uma direção que ficou fora depois do
ajuste global — mas não faça frame a frame à mão (são ~2500 frames).

## 3. Regra de sinal (se os lados precisarem de DX)

| direções (índices)        | efeito do DX                                          |
|---------------------------|-------------------------------------------------------|
| 2, 10, 18, … (W, +8k)     | DX **positivo** empurra a asa para frente do personagem |
| 6, 14, 22, … (E, +8k)     | DX **negativo** (mesmo valor) — sinal invertido        |
| 1,3 (SW/NW) e 5,7 (NE/SE) | ~metade do valor, se as diagonais também incomodarem; frente (0) e costas (4) ficam de fora |

No Script Runner dá para filtrar o action index no script (iterando
`act.Actions` e checando `i % 8`).

## 4. Salvando

`File > Save As` com um nome de teste (ex.: `teste-dy12.act`). Para aplicar
o valor final de forma reproduzível sem editor, use
[`tools/corrige_act.py`](tools/corrige_act.py) (patch binário com deltas por
ação, que revalida relendo o arquivo).

## 5. Validando

- **Render de composição**: o `tools/act_reader.py` monta corpo + capa +
  cabeça lendo o `.act`, igual ao cliente (z-order por direção documentado
  em [tools/README.md](tools/README.md) → "Composição com capa/robe e
  z-order").
- **In-game em server local** (se houver): copie o par `.act`/`.spr` para a
  pasta da capa na `data/` do client e relogue. Nunca na GRF do jogo
  oficial — risco de ban.

## 6. Referências

- **Spec do formato ACT**
  ([ACT.MD](https://github.com/rdw-archive/RagnarokFileFormats/blob/master/ACT.MD)):
  layout campo a campo por versão (layers com X/Y i32, mirror no bit 0 de
  Flags, âncoras com X/Y/Attr). A mais completa.
- **Formato ACT na wiki do Hercules**: https://docs.herc.ws/client/act/
- **Doc do ActEditor** (Tokeiburu):
  https://github.com/Tokeiburu/ActEditor/tree/main/doc — `Methods.html` e
  `ScriptGuide.html`, referência do Script Runner.
- **RagnaToS — "Act Editor and Anchors"**:
  https://ragnatos.blogspot.com/2016/10/Act-Editor-and-Anchors.html — curto,
  mas deixa claro que a costura é em **cadeia**: o acessório encaixa na
  âncora da cabeça, e cabeça+acessório juntos encaixam na âncora do corpo.
