# -*- coding: utf-8 -*-
"""Passada 3 do catalogo RE: mensagens (msgstringtable) + strings quentes.

1. Indexa <pasta-do-client>/data/msgstringtable.txt (formato `msg#`, linha = id).
2. Casa com os enums MSI_* do rAthena (src/map/clif.hpp).
3. Acha funcoes do exe que usam os ids (push/mov imm) — janela de -0x20/+0x10
   ao redor do id imediato, filtra por funcoes do catalogo.
4. View das strings do exe mais referenciadas (top 120 por nrefs).

Saida: tools/data/exe_strings_2025-07-16.md
"""
import bisect
import json
import re
import struct
import time
from collections import defaultdict

import pefile

EXE = "<pasta-do-client>/2025-07-16_Ragexe_175220998_clientinfo_patched.exe"
MSG = "<pasta-do-client>/data/msgstringtable.txt"
CATALOG = "tools/data/exe_catalog_2025-07-16.json"
RA_CLIF = "<usuario>/Documents/Projects/rathena/src/map/clif.hpp"
OUT_MD = "tools/data/exe_strings_2025-07-16.md"

t0 = time.time()

# ------------------------------------------------------- msgstringtable ----
msgs = {}
for i, line in enumerate(open(MSG, encoding="cp1252", errors="replace")):
    txt = line.rstrip("\r\n")
    if txt.endswith("#"):
        txt = txt[:-1]
    msgs[i] = txt
print("msgstringtable: %d entradas" % len(msgs))

# busca a msg do travamento (para conferencia)
busy = [i for i, t in msgs.items() if "finish your current action" in t.lower()]
print("msg 'finish your current action': ids %s" % [("%d=%r" % (i, msgs[i][:60])) for i in busy])

# ------------------------------------------------------------- MSI enums ---
msi = {}
for name, val in re.findall(r"(MSI_\w+)\s*=\s*(\d+)", open(RA_CLIF, encoding="utf-8", errors="replace").read()):
    msi[int(val)] = name
print("MSI enums rAthena: %d" % len(msi))

# ------------------------------------------------------- funcoes do exe ----
pe = pefile.PE(EXE, fast_load=True)
base = pe.OPTIONAL_HEADER.ImageBase
data = pe.__data__
secs = [(base + s.VirtualAddress, s.Misc_VirtualSize, s.PointerToRawData, s.SizeOfRawData,
         s.Name.rstrip(b"\x00").decode(errors="replace")) for s in pe.sections]
text = next(s for s in secs if s[4] == ".text")
TEXT_VA, TEXT_VSZ, TEXT_PRaw, TEXT_RSZ, _ = text
tb = data[TEXT_PRaw:TEXT_PRaw + TEXT_RSZ]

cat = json.load(open(CATALOG, encoding="utf-8"))
fvas = sorted(f["va"] for f in cat["functions"])
anchors = {int(k, 16): v for k, v in cat["anchors"].items()}


def func_of(va):
    i = bisect.bisect_right(fvas, va) - 1
    return fvas[i] if i >= 0 else None


# refs a um id imediato: varre .text por push imm8/imm32 e mov reg,imm32
def find_id_refs(want):
    refs = defaultdict(set)  # id -> {func}
    for i in range(len(tb) - 6):
        b = tb[i]
        va = TEXT_VA + i
        val = None
        if b == 0x68:  # push imm32
            val = struct.unpack("<I", tb[i + 1:i + 5])[0]
        elif b == 0x6A:  # push imm8
            val = tb[i + 1]
        elif 0xB8 <= b <= 0xBF:  # mov reg32, imm32
            val = struct.unpack("<I", tb[i + 1:i + 5])[0]
        if val in want:
            f = func_of(va)
            if f:
                refs[val].add(f)
    return refs


# ids de interesse: MSI do rAthena + a msg do busy + familia enchant
interesting = set(msi) | set(busy)
enchant_ids = [i for i, t in msgs.items() if "enchant" in t.lower()]
interesting |= set(enchant_ids)
print("ids de interesse: %d (%d com 'enchant')" % (len(interesting), len(enchant_ids)))
refs = find_id_refs(interesting)
print("[%0.0fs] refs encontradas para %d ids" % (time.time() - t0, len(refs)))

# --------------------------------------------------------- strings quentes ---
strs = cat["strings"]
hot = sorted(strs, key=lambda s: -s["nrefs"])[:120]

# ---------------------------------------------------------------- output ---
with open(OUT_MD, "w", encoding="utf-8") as fh:
    fh.write("# Mensagens (msgstringtable) e strings quentes — passada 3 RE\n\n")
    fh.write("msgstringtable do client (`G:` `data\\msgstringtable.txt`, %d entradas) "
             "cruzado com os enums MSI_* do rAthena (clif.hpp). 'funcoes' = funcoes "
             "do catalogo que usam o id como imediato (push/mov).\n\n" % len(msgs))
    fh.write("## Mensagens de interesse (MSI rAthena + familia enchant + busy)\n\n")
    fh.write("| id | nome MSI (rAthena) | mensagem | funcoes |\n|---|---|---|---|\n")
    rows = []
    for i in sorted(interesting):
        if i not in refs:
            continue
        rows.append((i, msi.get(i, ""), msgs.get(i, "")[:80], sorted(refs[i])))
    fh.write("(%d ids com refs no codigo\n\n" % len(rows))
    for i, name, txt, fs in rows[:200]:
        fh.write("| %d | `%s` | %s | %s |\n"
                 % (i, name, txt.replace("|", "\\|").replace("\n", " "),
                    ", ".join("`%08X`" % f for f in fs[:6])))
    fh.write("\n## Strings do exe mais referenciadas (top 120)\n\n")
    fh.write("| va | refs | texto |\n|---|---|---|\n")
    for s in hot:
        txt = s["text"].replace("|", "\\|").replace("\n", " ")[:100]
        fh.write("| `%08X` | %d | %s |\n" % (s["va"], s["nrefs"], txt))
print("md: %s" % OUT_MD)
print("concluido em %.0fs" % (time.time() - t0))
