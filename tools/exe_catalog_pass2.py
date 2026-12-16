# -*- coding: utf-8 -*-
"""Passada 2 do catalogo RE: tabelas de registro de pacotes do exe.

Extrai as entradas das tabelas de pacotes do client (padroes de push+call
observados na RE da UI de enchant) e casa os ids com os nomes de pacote do
rAthena (PACKETVER 20211103). Gera tools/data/exe_packets_2025-07-16.md.

Uso: python tools/exe_catalog_pass2.py
"""
import json
import re
import struct
import time
from collections import defaultdict

import capstone
import pefile

EXE = "<pasta-do-client>/2025-07-16_Ragexe_175220998_clientinfo_patched.exe"
CATALOG = "tools/data/exe_catalog_2025-07-16.json"
RA_SRC = "<usuario>/Documents/Projects/rathena/src/map/"
OUT_MD = "tools/data/exe_packets_2025-07-16.md"

t0 = time.time()
pe = pefile.PE(EXE, fast_load=True)
base = pe.OPTIONAL_HEADER.ImageBase
data = pe.__data__
secs = [(base + s.VirtualAddress, s.Misc_VirtualSize, s.PointerToRawData, s.SizeOfRawData,
         s.Name.rstrip(b"\x00").decode(errors="replace")) for s in pe.sections]


def va2off(va):
    for sva, vsz, praw, rsz, name in secs:
        if sva <= va < sva + min(vsz, rsz):
            return praw + (va - sva)
    return None


def sec_of(va):
    for sva, vsz, praw, rsz, name in secs:
        if sva <= va < sva + vsz:
            return name
    return "?"


md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
md.detail = True

# ------------------------------------------------- nomes de pacote rAthena ---
ps = open(RA_SRC + "packets_struct.hpp", encoding="utf-8", errors="replace").read()
id2names = defaultdict(list)
for name, hid in re.findall(r"DEFINE_PACKET_HEADER\(\s*(\w+)\s*,\s*(0x[0-9a-fA-F]+)\s*\)", ps):
    id2names[int(hid, 16)].append(name)
print("rAthena: %d nomes / %d ids" % (sum(len(v) for v in id2names.values()), len(id2names)))

# ------------------------------------------- tabela 1: push...; call 0xa9ff30
# padrao (regiao 0xaa61xx+): push FLAG ; push SIZE ; push SIZE ; push ID ;
# mov ecx, esi ; call 0xa9ff30
text = next(s for s in secs if s[4] == ".text")
TEXT_VA, TEXT_VSZ, TEXT_PRaw, TEXT_RSZ, _ = text
tb = data[TEXT_PRaw:TEXT_PRaw + TEXT_RSZ]

table1 = []  # (id, size, flag, site)
table2 = []  # (id, site)  padrao push ID ; call 0xa9ed30

md.detail = False
# varre linear: para cada call 0xa9ff30, re-disas os ~40 bytes antes
TARGETS = {0xA9FF30: "t1", 0xA9ED30: "t2"}
for i in range(len(tb) - 5):
    if tb[i] != 0xE8:
        continue
    rel = struct.unpack("<i", tb[i + 1:i + 5])[0]
    tgt = TEXT_VA + i + 5 + rel
    kind = TARGETS.get(tgt)
    if not kind:
        continue
    site = TEXT_VA + i
    off = va2off(site - 0x40)
    ins = list(md.disasm(data[off:off + 0x48], site - 0x40))
    # janela entre o call e o controle anterior (call/ret/jmp/int3);
    # movs no meio (ex.: mov ecx, esi antes do call) nao resetam
    run = []
    for x in reversed(ins):
        if x.address >= site:
            continue
        if x.mnemonic in ("call", "ret", "jmp", "int3"):
            break
        # capstone imprime imediatos pequenos sem "0x" (ex.: push 2)
        if x.mnemonic == "push" and re.fullmatch(r"(?:0x[0-9a-fA-F]+|\d+)", x.op_str or ""):
            v = x.op_str
            run.append(int(v, 16) if v.lower().startswith("0x") else int(v))
    run.reverse()
    if kind == "t1":
        if len(run) >= 4:
            flag, s1, s2, pid = run[-4:]
            table1.append((pid, s2, flag, site))
    else:
        if run:
            table2.append((run[-1], site))

print("tabela1 (0xa9ff30): %d entradas | tabela2 (0xa9ed30): %d entradas" % (len(table1), len(table2)))

# dedup por id (multiplas entradas com mesmo id em funcoes diferentes = senders)
t1_by_id = defaultdict(list)
for pid, size, flag, site in table1:
    t1_by_id[pid].append((size, flag, site))
t2_by_id = defaultdict(list)
for pid, site in table2:
    t2_by_id[pid].append(site)

# funcao que contem cada site (do catalogo: maior funcao cujo inicio <= site)
cat = json.load(open(CATALOG, encoding="utf-8"))
fvas = sorted(f["va"] for f in cat["functions"])


def func_of(va):
    import bisect
    i = bisect.bisect_right(fvas, va) - 1
    return fvas[i] if i >= 0 else None


pk_rows = []
all_ids = sorted(set(t1_by_id) | set(t2_by_id))
for pid in all_ids:
    t1 = t1_by_id.get(pid, [])
    t2 = t2_by_id.get(pid, [])
    sizes = sorted({s for s, fl, st in t1})
    funcs1 = sorted({func_of(st) for _, _, st in t1 if func_of(st)})
    funcs2 = sorted({func_of(st) for st in t2 if func_of(st)})
    pk_rows.append({"id": pid, "names": id2names.get(pid, []),
                    "t1": len(t1), "t2": len(t2), "sizes": sizes,
                    "funcs_t1": funcs1[:12], "funcs_t2": funcs2[:12]})
named = [r for r in pk_rows if r["names"]]
print("ids nas tabelas: %d | com nome no rAthena: %d" % (len(pk_rows), len(named)))

# ---------------------------------------------------------------- output ----
with open(OUT_MD, "w", encoding="utf-8") as fh:
    fh.write("# Tabelas de pacotes do client 2025-07-16 (passada 2 RE)\n\n")
    fh.write("Extraido de `tools/exe_catalog_pass2.py`. Tabela 1 = registro com "
             "tamanho (call 0xa9ff30, regiao 0xaa6xxx); Tabela 2 = registro por id "
             "(call 0xa9ed30, regiao 0x6a2xxx-0x6a4xxx). Nomes do rAthena "
             "(packets_struct.hpp, PACKETVER 20211103).\n\n")
    fh.write("Total: %d ids na tabela 1, %d na tabela 2, %d nomeados.\n\n"
             % (len(t1_by_id), len(t2_by_id), len(named)))
    fh.write("| id | nome(s) rAthena | tam | t1 | t2 | funcoes t1 | funcoes t2 |\n|---|---|---|---|---|---|---|\n")
    for r in pk_rows:
        nm = ", ".join("`%s`" % n for n in r["names"][:4]) or "?"
        f1 = ", ".join("`%08X`" % f for f in r["funcs_t1"][:4]) or "-"
        f2 = ", ".join("`%08X`" % f for f in r["funcs_t2"][:4]) or "-"
        sz = ", ".join(str(s) for s in r["sizes"][:4]) or "-"
        fh.write("| 0x%04X | %s | %s | %d | %d | %s | %s |\n"
                 % (r["id"], nm, sz, r["t1"], r["t2"], f1, f2))
print("md: %s" % OUT_MD)
json.dump(pk_rows, open(OUT_MD.replace(".md", ".json"), "w", encoding="utf-8"), ensure_ascii=False)

# --------------------------------------------- modulos (regioes de .text) ---
# buckets de 64KB com contagens e ancoras; label manual dos modulos principais
MODULES = {
    0x401000: "inicializacao/crt",
    0x640000: "rede/pacotes + pontes lua (enchant aqui)",
    0x6A0000: "despacho de pacotes (tabela 2)",
    0x770000: "nucleo do jogo (mapa/entidades?)",
    0x990000: "framework UI nativo (janelas/botoes/strip)",
    0xAA0000: "UI de enchant + tabelas de registro",
    0xC00000: "lua bridge / vm",
    0xD00000: "util/runtime C++ (aloc, exceptions)",
    0xDB0000: "runtime/emergencia (alloc/mem)",
}
CHUNK = 0x10000
frows = sorted(cat["functions"], key=lambda f: f["va"])
chunks = defaultdict(lambda: {"n": 0, "insns": 0, "anchors": [], "callers_max": 0})
for f in frows:
    c = chunks[(f["va"] - 0x401000) // CHUNK * CHUNK + 0x401000]
    c["n"] += 1
    c["insns"] += f["insns"]
    if f.get("anchor"):
        c["anchors"].append("%08X=%s" % (f["va"], f["anchor"]))
    c["callers_max"] = max(c["callers_max"], f["ncallers"])

OUT_MOD = "tools/data/exe_modules_2025-07-16.md"
with open(OUT_MOD, "w", encoding="utf-8") as fh:
    fh.write("# Modulos por regiao do .text (passada 2 RE)\n\n")
    fh.write("Buckets de 64KB. Label = heuristica (MODULES em exe_catalog_pass2.py).\n\n")
    fh.write("| chunk | n funcs | insns | module guess | anchors |\n|---|---|---|---|---|\n")
    for cva in sorted(chunks):
        c = chunks[cva]
        label = ""
        for start, name in sorted(MODULES.items()):
            if cva >= start:
                label = name
        fh.write("| `%08X` | %d | %d | %s | %s |\n"
                 % (cva, c["n"], c["insns"], label, "; ".join(c["anchors"][:3])))
print("md: %s" % OUT_MOD)

# ------------------------------------------------- vtables mais referidas ---
OUT_VT = "tools/data/exe_vtables_2025-07-16.md"
with open(OUT_VT, "w", encoding="utf-8") as fh:
    fh.write("# Vtables com mais xrefs de codigo (passada 2 RE)\n\n")
    fh.write("Vtables (>=3 ponteiros p/ .text) ordenadas por numero de funcoes que "
             "referenciam o endereco da vtable.\n\n")
    fh.write("| vtable | n entradas | xrefs | label | primeiras funcoes |\n|---|---|---|---|---|\n")
    vt_sorted = sorted(cat["vtables"], key=lambda v: -len(v.get("refs", [])))
    for v in vt_sorted[:60]:
        f0 = ", ".join("`%08X`" % x for x in v["funcs"][:4])
        fh.write("| `%08X` | %d | %d | %s | %s |\n"
                 % (v["va"], v["count"], len(v.get("refs", [])), v.get("label") or "", f0))
print("md: %s" % OUT_VT)
print("concluido em %.0fs" % (time.time() - t0))
