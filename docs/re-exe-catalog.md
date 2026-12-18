# Catálogo RE do exe 2025-07-16 — índice das views

Client: `2025-07-16_Ragexe_175220998_clientinfo_patched.exe` (x86, sem símbolos,
image base 0x400000, .text 0x401000+0xBC0000). Gerado por
[`tools/exe_catalog.py`](../tools/exe_catalog.py) e
[`tools/exe_catalog_pass2.py`](../tools/exe_catalog_pass2.py) /
[`tools/exe_catalog_pass3.py`](../tools/exe_catalog_pass3.py).

## Índice estruturado

- **JSON completo**: `tools/data/exe_catalog_2025-07-16.json` (13,8 MB;
  gitignored — regenerar com `python tools/exe_catalog.py`, ~2min23s).
  Conteúdo: 37.706 funções (va, tamanho, instruções, callers, callees,
  packet ids usados, strings referenciadas), 40.731 strings (ascii/utf-16
  com xrefs), 1.431 vtables (≥3 ponteiros), 3.031 packet ids por push imm,
  âncoras das REs anteriores.

## Views (md versionados)

| View | Arquivo | Conteúdo |
|---|---|---|
| Catálogo geral | [`exe_catalog_2025-07-16.md`](../tools/data/exe_catalog_2025-07-16.md) | âncoras conhecidas, top funções por callers, packet ids candidatos |
| Pacotes | [`exe_packets_2025-07-16.md`](../tools/data/exe_packets_2025-07-16.md) | tabelas de registro do client (t1 `call 0xa9ff30` c/ tamanho; t2 `call 0xa9ed30`) casadas com os nomes do rAthena |
| Módulos | [`exe_modules_2025-07-16.md`](../tools/data/exe_modules_2025-07-16.md) | funções por chunk de 64KB do .text com labels heurísticos |
| Vtables | [`exe_vtables_2025-07-16.md`](../tools/data/exe_vtables_2025-07-16.md) | vtables com mais xrefs (nota: contador satura em 16) |
| Mensagens | [`exe_strings_2025-07-16.md`](../tools/data/exe_strings_2025-07-16.md) | msgstringtable do client × MSI_* do rAthena, com funções que usam cada id; top strings por xrefs |
| Borda Windows (IAT) | [`exe_api_2025-07-16.md`](../tools/data/exe_api_2025-07-16.md) | passada 4 (`tools/exe_catalog_pass4.py`): 858 imports de 44 DLLs com xrefs (829 APIs com chamadores), por categoria — arquivo/GRF, janela, input, DX/GDI, rede, memória, sync; 222 thunks `jmp [iat]` resolvidos por scan `E8 rel32` (.text inteiro); strings de GRF e zlib |
| Efeitos (quadro completo) | [`exe_effects_2025-07-16.md`](../tools/data/exe_effects_2025-07-16.md) | passada 5 (`tools/exe_catalog_pass5.py`): 616 funções que tocam o mundo externo — registro (chaves `Software\Gravity*`, valores `CHECKSAVE`/`BITWISE`/`BINKMODE`/…), arquivos (`data.grf`, `clientinfo.xml`, `DATA.INI`, `savedata\*`, ScreenShot), janelas, DLLs por nome (libcurl, dbghelp, t2embed, SCSKAppLink…), URLs, processo/mutex/shell, recursos do jogo por extensão |

## Mapa de módulos (heurístico)

| Região | Papel |
|---|---|
| 0x401000–0x640000 | inicialização/CRT + lógica geral |
| 0x640000–0x6A0000 | rede/pacotes + pontes Lua (enchant: 0x6517a0, 0x652a60–0x652f20) |
| 0x6A0000–0x770000 | despacho de pacotes (tabela t2) |
| 0x770000–0x990000 | núcleo do jogo |
| 0x990000–0xAA0000 | framework de UI nativo (janelas/botões/strip; janela enchant) |
| 0xAA0000+ | UI de enchant + tabelas de registro de pacotes |
| 0xC00000+ | Lua bridge/VM |

## Achados já integrados em REs anteriores

- UI de enchant: gate de input `+0x30` do objeto-sessão `[0x12550d4]`,
  send do `CZ_CLOSE_UI_ENCHANT` (0x0ba0) no destrutor 0x9b1cf0→0x9be400→
  0x6517a0. **Correção 2026-12-18:** a suposição de "unlock só no caminho do
  ZC_RESPONSE (0x653280)" estava errada — enviar `ZC_RESPONSE_ENCHANT` no
  close **causa** o freeze (teste A/B); o handler original upstream (sem
  response) funciona. Ver seção correspondente do `handoff.md`.
- **MSI_BUSY** ("Please finish your current action...") = msg **1923**;
  funções que a usam: `0xC86740`, `0xCFCE10` (pontos de checagem do estado
  ocupado — começar por aqui em futuras REs de destrave).

## Pendências conhecidas

- xrefs de vtables saturam em 16 no JSON (cap em `exe_catalog.py`); refinar
  se precisar de contagem exata.
- 2.129 ids de pacote do client sem nome no rAthena (PACKETVER 20211103 não
  cobre tudo) — nomear conforme necessário por uso.
- Labels de módulo são heurísticos; refinar com evidência quando uma RE
  tocar a região.
