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
