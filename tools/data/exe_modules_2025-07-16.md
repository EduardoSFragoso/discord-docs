# Modulos por regiao do .text (passada 2 RE)

Buckets de 64KB. Label = heuristica (MODULES em exe_catalog_pass2.py).

| chunk | n funcs | insns | module guess | anchors |
|---|---|---|---|---|
| `00401000` | 151 | 6649 | inicializacao/crt |  |
| `00411000` | 120 | 4346 | inicializacao/crt |  |
| `00421000` | 81 | 3039 | inicializacao/crt |  |
| `00431000` | 61 | 2555 | inicializacao/crt |  |
| `00441000` | 152 | 5648 | inicializacao/crt |  |
| `00451000` | 249 | 8222 | inicializacao/crt |  |
| `00461000` | 95 | 3250 | inicializacao/crt |  |
| `00471000` | 105 | 3645 | inicializacao/crt |  |
| `00481000` | 113 | 4319 | inicializacao/crt |  |
| `00491000` | 114 | 4100 | inicializacao/crt |  |
| `004A1000` | 89 | 3242 | inicializacao/crt |  |
| `004B1000` | 82 | 3006 | inicializacao/crt |  |
| `004C1000` | 102 | 10090 | inicializacao/crt |  |
| `004D1000` | 189 | 19872 | inicializacao/crt |  |
| `004E1000` | 351 | 21013 | inicializacao/crt |  |
| `004F1000` | 255 | 23488 | inicializacao/crt |  |
| `00501000` | 231 | 30087 | inicializacao/crt |  |
| `00511000` | 390 | 25137 | inicializacao/crt |  |
| `00521000` | 329 | 26444 | inicializacao/crt |  |
| `00531000` | 283 | 22265 | inicializacao/crt |  |
| `00541000` | 258 | 20519 | inicializacao/crt |  |
| `00551000` | 260 | 21916 | inicializacao/crt |  |
| `00561000` | 334 | 23424 | inicializacao/crt |  |
| `00571000` | 274 | 25550 | inicializacao/crt |  |
| `00581000` | 351 | 23742 | inicializacao/crt |  |
| `00591000` | 358 | 30230 | inicializacao/crt |  |
| `005A1000` | 233 | 29316 | inicializacao/crt |  |
| `005B1000` | 301 | 25405 | inicializacao/crt |  |
| `005C1000` | 211 | 28365 | inicializacao/crt |  |
| `005D1000` | 262 | 22379 | inicializacao/crt |  |
| `005E1000` | 291 | 25577 | inicializacao/crt |  |
| `005F1000` | 293 | 29340 | inicializacao/crt |  |
| `00601000` | 256 | 22867 | inicializacao/crt |  |
| `00611000` | 305 | 20283 | inicializacao/crt |  |
| `00621000` | 303 | 49095 | inicializacao/crt |  |
| `00631000` | 233 | 22484 | inicializacao/crt |  |
| `00641000` | 307 | 32960 | rede/pacotes + pontes lua (enchant aqui) | 0064EDA0=ctor do objeto-sessao enchant |
| `00651000` | 269 | 42126 | rede/pacotes + pontes lua (enchant aqui) | 006517A0=send CZ_CLOSE_UI_ENCHANT (0x0ba0) + lock gate; 00652A60=ponte lua ZC_RESPONSE enchant A; 00652B50=ponte lua ZC_RESPONSE enchant B |
| `00661000` | 451 | 31874 | rede/pacotes + pontes lua (enchant aqui) |  |
| `00671000` | 362 | 28293 | rede/pacotes + pontes lua (enchant aqui) |  |
| `00681000` | 230 | 36163 | rede/pacotes + pontes lua (enchant aqui) |  |
| `00691000` | 305 | 25647 | rede/pacotes + pontes lua (enchant aqui) |  |
| `006A1000` | 383 | 33261 | despacho de pacotes (tabela 2) |  |
| `006B1000` | 166 | 33201 | despacho de pacotes (tabela 2) |  |
| `006C1000` | 314 | 28936 | despacho de pacotes (tabela 2) |  |
| `006D1000` | 319 | 28003 | despacho de pacotes (tabela 2) |  |
| `006E1000` | 302 | 32296 | despacho de pacotes (tabela 2) |  |
| `006F1000` | 338 | 23814 | despacho de pacotes (tabela 2) |  |
| `00701000` | 199 | 19778 | despacho de pacotes (tabela 2) |  |
| `00711000` | 256 | 24594 | despacho de pacotes (tabela 2) |  |
| `00721000` | 271 | 31737 | despacho de pacotes (tabela 2) |  |
| `00731000` | 457 | 37519 | despacho de pacotes (tabela 2) |  |
| `00741000` | 640 | 54002 | despacho de pacotes (tabela 2) |  |
| `00751000` | 645 | 56993 | despacho de pacotes (tabela 2) |  |
| `00761000` | 650 | 49056 | despacho de pacotes (tabela 2) |  |
| `00771000` | 314 | 31420 | nucleo do jogo (mapa/entidades?) |  |
| `00781000` | 251 | 23495 | nucleo do jogo (mapa/entidades?) |  |
| `00791000` | 185 | 19836 | nucleo do jogo (mapa/entidades?) |  |
| `007A1000` | 241 | 25110 | nucleo do jogo (mapa/entidades?) |  |
| `007B1000` | 196 | 22124 | nucleo do jogo (mapa/entidades?) |  |
| `007C1000` | 188 | 31701 | nucleo do jogo (mapa/entidades?) |  |
| `007D1000` | 188 | 23286 | nucleo do jogo (mapa/entidades?) |  |
| `007E1000` | 227 | 27822 | nucleo do jogo (mapa/entidades?) |  |
| `007F1000` | 183 | 27347 | nucleo do jogo (mapa/entidades?) |  |
| `00801000` | 230 | 25860 | nucleo do jogo (mapa/entidades?) |  |
| `00811000` | 253 | 32780 | nucleo do jogo (mapa/entidades?) |  |
| `00821000` | 235 | 34773 | nucleo do jogo (mapa/entidades?) |  |
| `00831000` | 399 | 27426 | nucleo do jogo (mapa/entidades?) |  |
| `00841000` | 245 | 45078 | nucleo do jogo (mapa/entidades?) |  |
| `00851000` | 222 | 29843 | nucleo do jogo (mapa/entidades?) |  |
| `00861000` | 251 | 25018 | nucleo do jogo (mapa/entidades?) |  |
| `00871000` | 120 | 44315 | nucleo do jogo (mapa/entidades?) |  |
| `00881000` | 238 | 20416 | nucleo do jogo (mapa/entidades?) |  |
| `00891000` | 279 | 28974 | nucleo do jogo (mapa/entidades?) |  |
| `008A1000` | 135 | 65154 | nucleo do jogo (mapa/entidades?) |  |
| `008B1000` | 120 | 26015 | nucleo do jogo (mapa/entidades?) |  |
| `008C1000` | 92 | 27142 | nucleo do jogo (mapa/entidades?) |  |
| `008D1000` | 323 | 22357 | nucleo do jogo (mapa/entidades?) |  |
| `008E1000` | 136 | 44350 | nucleo do jogo (mapa/entidades?) |  |
| `008F1000` | 106 | 21782 | nucleo do jogo (mapa/entidades?) |  |
| `00901000` | 189 | 24166 | nucleo do jogo (mapa/entidades?) |  |
| `00911000` | 242 | 32051 | nucleo do jogo (mapa/entidades?) |  |
| `00921000` | 132 | 28195 | nucleo do jogo (mapa/entidades?) |  |
| `00931000` | 186 | 22891 | nucleo do jogo (mapa/entidades?) |  |
| `00941000` | 108 | 24913 | nucleo do jogo (mapa/entidades?) |  |
| `00951000` | 125 | 28236 | nucleo do jogo (mapa/entidades?) |  |
| `00961000` | 240 | 20771 | nucleo do jogo (mapa/entidades?) |  |
| `00971000` | 209 | 29546 | nucleo do jogo (mapa/entidades?) |  |
| `00981000` | 380 | 107904 | nucleo do jogo (mapa/entidades?) |  |
| `00991000` | 394 | 30477 | framework UI nativo (janelas/botoes/strip) |  |
| `009A1000` | 379 | 39435 | framework UI nativo (janelas/botoes/strip) | 009A55D0=helper item/acao (usado nos handlers ZC); 009AE190=SelectButton nativo |
| `009B1000` | 427 | 52631 | framework UI nativo (janelas/botoes/strip) | 009B1CF0=deleting destructor controller janela enchant; 009B28F0=strip ctor; 009B2990=btn ctor |
| `009C1000` | 344 | 66280 | framework UI nativo (janelas/botoes/strip) |  |
| `009D1000` | 333 | 124682 | framework UI nativo (janelas/botoes/strip) |  |
| `009E1000` | 537 | 25723 | framework UI nativo (janelas/botoes/strip) |  |
| `009F1000` | 404 | 92201 | framework UI nativo (janelas/botoes/strip) |  |
| `00A01000` | 377 | 95677 | framework UI nativo (janelas/botoes/strip) |  |
| `00A11000` | 375 | 57454 | framework UI nativo (janelas/botoes/strip) |  |
| `00A21000` | 292 | 29332 | framework UI nativo (janelas/botoes/strip) | 00A23220=hit-test walker; 00A2E770=Close (framework UI) |
| `00A31000` | 98 | 15711 | framework UI nativo (janelas/botoes/strip) | 00A336D0=dispatch hover/click (UIROOT); 00A39340=CreateWindow framework UI |
| `00A41000` | 133 | 35748 | framework UI nativo (janelas/botoes/strip) | 00A47B90=FindWindow (framework UI) |
| `00A51000` | 264 | 26080 | framework UI nativo (janelas/botoes/strip) |  |
| `00A61000` | 271 | 23249 | framework UI nativo (janelas/botoes/strip) |  |
| `00A71000` | 299 | 22689 | framework UI nativo (janelas/botoes/strip) |  |
| `00A81000` | 329 | 27523 | framework UI nativo (janelas/botoes/strip) |  |
| `00A91000` | 312 | 35748 | framework UI nativo (janelas/botoes/strip) |  |
| `00AA1000` | 69 | 14041 | UI de enchant + tabelas de registro |  |
| `00AB1000` | 476 | 20535 | UI de enchant + tabelas de registro |  |
| `00AC1000` | 20 | 10685 | UI de enchant + tabelas de registro |  |
| `00AD1000` | 175 | 19386 | UI de enchant + tabelas de registro |  |
| `00AE1000` | 175 | 22007 | UI de enchant + tabelas de registro |  |
| `00AF1000` | 46 | 14497 | UI de enchant + tabelas de registro |  |
| `00B01000` | 214 | 16764 | UI de enchant + tabelas de registro |  |
| `00B11000` | 251 | 18895 | UI de enchant + tabelas de registro |  |
| `00B21000` | 365 | 31441 | UI de enchant + tabelas de registro |  |
| `00B31000` | 197 | 27159 | UI de enchant + tabelas de registro |  |
| `00B41000` | 121 | 27051 | UI de enchant + tabelas de registro |  |
| `00B51000` | 72 | 13494 | UI de enchant + tabelas de registro |  |
| `00B61000` | 53 | 20671 | UI de enchant + tabelas de registro |  |
| `00B71000` | 75 | 17923 | UI de enchant + tabelas de registro |  |
| `00B81000` | 94 | 22122 | UI de enchant + tabelas de registro |  |
| `00B91000` | 3 | 6628 | UI de enchant + tabelas de registro |  |
| `00BA1000` | 72 | 14466 | UI de enchant + tabelas de registro |  |
| `00BB1000` | 50 | 47350 | UI de enchant + tabelas de registro |  |
| `00BC1000` | 29 | 21351 | UI de enchant + tabelas de registro |  |
| `00BD1000` | 108 | 19727 | UI de enchant + tabelas de registro |  |
| `00BE1000` | 73 | 17896 | UI de enchant + tabelas de registro |  |
| `00BF1000` | 129 | 21749 | UI de enchant + tabelas de registro |  |
| `00C01000` | 109 | 18666 | lua bridge / vm |  |
| `00C11000` | 282 | 19507 | lua bridge / vm |  |
| `00C21000` | 245 | 23208 | lua bridge / vm |  |
| `00C31000` | 320 | 20998 | lua bridge / vm |  |
| `00C41000` | 115 | 20634 | lua bridge / vm |  |
| `00C51000` | 87 | 18416 | lua bridge / vm |  |
| `00C61000` | 187 | 30666 | lua bridge / vm |  |
| `00C71000` | 92 | 31604 | lua bridge / vm |  |
| `00C81000` | 115 | 14817 | lua bridge / vm |  |
| `00C91000` | 188 | 20742 | lua bridge / vm |  |
| `00CA1000` | 37 | 13444 | lua bridge / vm |  |
| `00CB1000` | 168 | 23813 | lua bridge / vm |  |
| `00CC1000` | 149 | 26662 | lua bridge / vm |  |
| `00CD1000` | 154 | 21549 | lua bridge / vm |  |
| `00CE1000` | 147 | 23369 | lua bridge / vm |  |
| `00CF1000` | 179 | 23829 | lua bridge / vm |  |
| `00D01000` | 118 | 24074 | util/runtime C++ (aloc, exceptions) |  |
| `00D11000` | 97 | 23557 | util/runtime C++ (aloc, exceptions) |  |
| `00D21000` | 171 | 28148 | util/runtime C++ (aloc, exceptions) |  |
| `00D31000` | 163 | 19739 | util/runtime C++ (aloc, exceptions) |  |
| `00D41000` | 144 | 23911 | util/runtime C++ (aloc, exceptions) |  |
| `00D51000` | 329 | 25320 | util/runtime C++ (aloc, exceptions) |  |
| `00D61000` | 95 | 25575 | util/runtime C++ (aloc, exceptions) |  |
| `00D71000` | 327 | 24495 | util/runtime C++ (aloc, exceptions) |  |
| `00D81000` | 127 | 21440 | util/runtime C++ (aloc, exceptions) |  |
| `00D91000` | 174 | 37749 | util/runtime C++ (aloc, exceptions) |  |
| `00DA1000` | 132 | 31162 | util/runtime C++ (aloc, exceptions) |  |
| `00DB1000` | 298 | 29258 | runtime/emergencia (alloc/mem) |  |
| `00DC1000` | 236 | 27331 | runtime/emergencia (alloc/mem) |  |
| `00DD1000` | 341 | 22436 | runtime/emergencia (alloc/mem) |  |
| `00DE1000` | 225 | 19547 | runtime/emergencia (alloc/mem) |  |
| `00DF1000` | 93 | 14838 | runtime/emergencia (alloc/mem) |  |
| `00E01000` | 179 | 29827 | runtime/emergencia (alloc/mem) |  |
| `00E11000` | 2 | 14 | runtime/emergencia (alloc/mem) |  |
| `00E21000` | 4 | 48 | runtime/emergencia (alloc/mem) |  |
| `00E31000` | 3 | 6 | runtime/emergencia (alloc/mem) |  |
| `00E41000` | 7 | 220 | runtime/emergencia (alloc/mem) |  |
| `00E51000` | 6 | 31 | runtime/emergencia (alloc/mem) |  |
| `00E61000` | 1 | 6 | runtime/emergencia (alloc/mem) |  |
| `00E71000` | 59 | 329 | runtime/emergencia (alloc/mem) |  |
| `00E81000` | 44 | 435 | runtime/emergencia (alloc/mem) |  |
| `00E91000` | 2 | 15 | runtime/emergencia (alloc/mem) |  |
| `00EA1000` | 1 | 29 | runtime/emergencia (alloc/mem) |  |
| `00EB1000` | 5 | 22 | runtime/emergencia (alloc/mem) |  |
| `00EC1000` | 7 | 41 | runtime/emergencia (alloc/mem) |  |
| `00ED1000` | 4 | 9 | runtime/emergencia (alloc/mem) |  |
| `00EE1000` | 4 | 1281 | runtime/emergencia (alloc/mem) |  |
| `00EF1000` | 4 | 22 | runtime/emergencia (alloc/mem) |  |
| `00F01000` | 2 | 6495 | runtime/emergencia (alloc/mem) |  |
| `00F11000` | 1 | 37 | runtime/emergencia (alloc/mem) |  |
| `00F21000` | 4 | 14 | runtime/emergencia (alloc/mem) |  |
| `00F31000` | 43 | 2729 | runtime/emergencia (alloc/mem) |  |
| `00F41000` | 151 | 8867 | runtime/emergencia (alloc/mem) |  |
| `00F51000` | 137 | 7908 | runtime/emergencia (alloc/mem) |  |
| `00F61000` | 139 | 7769 | runtime/emergencia (alloc/mem) |  |
| `00F71000` | 126 | 7127 | runtime/emergencia (alloc/mem) |  |
| `00F81000` | 160 | 7474 | runtime/emergencia (alloc/mem) |  |
| `00F91000` | 153 | 7633 | runtime/emergencia (alloc/mem) |  |
| `00FA1000` | 135 | 7423 | runtime/emergencia (alloc/mem) |  |
| `00FB1000` | 147 | 7124 | runtime/emergencia (alloc/mem) |  |
