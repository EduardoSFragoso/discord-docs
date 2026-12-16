# -*- coding: utf-8 -*-
"""Passada 4 do catalogo RE: borda do exe — imports do Windows (IAT) com xrefs,
agrupados por categoria, e funcoes internas de acesso a GRF/arquivo.

- Import table via pefile; cada entrada IAT -> funcoes do .text que o chamam
  (call/jmp [iat] e mov reg,[iat]).
- Categorias por nome de API (arquivo, janela, input, gdi/dx, memoria, sync...).
- GRF: strings "*.grf"/"data\\" e funcoes que as referenciam; zlib (inflate)
  se estatico.

Saida: tools/data/exe_api_2025-07-16.md + .json
"""
import bisect
import json
import re
import struct
import time
from collections import defaultdict

import capstone
import pefile

EXE = "<pasta-do-client>/2025-07-16_Ragexe_175220998_clientinfo_patched.exe"
CATALOG = "tools/data/exe_catalog_2025-07-16.json"
OUT_MD = "tools/data/exe_api_2025-07-16.md"
OUT_JSON = "tools/data/exe_api_2025-07-16.json"

t0 = time.time()
pe = pefile.PE(EXE)
base = pe.OPTIONAL_HEADER.ImageBase
data = pe.__data__
secs = [(base + s.VirtualAddress, s.Misc_VirtualSize, s.PointerToRawData, s.SizeOfRawData,
         s.Name.rstrip(b"\x00").decode(errors="replace")) for s in pe.sections]


def sec_of(va):
    for sva, vsz, praw, rsz, name in secs:
        if sva <= va < sva + vsz:
            return name
    return "?"


text = next(s for s in secs if s[4] == ".text")
TEXT_VA, TEXT_VSZ, TEXT_PRaw, TEXT_RSZ, _ = text
tb = data[TEXT_PRaw:TEXT_PRaw + TEXT_RSZ]

cat = json.load(open(CATALOG, encoding="utf-8"))
fvas = sorted(f["va"] for f in cat["functions"])


def func_of(va):
    i = bisect.bisect_right(fvas, va) - 1
    return fvas[i] if i >= 0 else None


# ---------------------------------------------------------------- imports ---
imports = {}  # iat_va -> "dll!func"
for entry in pe.DIRECTORY_ENTRY_IMPORT:
    dll = entry.dll.decode(errors="replace")
    for imp in entry.imports:
        if imp.name:
            imports[imp.address] = "%s!%s" % (dll, imp.name.decode(errors="replace"))
        else:
            imports[imp.address] = "%s!#%d" % (dll, imp.ordinal)
print("imports: %d entradas IAT de %d DLLs"
      % (len(imports), len(pe.DIRECTORY_ENTRY_IMPORT)))

# ------------------------------------------- xrefs: call/jmp/mov [iat_va] ---
iat_vals = set(imports)
iat_xrefs = defaultdict(set)  # iat_va -> {funcao real (nao-thunk)}
thunk_to = {}                 # func_va -> iat_va (thunk 'jmp [iat]' no 1o insn)
md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
size_of = {f["va"]: f["size"] for f in cat["functions"]}
for fva in fvas:
    off = TEXT_PRaw + (fva - TEXT_VA)
    # janela limitada ao corpo real da funcao (evita atribuir calls de vizinhas)
    code = data[off:off + min(0x3000, max(size_of.get(fva, 0x1000), 16))]
    for ins in md.disasm(code, fva):
        # op_str NAO inclui o mnemonic; monta a linha completa pro regex
        line = "%s %s" % (ins.mnemonic, ins.op_str or "")
        m = re.match(r"(?:call|jmp)\s+(?:dword ptr )?\[(0x[0-9a-f]+)\]", line)
        if not m:
            m = re.match(r"mov\s+\w+, (?:dword ptr )?\[(0x[0-9a-f]+)\]", line)
        if m:
            v = int(m.group(1), 16)
            if v in iat_vals and ins.mnemonic == "jmp" and ins.bytes[:2] == b"\xff\x25":
                # slot de thunk: 'jmp dword ptr [iat]' (FF 25). Pode ser o
                # inicio da funcao (thunk proprio) ou um slot dentro de um
                # bloco de thunks que a passada 1 gravou como funcao unica.
                thunk_to[ins.address] = v
                if ins.address != fva:
                    break  # resto do bloco sao mais thunks; nada a atribuir
            elif v in iat_vals:
                iat_xrefs[v].add(fva)
        if ins.mnemonic == "int3" or ins.address + ins.size >= fva + size_of.get(fva, 0):
            break
print("[%0.0fs] IAT xrefs: %d apis com refs (%d thunks identificados)"
      % (time.time() - t0, len(iat_xrefs), len(thunk_to)))

# ------------------------------------------------------------- categorias ---
# regex ancorados no nome da funcao (evita substring solta: SendMessage caindo
# em 'rede' por 'send', SelectObject por 'select')
CATS = [
    ("arquivo/grf", r"(?i)^(CreateFile|ReadFile|WriteFile|SetFilePointer|CloseHandle|fopen|fread|fwrite|_read|_write|_open|FindFirstFile|FindNextFile|GetFileAttributes|MapViewOfFile|CreateFileMapping|GetFileSize|UnmapViewOfFile|DeleteFile|MoveFile|GetFileTime|_wfopen|RemoveDirectory|CreateDirectory)"),
    ("janela/tela", r"(?i)^(CreateWindowEx|RegisterClass|ShowWindow|DestroyWindow|SetWindowPos|MoveWindow|GetClientRect|AdjustWindowRect|DefWindowProc|MessageBox|DialogBox|CreateDialog|SetWindowText|GetWindowRect|ClientToScreen|UpdateWindow|InvalidateRect|BeginPaint|EndPaint|GetDC|ReleaseDC|SendMessage|PostMessage|GetMessage|EnumWindows|GetForegroundWindow|GetDesktopWindow|ScreenToClient|LoadCursor|LoadIcon|SetCursor|GetWindowLong|SetWindowLong|WinHelp)"),
    ("input/mouse/teclado", r"(?i)^(PeekMessage|TranslateMessage|DispatchMessage|GetAsyncKeyState|GetKeyState|GetCursorPos|SetCursorPos|mouse_event|SendInput|DirectInput|MapVirtualKey|GetKeyboardState|SetCapture|ReleaseCapture|GetKeyNameText|ToAscii|VkKeyScan|keybd_event|GetDoubleClickTime)"),
    ("grafico/dx", r"(?i)^(DirectDrawCreate|Direct3D|D3DX|Blt|Flip|SetDisplayMode|GetDeviceCaps|BitBlt|StretchBlt|CreateCompatibleDC|DeleteDC|DeleteObject|SelectObject|CreateDIB|D3D|Gdip|TransparentBlt|AlphaBlend|SetPixelFormat|SwapBuffers|wgl)"),
    ("memoria", r"(?i)^(VirtualAlloc|VirtualFree|VirtualProtect|HeapAlloc|HeapFree|HeapCreate|HeapDestroy|GlobalAlloc|GlobalFree|GlobalLock|GlobalUnlock|LocalAlloc|LocalFree|malloc|free|calloc|realloc|_expand|_msize|SysAllocString|SysFreeString)"),
    ("sync/tempo", r"(?i)^(CreateThread|Sleep|WaitForSingleObject|WaitForMultipleObjects|timeGetTime|timeSetEvent|timeBeginPeriod|timeKillEvent|QueryPerformance|GetTickCount|InitializeCriticalSection|DeleteCriticalSection|EnterCriticalSection|LeaveCriticalSection|SetEvent|ResetEvent|CreateEvent|GetSystemTime|GetLocalTime|GetTimeZoneInformation)"),
    ("rede/winsock", r"(?i)^(WSA|socket|connect|send|recv|closesocket|select|ioctlsocket|setsockopt|getsockopt|bind|listen|accept|shutdown|gethostbyname|gethostname|htons|htonl|ntohs|ntohl|inet_addr|inet_ntoa)"),
    ("dll/plugin", r"(?i)^(LoadLibrary|GetProcAddress|FreeLibrary|GetModuleHandle|GetModuleFileName)"),
]
api_cat = {}
for iat, name in imports.items():
    func = name.split("!", 1)[1]
    for cat_name, pat in CATS:
        if re.match(pat, func):
            api_cat[iat] = cat_name
            break

# ------------------------------------------------------------------- GRF ---
# strings .grf / data\ e funcoes que as referenciam
grf_hits = []
for s in cat["strings"]:
    t = s["text"].lower()
    if ".grf" in t or t.startswith("data\\") or "rdata" in t or t == "data":
        grf_hits.append(s)
print("strings GRF: %d" % len(grf_hits))

# zlib estatico? assinatura de inflate (1f 8b) nao serve; procura strings
zlib_strs = [s for s in cat["strings"] if "inflate" in s["text"].lower()
             or "deflate" in s["text"].lower() or "zlib" in s["text"].lower()]

# ---------------------------------------------------------------- output ---
# thunks 'jmp [iat]' nao entram como chamadores diretos; quem chama o thunk
# usa a API. Callers de thunk via scan de bytes 'E8 rel32' no .text (mais
# confiavel que o call graph da passada 1, que nao cobre slots de meio de
# bloco de thunks).
thunks_of = defaultdict(list)  # iat_va -> [func_va (endereco do slot)]
for fva_t, iat_v in thunk_to.items():
    thunks_of[iat_v].append(fva_t)
thunk_addrs = set(thunk_to)

def func_of_va(va):
    i = bisect.bisect_right(fvas, va) - 1
    return fvas[i] if i >= 0 else None

thunk_callers = defaultdict(set)  # slot -> {funcao real que chama}
tb_start_va = TEXT_VA
for i in range(len(tb) - 5):
    if tb[i] == 0xE8:
        rel = int.from_bytes(tb[i + 1:i + 5], "little", signed=True)
        tgt = tb_start_va + i + 5 + rel
        if tgt in thunk_addrs:
            thunk_callers[tgt].add(func_of_va(tb_start_va + i))
print("[%0.0fs] callers de thunks via E8: %d slots com chamadores"
      % (time.time() - t0, len(thunk_callers)))

api_rows = []
for iat, name in sorted(imports.items(), key=lambda kv: kv[1]):
    fs = set(iat_xrefs.get(iat, ()))
    thunks = thunks_of.get(iat, [])
    for t in thunks:
        fs.update(c for c in thunk_callers.get(t, ()) if c is not None)
    if not fs:
        continue
    api_rows.append({"iat": iat, "api": name, "cat": api_cat.get(iat, "outro"),
                     "nfuncs": len(fs), "funcs": sorted(fs),
                     "nthunk": len(thunks),
                     "thunks": sorted(thunks)})

by_cat = defaultdict(list)
for r in api_rows:
    by_cat[r["cat"]].append(r)

with open(OUT_MD, "w", encoding="utf-8") as fh:
    fh.write("# Borda do exe: imports do Windows (IAT) com xrefs — passada 4 RE\n\n")
    fh.write("Gerado por `tools/exe_catalog_pass4.py`. 'n funcs' = funcoes do "
             "catalogo que chamam a API via IAT.\n\n")
    total = len(api_rows)
    fh.write("Total: %d APIs com refs de %d entradas IAT (%d sem refs diretas "
             "— via thunk/indireto).\n\n" % (total, len(imports), len(imports) - total))
    for cname in ["arquivo/grf", "janela/tela", "input/mouse/teclado", "grafico/dx",
                  "rede/winsock", "memoria", "sync/tempo", "dll/plugin", "outro"]:
        rows = sorted(by_cat.get(cname, []), key=lambda r: -r["nfuncs"])
        if not rows:
            continue
        fh.write("\n## %s (%d apis)\n\n" % (cname, len(rows)))
        fh.write("| API | n funcs | primeiras funcoes |\n|---|---|---|\n")
        for r in rows[:60]:
            thunk_note = " (+%d thunks)" % r["nthunk"] if r["nthunk"] else ""
            fh.write("| `%s` | %d%s | %s |\n"
                     % (r["api"], r["nfuncs"], thunk_note,
                        ", ".join("`%08X`" % f for f in r["funcs"][:6])))
    fh.write("\n## Strings de GRF/arquivo e quem referencia\n\n")
    fh.write("| string | va | refs |\n|---|---|---|\n")
    for s in grf_hits[:60]:
        fh.write("| `%s` | `%08X` | %s |\n"
                 % (s["text"][:40].replace("|", "\\|"), s["va"],
                    ", ".join("`%08X`" % f for f in s["refs"][:6]) or "-"))
    if zlib_strs:
        fh.write("\n## Strings de zlib (compressao estatica presente)\n\n")
        for s in zlib_strs[:20]:
            fh.write("- `%s` @ `%08X`\n" % (s["text"][:60], s["va"]))
print("md: %s" % OUT_MD)
json.dump({"apis": api_rows,
           "grf_strings": [{"va": s["va"], "text": s["text"][:80], "refs": s["refs"][:8]}
                            for s in grf_hits]},
          open(OUT_JSON, "w", encoding="utf-8"), ensure_ascii=False)
print("concluido em %.0fs" % (time.time() - t0))
