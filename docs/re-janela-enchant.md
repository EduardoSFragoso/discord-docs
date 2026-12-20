# RE — Janela de enchant (kRO 2025-07-16, PE32, base 0x400000)

Relatório de engenharia reversa da UI de enchant, feito por análise estática
(capstone + varredura de bytes), sem executar o exe. Base da proxy DLL
`enchant-filter-dll/`.

## Seções PE

| seção | va | vsize | rptr |
|---|---|---|---|
| .text | 0x401000 | 0xbc0000 | 0x400 |
| .rdata | 0xfc1000 | 0x217000 | 0xbbf800 |
| .data | 0x11d8000 | 0x42f000 | 0xdd1000 |

DllCharacteristics 0x8100 — **sem ASLR** (endereços fixos).

## 1. Caminho client-side que abre a janela (ZC_UI_OPEN_V3, 0x0b9a, type=10)

Cadeia completa (todas as ligações verificadas por E8/byte-scan):

```
dispatcher RX (loop 0xc9e1dd) → case type=10 (~0xca9ef9) → 0xd0d2b0 → 0x652a00
→ 0xa39340 (cria janela 0x2716) → 0x9c07e0 (popula)
```

**a) Case do dispatcher.** O payload do 0x0b9a fica em globals: tipo em
`0x15e819a` (byte), 8 bytes de dados em `0x15e819b` (dword baixo) e
`0x15e819f` (dword alto):

```asm
0x00ca9ef9  push dword ptr [0x15e819f]      ; hi
0x00ca9f00  movzx eax, byte ptr [0x15e819a] ; type
0x00ca9f07  mov ecx, edi
0x00ca9f09  push dword ptr [0x15e819b]      ; lo
0x00ca9f0f  push eax                        ; type
0x00ca9f11  call 0xd0d2b0
0x00ca9f16  jmp 0xc9e1dd
```

**b) Handler 0xd0d2b0** `(type, lo, hi)` — ret 0xc:

```asm
0x00d0d2d2  cmp byte ptr [ebp+8], 0xa       ; só trata OUT_UI_ENCHANT (10)
0x00d0d2d8  mov eax, [0x12550d4]            ; singleton CEnchantMgr
0x00d0d2df  jne → cria (alloc 0x38, ctor 0x64eda0, vft 0x10a4bc0)
0x00d0d315  push [ebp+0x10]                 ; hi
0x00d0d31a  push [ebp+0xc]                  ; lo
0x00d0d31d  call 0x652a00                   ; (ecx = mgr)
```

**c) 0x652a00 = OpenEnchantUI(mgr, lo, hi)** — ret 8 (verificado instrução a
instrução):

```asm
0x00652a03  imul eax, [0x15fbaa0], 0x64 ; cdq; idiv [0x15fba9c]
0x00652a1e  cmp eax, 0x46               ; peso >= 70% ?
0x00652a21  jl  0x652a40
0x00652a23  call 0xa47b90               ; find(0x131f4e8, 0x2716)
0x00652a2c  ...  call 0xa2e770          ; se aberta: fecha e retorna
0x00652a40  call 0xa39340               ; create-by-id (0x131f4e8, 0x2716)
0x00652a49  push [ebp+0xc]              ; hi
0x00652a4e  push dword ptr [ebp + 8]    ; lo
0x00652a51  call 0x9c07e0               ; popula a janela
0x00652a56  mov byte ptr [esi + 0x30], 0
```

**Gate de peso:** `[0x15fbaa0]*100/[0x15fba9c] >= 70` bloqueia a abertura
silenciosamente (comportamento visto em teste: janela não muda, próximo
request cai no check de grupo divergente e a UI trava).

**d) 0x9c07e0 = CUIEnchantUI::Setup(wnd, lo, hi)** — o ponto onde o luaIndex
entra no objeto:

```asm
0x009c0860  call 0x6517e0               ; ecx=mgr: busca container por (lo,hi)
0x009c0865  mov [ebx+0x100], eax        ; wnd->container
0x009c086f  push 0x2716 ... call 0xa2e770  ; container nulo ⇒ fecha a janela
0x009c08a2  mov [ebx+0xf8], esi         ; wnd->luaIndex_lo = lo
0x009c08a8  mov [ebx+0xfc], edi         ; wnd->luaIndex_hi = hi
0x009c08ae  call 0x9a70a0               ; reset do renderer [wnd+0xf4]
0x009c08c3  call 0x9a6c70               ; config com container+0x48
; loop: 0xd5a8a0(0x15fa3c0, &out, [ecx]) = lua_getglobal por nome de script;
; monta nós em [wnd+0xe0]+0xd4; rebuild 0x9afd50/0x9b0060/0x9af710; [wnd+0xe1]=1
```

0x6517e0 é um `lower_bound` em `map<pair<dword,dword>>` do mgr+4 (chave em
node+0x10/+0x14, valor em node+0x18) — o par (lo,hi) do pacote é a chave de
8 bytes do grupo (luaIndex).

**OnCreate (0x9bc180) NÃO recebe o luaIndex** — seus 2 ints são repassados à
base (`call 0xa245c0`) e usados no rebuild da grade. O dado do pacote entra
exclusivamente por 0x9c07e0 → +0xf8/+0xfc.

### Reabrir com outro luaIndex (usado pela proxy DLL)

- `0x652a00(this=[0x12550d4], lo, hi)` — uma chamada faz gate + criar/reusar
  + popular (mas passa pelo gate de peso).
- **Sem o gate:** `0x9c07e0(wnd, lo, hi)` com
  `wnd = 0xa47b90(0x131f4e8, 0x2716)` (thiscall, push id); se nulo, criar
  antes com `0xa39340(0x131f4e8, 0x2716)`. É o que a proxy DLL usa.
- Fechar: `push 0x2716; mov ecx, 0x131f4e8; call 0xa2e770`.

## 2. Criação de controles filhos (builder 0x9bbb00)

- Builder da grade: 0x9bbb00 (chamado do OnCreate 0x9bc180 @0x9bc193).
  Campos do CUIEnchantUI: +0xb0 (renderer), +0xb4/+0xb8 (cols/rows),
  +0xc8/+0xcc (vector&lt;CUITargetItem*&gt;), +0xd8 (base da página),
  +0xdc (seleção = -1).
- Fábrica de item: **0x9b4ec0** (CUITargetItem, alloc 0xf8, vft 0x1042fe8;
  chamada no loop 0x9bbbd0). Dentro: `SetSize 0xa1cb70`, `SetPos 0x9ad560`,
  dois `std::function` no filho em **+0x98 e +0xc0**
  (`{vft 0x1044a10/0x1044a2c, capture=this}` via move-assign 0x986080) e
  registro no pai via **0xa1b780** (rb-tree do pai em this+0x50 → 0xa1a830).
- **Callbacks = std::function com capture do pai** (não member fn pointer).
  Thunks despachantes em 0x9bd150–0x9bd290: `[ecx+4]` = capture (pai),
  `[arg+0]` = filho; casos: 0x9bc200 (scroll), 0x9bc400 (seleção),
  0x9bd200 (`jmp 0x9bee20` = fechar).
- Botões de imagem: **0x9a6600 = SetButtonImages(this, normal*, over*,
  pressed*, disabled*)** (4× std::string*, ret 0x10; mapa em this+0x174;
  depois vft+0xd4 rebuild + vft+0x98 notify). Exemplo real: 0x9b7786 (botão
  confirm da CUIEnchantPage; bmps em `유저인터페이스\EnchantUI\*.bmp`,
  bloco 0x1044040–0x1044860).

## 3. CUIDropDownBox — API (e por que NÃO usar)

- Objeto 0x84 bytes. Ctor **0x9a1c10** (vft 0x1042198 @0x9a1c39; base vft
  0x103fb64 @0x9a1c6e; init base 0xa1b590; rb-tree +0x50/+0x54; "current" +0x80).
- Create = **0x9a1e10** `(this, arg1→[this+0x80], arg2)`: se ainda não anexado,
  chama vft[1]=SetSize(`[arg2+0x14]+2, [arg2+0x18]+2`), 0xa1b780(this, arg2) e
  notifica (vft+0x98).
- Outros: 0x9a1d40 (detach), 0x9a1d70 (FindNode), 0x9a1da0 (IsNodeSelected),
  0x9a1de0 = OnDraw (vft[20]): só fill retangular chapado
  `0xa1d330(this,0,0,[this+0x14],[this+0x18],0xc6c6c6)` — sem seta/borda/itens.
- **Não existe AddItem/SetSelection/callback de seleção na classe** — é um
  container "popup" dirigido por um desc; conteúdo em controles filhos. Único
  uso real do exe: janela 0x271e (não a enchant), em 0xa442f0.

**Veredito:** classe semi-morta/infraestrutura — não serve para o dropdown.

## 4. luaIndex e dados do pacote CZ

- **luaIndex (8 bytes):** `CUIEnchantUI +0xf8 (lo) / +0xfc (hi)`.
- Cópia para a sub-página: 0x9bf510 copia para o objeto em `[wnd+0xe8]`:
  **page+0xa8 = luaIndex_lo**, **page+0xac = luaIndex_hi** (@0x9bf571/0x9bf57a),
  além de page+0xa4 = container.
- Pacote CZ 0xb9c (confirm de enchant): builder/sender **0x652a60**
  `(ecx=mgr 0x12550d4, a1=page+0xa8, a2=page+0xac, a3=word[item+4],
  a4=word[page+0xb0], a5=node data)`, chamado por **0x9be910** (0x9be9db) —
  resolve item por `0x9a55d0(page+0x84)` e nó selecionado por
  `[renderer+0xdc]` dentro da lista `[renderer+0xd4]`→node+8. Layout (16 bytes):

| offset | tam | conteúdo |
|---|---|---|
| 0x00 | 2 | header **0xb9c** |
| 0x02 | 4 | a1 = luaIndex_lo (page+0xa8) |
| 0x06 | 4 | a2 = luaIndex_hi (page+0xac) |
| 0x0a | 2 | a3 = word[item+4] (id/índice do inventário via 0x9a55d0) |
| 0x0c | 4 | a5 = dado do nó selecionado ([renderer+0xd4] → node+8) |

Envio via pipeline `0xc14d60` (buffer) → `0xc14460(this, hdr)` →
`0xc14920(buf, &pkt, 16)`; cópia no mgr em `[ecx+0x18]` (xmm) e `[ecx+0x28]`
(movq), flag `[ecx+0x30]=1`.
- Família CZ do enchant (mesmo bloco, todos via 0xa4ad20): 0x652a60→**0xb9c**;
  0x652b50→**0xb9b** (chamada por 0x9bea00, mesmos campos); 0x652c40→**0xb9e**;
  0x652d30→**0xbf1**; 0x652e30→**0xb9d**; 0x652f20→**0xbf0**; 0x653010→0xb9e
  (variante). Peso ≥70% desvia para 0xefd (0x651740/0x651760).
- Ponte Lua: dados dos grupos vêm de `EnchantList.lub`/`EnchantList_f.lub`
  (strings 0x1006b60/0x1006b90, carregadas em 0x652886/0x6528f1). Registro dos
  bridges em 0x652400–0x652900 (map nome→fn em mgr+0xc). `C_SetEnchant` NÃO
  envia pacote — grava em mapa e notifica (0x653400/0x64e2c0). Globals Lua
  `OnStartEquip` (0x1006ce4, ref 0x65aabe) e `OnStartPrete` (0x1006cf4, refs
  0x65ae10/0x65af51/0x65b844) são chamados pelo C++ na abertura.

## 5. Classes RTTI (referência)

| classe | TD | COL | vftable |
|---|---|---|---|
| CUIEnchantUI | 0x1242b60 | 0x10c8ab8 | 0x1042ab4 |
| CUIDropDownBox | 0x12427b0 | 0x10c854c | 0x1042198 |
| CUIEditBox | 0x1247dfc | 0x10cc588 | 0x1047e94 |
| CUINormalPerfect | 0x1242d98 | 0x10c90c0 | 0x10438c8 |

Outras: CUIMainPage, CUINormal, CUINormalRandom, CUIUpgrade*, CUIReset,
CUIEnchantPage, CUISlot0..3, CUIIngredient, CUIEnchantItem, CUITargetItem,
CUIListBoxEx&lt;CUIEnchantItem,CEnchantItemData&gt;, CUIListBoxEx&lt;CUITargetItem,
ITEM_INFO&gt;. Exemplo de busca existente no client: UICashEmotionPack_Search.

Método RTTI x86: TD = string `.?AV...` − 8. COL: ref ao TD com
`[ref-12]==0` e `[ref-8]==0`, COL = ref−12; vftable = (ref ao COL)+4.
Refs ao TD também caem em BaseClassDescriptors — não confundir.

## 6. Decisão de implementação (proxy DLL)

- **Injeção:** proxy `binkw32.dll` (original renomeada `binkw32_real.dll`;
  73 exports stdcall encaminhados por `/export:`). O exe importa binkw32
  sem ASLR; proxy é carregada no start.
- **UI:** overlay GDI (janela WS_POPUP com ComboBox Win32 real) ancorada na
  área do cliente (~55% x, ~22% y), sem hooks D3D. Aparece quando
  `0xa47b90(0x131f4e8, 0x2716) != null` (janela de enchant aberta).
- **Ação do filtro:** selecionar no ComboBox marca um filtro pendente;
  hook `WH_GETMESSAGE` na thread do jogo executa
  `0x9c07e0(wnd, filtro*1000000 + (lo % 1000000), 0)` — sem round-trip no
  servidor e sem o gate de peso.
- **Riscos/pendências:** semântica exata de a3/a5 do CZ 0xb9c não é 100%
  dedutível estaticamente (validar em runtime antes de forjar pacotes);
  overlay assume jogo em modo janela.

## 7. Ciclo de vida do Setup ao vivo (RE da rodada 2025-12-14)

### 7.1 Por que o Setup ao vivo duplicava a arma — mecanismo encontrado

`0x9c07e0` (Setup) **é** re-executável na janela viva, mas tem DOIS alvos de
limpeza com sorteios diferentes:

**a) Renderer `[wnd+0xf4]` — limpo pelo próprio Setup.**
`0x9a70a0(this=[wnd+0xf4])` (chamada em 0x9c08ae, ecx vem de
`mov ecx, [ebx+0xf4]`):

```asm
0x009a70aa  lea eax, [ebx + 0xd0]      ; std::list de 0x1c bytes em this+0xd0
; itera: 0xa24560(this, [node+0x10], 1)  -> destroi o CUIControl de cada no
; depois libera os nos (0x1c) e reseta a lista (sentinela self-linked)
```

Ou seja: os **controles** antigos são destruídos e a lista do renderer
recomeça vazia a cada Setup.

**b) Lista de nós de display do page `[wnd+0xe0]+0xd4` — NÃO limpa.**
No loop de entrada (0x9c09da–0x9c0a61), para cada item do container:

```asm
0x009c09da  mov ebx, [ebx + 0xe0]      ; page = [wnd+0xe0]
0x009c09e0  add ebx, 0xd4              ; &std::list do page
0x009c09ed  mov eax, [ebx]             ; _Myhead (sentinela)
0x009c0a47  inc dword ptr [ebx + 4]    ; _Mysize++
0x009c0a0f  push 0x100 / call 0xdbbc4f ; aloca no de 0x100 bytes
0x009c0a38  call 0x5b72d0              ; copy-ctor do dado (0xf8) em no+8
0x009c0a54  ...                        ; encadeia: no+0=prev, no+4=next,
                                           insere entre sentinela e sentinela->next
```

O Setup só **insere**; nada no caminho dele remove os nós da rodada anterior.
Re-Setup ao vivo ⇒ mesmos itens inseridos 2× ⇒ arma duplicada na exibição.
(Close+recreate funcionava porque o dtor do page libera a lista inteira.)

### 7.2 Layout do listbox `[wnd+0xe0]` (0x138 bytes)

O objeto é `CUIListBoxEx<CUITargetItem,ITEM_INFO>` (vft `0x10445ac`), não um
`CUIEnchantPage`; o nome “page” abaixo refere-se a esse listbox.

- vtable: **0x10445ac** (setada no dtor base 0x9b2be0; dtor completo
  `vft[0] = 0x9b41f0`, que chama 0x9b2be0 e depois `free(this, 0x138)`).
- `+0xd4` = `std::list<no>` (MSVC): `[+0xd4] = _Myhead` (sentinela, nó de
  0x100 também), `[+0xd8] = _Mysize`. Nó: `+0 prev`, `+4 next`, `+8..0x100`
  dado de display (0xf8) copiado por **0x5b72d0** (contém 2+ `std::string`,
  dtors `0x4f08f0` em no+0x34 e no+0x4c).
- `+0xc8/+0xcc` = `vector<CUITargetItem*>` (controles), `+0xdc` = seleção (-1).
- `+0xb0` renderer da grade, `+0xb8/+0xc0/+0xd8` dims/índice usados no
  rebuild (`0x9afd50([page+0xd8]*[page+0xb8]+[page+0xc0], [page+0xb0])`),
  `+0xe1` flag redraw.

### 7.3 Funções de limpeza prontas no exe

| função | assinatura | efeito |
|---|---|---|
| `0x7936c0` | `(list*, sentinela)`cdecl-ish | percorre a cadeia `prev` a partir de `sentinela->prev`, dtor das strings (0x4f08f0 em no+0x34/no+0x4c) e `free(no, 0x100)`; **não toca na sentinela**; deixa `primeiro->prev = 0` |
| `0x793c80` | `thiscall(list*)` | 0x7936c0 + `free(sentinela, 0x100)` — dtor completo da lista (deixa `[list]` dangling; **não usar** antes de re-Setup) |
| `0x9b51e0` | `thiscall(page)` | ClearTargetItems: `0xa24560(page, ctrl, 1)` p/ cada ptr em `[page+0xc8..0xcc]`, reseta o vector e `[page+0xdc] = -1` |
| `0x9a70a0` | `thiscall([wnd+0xf4])` | já chamada pelo Setup (limpa controles do renderer) |

**Clear correto para re-Setup ao vivo:**

```
page     = [wnd+0xe0]
list     = page + 0xd4
sentinela = [list]
0x7936c0(list, sentinela)            ; libera nos de dados com dtors
sentinela->next = sentinela          ; [+4]
sentinela->prev = sentinela          ; [+0]
[list+4] = 0                         ; _Mysize = 0
; NÃO chamar 0x9b51e0(page): destrói controles que só o OnCreate recria
0x9c07e0(wnd, lo_novo, hi_novo)      ; re-Setup na janela VIVA
```

Janela nunca fecha ⇒ sem `[mgr+0x30]`, sem flag `+0x58`, sem janela zombie,
sem cursor/overlay. **Este é o mecanismo do "filtro nativo".**

### 7.4 Duplicação também confirmada no container Lua (contexto)

`GetEnchantInfo(in_EnchantNum)` (EnchantList_f.lub) registra TUDO via pontes
C_*; `C_AddTargetItem` (0x655d70) faz **append sem dedup** no vector do
container. `LoadAllData` pré-constrói no mgr, no load, o grupo base E as 16
variantes `filtro*1000000 + grupo` (só para grupos com ≥
`EnchantFilterMinOrbs` = 12 orbes perfeitos). Filtros 1–6 por palavra-chave
(`EnchantFilterWords`), 7–16 por classe (`EnchantOrbClasses`). Conclusão: o
container da variante já existe antes da janela abrir — o filtro nativo é
só trocar a chave do Setup, sem round-trip no servidor e sem tocar no Lua.

### 7.5 Tabs Common/Upgrade/Reset — como são criadas

- As strings das imagens (`tab_enc_common_out/select.bmp`,
  `tab_enc_grow_*`, `tab_enc_reset_*`; bloco .rdata 0x1044742–0x1044865)
  **não têm nenhuma referência imm32 no .text** — são constantes de um chunk
  Lua compilado **embutido no exe** (região ~0xc05100–0xc43xxx; também
  embutidos: os nomes das pontes C_*, `OnStartEquip`, `OnStartPrete`,
  caminhos `EnchantUI\*.bmp`).
- Logo, as 3 tabs nascem de código Lua embutido via pontes de UI — não há
  tabela C++ simples para estender.
- Botões de imagem C++ existentes na janela (Random/Perfect/Confirm), criados
  em **0x9bae00** (builder de controles; chamado com `this` = dono que guarda
  filhos em +0x80/+0x84/+0x88):
  - alloc **0x1c8** (0xdbbc4f) → ctor **0x9b2990** (vft base 0x1042e28; base
    0x9a6010) → cadeia de vfts intermediários inlined
    (`[edi] = 0x10439bc` → final `0x1043ab0` ou `0x1043ba4`);
  - `SetSize(0xa1cb70)` = **0x26 × 0x14** (38×20 — tamanho de tab);
  - **0x9a6600 = SetButtonImages(this, &disable, &out, &pressed, &sel)**
    (4× std::string*);
  - attach no pai: `0xa1b780(pai, btn)`;
  - handler de clique = **vtable+0x3c** (0x9bb780 na variante 0x1043ab0,
    0x9bb650 na 0x1043ba4): assinatura `(this, x, y)` ret 8; chama
    `0x9b5880(this, x, y)` (hit/anim) e depois som/textura via `[this+0x80]`
    + `0x9adbc0`.
- **Plano da aba de filtro:** DLL replica essa criação com uma **cópia da
  vtable 0x1043ba4 com +0x3c substituído** pelo handler que cicla o filtro
  (chama o clear+Setup da seção 7.3). Bmps próprios
  `tab_enc_filter_out/select.bmp` em `data\texture\유저인터페이스\EnchantUI\`.
  Pendências: replicar a init dos campos que os ctors intermediários inlined
  fazem (ou confirmar que alloc+0x9b2990+vft patch basta) e achar posição
  exata da linha de tabs.

## 8. Decisão de implementação v2 (nativo, substitui a seção 6)

- **Filtro nativo:** hook WH_GETMESSAGE executa o clear da seção 7.3 +
  `0x9c07e0` na janela viva. Sem fechar/recriar, sem overlay para a ação.
- **UI:** aba de filtro criada pela DLL com a classe de botão do jogo
  (seção 7.5). O overlay Win32/ComboBox da seção 6 fica **desativado**.
- O `dllmain.cpp` atual ainda contém o overlay; a v2 remove o caminho de
  close/recreate em 2 fases.

## 9. Diagnóstico do filtro nativo v2 (rodada 2025-12-14, pós-teste)

### 9.1 O que o teste in-game mostrou

Com o clear+Setup da seção 7.3, ao trocar de filtro: arma some, lista vazia,
janela continua interativa (não trava). Log da proxy:

```
filtro nativo ao vivo filtro=9 alvo=(9000047,0) pos: size=1 vec=0 container=12F140C8 n=28
```

- **Todos os 17 containers existem** (base `(47,0)` e variantes
  `filtro*1000000+47`), todos com **n=28 itens** no vetor `container+0..+4`.
- Mas o Setup só inseriu **1 nó** (`size=1`) e criou **0 controles** (`vec=0`).

### 9.2 Como o Setup realmente popula a lista (0x9c08c8–0x9c0a8e)

- `container+0/+4` = begin/end de um vetor; o Setup **itera todos os elementos**
  (`0x9c08c8` lê begin/end e o laço avança em `0x9c0a85`) e chama
  **0xd5a8a0(L=0x15fa3c0, &out, elem, 1)** para cada um — é disso que sai a
  lista de exibição (`out` = vetor em `[ebp-0x130..0x12c]`). A afirmação anterior
  de que só o elemento 0 era lido estava errada; o filtro do registry pode ainda
  reduzir `out` a menos elementos.
- Loop interno itera `out` (não o container!): para cada elemento `edi`:
  - **0xd9d320(L, edi)**: confere se `edi` é um dos **10 objetos C++
    registrados no estado Lua** (slots de 0xf8 bytes a partir de
    `L+0x6b4c-0x9b0`, 2 ponteiros por slot, passo 0xf8, 10 iterações).
    Se for → **pula o item** (`jne 0x9c0a85`).
  - Senão, **0xd5aa40(L, &data, edi)** preenche os dados de display (0xf8)
    em `[ebp-0x108]`, que passam por validações contra o container antes da
    inserção do nó:
    - `dword[data+0x60] >= container+0xc` senão descarta (cmp/jae — o fluxo
      de descarte chama os dtors 0x4f08f0 e vai pro próximo item);
    - `word[data+0x88] >= container+0x10` senão descarta;
    - `container+0x14 != 0` → insere; senão insere só se `dword[data+0x98] <= 0`.
  - Inserção do nó: igual à seção 7.1b (alloc 0x100, copy-ctor 0x5b72d0,
    encadeia na lista `page+0xd4`).
- **Headers logados**: base e variante têm `+0xc=0, +0x10=0, +0x14=1`
  idênticos — as validações não são o que diferencia a variante.

### 9.3 Hipótese corrente

O conteúdo de `out` (vindo da Lua via `0xd5a8a0` com o elemento 0 do
container) é que muda: para a variante, a Lua devolveu só 1 item (vs. lista
cheia na base). Elementos do container **não são ponteiros-para-string** —
dumpar como bytes causou `0xc0000005` no cliente (crash em binkw32.dll,
eax=0x1c); são inteiros/refs ou objetos registrados. Próximo diagnóstico:
dump cru (dword) dos elementos base vs. variante + Setup de 2 fases
(variante → base) para isolar se o clear+Setup funciona com o container base.

## 10. O mecanismo real do refresh (rodada 2025-12-14, v2→v6)

### 10.1 Correção da seção 7 (o clear NÃO era necessário — e era nocivo)

Bisseção com 4 modos de clear (Setup puro / só ClearTargetItems / só erase
da lista / completo), sempre com o par base:

- **Setup puro na janela viva NÃO duplica a grade de orbes**: ela vive no
  **renderer** (`renderer+0xc4`, entradas de 0x18 bytes, recarregada por
  `0x9a70a0` + `0x9a6c70` dentro do próprio Setup). A teoria da duplicação
  da seção 7.1 vale só para a **lista `page+0xd4`**, que tem 1 nó de ARMA
  (fresh open = size 1); cada Setup insere +1 nó de arma → uma caixa de arma
  a mais na coluna da esquerda (confirmado visualmente na v3: 5 seleções =
  5 caixas).
- **Os controles (`[page+0xc8..0xcc]`, vec=9) só nascem no OnCreate**
  (builder 0x9bbb00). `ClearTargetItems` (0x9b51e0) os destrói e NADA os
  recria → janela vazia. **Nunca usar no re-Setup.**
- A "lista" `page+0xd4` NÃO é a lista de orbes; é a coluna de caixas de arma.

### 10.2 De onde vem a lista de orbes (caminho do refresh)

`Setup` → `0x9a6c70(renderer, container+0x48)` → `0x7ff3e0` (monta a lista,
recebe container+0x48 e nome) → entradas em `renderer+0xc4`. O `0xd5a8a0`
não é lua_getglobal: é busca por NOME numa **lista circular de registry** em
`[0x15fa3c0]+0x16f0` (nós: string em +0x34/+0x4c, valor +0xc, flag +0x64;
flag=1 = ativo) — disso sai o nó de arma (`out` → 0xd5aa40 → dados 0xf8).
`0xd9d320` confere se o ponteiro é um dos 10 objetos registrados no estado
Lua (slots de 0xf8 em `L+0x6b4c`). Elementos do container (28 em todos,
base e variantes IDÊNTICOS) NÃO são strings — não desreferenciar (crash).

### 10.3 Por que só a 1ª troca de filtro atualizava

O refresh da lista de orbes com o luaIndex NOVO passa por **`0x9bf510`**
(único caller direto: thunk de seleção de arma `0x9bd490`): para cada uma das 3
sub-páginas `[wnd+0xe8]`, `[wnd+0xec]`, `[wnd+0xf0]`, obtém o endereço
embutido em `+0x90` (`0x9a55d0` é apenas `lea eax,[ecx+0x90]; ret`, não um
resolvedor de item), valida (`0x9c1580`), copia luaIndex para
`sub+0xa8/+0xac` e container para `sub+0xa4`, e dispara o notify
`vtable+0xe4` (que reconstrói a lista com o filtro novo). O Setup sozinho
NÃO faz isso → 1ª troca funciona (estado inicial coerente), seguintes não.

### 10.4 Tentativas v5/v6 de sync ao vivo — revertidas

Replicar o notify manualmente (sem os guards `0x9c1580`) crashou no driver
de GPU. A chamada direta **`0x9bf510(this=wnd, arg1=wnd, arg2=null)`** também
foi tentada após o Setup, mas o RE posterior mostrou que seu contrato de
`arg1` diverge do thunk nativo e que o epílogo altera `wnd+0x58`. Portanto o
fluxo abaixo é **histórico e não é uma baseline segura**:

```
erase nós de arma de page+0xd4 (0x7936c0 + sentinela self-linked + size=0)
0x9c07e0(wnd, filtro*1000000+grupo, 0)   — Setup na janela viva
0x9bf510(wnd, wnd, 0)                    — tentativa revertida de sync
```

## 11. Solução final: reabertura em 2 fases + fixes no servidor (rodada 2025-12-14, v7→v13)

### 11.1 Por que o caminho da seção 10.4 foi abandonado

`0x9bf510(wnd,wnd,0)` atualiza as sub-páginas só na 1ª troca; chamado com
arg1 diferente ou com notify manual (sem os guards `0x9c1580`) crasha
(EIP=0x927de — sub-página com estado inconsistente). v11 (reescrever
luaIndex real nas 3 sub-páginas) virou guerra de escrita (a sub Upgrade se
reescreve a cada mensagem); v12 (só sub0) deixou luaIndex real + container
variante → crash no refresh 0x9c03a0 ao selecionar arma. **Ambos
revertidos.** Conclusão: o índice sintético (`filtro*1000000 + grupo`) é
o estado da janela; quem normaliza é o SERVIDOR.

### 11.2 Fluxo final da proxy (v10/v13, testado in-game)

No hook WH_GETMESSAGE, em 2 fases adiadas (fechar e recriar no MESMO
callback trava a UI — a janela morre com mensagem em processamento):

```
fase 1: 0xa2e770(root, 0x2716)               — fecha (close nativo)
fase 2 (após ~5 callbacks com FindWindow nulo):
        0xa39340(root, 0x2716)               — recria
        0x9c07e0(nw, filtro*1000000+grupo, 0)— Setup com a variante
        byte[mgr+0x30] = 0                   — libera o gate de input
```

luaIndex real capturado quando `wnd+0xf8 < 1000000` (g_origLo/g_origHi);
"Sem filtro" reabre com o par original. Resultado: filtro troca quantas
vezes quiser, arma selecionável sempre, sem Unknown Items, reabertura
rápida, sem crash.

### 11.3 Causa do freeze no apply era no SERVIDOR (rAthena)

Sintoma: aplicar enchant após trocar o filtro travava a UI (sem
ZC_RESPONSE_ENCHANT, o gate `[mgr+0x30]` ficava eterno). Diagnóstico com
instrumentação temporária (`ENCH_DBG_FAIL`) nos 4 handlers do
`CZ_REQUEST_*_ENCHANT` em `clif.cpp` mostrou `state=0` no apply. Duas
causas, ambas corrigidas no servidor:

1. **Guards cru**: os 4 handlers comparavam
   `sd->state.item_enchant_index != p->enchant_group`; com o filtro, o
   client envia o índice sintético (`7000047`) e o servidor guardou `47`
   → mismatch → return silencioso. Correção: comparar os dois lados com
   `% 1000000`.
2. **CZ_CLOSE_UI_ENCHANT zerava o state**: a reabertura da proxy FECHA a
   janela; cada fechamento emite `CZ_CLOSE_UI_ENCHANT` e
   `clif_parse_enchantwindow_close` zerava `item_enchant_index` → no
   apply, `state=0` → guard falha mesmo normalizado. Correção: não zerar
   no close (o índice é sobrescrito em `clif_enchantwindow_open` quando a
   janela reabre; NPC de teste).

Fluxo validado in-game (igual ao client oficial): trocar filtro N vezes →
selecionar arma + orbe → aplicar → enchant aplica, janela fecha, reabre
pelo NPC.

### 11.4 Pegadinha de deploy (custou uma rodada de teste)

O `binkw32.dll` em `<pasta-do-client>` ficou no build v12 (revertido) por
4 minutos de diferença entre builds; o log `enchant_proxy.log` (no
diretório do exe do jogo) mostrou a linha `v12: sub0 luaIndex -> real`,
que não existe na v13. **Sempre conferir hash do DLL deployado vs build**
(`md5sum`) antes de testar.

## 12. Estado final do servidor — UI aberta separado do filtro

A correção final no rAthena remove a confusão entre o estado de bloqueio da UI
e o índice usado pelo filtro:

- `state.enchant_ui_open` controla `pc_cant_act2`; abrir, terminar e fechar a
  UI atualizam esse booleano, e `pc_setpos` também o limpa ao trocar de mapa.
- `state.item_enchant_index` preserva o luaIndex codificado quando
  `CZ_CLOSE_UI_ENCHANT` chega. A proxy reabre a UI ao trocar o filtro e a
  próxima abertura substitui o índice; não há envio de
  `ZC_RESPONSE_ENCHANT` no handler de close.

O teste in-game validou enchant na arma Glacier, reabrir a UI e fechar pelo X
sem travamento. A compilação Release x64 do fonte limpo foi verificada. Os
logs temporários de pacotes não são parte dessa correção.

Pendências da proxy: deixar o filtro com a aparência e a posição solicitadas
pelo usuário e permitir a troca sem fechar/recriar a UI.

## 13. Combo nativo experimental (tentativa anterior, não validada in-game)

Decisão do usuário: usar um `CUIComboBox<CUIComboItem, std::string>` nativo,
com os 17 filtros, mantendo aparência e cursor dos controles do jogo. O overlay
Win32 está desativado (`return;` no início de `UpdateOverlay`). O fluxo validado
da seção 11 (fechar/recriar em duas fases + normalização no servidor) permanece
no fonte como baseline; o caminho do combo é experimental.

### 13.1 Classe e criação

- Combo: `CUIComboBox<CUIComboItem, std::string>`, vft **0x1045bd4**, objeto de
  **0xf0** bytes.
- `Create(w,h,tipo)` = **0x9d4450**; chamada real `Create(0xa2,0x10,5)` em
  **0x9dd25c**.
- Layout do combo: `+0x80` CUIComboItem, `+0x84` botão, `+0x88` botão de imagem
  criado por `SetButton`, `+0x8c` lista.
- Lista: `CUIListBoxEx<CUIComboItem,std::string>`, vft **0x1046164**.
- `SetButton` = **0x9e4a10** (ret 0x18); ainda não é usado na implementação
  atual.

### 13.2 Lista, nós e strings

- Dados da lista em `list+0xd4`: sentinela self-linked; nós de **0x20 bytes**,
  `+0` próximo, `+4` anterior, `+8` `std::string`. Na insertion nativa o último
  nó aponta para a sentinela em `+0` (não para nulo); sentinela `+0` = primeiro
  e `+4` = último. A insertion do combo é **0x9ebf70(combo, const std::string*,
  update)**; a insertion da lista é **0x9ec3c0(list, const std::string*, update)**.
  As variantes de `0x2c`/`0x24` pertencem às listas `RenderResolutionInfo` e
  `RenderSystemInfo`, respectivamente; não devem ser usadas neste combo.
- `std::string` MSVC x86: união de 0x10 bytes em `+0`, tamanho em `+0x10` e
  capacidade em `+0x14`; construtor de C-string = **0x4e5330**, destrutor =
  **0x4f08f0**. O `AddItem` copia a string; o temporário pode ser destruído
  imediatamente depois da chamada.
- `0x9e2510` é o **Rebuild** do tipo atual: recria os controles visíveis de
  `CUIComboItem` conforme a altura da lista e o vetor `list+0xc8..0xcc`; não é
  a API de insertion de dados. O wrapper **0x9e3570(list,w,h)** faz `SetSize`
  + Rebuild + update do scroll. A altura inicial de 16 pixels produz apenas
  `vec=2`; a fonte passou a chamar `0x9e3570` com `17 * list+0xb8` para criar
  todas as linhas visíveis. Isso é uma correção estática ainda pendente de
  validação no dropdown.
- alloc = **0xdbbc4f**; `BaseCtor` = **0xa1b190**; `Attach` = **0xa1b780**.
- Geometria confirmada por desmontagem/vtable: `0xa245c0` e `0xa1cb70` gravam
  `+0x14/+0x18` (tamanho); `0xa23450` grava `+0x1c/+0x20` (posição). A
  implementação anterior usava o endereço de tamanho como se fosse posição.

### 13.3 Callbacks e seleção

- Callbacks `std::function`: combo `+0xa0/+0xc8`, lista `+0xe8/+0x110`;
  manager em `+0x24`.
- No `Create` nativo, `list+0xe8` recebe o functor **0x10469c0** com capture do
  combo. No `CUIGroupSkin::OnCreate`, `combo+0xa0` recebe o lambda **0x1046560**
  com capture do owner; `combo+0xc8` recebe o lambda **0x104657c** com capture do
  owner; `list+0x110` recebe uma cópia desse lambda2. O lambda1 lê a seleção via
  `owner+0x84 → combo+0x8c → list+0xdc`; o lambda2 repassa o texto via
  `0x9ed090` → `0x9ae0d0` e não usa o capture em seu corpo.
- A build deployada `89b1ff...` preservava os callbacks nativos, inclusive o
  lambda1 em `combo+0xa0`. A build `415cdd...` desativa esse lambda com
  `ClearStdFunction`; lambda2 e o callback da lista são preservados. O teste
  runtime da `415cdd...` funcionou para todos os filtros, sem crash (seção 13.5.2).
- Rebuild = **0x9e2510**; bind/scroll = **0x9e3c70(list,pos)**. O scroll só binds
  o texto das linhas visíveis quando `list+0x134` é não nulo.
- A seleção foi implementada por polling de `list+0xdc` no hook
  `WH_GETMESSAGE`, sem callback customizado. É preciso confirmar em runtime que
  esse campo muda na seleção e que o texto fecha/atualiza corretamente.

### 13.4 Estado da implementação e pendências

- `EnsureNativeCombo` agora aloca um `CUIGroupSkin` de **0x88 bytes**,
  executa o construtor **0x9ea0d0** e o `OnCreate` **0x9dcfd0(owner,0,0)**,
  extrai o combo de `owner+0x84` e o desanexa da lista de filhos `owner+0x50`
  antes de anexá-lo à janela de enchant. Assim o `OnCreate` nativo executa a
  inicialização posterior ao `Create` e instala os callbacks com capture do
  owner; o texto extra em `owner+0x80` não é anexado à janela.
- A população chama `0x9ebf70(combo, &str, 0)` para cada um dos 17
  `std::string` temporários; não há mais allocation/links manual dos nós. Depois
  da população, a lista é redimensionada com `0x9e3570` para `17 *
  list+0xb8` e o scroll é executado; o log agora percorre os ponteiros reais do
  vetor e lê o texto do controle filho em `item+0xe8+0x80`.
- Na build anterior `89b1ff...`, a ignorar inicial era aplicada a cada reabertura
  e podia descartar a primeira escolha do usuário. A build `415cdd...` limita isso
  a `sel==0` na primeira criação (`g_nativeComboSerial`) e foi validada runtime.
- `PollNativeCombo` marca `g_pendingFilter` quando o índice muda.
- A população nativa foi compilada e deployada nas builds `e3451c...`,
  `60ea33...`, `89b1ff...` e `415cdd...`; os testes runtime estão registrados nas
  seções 13.5 e 13.5.2. O fonte atual corresponde à build `415cdd...`.
- Validar em runtime: chamada de `AddItem`, links terminando na sentinela,
  callbacks remanescentes, posição `(468,18)` e mudança de `list+0xdc` na
  seleção.
- Conferir `enchant_proxy.log` (`combo nativo`, `selecao`) e ausência de
  crash/duplicação antes de considerar o caminho aprovado.

### 13.5 Diagnóstico do primeiro teste do combo

- O log da proxy mostra `proxy iniciada`, janela encontrada e três criações de
  combo, todas com `sel=-1`; não há linha de seleção.
- Portanto, a DLL experimental foi carregada e a criação foi chamada. A ausência
  visual não é um problema de deploy.
- Comparação com o caminho real em `0x9dd1af–0x9dd20e` mostra que o jogo faz
  `BaseCtor` → vft `0x103fb64` → `+0x7c=1` → vft `0x1045bd4`. A implementação
  experimental omitia o estado intermediário e o flag `+0x7c`.
- Hipótese a validar: essa inicialização incompleta impede a renderização. O
  log foi ampliado com os campos de retângulo do combo para o próximo teste.
- A build corrigida foi gerada com MD5 `9d4460234bbc9098c4bbeded0face689`;
  deployment e teste in-game ainda estão pendentes.
- O segundo teste manteve a UI padrão. O log mostrou `rect=468,18,0,0` e a
  análise das vtables corrigiu os offsets: o valor anterior era tamanho, não
  posição. O `SetPos` correto é `0xa23450`; a build corrigida tem MD5
  `cda0db68e39040a2219070b02e6d8e0a`, com deployment/teste pendentes.
- O combo passou a aparecer com ícone, mas a lista permaneceu vazia. O construtor
  real `0x9d0660` confirma `list+0xd4` = sentinela, `list+0xd8` = contador e
  `list+0xdc` = seleção. O preenchimento manual incrementava o contador, mas
  bypassava a insertion nativa e terminava a cadeia com próximo nulo. Build
  inicial com MD5 `1287df639100232bc3d558a01ef6d646`. Uma build de diagnóstico
  com MD5 `c2881036175945a1ae6fe628bba4c68e` também registra dimensões, vector e
  links dos nós. O teste mostrou `count=17`, `dims=162,16`, `vec=2`, mas só “Sem
  filtro”. A build MD5 `1e7adc860ebd833133802e23f38ece0c` percorre a cadeia
  dos nós para identificar o percurso; deployment/teste pendentes.
- RE estático posterior: os chamadores reais de `0x9ebf70` constroem um
  `std::string` e chamam `AddItem(combo, &str, 0)`. A população manual criava
  nós com links diferentes e não executava a insertion/scroll nativa; por isso
  `count=17` não garantía renderização dos 17 itens. A fonte foi alterada para
  usar essa API.
- O log da build com owner nativo também registra `list+0x134`, seleção/flags e
  o texto dos controles visíveis (`list+0xc8..0xcc`), para distinguir dados da
  lista de renderização. Esses campos ainda precisam de validação runtime.
- Build com a população nativa: MD5 `e3451c73c0f0f693b0ddb68945f06ac0`.
  Cliente confirmado fechado; DLL deployada em `<pasta-do-client>` com hash
  idêntico e backup `binkw32.dll.bak_pre_additem_20261218_235713`. Teste
  in-game do dropdown ainda pendente.
- Build com `CUIGroupSkin` nativo: MD5 `60ea33d62f09b57f2baf04c95d103dd1`.
  Cliente confirmado fechado; DLL deployada com hash idêntico e backup
  `binkw32.dll.bak_pre_groupowner_20261219_082345`. O teste da lista e da
  seleção inicial continua pendente.
- Build com lista expandida via `0x9e3570`: MD5 `89b1ff31889c6448b37775cfc8a99891`.
  Cliente confirmado fechado; DLL deployada com hash idêntico e backup
  `binkw32.dll.bak_pre_listsetsize_20261219_083450`. No teste runtime o log
  mostrou `count=17`, `vec=18` e os 17 textos, e os filtros apareceram; alguns
  filtros funcionaram, outros mantiveram o filtro anterior e uma seleção causou
  crash. Portanto a expansão da lista funcionou, mas o conjunto ainda não está
  validado.

### 13.5.1 Crash do teste com a build `89b1ff...`

- O cliente fechou com `0xc0000005`; EIP `0x004e5353`, `eax=edx=0xf5ffffff`.
  O frame `0x004e5353` executa `mov cl, byte ptr [eax]` no construtor de
  `std::string` (`0x4e5330`), ou seja, recebeu um ponteiro de string inválido.
- A cadeia estática do crash é `0x4e5353 <- 0xa9f1dd (0xa9f030) <- 0x7ea72a
  (função iniciada em 0x7ea710)`. Em `0xa9f1d1` é chamada `0x7a6e90`; essa
  função lê `[ecx+0x1c]` e, se diferente de `-1`, usa `[ecx+0x2c]` como base de
  um vetor de strings. O valor retornado chegou a `0x4e5353` como `0xf5ffffff`.
- A RTTI das vtables próximas identificou `CBmpObjWnd` (`0x1025408`) e
  `C3DCooRendering` (`0x10255b8`). O topo do crash pertence a esse caminho de
  renderização/estado de item, **não** a `CUIGroupSkin` (`0x1047104`). O report
  sozinho não prova qual filtro ou qual escrita anterior corrompeu o estado;
  não atribuir o crash ao lambda1 sem uma trilha de runtime.
- O log da build terminava em `selecao inicial ignorada=15`; a relação exata
  entre essa seleção, a recriação da UI e o crash ainda precisa ser confirmada
  com o log da próxima build.
- As mudanças `ClearStdFunction(combo+0xa0)` e `g_nativeComboSerial` foram
  compiladas na candidata `415cdd...` e deployadas; o resultado runtime está na
  seção 13.5.2.
- Validação estática nova: o cleanup nativo em `0x9d1fb0`/`0x9d2037` confirma
  o layout usado por `ClearStdFunction`: manager em `stdfunc+0x24`, destructor
  em `vft+0x10` e `freeIt = (functor != stdfunc)`. A implementação atual segue
  esse contrato; a chamada e a ausência de reentrância ainda precisam de teste.
- Validação estática nova do `DetachChild`: `BaseCtor` (`0xa1b190`) cria a
  sentinela em `parent+0x50` e o contador em `parent+0x54`; `Attach`
  (`0xa1b780` → `0xa1a830`) usa nós de `0xC` bytes, objeto do filho em `+8` e
  parent do filho em `+0x10`. A remoção atual de links, decremento do contador
  e free de `0xC` corresponde a esse layout. Não há evidência estática para
  mudar essa função.
- Candidata compilada para arquivo temporário: MD5
  `415cdd524ebcc3a05368ca1ed354c003`; PE x86 e as mesmas 73 exportações da DLL
  deployada. Foi feito backup `binkw32.dll.bak_pre_clearlambda_20261219_085209`
  (MD5 anterior `89b1ff31889c6448b37775cfc8a99891` verificado) e a candidata foi
  deployada com cliente confirmado fechado. O teste runtime está na seção 13.5.2.

### 13.5.2 Resultado runtime da build `415cdd...`

- Todos os filtros funcionaram e não ocorreu crash durante o teste. Isso valida
  a população da lista, a seleção e as mudanças de callback nessa build.
- A UI **reabriu** na troca. A reabertura é causada pelo caminho ainda presente
  em `GameMsgHook`: `g_pendingFilter` chama `Game_CloseWindow` e a fase 2 recria
  a janela com `Game_SetupEnchantUI`; não é um crash nem uma falha da lista.
- A funcionalidade de filtro está validada, mas a meta de trocar sem reabrir a UI
  ainda não foi alcançada. Não reintroduzir `Setup` ao vivo sem resolver primeiro
  as duplicações e os crashes já documentados nas seções 7 e 13.
- Próxima etapa: RE estático para mapear uma atualização ao vivo com ciclo de
  vida seguro. A baseline funcional está preservada para rollback no arquivo
  `binkw32.dll.bak_baseline_415cdd_20261219_085900` (MD5
  `415cdd524ebcc3a05368ca1ed354c003`); nenhuma build experimental deve
  sobrescrevê-la. Qualquer deploy exige cliente fechado e backup novo.

### 13.6 Limitação estrutural do combo

- A vtable `0x1047104` tem RTTI `CUIGroupSkin`; seu `OnCreate` (`0x9dcfd0`)
  cria o combo em `+0x84` e configura callbacks com capture do `CUIGroupSkin`.
- Portanto, o `CUIComboBox` não é um controle genérico da janela de enchant.
  Anexá-lo diretamente a `wnd` e replicar callbacks manualmente não reproduz o
  contexto nativo esperado.
- Decisão do usuário: continuar no combo. O próximo RE deve mapear o embedding
  em `CUIGroupSkin` antes de novas builds; o baseline v13 continua preservado.
- Fallback aprovado: se esse RE não permitir um embedding funcional, seguir a
  aba nativa da seção 14.

## 14. Plano da aba nativa — relatório do subagente `native_embed_plan`

> Análise estática somente leitura: o subagente não editou arquivos, não
> executou o jogo e não fez commits. Os endereços abaixo são do exe específico e
> ainda precisam de validação em runtime. A recomendação é priorizar uma aba
> nativa como primeiro incremento; a tentativa de combo da seção 13 não é uma
> baseline segura.

### 14.1 Recomendação

- Criar uma aba nativa de verdade na strip principal **`[wnd+0xe4]`**, usando o
  construtor, a vtable e o caminho de clique do próprio jogo.
- A ação do filtro deve continuar no mecanismo **v13 validado: fechar/recriar em
  duas fases adiadas**.
- Não recomendar: clone de `CUITabButton` com `memcpy`; cópia/patch de vtable;
  hook global de renderer ou input; reintroduzir `Setup` ao vivo ou chamadas a
  `0x9bf510`.
- `dllmain.cpp.wip.bak` é útil como referência de RE, mas **não é uma baseline
  segura**: as versões v14–v21 contêm detours, clones e probes que apresentam
  crashes e risco de double-free.

### 14.2 Achados estáticos relatados

- `CUIEnchantUI` tem vtable `0x1042ab4`; `OnCreate` está em **`vft+0x3c` =
  `0x9b0380`**.
- Esse builder cria um objeto de `0xd8` bytes com construtor `0x9b28f0`,
  armazena em **`[wnd+0xe4]`**, configura tamanho `0xe1 × 0x16` e anexa três
  `CUITabButton`.
- Os botões são alocados com `0x1c8` bytes, construtor `0x9b2990` e vtable real
  `0x1042e28`.
- O clique nativo segue aproximadamente:

  `CUITabButton::OnClick` (`vft+0x64` = `0x9ae860`)
  → `SelectButton` (`0x9ae190`, `this=strip`, argumento=botão).

- `SelectButton` consulta:
  - validador em `[strip+0xd4]`, via `vft+8`;
  - observer em `[strip+0xac]`, via `vft+8`;
  - a página associada ao botão em **`[btn+0x198]`**.
- Portanto, `[wnd+0xe4]` é evidência forte de ser a strip principal. O WIP foi
  para `[wnd+0xec]`/`[builder+0x88]`, relacionada ao subpage `CUIUpgrade`; não
  deve ser usado como strip principal.
- A nota antiga da seção 7.5 sobre clique em `vft+0x3c` não corresponde ao
  `CUITabButton` base dessas tabs.

### 14.3 Contrato de seleção a resolver antes de criar o botão

Mapear estaticamente:

1. quais objetos são instalados em `[strip+0xd4]` e `[strip+0xac]`;
2. se o validador aceita um botão novo;
3. se o observer exige `[btn+0x198]` válido;
4. se é possível manter a página atual ou se será necessário interceptar o
   observer.

Não deixar `[btn+0x198]` nulo por suposição: o observer pode dereferenciá-lo ou
trocar indevidamente de página.

### 14.4 Criação no builder principal

- O ponto candidato é o `CUIEnchantUI::OnCreate` (`0x9b0380`), **não** o builder
  `0x9bae00` usado pelo WIP para `CUIUpgrade`.
- A criação deve replicar o caminho nativo:
  - alloc nativo de `0x1c8`;
  - construtor `0x9b2990`;
  - vtable real `0x1042e28`;
  - inicialização de texto/imagens pelos mesmos helpers nativos, como `0x9a6600`;
  - anexar com `0xa1b780(strip, btn)`.
- Se for necessário interceptar a construção, usar um wrapper estreito com
  trampoline e preservar `thiscall`/`ret 8`. Se não for possível garantir o ciclo
  de vida, adiar a aba em vez de fazer polling e clones.

### 14.5 Uso do clique nativo e troca adiada do filtro

- O ideal é que o botão novo passe pelo validador e pelo observer nativos. Se
  interceptação for inevitável, preferir um hook estreito em `0x9ae190` ou no
  observer da strip, tratando somente o botão próprio e passando os demais
  intactos.
- Hooks globais em renderer/input (`0xa336d0`/`0xa46380`) só adicionam hit-test,
  foco, coordenadas, z-order e riscos de lifetime sem resolver a propriedade dos
  objetos nativos.
- Ao seleccionar a aba/filtro:
  - registrar o filtro pendente;
  - retornar do callback nativo;
  - executar a sequência v13 em duas fases via `WH_GETMESSAGE`;
  - recriar a UI e reanexar a aba na nova strip;
  - invalidar ponteiros da strip, botão e página antigos.
- Não destruir a janela dentro do observer/clique nativo; isso pode liberar
  objetos que ainda estão na pilha de chamada.

### 14.6 Lista nativa — segundo incremento

- A lista nativa deve ser um **segundo incremento**, não o primeiro.
- `CUIDropDownBox` está documentada como inadequada: não há `AddItem`,
  `SetSelection` ou callback de seleção pronto; é apenas infraestrutura de
  popup.
- `CUIListBoxEx` existe no RTTI para enchant, mas construtor, criação, popup,
  seleção e destruição ainda não foram mapeados.
- Se a lista for obrigatória, o RE adicional deve cobrir um exemplo funcional
  completo: `construtor → Create/attach → AddNewItem → callback de seleção →
  Show → Destroy`.
- Preferencialmente, reutilizar um exemplo nativo existente e embutir a lista na
  UI; não criar um HWND próprio. Se a UX aceitar, a primeira versão da aba pode
  apenas ciclar filtros.

### 14.7 Riscos principais

- validador rejeitando o botão novo;
- observer trocando de página ou dereferenciando `[btn+0x198]` inválido;
- ponteiros antigos após fechar/recriar a UI;
- double-free por clones ou campos compartilhados;
- convenção `thiscall`, `ret 4`/`ret 8` ou allocator incorretos;
- reentrância ao recriar a UI dentro do callback;
- índices sintéticos de `luaIndex` sem a normalização já feita no servidor;
- endereços válidos apenas para o build específico do exe e DLL deployada
  desatualizada.

### 14.8 Menor conjunto de RE necessário

Para a **aba nativa**, apenas:

1. contrato de validador/observer/`btn+0x198`;
2. ciclo de vida de `CUIEnchantUI`, `CUITab` e `CUITabButton`, incluindo
   ownership e recriação.

Para a **lista nativa**, acrescentar somente:

3. um exemplo funcional completo de lista/popup nativo.

Não é necessário RE de renderer/input nem do refresh ao vivo para esse plano.

## 15. RE estático para eliminar a reabertura (2026-12-19)

Escopo: duas revisões independentes somente leitura do exe
`2025-07-16_Ragexe_175220998_clientinfo_patched.exe` (MD5
`dbb122e53c81ac865fafd0fefafad5e8`, base `0x400000`). Nenhum runtime novo foieito; a build `415cdd...` permanece a baseline validada e o rollback.

### 15.1 O que o Setup faz e não faz

- `0x9c07e0` grava container em `wnd+0x100`, luaIndex em `wnd+0xf8/+0xfc`,
  reseta o renderer em `wnd+0xf4` e insere nós em `page+0xd4`. O laço percorre
  **todos** os elementos de `container+0/+4`; a antiga nota de “somente elemento
  0” foi corrigida acima.
- O Setup **não acessa** `wnd+0xe8/+0xec/+0xf0` (subpáginas) nem
  `page+0xc8/+0xcc` (vector de controles). Erase da lista + Setup remove a
  duplicação de armas, mas não propaga o novo grupo para as subpáginas.
- Container nulo faz `Setup` fechar a janela por `0xa2e770`; isso precisa ser
  tratado antes de qualquer chamada ao vivo.

### 15.2 Limpeza e controles

- `0x7936c0` usa o segundo argumento como sentinela; o primeiro é ignorado. Ele
  destrói os nós de `0x100` e as strings, mas não self-linka a sentinela nem zera
  `_Mysize`; o caller deve fazer ambos. Há um assert de checked iterator se o
  tamanho estiver em `-1`.
- `0x9b51e0` (`ClearTargetItems`) destrói os controles de `page+0xc8/+0xcc` e
  zera a seleção. Varredura de chamadas e referências no `.text` encontrou **zero
  chamadores/referências nativas** para essa função; o builder é chamado apenas
  na criação. Não usá-la no re-Setup ao vivo.

### 15.3 Sincronização de subpáginas

- `0x9bf510` é `thiscall` com `ret 8`; `arg2` não é lido. `arg1` é lido somente
  como `[arg1+0xe8]` nos três slots. `0x9a55d0` é apenas
  `lea eax,[ecx+0x90]; ret`, não um resolvedor de item.
- O callback nativo é instalado em `0x9b0d30–0x9b0d68` no listbox
  `[wnd+0xe0]+0xe8`, com capture `wnd` e functor vft `0x1044968`. A RTTI dá a
  assinatura `(CUITargetItem*, const ITEM_INFO&)`. No invoker `0x9bd490`, o
  `arg1` recebido é um ponteiro para `CUITargetItem*`; o sync recebe o filho,
  e a cadeia é `CUITargetItem+0xe8 → CUIGameItem* → +0x90` (objeto de dados
  validado pelo guard). Chamar `0x9bf510(wnd,wnd,0)` calcula
  `[[wnd+0xe8]]+0x90`, que não é esse objeto; isso é consistente com as falhas
  antigas, mas a causalidade runtime não foi provada.
- O epílogo de `0x9bf510` chama `CUIEnchantUI::vft+0x98` = `0xa23340`, que grava
  `wnd+0x58=1` e propaga notify; esse efeito colateral precisa ser considerado.
- `wnd+0xe0` é **`CUIListBoxEx<CUITargetItem,ITEM_INFO>`** (vft `0x10445ac`),
  não `CUIEnchantPage`. Os slots finais das abas, após os overrides do
  `OnCreate`, são:
  - `A0=[wnd+0xe8]`: `CUINormal` (vft `0x1043e68`); filhos
    `B=CUINormalRandom` (`0x10437d4`) e `C=CUINormalPerfect` (`0x10438c8`).
  - `A1=[wnd+0xec]`: `CUIUpgrade` (vft `0x1043f44`); filhos
    `B=CUIUpgradeRandom` (`0x1043ab0`) e `C=CUIUpgradePerfect` (`0x1043ba4`).
  - `A2=[wnd+0xf0]`: `CUIReset` (vft `0x1043c98`), operado diretamente.
- O construtor `0x9b2630` inicializa `+0x88` como estrutura de nós de `0x18`
  bytes (chave/valor) e `+0x90` como lista intrusiva de nós de `0xc` bytes.
  As routines de preenchimento foram mapeadas, mas repetir `0x9bf890` em uma
  janela viva não é provado seguro.
- Para `CUIReset`, existe uma cadeia nativa completa: `0x9bf510` grava
  `+0xa4/+0xa8/+0xac` → notify `0x9c00c0` → `0x9c0e80` lê `page+0xa4` e chama
  `0x9c1aa0(container+0x38)`, que atualiza ingredientes/texto. Para Normal e
  Upgrade não foi encontrada uma routine única dirigida pelo container; os
  handlers usam Lua/registry e rebuild específico.
- `0x9c03a0` e `0x9c1580` têm efeitos colaterais e desreferências de listas;
  copiar luaIndex/container não é suficiente para recompor todas as listas.
- Existem blocos `0x9c0240` e `0x9c0290` com assinatura `(this,lo,hi,container,item)`
  e `ret 0x10`, mas **nenhuma referência ou chamador direto foi encontrado**.
  Eles apenas duplicam partes do sync e não são uma solução aprovada.

### 15.4 Seleção e candidata de sync

- A factory `0x9b4ec0` cria `CUITargetItem` e seu `OnCreate` (`vft+0x3c` =
  `0x9baa80`) já aloca `CUIGameItem` em `item+0xe8`; não há um chamador externo
  obrigatório para esse campo.
- A seleção ativa é tratada pelo callback do filho em `child+0xc0` (invoker
  `0x9bd390`): ele percorre `page+0xc8/+0xcc`, marca o filho selecionado e grava
  `page+0xdc = child+0x94`. Não existe uma API pública simples de `SetSelection`.
- Erase puro + `Setup` **não toca** `page+0xc8/+0xcc` nem `page+0xdc`; se o vector
  estiver preenchido, os `CUITargetItem` e seu `+0xe8` continuam vivos. Já
  `ClearTargetItems` esvazia o vector e define seleção `-1`, eliminando o `arg1`
  nativo válido.
- Sequência mínima **candidata, ainda hipótese**:
  1. erase somente dos nós de `page+0xd4` (`0x7936c0`, sentinela self-linked,
     `_Mysize=0`), sem `ClearTargetItems`;
  2. `0x9c07e0(wnd,lo_novo,hi_novo)`;
  3. escolher o `CUITargetItem` do vector cujo `child+0x94 == page+0xdc`, com
     índice válido e `child+0xe8 != 0`;
  4. chamar `0x9bf510(this=wnd,arg1=child,arg2=0)`.
- A escolha do item selecionado tem pareamento nativo com a subpágina; escolher
  outro filho é risco maior porque o guard lê o conteúdo dele. A segurança de
  reentrância, os guards, os notifies e o efeito `wnd+0x58=1` ainda não foram
  validados em runtime.
- Implementação experimental no fonte com logs de início, filhos, Setup e sync.
  Build MD5 `6cc25a8ec637282838009886a825701d`, PE x86 e as mesmas 73
  exportações. Com autorização e cliente fechado, foi feito backup
  `binkw32.dll.bak_pre_live_candidate_20261219_095005` (MD5 da baseline
  `415cdd...` verificado) e a build experimental foi deployada.
- **Resultado runtime no caso de encantamento perfeito (grupo 47):** a UI não
  reabriu, o filtro mudou e não houve crash nem travamento de input. O log
  mostra `live candidate ... wnd58=1` nas trocas. O rollback
  `binkw32.dll.bak_baseline_415cdd_20261219_085900` permanece intacto.
- **Caso ainda sem filtro:** armadura Graywolf com opção aleatória (grupo 1).
  O dropdown muda, mas a lista aleatória continua igual; ver a seção 16.

### 15.5 Pendências restantes após o teste da candidata

1. O caso perfeito do grupo 47 passou no teste; faltam validar as abas
   Normal/Upgrade/Reset e outros grupos, incluindo os guards, notifies e
   `wnd+0x58=1` fora desse cenário.
2. Medir os efeitos de `0x9c03a0` e da interação com o gate de input; não
   presumir causalidade dos crashes antigos.
3. A invocação de `0x9c0240`/`0x9c0290` permanece sem xref, mas não é prioridade
   enquanto não houver uma routine que recomponha as listas.
4. Filtrar a lista aleatória do Graywolf (seção 16) sem regressar no caso
   perfeito.

### 15.6 Rollback

- Baseline funcional preservada: DLL MD5 `415cdd524ebcc3a05368ca1ed354c003`.
- DLL atualmente deployada: build com rótulos em inglês, MD5
  `e31849d76574d585dc6d41d3a90f8d00`. Backup da build anterior `6cc25a...`:
  `binkw32.dll.bak_pre_english_filter_20261219_174227`.
- Cópia de rollback: `binkw32.dll.bak_baseline_415cdd_20261219_085900`, com o
  mesmo hash da baseline verificado. Nenhuma build experimental deve
  sobrescrevê-la; deploy futuro exige cliente fechado, backup novo e autorização.

## 16. Lista aleatória do Graywolf — achado runtime e causa estrutural

- No teste com armadura Graywolf com opção aleatória, o filtro não produziu a
  mudança esperada na lista. O log captura `orig lo=1 hi=0` e registra as
  chamadas `lo=7000001`, `lo=1000001` e `lo=1`; não há crash nos trechos
  inspecionados do log.
- O grupo da Graywolf é `1` em `EnchantList.lub`. O `GetEnchantInfo` do
  `EnchantList_f.lub` decodifica `filtro*1000000 + grupo`, mas filtra somente
  `slotInfo.PerfectECTbl`; cada `slotInfo.EnchantRateTbl` é passado integralmente
  para `C_SetEnchant`.
- As variantes filtradas são pré-construídas somente quando há pelo menos
  `EnchantFilterMinOrbs` (12) orbes em `PerfectECTbl`. Isso pode atingir o grupo
  1, mas a ausência de filtro na lista aleatória já está confirmada pelo código;
  a causa exata da apresentação in-game ainda precisa ser validada com a nova
  build.
- A decisão anterior de deixar `EnchantRateTbl` sem filtrar está registrada no
  handoff. O pedido atual muda esse escopo: a lista aleatória também precisa
  respeitar o filtro. Não alterar o servidor nem o resultado aleatório sem uma
  validação específica.
- `CheckFile` é executado antes de `LoadAllData` e exige que a soma das taxas
  de cada grau seja exatamente `100000`. A filtragem, portanto, não pode remover
  entradas da tabela original nem ocorrer antes dessa validação. A candidata
  deve criar uma tabela local nova somente dentro de `GetEnchantInfo`, no
  `C_SetEnchant`, preservando `slotInfo.EnchantRateTbl` para as demais variantes.
- A bridge `C_SetEnchant` está em `0x6569f0` e chama a routine nativa
  `0x653400`; no corpo inspecionado desta não há comparação com `100000`.
  Isso é evidência estática, não validação runtime de tabela parcial ou vazia.
- O request aleatório `0x0B9B` tem 12 bytes e não transporta `EnchantRateTbl`
  nem o orbe selecionado. No rAthena local, o sorteio usa o banco do servidor.
  Logo, filtrar o Lua altera o modelo/lista local da UI, mas **não restringe
  quais resultados o servidor pode produzir**.
- Simulação offline Lua 5.1 com os lubs reais e mocks dos `C_*`: no grupo 1,
  antes da mudança as variantes enviavam 114 entradas aleatórias; com a
  filtragem não destrutiva proposta, Status=30, Ataque=0, Defesa=10,
  Cast/Delay=1, HP/SP=0 e Espadachim=6. Os casos perfeitos do grupo 47 não
  mudaram. Isso é teste de simulação, não teste in-game.
- **Decisão do usuário:** o filtro deve afetar somente a lista exibida na UI;
  o resultado aleatório do servidor não será restringido e nenhum servidor será
  alterado nesta etapa.
- **Alteração aplicada no client (fora do repo):** `EnchantList_f.lub` ganhou
  uma tabela local `filteredRateTbl` para `C_SetEnchant`; quando `filtro > 0`,
  somente entradas que passam em `EnchantFilterMatch` são copiadas. A tabela
  original não é mutada. Backup:
  `EnchantList_f.lub.bak_pre_random_filter_20261219_101618` (MD5
  `d45c0b3a9a498d218a6f2d8e36eda79b`); novo MD5
  `0416f26dd0f5c81749a2071e10279916`.
- Validação offline Lua 5.1 contra o backup: grupos base 1 e 47 idênticos;
  listas perfeitas das variantes testadas idênticas; contagens aleatórias do
  grupo 1 = Status 30, Ataque 0, Defesa 10, Cast/Delay 1, HP/SP 0 e
  Espadachim 6; tabelas originais preservadas (58/34/22). O `CheckFile` global
  retornou falso **igualmente no backup e na versão nova** no ambiente com
  mocks, portanto isso não valida o load real. Teste in-game pendente.
- **Resultado runtime após a alteração:** Status/atributo e Defesa
  funcionaram corretamente na lista aleatória da Graywolf; **Ataque esvaziou
  a lista**. A simulação offline já previra Ataque=0, então o próximo achado a
  investigar é o casamento dos orbes de ataque (`Wolf_Orb_Ran/War/Mag` etc.)
  com `EnchantFilterWords[2]`, sem regressar Status/Defesa.
- Instrumentação temporária aplicada para confirmar a resolução em runtime:
  log de `id`, `type(tbl)`, `type(ItemDB_To_ItemID)` e existência de `info`
  para `Wolf_Orb_Ran_1`, `War_1`, `Mag_1`, `Def_1` e `Str_1` no filtro Ataque.
  Backup da versão funcional anterior:
  `EnchantList_f.lub.bak_pre_item_debug_20261219_102507` (MD5
  `0416f26dd0f5c81749a2071e10279916`); build de diagnóstico MD5
  `603eab039dceb01ede26b79ba5486c04`. Nenhum comportamento de filtro foi
  alterado por essa instrumentação.
- **Causa confirmada no log runtime:** para os orbes testados, `id=nil`,
  `tbl_type=nil`, `map_type=nil` e `info=false` durante `LoadAllData`. Ou
  seja, `SystemEN/iteminfo.lua` e `ItemDBNameTbl.lub` ainda não estavam
  carregados quando as variantes foram pré-construídas; o fallback pelo
  AegisName explica Status/Defesa funcionarem e Ataque ficar vazio.
- Candidata de correção de carga: `EnsureFilterData` é chamado no início de
  `LoadAllData` somente quando `IS_CLIENT == true`. Se `tbl` ou
  `ItemDB_To_ItemID` não for tabela, tenta `dofile("SystemEN/iteminfo.lua")` e
  `dofile("LuaFiles514/Lua Files/ItemDBNameTbl.lub")` via `pcall`, registrando
  resultado e tipos no log. A instrumentação específica foi removida. Backup:
  `EnchantList_f.lub.bak_pre_loadfix_20261219_102719` (MD5
  `603eab039dceb01ede26b79ba5486c04`); nova MD5
  `7b27d02c141ad855a730867a33ca73b3`. Sintaxe e simulação com dados reais
  passaram (Ataque=92; grupo 47 perfeito=45), mas o carregamento por `dofile`
  ainda precisa ser validado no cliente.
- O log da candidata mostrou `iteminfo=true`, mas `itemdb=false`: o caminho
  `LuaFiles514/Lua Files/ItemDBNameTbl.lub` não existe para `dofile` no
  cliente. A candidata foi alterada para não depender desse `.lub`: se
  `ItemDBNameTbl` existir, é reutilizado; senão, `EnsureFilterData` reconstrói
  nome→ID a partir do `tbl` carregado, usando o menor ID em duplicidades.
  Backup: `EnchantList_f.lub.bak_pre_reverse_map_20261219_103200` (MD5
  `7b27d02c141ad855a730867a33ca73b3`); nova MD5
  `3a468058218b6bc17878cbc0e2233e2f`.
- Offline com o fallback e sem o mapa oficial: os IDs de `Ran_1`, `War_1` e
  `Mag_1` conferem com o GRF; Ataque=89 e grupo 47 perfeito=45. Os 3 itens
  a menos que o resultado oficial (92) são `Wolf_Orb_Skill_52/53/54`; os nomes
  de recurso no `itemInfo` solto são inconsistentes (`Skill_2`, `Skill_4`,
  `Skill_42`). Não há itens extras no fallback; o resultado ainda precisa ser
  validado no runtime.
- **Runtime intermediário:** Ataque populou, mas Status mostrava todas as
  orbes e Ataque também incluía orbes de Status. Duas causas foram confirmadas:
  `EnchantFilterHasWord` usava `"%%a"`, que nunca detecta letras e transformava
  a busca em substring; e o fallback reverso escolha IDs errados em nomes
  duplicados (ex.: `Wolf_Orb_Agi_1` apontava para Snapdragon's Illusion
  Crystal).
- Correção aplicada: fronteira de palavra usa `"%a"`; `EnchantFilterIdOverrides`
  agora contém 2.365 IDs oficiais de todos os itens usados nas tabelas de
  enchant, extraídos do `ItemDBNameTbl` do GRF; o fallback reverso usa somente
  nomes sem duplicidade. Backup anterior à tabela Graywolf:
  `EnchantList_f.lub.bak_pre_official_wolf_20261219_103756` (MD5
  `3a468058218b6bc17878cbc0e2233e2f`); backup antes da cobertura completa:
  `EnchantList_f.lub.bak_pre_all_enchant_ids_20261219_103846` (MD5
  `1906ca98b123153d01760bfcf8310d57`). MD5 antes da patch de Ataque/classe:
  `eec1eda29452990c4e09035f8585b782`.
- Validação offline com `itemInfo` real e referência pelo mapa oficial: todos
  os conjuntos testados são idênticos. Graywolf: Status=30, Ataque=87,
  Defesa=10, Cast/Delay=4, HP/SP=0, Tam/Raça/Elem=13 e Espadachim=6; grupo 47:
  perfeito base=318, Status=2 e Espadachim=45. A validação in-game parcial
  está registrada nas notas abaixo.
- **Runtime atual:** Status voltou correto; Ataque melhorou, mas mantém
  overlap com orbes de Status. A inspeção das descrições reais confirma que
  isso não é mais falso-positivo de substring: no +11, `Wolf_Orb_Str_2/3`
  dão dano físico corpo a corpo, `Dex_2/3` dano à distância, `Int_2/3` dano
  mágico, `Luk_2/3` dano crítico e `Agi_2/3` HIT. Com a regra atual de
  "qualquer palavra-chave", essas orbes pertencem a Ataque e Status
  simultaneamente. **Decisão do usuário: manter o overlap**; não aplicar
  prioridade de Status nem tornar as categorias exclusivas.
- Validação runtime adicional: **Defesa está correta**. Status, Ataque e
  Defesa foram validados in-game com o overlap mantido; Pistoleiro,
  Size/Race/Element e as demais abas/grupos foram validados depois, conforme a
  consolidação abaixo.
- **Cast/Delay:** no primeiro enchant testado, o slot mostrou somente uma
  pedra compatível; no enchant seguinte, com o mesmo filtro, já apareceram
  outras opções. Portanto o fato não foi confirmado como falha do filtro e
  pode depender do pool/inventário do item.
- **Mojibake do item 310510 — correção pontual aplicada e validada em runtime:**
  os dois campos `unidentifiedDisplayName` e `identifiedDisplayName` de
  `SystemEN/LuaFiles514/itemInfo.lua` tinham o nome coreano CP949 (`마도사`).
  Foram substituídos por `Wolf Orb(Mage) Lv 3`, em ASCII, consistente com os
  orbes 310504 e 310507. Não houve conversão do arquivo misto inteiro. Backup:
  `itemInfo.lua.bak_pre_mage_name_20261219_175913` (MD5
  `cbc2184b387f223367cafaea8aec350a`); MD5 atual
  `c0a5bb8ca8146634005716a8c601d47b`. A comparação byte a byte confirmou que
  somente os dois nomes mudaram. Validação in-game confirmada pelo usuário após restart.
- **Filtro de classe — Graywolf slot 2 perfeito:** o filtro 15 (Pistoleiro)
  incluía indevidamente `Wolf_Orb_Skill_24` (item 310539, Diamond Grave:
  `SO_DIAMONDDUST`/`SO_EARTHGRAVE`, Sorcerer → linha 11) e
  `Wolf_Orb_Skill_53` (item 314275, Gust Hail: skills `KR_*`, Karnos/
  `JT_KARNOS`, sem linha 7–16). `Wolf_Orb_Skill_43/44/45` são GS/RL → linha
  15 e devem permanecer. Correção aplicada no Lua: 24 → `{ 11 }`; 53 removido do mapa de classe,
  como 52/54, até existir um filtro Karnos. Backup:
  `EnchantList_f.lub.bak_pre_attack_class_fix_20261219_173928` (MD5
  `eec1eda29452990c4e09035f8585b782`); MD5 antes do filtro Size/Race/Element:
  `96bf844cd00e2469800301e84974ea5b`.
- **Filtro Ataque — falsos positivos (aplicado no Lua; validado em runtime):**
  `EnchantFilterMatch` agora exclui orbes de classe e nomes com
  `_Skill_` de Ataque, além de textos `damage taken` e `increases damage of`.
  Defesa ganhou `reflected` e `damage taken`, portanto Reflection Reject sai
  de Ataque e entra em Defesa. O overlap validado de STR/DEX/AGI/INT/LUK foi
  preservado. Offline, `CheckFile` e `LoadAllData` retornaram `true` no atual
  e no backup; Graywolf grupo 1: Ataque aleatório slot 2=19, slot 3=11 e
  slot 1=1 (`Wolf_Orb_Force`); Reflection Reject aparece em Defesa. Validação
  runtime confirmada pelo usuário: Ataque/Defesa corretos.
- **Rótulos do dropdown em inglês:** `g_nativeNames` e `g_filters` agora usam
  `No filter`, `Attack`, `Defense`, `Size/Race/Element`, `Swordsman`,
  `Merchant`, `Thief`, `Archer`, `Mage`, `Priest/Monk`,
  `Taekwon/Star Gladiator`, `Ninja/Kagerou`, `Gunslinger` e `Summoner`.
  Os códigos 0–16 não mudaram. Build MD5 `e31849d76574d585dc6d41d3a90f8d00`;
  comparação normalizada do `.text`: zero diferenças de instruções e 73
  exportações idênticas. Backup da DLL anterior:
  `binkw32.dll.bak_pre_english_filter_20261219_174227`. Validação runtime
  confirmada pelo usuário: rótulos em inglês.
- **Filtro Size/Race/Element (aplicado no Lua; validado em runtime):** skills
  com `_Skill_`, textos `increases damage of` e dano mágico genérico com
  `every element` foram excluídos. Orbes reais `Bless_*`, `Above`, `M_F` e
  `P_F` foram preservados. Backup:
  `EnchantList_f.lub.bak_pre_size_race_fix_20261219_174923` (MD5
  `96bf844cd00e2469800301e84974ea5b`); MD5 atual
  `57177bb2dbe8cdf852f280a1e8057617`. Offline: demais filtros sem diferenças,
  Graywolf grupo 1 sem orbes em filtro 6 e `CheckFile`/`LoadAllData` = true.
  Validação runtime confirmada pelo usuário.
- **Validação runtime consolidada (usuário):** Pistoleiro, demais abas/grupos,
  Cast/Delay, aparência/posição e troca sem reabrir a UI foram confirmados como
  funcionando. O item 310510 teve os dois nomes alterados para
  `Wolf Orb(Mage) Lv 3`; nome validado in-game pelo usuário após restart.
  Classes/Karnos ausentes no servidor
  permanecem fora dos filtros até estarem disponíveis para validação.

## RE de fontes do exe — referência (2026-12-20)

- `EnchantUI` = `0x9b0380`; janela de item com `itemwin_mid.bmp` = `0x9cb790`.
- Textos com `"Gulim"` (VA `0xfd5e0c`) passam por `0x546740`, que procura
  somente as entries 0–11 da tabela de fontes e retorna a entry 0 quando não
  encontra.
- Setters: `0x9ae060` grava o índice em `+0xd4`; `0x9a7b10` em `+0x88`;
  `0x9aa690` em `+0x120`. O downstream segue para `0xa25a70` → `0x546f60`.
- Textos específicos de status em `0x8b66a0` passam índice 1 (Arial/ANSI), não
  a entry 0.
- Para ajuste futuro isolado de enchant/item, atribuição direta de índice nos
  campos específicos é mais determinística que alterar a tabela global; validar
  glifos ANSI se o texto contiver coreano.
- O candidate de fonte anterior `d417ed...` também difere no byte de startup
  `0x9b9233`; não deve ser tratado como alteração exclusivamente de fonte.
- Análise estática somente leitura; nenhum patch baseado nela foi deployado.
