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

### 7.2 Layout do page (objeto `[wnd+0xe0]`, 0x138 bytes)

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
0x9b51e0(page)                       ; (defensivo) destruir controles antigos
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

- `container+0/+4` = begin/end de um vetor; o Setup pega **só o elemento 0**
  (`push [ecx]`) e chama **0xd5a8a0(L=0x15fa3c0, &out, elem0, 1)** — é disso
  que sai a lista de exibição (`out` = vetor em `[ebp-0x130..0x12c]`).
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
(único caller: thunk de seleção de arma `0x9bd490`): para cada uma das 3
sub-páginas `[wnd+0xe8]`, `[wnd+0xec]`, `[wnd+0xf0]`, resolve o item
(`0x9a55d0([arg1+0xe8])`), valida (`0x9c1580`), copia luaIndex para
`sub+0xa8/+0xac` e container para `sub+0xa4`, e dispara o notify
`vtable+0xe4` (que reconstrói a lista com o filtro novo). O Setup sozinho
NÃO faz isso → 1ª troca funciona (estado inicial coerente), seguintes não.

### 10.4 v5 (notify incondicional) crashou — v6 usa a função nativa

Replicar o notify manualmente (sem os guards `0x9c1580`) crashou no driver
de GPU. Correto: chamar **`0x9bf510(this=wnd, arg1=wnd, arg2=null)`** após
o Setup (arg2 não é usado; arg1 só `[arg1+0xe8]`). É o caminho nativo, com
guards. Fluxo final do filtro nativo:

```
erase nós de arma de page+0xd4 (0x7936c0 + sentinela self-linked + size=0)
0x9c07e0(wnd, filtro*1000000+grupo, 0)   — Setup na janela viva
0x9bf510(wnd, wnd, 0)                    — sincroniza sub-páginas + notify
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
  `+0` próximo, `+4` anterior, `+8` `std::string`; último nó tem próximo nulo.
  Os links precisam ser confirmados em runtime.
- `std::string` MSVC x86: união de 0x10 bytes em `+0`, tamanho em `+0x10` e
  capacidade em `+0x14`; construtor de C-string = **0x4e5330**.
- alloc = **0xdbbc4f**; `BaseCtor` = **0xa1b190**; `SetPos` = **0xa245c0**;
  `SetSize` = **0xa1cb70**; `Attach` = **0xa1b780**.

### 13.3 Callbacks e seleção

- Callbacks `std::function`: combo `+0xa0/+0xc8`, lista `+0xe8/+0x110`;
  manager em `+0x24`.
- Functor **0x104657c** copia a string selecionada para o item via
  `0x9ed090` → `0x9ae0d0`; o capture pode ser nulo nesse caminho.
- Rebuild = **0x9e2510**; bind/scroll = **0x9e3c70(list,pos)**.
- A seleção foi implementada por polling de `list+0xdc` no hook
  `WH_GETMESSAGE`, sem callback customizado. É preciso confirmar que esse campo
  realmente muda na seleção.

### 13.4 Estado da implementação e pendências

- `EnsureNativeCombo` aloca/inicializa o combo, popula as 17 strings, anexa à
  janela e posiciona em tentativa em `(468,18)`.
- `PollNativeCombo` marca `g_pendingFilter` quando o índice muda.
- A DLL experimental foi compilada, mas ainda não foi deployed nem testada
  in-game.
- Validar em runtime: assinaturas/inicialização do combo, links da lista,
  functor `0x104657c`, posição `(468,18)` e mudança de `list+0xdc` na seleção.
- Conferir `enchant_proxy.log` (`combo nativo`, `selecao`) e ausência de
  crash/duplicação antes de considerar o caminho aprovado.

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
