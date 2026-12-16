# -*- coding: utf-8 -*-
"""Passada 5 do catalogo RE: quadro de efeitos — tudo que o client interage/
cria/altera fora dele mesmo.

Para cada funcao do catalogo (corpo limitado pelo size da passada 1):
- APIs de efeito chamadas via IAT (registro, arquivo, janela, dll, processo,
  shell, sistema, rede);
- strings que referencia (via stringrefs da passada 1 + refs das strings).
Cruzamento gera o "quadro completo": chaves de registro, arquivos por tipo,
classes de janela, DLLs carregadas por nome, URLs/hosts, mutexes, comandos.

Saida: tools/data/exe_effects_2025-07-16.md + .json
"""
import bisect
import json
import re
import time
from collections import defaultdict

import capstone
import pefile

EXE = "<pasta-do-client>/2025-07-16_Ragexe_175220998_clientinfo_patched.exe"
CATALOG = "tools/data/exe_catalog_2025-07-16.json"
OUT_MD = "tools/data/exe_effects_2025-07-16.md"
OUT_JSON = "tools/data/exe_effects_2025-07-16.json"

t0 = time.time()
pe = pefile.PE(EXE)
base = pe.OPTIONAL_HEADER.ImageBase
data = pe.__data__
secs = [(base + s.VirtualAddress, s.Misc_VirtualSize, s.PointerToRawData, s.SizeOfRawData,
         s.Name.rstrip(b"\x00").decode(errors="replace")) for s in pe.sections]
text = next(s for s in secs if s[4] == ".text")
TEXT_VA, TEXT_VSZ, TEXT_PRaw, TEXT_RSZ, _ = text

cat = json.load(open(CATALOG, encoding="utf-8"))
fvas = sorted(f["va"] for f in cat["functions"])
size_of = {f["va"]: f["size"] for f in cat["functions"]}

# --------------------------------------------------- imports de efeito ------
imports = {}
for entry in pe.DIRECTORY_ENTRY_IMPORT:
    dll = entry.dll.decode(errors="replace")
    for imp in entry.imports:
        n = imp.name.decode(errors="replace") if imp.name else "#%d" % imp.ordinal
        imports[imp.address] = "%s!%s" % (dll, n)

GROUPS = [
    ("registro", r"(?i)^(Reg(Open|Create|Query|Set|Delete|Enum|Close)Key|Reg(Open|Create|Query|Set|Delete|Enum|Close)KeyEx|Reg(Query|Set|Delete)Value|RegQueryValue|RegCloseKey)"),
    ("arquivo", r"(?i)^(CreateFile|ReadFile|WriteFile|DeleteFile|CopyFile|SetFileAttributes|MoveFile|CreateDirectory|RemoveDirectory|SetCurrentDirectory|GetCurrentDirectory|FindFirstFile|FindNextFile|GetFileAttributes|fopen|fopen_s|_wfopen|fwrite|fread|_read|_write|GetFileSize|MapViewOfFile|CreateFileMapping|UnmapViewOfFile|SetFilePointer|CloseHandle)"),
    ("janela", r"(?i)^(RegisterClass|CreateWindowEx|FindWindow|DialogBox|CreateDialog|MessageBox|DestroyWindow|SetWindowText|GetWindowText|ShowWindow)"),
    ("dll", r"(?i)^(LoadLibrary|GetModuleHandle|GetProcAddress)"),
    ("processo", r"(?i)^(CreateProcess|WinExec|CreateMutex|OpenMutex|ReleaseMutex)"),
    ("shell", r"(?i)^(ShellExecute|SHGetSpecialFolder|SHGetFolderPath|SHBrowseForFolder)"),
    ("sistema", r"(?i)^(GetUserName|GetComputerName|GetWindowsDirectory|GetSystemDirectory|GetTempPath|GetModuleFileName|GetVolumeInformation|GetDriveType|GetEnvironmentVariable|SetEnvironmentVariable|ExpandEnvironmentStrings)"),
    ("rede", r"(?i)^(WSAStartup|socket|connect|send|recv|closesocket|select|ioctlsocket|setsockopt|gethostbyname|gethostname|htons|htonl|ntohs|ntohl|inet_addr|inet_ntoa|InternetOpen|InternetConnect|HttpOpenRequest|HttpSendRequest|HttpQueryInfo|InternetReadFile|InternetCloseHandle|URLDownload|FtpGetFile|FtpPutFile)"),
]
eff_api = {}  # iat -> (grupo, nome)
for iat, full in imports.items():
    func = full.split("!", 1)[1]
    for g, pat in GROUPS:
        if re.match(pat, func):
            eff_api[iat] = (g, func)
            break
print("apis de efeito no IAT: %d de %d" % (len(eff_api), len(imports)))

# ------------------------------------ perfil por funcao (apis de efeito) ----
md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
func_apis = {}     # fva -> set de nomes de api
func_groups = {}   # fva -> set de grupos
for fva in fvas:
    off = TEXT_PRaw + (fva - TEXT_VA)
    code = data[off:off + min(0x3000, max(size_of.get(fva, 0), 16))]
    apis, groups = set(), set()
    for ins in md.disasm(code, fva):
        line = "%s %s" % (ins.mnemonic, ins.op_str or "")
        m = re.match(r"(?:call|jmp)\s+(?:dword ptr )?\[(0x[0-9a-f]+)\]", line)
        if not m:
            m = re.match(r"mov\s+\w+, (?:dword ptr )?\[(0x[0-9a-f]+)\]", line)
        if m:
            v = int(m.group(1), 16)
            if v in eff_api:
                g, n = eff_api[v]
                if ins.mnemonic == "jmp" and ins.bytes[:2] == b"\xff\x25":
                    pass  # thunk, nao conta como uso
                else:
                    apis.add(n)
                    groups.add(g)
        if ins.mnemonic == "int3" or ins.address + ins.size >= fva + size_of.get(fva, 0):
            break
    if apis:
        func_apis[fva] = apis
        func_groups[fva] = groups
print("[%0.0fs] funcs que chamam apis de efeito: %d" % (time.time() - t0, len(func_apis)))

# --------------------------------- strings -> funcao (via refs + stringrefs) -
str_by_func = defaultdict(list)  # fva -> [ (va, text) ]
str_by_va = {s["va"]: s for s in cat["strings"]}
for s in cat["strings"]:
    for r in s.get("refs", ()):
        str_by_func[r].append((s["va"], s["text"]))
for f in cat["functions"]:
    for v in f.get("stringrefs", ()):
        st = str_by_va.get(v)
        if st:
            str_by_func[f["va"]].append((st["va"], st["text"]))
# dedup
for fva in str_by_func:
    str_by_func[fva] = sorted(set(str_by_func[fva]))

# --------------------------------------------- classificacao de strings -----
def cls_of(t):
    tl = t.lower()
    if re.search(r"(?i)^software(\\|/)", t):
        return "registro"
    if tl.endswith(".dll"):
        return "dll"
    if tl.startswith(("http://", "https://", "ftp://")) or tl.startswith("www."):
        return "url"
    if tl.endswith((".grf", ".gpf", ".rgz", ".rag", ".rgf")):
        return "grf/patch"
    if tl.endswith((".ini", ".cfg", ".conf", ".xml")):
        return "config"
    if tl.endswith((".rsw", ".gat", ".gnd", ".gam", ".rsm", ".rsm2", ".spr", ".act", ".pal",
                    ".gnt", ".ebm", ".rmd", ".skn", ".mrg", ".bmp", ".jpg", ".png", ".tga",
                    ".wav", ".mp3", ".ogg", ".txt", ".lua", ".lub", ".lis")):
        return "recurso"
    if re.search(r"(?i)(^|\\)(save|screenshot)", t) and "\\" in t:
        return "save/screenshot"
    if re.match(r"^[A-Za-z]:\\", t):
        return "path-abs"
    return None

str_class = defaultdict(list)  # classe -> [(va, text, refs)]
for s in cat["strings"]:
    c = cls_of(s["text"])
    if c:
        str_class[c].append((s["va"], s["text"], s.get("refs", ())))

# -------------------------------------------------------------- helpers -----
def fmt_refs(refs, n=5):
    return ", ".join("`%08X`" % r for r in refs[:n]) or "-"

def funcs_with(group, extra_strclass=None):
    """funcs que chamam apis do grupo; com suas strings da classe dada."""
    rows = []
    for fva, gs in func_groups.items():
        if group in gs:
            strs = [t for _, t in str_by_func.get(fva, ())]
            rows.append((fva, sorted(func_apis[fva]), strs))
    return rows

def w_table(fh, header, rows):
    fh.write("| " + " | ".join(header) + " |\n")
    fh.write("|" + "|".join("---" for _ in header) + "|\n")
    for r in rows:
        fh.write("| " + " | ".join(str(x) for x in r) + " |\n")

# ---------------------------------------------------------------- output ----
with open(OUT_MD, "w", encoding="utf-8") as fh:
    fh.write("# Quadro de efeitos do client — passada 5 RE\n\n")
    fh.write("Gerado por `tools/exe_catalog_pass5.py`. Cada funcao do catalogo "
             "foi perfilada: APIs de efeito (IAT) + strings que referencia. "
             "Enderecos sao tops de funcao.\n\n")
    tot_g = defaultdict(int)
    for fva, gs in func_groups.items():
        for g in gs:
            tot_g[g] += 1
    fh.write("Resumo: %d funcoes chamam pelo menos uma API de efeito. Por area: %s.\n\n"
             % (len(func_groups),
                ", ".join("%s=%d" % (g, tot_g[g]) for g, _ in GROUPS if g in tot_g)))

    # 1. registro -----------------------------------------------------------
    fh.write("\n## 1. Registro do Windows\n\n")
    regs = sorted(str_class["registro"], key=lambda x: -len(x[2]))
    fh.write("Chaves/valores como string (%d), com funcoes que as referenciam:\n\n" % len(regs))
    w_table(fh, ["string", "va", "refs"],
            [("`%s`" % t[:70].replace("|", "\\|"), "`%08X`" % va, fmt_refs(refs))
             for va, t, refs in regs[:40]])
    fh.write("\nFuncoes que chamam Reg* (com strings que citam):\n\n")
    reg_funcs = [r for r in funcs_with("registro")]
    w_table(fh, ["funcao", "apis", "strings"],
            [("`%08X`" % fva, ", ".join(apis),
              "; ".join("`%s`" % s[:40] for s in strs[:6]) or "-")
             for fva, apis, strs in reg_funcs[:40]])
    if len(reg_funcs) > 40:
        fh.write("\n(+%d funcoes no JSON)\n" % (len(reg_funcs) - 40))

    # 2. arquivos -----------------------------------------------------------
    fh.write("\n## 2. Arquivos (lidos/criados/alterados)\n\n")
    for c, label in [("grf/patch", "GRF/patch"), ("config", "Configs (.ini/.cfg/.conf/.xml)"),
                     ("save/screenshot", "Saves/Screenshots"), ("path-abs", "Paths absolutos")]:
        items = sorted(str_class[c], key=lambda x: -len(x[2]))
        fh.write("\n### %s (%d strings)\n\n" % (label, len(items)))
        w_table(fh, ["string", "va", "refs"],
                [("`%s`" % t[:60].replace("|", "\\|"), "`%08X`" % va, fmt_refs(refs))
                 for va, t, refs in items[:50]])
    fh.write("\n### Funcoes de escrita/alteracao (WriteFile/DeleteFile/CopyFile/"
             "SetFileAttributes/MoveFile/CreateDirectory/RemoveDirectory/SetCurrentDirectory)\n\n")
    mut = re.compile(r"(?i)^(WriteFile|DeleteFile|CopyFile|SetFileAttributes|MoveFile|"
                     r"CreateDirectory|RemoveDirectory|SetCurrentDirectory)")
    writers = []
    for fva, apis in func_apis.items():
        hit = sorted(a for a in apis if mut.match(a))
        if hit:
            strs = [t for _, t in str_by_func.get(fva, ())]
            writers.append((fva, hit, strs))
    writers.sort(key=lambda r: -len(r[1]))
    w_table(fh, ["funcao", "apis de alteracao", "strings"],
            [("`%08X`" % fva, ", ".join(apis),
              "; ".join("`%s`" % s[:36] for s in strs[:5]) or "-")
             for fva, apis, strs in writers[:50]])
    if len(writers) > 50:
        fh.write("\n(+%d funcoes no JSON)\n" % (len(writers) - 50))

    # 3. janelas ------------------------------------------------------------
    fh.write("\n## 3. Janelas (classes criadas/procuradas)\n\n")
    win_funcs = []
    for fva, apis in func_apis.items():
        hit = sorted(a for a in apis if re.match(r"(?i)^(RegisterClass|CreateWindowEx|FindWindow|DialogBox|CreateDialog)", a))
        if hit:
            win_funcs.append((fva, hit, [t for _, t in str_by_func.get(fva, ())]))
    win_funcs.sort(key=lambda r: (-len(r[1]), r[0]))
    w_table(fh, ["funcao", "apis", "strings"],
            [("`%08X`" % fva, ", ".join(apis),
              "; ".join("`%s`" % s[:36] for s in strs[:5]) or "-")
             for fva, apis, strs in win_funcs[:40]])

    # 4. dlls ---------------------------------------------------------------
    fh.write("\n## 4. DLLs carregadas por nome (LoadLibrary)\n\n")
    dlls = sorted(str_class["dll"], key=lambda x: -len(x[2]))
    w_table(fh, ["dll (string)", "va", "refs"],
            [("`%s`" % t.replace("|", "\\|"), "`%08X`" % va, fmt_refs(refs))
             for va, t, refs in dlls[:50]])
    fh.write("\nFuncoes que chamam LoadLibrary/GetProcAddress, com strings:\n\n")
    for fva, apis, strs in [r for r in funcs_with("dll")][:25]:
        fh.write("- `%08X`: %s\n" % (fva, "; ".join("`%s`" % s[:40] for s in strs[:6]) or "-"))

    # 5. rede ---------------------------------------------------------------
    fh.write("\n## 5. Rede\n\n")
    urls = sorted(str_class["url"], key=lambda x: -len(x[2]))
    fh.write("URLs como string (%d):\n\n" % len(urls))
    w_table(fh, ["url", "va", "refs"],
            [("`%s`" % t[:60].replace("|", "\\|"), "`%08X`" % va, fmt_refs(refs))
             for va, t, refs in urls[:40]])
    fh.write("\nFuncoes que resolvem host (gethostbyname) ou conectam, com strings:\n\n")
    net_funcs = [r for r in funcs_with("rede")
                 if any(re.match(r"(?i)^(gethostbyname|connect|InternetOpen|InternetConnect|URLDownload)", a) for a in r[1])]
    w_table(fh, ["funcao", "apis", "strings"],
            [("`%08X`" % fva, ", ".join(apis),
              "; ".join("`%s`" % s[:36] for s in strs[:5]) or "-")
             for fva, apis, strs in net_funcs[:40]])

    # 6. processo/mutex/shell/sistema ----------------------------------------
    fh.write("\n## 6. Processo, mutex, shell e sistema\n\n")
    for g, label in [("processo", "Processo/mutex"), ("shell", "Shell"), ("sistema", "Sistema")]:
        fs = [r for r in funcs_with(g)]
        if not fs:
            continue
        fh.write("\n### %s (%d funcoes)\n\n" % (label, len(fs)))
        w_table(fh, ["funcao", "apis", "strings"],
                [("`%08X`" % fva, ", ".join(apis),
                  "; ".join("`%s`" % s[:36] for s in strs[:5]) or "-")
                 for fva, apis, strs in fs[:40]])
        if len(fs) > 40:
            fh.write("\n(+%d funcoes no JSON)\n" % (len(fs) - 40))

    # 7. recursos do jogo ----------------------------------------------------
    fh.write("\n## 7. Recursos do jogo (tipos de arquivo referenciados)\n\n")
    kinds = defaultdict(int)
    for va, t, refs in str_class["recurso"]:
        kinds["." + t.lower().rsplit(".", 1)[-1]] += 1
    fh.write(", ".join("%s=%d" % (k, v) for k, v in sorted(kinds.items(), key=lambda kv: -kv[1])))
    fh.write("\n\nTop strings de recursos com mais refs:\n\n")
    rec = sorted(str_class["recurso"], key=lambda x: -len(x[2]))
    w_table(fh, ["string", "va", "refs"],
            [("`%s`" % t[:50].replace("|", "\\|"), "`%08X`" % va, fmt_refs(refs))
             for va, t, refs in rec[:40]])

print("[%0.0fs] md: %s" % (time.time() - t0, OUT_MD))

# ----------------------------------------------------------------- json -----
json_out = {
    "func_apis": {"%08X" % fva: sorted(a) for fva, a in func_apis.items()},
    "func_strings": {"%08X" % fva: [t[:120] for _, t in v][:40]
                     for fva, v in str_by_func.items()},
    "str_class": {c: [{"va": "%08X" % va, "text": t[:120], "refs": ["%08X" % r for r in refs[:8]]}
                      for va, t, refs in items]
                  for c, items in str_class.items()},
    "writers": ["%08X" % fva for fva, apis, _ in writers],
}
json.dump(json_out, open(OUT_JSON, "w", encoding="utf-8"), ensure_ascii=False)
print("concluido em %.0fs" % (time.time() - t0))
