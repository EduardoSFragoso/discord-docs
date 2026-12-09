# Passo-a-passo: corrigir a asa da capa riding no ActEditor (manual)

> **✅ ESTADO FINAL (2025) — valores já aplicados e aprovados.**
> O act buildado com esses valores não fica mais versionado (limpeza de
> 2026-06; regenere com `tools/corrige_act.py` a partir do act original).
> Offsets por direção (frame 0; iguais nos 24 frames de cada ação):
>
> | direção | original LatamRO | final | delta |
> |---------|------------------|-------|-------|
> | a0 frente (S)  | (1, -62)  | (1, -50)  | (0, +12) |
> | a1 SW          | (23, -64) | (15, -72) | (-8, -8)  |
> | a2 lado W      | (19, -60) | (19, -60) | (0, 0)    |
> | a3 NW          | (-1, -61) | (-9, -69) | (-8, -8)  |
> | a4 costas (N)  | (1, -63)  | (1, -68)  | (0, -5)   |
> | a5 NE (mirror) | (2, -61)  | (10, -69) | (+8, -8)  |
> | a6 lado E (mirror) | (-19, -60) | (-19, -60) | (0, 0) |
> | a7 SE (mirror) | (-27, -64) | (-19, -72) | (+8, -8) |
>
> **Regra de Z no renderizador do bot (NÃO está no act):** na montaria, a asa
> é desenhada **na frente do corpo** (ordem corpo → asa → cabeça) em todas as
> direções, **exceto na frente (a0)**, onde fica **atrás** do corpo
> (asa → corpo → cabeça). Na frente, com o offset (1,-50), as pontas da asa
> aparecem nas laterais do rabo/lombo da montaria ("asa no rabo" — look
> aprovado); mais alta que isso ela some atrás da calda, e na frente do corpo
> ela cobre o peito do rider. A cabeça é sempre desenhada por cima da asa
> (`head_pos = anchor_corpo − anchor_cabeca + xy_layer`).
> Painéis de validação: eram gerados por sessão e ficavam em
> `media/em-fem-teste/` (limpos após aprovação — re-renderize com
> `act_reader` se precisar conferir de novo).

O restante deste documento descreve o fluxo manual no ActEditor que levou a
esses valores (mantido como referência do método).

Objetivo: ajustar os OffsetX/OffsetY das camadas do `.act` da capa
(`elemetal_master_riding_여.act`) direto no ActEditor, testando no editor
mesmo até a asa sentar certa na garupa, e salvar pra testar in-game.

Isso substitui o plano das variantes pré-geradas (`dy+8/12/16`) se você
preferir achar o valor "no olho".

---

## 0. O que você vai precisar

1. **ActEditor** (Tokeiburu): https://github.com/Tokeiburu/ActEditor
2. Os arquivos da capa, extraídos da GRF (já estão em `%TEMP%\riding\`):
   - `sprite/로브/c_demi_freyja_wing/여/elemetal_master_riding_여.act`
   - `sprite/로브/c_demi_freyja_wing/여/elemetal_master_riding_여.spr`
   Os dois precisam ficar **na mesma pasta** (o editor carrega o .spr pra
   desenhar as camadas).
3. Referência de formato (o que é cada campo do .act): https://docs.herc.ws/client/act/

> Faça uma cópia do .act original antes de salvar por cima.

## 1. Entendendo o arquivo

O act da capa riding tem **104 actions = 13 animações × 8 direções**,
24 frames por action. A direção dentro de cada bloco de 8:

| índice mod 8 | direção      |
|--------------|--------------|
| 0            | frente (S)   |
| 2            | lado esquerdo (W) |
| 4            | costas (N)   |
| 6            | lado direito (E) |

Cada frame tem camadas; cada camada tem um **OffsetX/OffsetY** — é isso que
está deslocado de fábrica. O cliente não corrige nada: o que vem no arquivo
é o que aparece no jogo.

Valores atuais da asa (para referência):

- frente: camada em (1, -62) — na versão final ficou (1, -50) (12 px mais
  baixa), mas só funciona com a regra de Z "asa atrás" na frente (ver tabela
  do estado final no topo deste documento)
- lado esquerdo: (19, -60) — o desenho da asa em vista lateral é uma "lasca"
  no canto do sprite (imagem 32×48), e está recuando demais pra garupa

**Detalhe importante (armadilha):** as direções do act são *autorais* — a
vista E (índice 6) não é espelhada pelo cliente, ela já vem espelhada no
próprio arquivo: a layer tem o flag de espelho (bit 0 do campo Flags, ver
[ACT.MD](https://github.com/rdw-archive/RagnarokFileFormats/blob/master/ACT.MD))
e um OffsetX já invertido (=-19). Então um empurrão horizontal tem **sinal
oposto** entre os lados: o que sobe o X de um lado **desce** o do outro.

## 2. Abrir e testar no editor

1. Abra o ActEditor → `File > Open` → o `.act` da capa (com o `.spr` do lado).
2. Selecione o action da direção frente (índice 0). Os 24 frames da asa só
   variam o **brilho** (efeito de pulsação) — a posição da layer é a mesma em
   todos os frames, então **1 frame por direção basta** pra avaliar posição.

> **O que você vê no editor:** só a asa. O `.act` da capa não contém o
> personagem nem a montaria (cada um é outro .act/.spr), então não dá pra
> julgar a posição composta dentro do editor — só conferir os números dos
> offsets e testar in-game depois.

### Opção A — ajuste via Script Runner (como funciona)

O Script Runner roda um mini-programa (C#) dentro do editor. O nosso script
faz uma única coisa: **soma um valor de X e um de Y no offset de todas as
camadas** do arquivo. É um "empurrão" que você aplica e depois mede in-game.

1. `Scripts > Script Runner`, cole o conteúdo de
   `tools/acteditor-corrigir-asa.cs` (neste repo) e dê Run.
2. Os valores que importam estão no topo do script — **um par por direção**
   (`DY_FRENTE/DX_FRENTE`, `DY_LADO_W/DX_LADO_W`, `DY_LADO_E/DX_LADO_E`,
   `DY_COSTAS/DX_COSTAS`; DY positivo desce). Os valores finais de cada
   direção estão na tabela do topo — rode sempre a partir do act ORIGINAL.
   Troque o número da direção que quer ajustar, rode, `Save As` e me mande
   renderizar. Sempre rode a partir do act original (empurrões somam).
3. O script é colado **inteiro** na caixa (comandos soltos — o runner já
   fornece as variáveis; não envolva em `Execute(...)`, isso é só pra
   scripts de arquivo). Se rodar duas vezes por engano, os empurrões se
   somam — reabra o `.act` original (o undo do runner pode não reverter)
   antes de testar outro valor.
4. Como no editor não se vê o personagem montado, o fluxo real é:
   ajustar → `Save As` → **me mandar o act pra eu renderizar a composição**
   → julgar no PNG → voltar e corrigir o valor se precisar (seção 4).

> **Atalho:** em vez do editor, posso gerar vários `.act` com empurrões
> prontos (`variantes-act/` já tem dy+8/+12/+16) e renderizar os painéis de
> comparação de todos de uma vez — mesmo resultado, sem tocar em código.

### Opção B — ajuste fino direto nas camadas

Se quiser mexer só numa direção ou num frame: selecione a camada da asa e
edite o offset dela (painel de propriedades da camada / arraste com o mouse).
Serve pra calibrar um lado que ficou fora depois do ajuste global — mas não
faça frame a frame à mão (são 2496 frames).

## 3. Regra de sinal (se os lados precisarem de dx)

Depois de acertar o DY global, se a vista de **lado** ainda estiver com a asa
recuada pra trás da garupa, corrija só as direções laterais/diagonais:

| direções (índices)         | efeito do DX              |
|----------------------------|---------------------------|
| 2, 10, 18, … (W, +8k)      | DX **positivo** empurra a asa pra frente do personagem |
| 6, 14, 22, … (E, +8k)      | DX **negativo** (mesmo valor) — sinal invertido |
| 1,3 (SW/NW) e 5,7 (NE/SE)  | ~metade do valor, se as diagonais também incomodarem; frente (0) e costas (4) ficam de fora |

No Script Runner dá pra fazer isso filtrando o action index no script
(`selectedActionIndex` ou iterando `act.Actions` e checando `i % 8`).

## 4. Salvar e validar por render (sem teste in-game)

**Não há teste in-game:** não temos server próprio, e mexer na GRF do jogo
oficial é risco de ban. A validação de posição é toda pelo **render de
composição** que eu gero: o renderer monta corpo riding + asa lendo o `.act`
corrigido, igualzinho ao cliente, e o PNG substitui a tela do jogo.

1. Ajustou os offsets (editor ou script)? `File > Save As` com qualquer nome
   (ex.: `teste-dy12.act`) e me mande o arquivo / me diga o caminho.
2. Eu rodo o renderer com esse act e devolvo painel com frente + lado +
   costas compostos.
3. Você julga o PNG e devolve o ajuste (ex.: "desce mais 3"). Repete até
   fechar — os critérios são os mesmos que seriam in-game:
   - frente: asa na altura certa da garupa
   - os dois lados: asa junto ao corpo do cavaleiro, não na traseira
   - costas: sem regredir
4. Valor final em mãos, eu regenero o act definitivo com
   `tools/corrige_act.py` e os renders do bot passam a usá-lo.

Como o editor não mostra o personagem montado (só a asa), **todo** o
julgamento visual acontece nos PNGs — o editor serve só pra aplicar e
conferir os números dos offsets.

## 5. Referências

- **Spec do formato ACT** (rdw-archive/RagnarokFileFormats —
  [ACT.MD](https://github.com/rdw-archive/RagnarokFileFormats/blob/master/ACT.MD)):
  layout campo a campo por versão (layers com X/Y i32, mirror no bit 0 de
  Flags, âncoras com X/Y/Attr), fórmula de costura e vídeo de visualização
  das âncoras do próprio Tokei. É a referência mais completa das três.
- **Formato ACT na wiki do Hercules**:
  https://docs.herc.ws/client/act/ (já linkado na seção 0).
- **Doc do ActEditor** (Tokeiburu):
  https://github.com/Tokeiburu/ActEditor/tree/main/doc — Methods.html e
  ScriptGuide.html, referência do Script Runner usado na seção 2.
- **RagnaToS — "Act Editor and Anchors"**:
  https://ragnatos.blogspot.com/2016/10/Act-Editor-and-Anchors.html — curto,
  mas deixa claro que a costura é em **cadeia**: o acessório encaixa na
  âncora da cabeça, e cabeça+acessório juntos encaixam na âncora do corpo.
  Por isso chapéu usa âncora de cabeça (o nosso renderer já faz assim).
- **RaGEZONE — "ACT Editor"** (2007):
  https://forum.ragezone.com/threads/act-editor.295295/ — tópico antigo sobre
  o ACTor, editor pré-ActEditor. Só valor histórico.

## 6. Depois de achar o valor

Me informe o **DX/DY final** (e se mexeu em direções separadas). Aí:

1. eu regenero o `.act` corrigido com `tools/corrige_act.py` (mesmo resultado,
   reproduzível) e commito como arquivo final;
2. aplico a mesma lógica nas outras capas (bloody, flower, ice), que têm
   offsets errados parecidos;
3. atualizo os renders do bot pra usar o act corrigido.
