# -*- coding: utf-8 -*-
"""Catalogador/indexador RE do client 2025-07-16 (x86, sem simbolos).

Varre o exe com pefile + capstone e produz:
  - <saida>.json   indice estruturado (funcoes, strings, vtables, pacotes, globals)
  - <saida>.md     catalogo legivel com as views principais

Descoberta de funcoes: alvos de E8 call (recursive), prologos classicos
precedidos de padding (int3/cc) ou ret, e seeds conhecidos (anchors).
Para cada funcao: tamanho, callers, callees, refs a strings/imediatos.

Uso:  python tools/exe_catalog.py [exe] [saida_base]
Padrao: exe do WarpGate, saida tools/data/exe_catalog_2025-07-16
"""
import json
import re
import struct
import sys
import time
from collections import defaultdict

import capstone
import pefile

EXE = sys.argv[1] if len(sys.argv) > 1 else "<pasta-do-client>/2025-07-16_Ragexe_175220998_clientinfo_patched.exe"
OUT = sys.argv[2] if len(sys.argv) > 2 else "tools/data/exe_catalog_2025-07-16"

# Enderecos mapeados em REs anteriores (docs/re-janela-enchant.md, handoff.md,
# scratchpad re-enchant-input.md) — usados como ancoras do indice.
ANCHORS = {
    0x131F4E8: "UIROOT manager (dispatch 0xa336d0)",
    0x12550D4: "objeto-sessao UI enchant (byte +0x30 = gate de input)",
    0x64EDA0: "ctor do objeto-sessao enchant",
    0x6517A0: "send CZ_CLOSE_UI_ENCHANT (0x0ba0) + lock gate",
    0x653280: "callback result: fecha janela 0x2716 + unlock gate",
    0x652A20: "open/toggle UI enchant (Create+Setup desbloqueia)",
    0x9BE400: "destrutor-path: send close + unregister",
    0x9B1CF0: "deleting destructor controller janela enchant",
    0x9BE471: "call send close (dentro 0x9be400)",
    0x9C1CB0: "gate da janela enchant (retorna +0x30==0)",
    0x9C07E0: "Setup da janela enchant",
    0xA39340: "CreateWindow framework UI",
    0xA2E770: "Close (framework UI)",
    0xA47B90: "FindWindow (framework UI)",
    0xA336D0: "dispatch hover/click (UIROOT)",
    0xA23220: "hit-test walker",
    0x9AE190: "SelectButton nativo",
    0x9AE860: "OnClick botao",
    0x9BAE00: "builder build (enchant)",
    0x9B28F0: "strip ctor",
    0x9B2990: "btn ctor",
    0x9A55D0: "helper item/acao (usado nos handlers ZC)",
    0x652A60: "ponte lua ZC_RESPONSE enchant A",
    0x652B50: "ponte lua ZC_RESPONSE enchant B",
    0x652C40: "ponte lua ZC_RESPONSE enchant C",
    0x652D30: "ponte lua ZC_RESPONSE enchant D",
    0x652E30: "ponte lua ZC_RESPONSE enchant E",
    0x652F20: "ponte lua ZC_RESPONSE enchant F",
    0x9BE940 + 0x10: "handler ZC response enchant (loop)",
}

t0 = time.time()
pe = pefile.PE(EXE, fast_load=True)
base = pe.OPTIONAL_HEADER.ImageBase
data = pe.__data__
secs = [(base + s.VirtualAddress, s.Misc_VirtualSize, s.PointerToRawData, s.SizeOfRawData,
         s.Name.rstrip(b"\x00").decode(errors="replace")) for s in pe.sections]


def off2va(off):
    for sva, vsz, praw, rsz, name in secs:
        if praw <= off < praw + rsz:
            return sva + (off - praw)
    return None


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


text = next(s for s in secs if s[4] == ".text")
TEXT_VA, TEXT_VSZ, TEXT_PRaw, TEXT_RSZ, _ = text
print("image base %#x, .text %#x+%#x" % (base, TEXT_VA, TEXT_VSZ))

md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
md.detail = True

# ---------------------------------------------------------------- strings ---
print("[%4.0fs] strings..." % (time.time() - t0))
MINSTR = 6
strings = {}  # va -> (tipo, texto)
# ASCII
for m in re.finditer(rb"[\x20-\x7e]{%d,512}" % MINSTR, data):
    va = off2va(m.start())
    if va:
        strings[va] = ("ascii", m.group().decode("ascii"))
# UTF-16LE
for m in re.finditer(rb"(?:[\x20-\x7e]\x00){%d,256}" % MINSTR, data):
    va = off2va(m.start())
    if va and va not in strings:
        strings[va] = ("utf16", m.group().decode("utf-16-le"))
print("  %d strings" % len(strings))

# ------------------------------------------------------- candidate funcs ----
print("[%4.0fs] call targets + prologos..." % (time.time() - t0))
seeds = set()
# 1) todos os alvos de E8 call dentro do .text
tb = data[TEXT_PRaw:TEXT_PRaw + TEXT_RSZ]
for i in range(len(tb) - 5):
    if tb[i] == 0xE8:
        rel = struct.unpack("<i", tb[i + 1:i + 5])[0]
        tgt = TEXT_VA + i + 5 + rel
        o = va2off(tgt)
        if o is not None and sec_of(tgt) == ".text":
            seeds.add(tgt)
n_call = len(seeds)
# 2) prologos classicos precedidos de int3/cc (funcoes nao chamadas por E8,
#    ex.: chamadas por ponteiro/vtable)
for i in range(3, len(tb) - 4):
    if tb[i - 1] in (0xCC, 0x90, 0xC3) or tb[i - 2:i] == b"\xcc\xcc" or tb[i - 3:i] == b"\xcc\xcc\xcc":
        # push ebp; mov ebp, esp
        if tb[i] == 0x55 and tb[i + 1] == 0x8B and tb[i + 2] == 0xEC:
            seeds.add(TEXT_VA + i)
print("  %d seeds (%d de E8 call, resto prologo)" % (len(seeds), n_call))

# ------------------------------------------------------------ disasm pass ---
print("[%4.0fs] disassembly das funcoes..." % (time.time() - t0))
funcs = {}  # va -> dict
xref_call = defaultdict(set)   # callee -> {caller}
xref_data = defaultdict(set)   # data va -> {funcao que referencia}
imms_packets = defaultdict(set)  # packet id (push imm) -> {funcao}


def parse_func(fva):
    off = va2off(fva)
    if off is None:
        return None
    ins_list = []
    end = 0
    code = data[off:off + 0x4000]
    for ins in md.disasm(code, fva):
        ins_list.append(ins)
        m = ins.mnemonic
        if m == "int3":
            end = ins.address + 1
            break
        if m in ("ret", "jmp") and ins.op_str and not ins.op_str.startswith("0x") is False:
            pass
        # heuristica de fim: ret seguido de int3/padding/prologo
        if m == "ret":
            # olha proximos bytes
            no = va2off(ins.address + ins.size)
            nb = data[no:no + 2]
            if nb and (nb[0] in (0xCC, 0x55) or nb == b"\x8b\xff"):
                end = ins.address + ins.size
                break
    if not ins_list:
        return None
    # junta no proximo seed se caiu no meio (aprox: limite 0x4000)
    f = {"va": fva, "size": (end or (fva + sum(i.size for i in ins_list))) - fva,
         "insns": len(ins_list), "callees": set(), "datarefs": set(), "packetids": set()}
    for idx, ins in enumerate(ins_list):
        if ins.mnemonic == "call" and ins.op_str.startswith("0x"):
            tgt = int(ins.op_str, 16)
            if sec_of(tgt) == ".text":
                f["callees"].add(tgt)
                xref_call[tgt].add(fva)
        # imediatos de dados (push/mov imm32)
        if ins.mnemonic in ("push", "mov", "lea", "cmp", "movzx") and ins.op_str:
            for mm in re.finditer(r"0x([0-9a-f]{6,8})", ins.op_str):
                v = int(mm.group(1), 16)
                o = va2off(v)
                if o is not None and sec_of(v) in (".rdata", ".data", ".rsrc"):
                    f["datarefs"].add(v)
                    xref_data[v].add(fva)
                elif v in strings:
                    f["datarefs"].add(v)
                    xref_data[v].add(fva)
        # push imm16 plausivel de packet id (tabelas 0x6a3xxx / 0xaa62xx)
        if ins.mnemonic == "push" and re.fullmatch(r"0x[0-9a-f]{3}", ins.op_str or ""):
            v = int(ins.op_str, 16)
            if 0x100 <= v <= 0xFFF:
                f["packetids"].add(v)
                imms_packets[v].add(fva)
    f["callees"] = sorted(f["callees"])
    f["datarefs"] = sorted(f["datarefs"])
    f["packetids"] = sorted(f["packetids"])
    return f


done = set()
queue = sorted(seeds)
# breadth-first com limite de funcoes (exe grande); processa todos os seeds
while queue:
    fva = queue.pop(0)
    if fva in done:
        continue
    done.add(fva)
    f = parse_func(fva)
    if f is None:
        continue
    funcs[fva] = f
    # segue callees que ainda nao sao seeds
    for c in f["callees"]:
        if c not in done and c not in seeds:
            seeds.add(c)
            queue.append(c)
    if len(funcs) % 2000 == 0:
        print("  %d funcoes (%4.0fs)" % (len(funcs), time.time() - t0))

print("[%4.0fs] %d funcoes" % (time.time() - t0, len(funcs)))

# ---------------------------------------------------------------- vtables ---
print("[%4.0fs] vtables..." % (time.time() - t0))
vtables = []
for sva, vsz, praw, rsz, name in secs:
    if name not in (".rdata", ".data"):
        continue
    # varre procurando runs de ponteiros pro .text
    run_start, run = None, []
    for i in range(0, rsz - 4, 4):
        v = struct.unpack("<I", data[praw + i:praw + i + 4])[0]
        isptr = va2off(v) is not None and sec_of(v) == ".text" and v in funcs
        if isptr:
            if run_start is None:
                run_start = sva + i
            run.append(v)
        else:
            if len(run) >= 3:
                vtables.append({"va": run_start, "count": len(run), "funcs": run})
            run_start, run = None, []
    if len(run) >= 3:
        vtables.append({"va": run_start, "count": len(run), "funcs": run})
print("  %d vtables (>=3 entradas)" % len(vtables))

# anchors: vtable conhecidas
KNOWN_VFT = {
    0x1042E28: "btn (enchant strip)",
    0x1043E68: "container ativo (enchant)",
    0x1043F44: "builder (enchant)",
    0x1042F0C: "strip (enchant)",
    0x1042AB4: "controller janela enchant",
}

# ---------------------------------------------------------------- output ----
print("[%4.0fs] gravando saida..." % (time.time() - t0))
func_rows = []
for fva, f in sorted(funcs.items()):
    func_rows.append({
        "va": fva, "size": f["size"], "insns": f["insns"],
        "section": sec_of(fva),
        "anchor": ANCHORS.get(fva),
        "callers": sorted(xref_call.get(fva, ())),
        "callees": f["callees"][:64],
        "ncallers": len(xref_call.get(fva, ())),
        "packetids": f["packetids"],
        "stringrefs": [s for s in f["datarefs"] if s in strings][:32],
    })

str_rows = []
for va, (tipo, txt) in sorted(strings.items()):
    refs = sorted(xref_data.get(va, ()))
    str_rows.append({"va": va, "type": tipo, "len": len(txt), "text": txt[:160],
                     "refs": refs[:16], "nrefs": len(refs)})

vt_rows = []
for vt in vtables:
    vt_rows.append({"va": vt["va"], "count": vt["count"],
                    "label": KNOWN_VFT.get(vt["va"]),
                    "funcs": vt["funcs"][:64],
                    "refs": sorted(xref_data.get(vt["va"], ()))[:16]})

catalog = {
    "exe": EXE, "image_base": base, "generated": time.strftime("%Y-%m-%d %H:%M:%S"),
    "sections": [{"name": n, "va": sva, "size": vsz} for sva, vsz, praw, rsz, n in secs],
    "stats": {"funcs": len(func_rows), "strings": len(str_rows),
              "vtables": len(vt_rows), "packet_ids": len(imms_packets)},
    "anchors": {hex(k): v for k, v in sorted(ANCHORS.items())},
    "functions": func_rows,
    "strings": str_rows,
    "vtables": vt_rows,
    "packet_ids": {hex(pid): sorted(fas) for pid, fas in sorted(imms_packets.items())},
}
with open(OUT + ".json", "w", encoding="utf-8") as fh:
    json.dump(catalog, fh, ensure_ascii=False)
print("json: %s.json" % OUT)

# markdown: visao geral + anchors + funcoes com mais callers + strings citadas
top = sorted(func_rows, key=lambda r: -r["ncallers"])[:40]
anch = [r for r in func_rows if r["anchor"]]
pk = sorted(imms_packets.items())
with open(OUT + ".md", "w", encoding="utf-8") as fh:
    fh.write("# Catalogo RE — client 2025-07-16\n\n")
    fh.write("Gerado por `tools/exe_catalog.py` em %s. Indice completo em "
             "`tools/data/exe_catalog_2025-07-16.json`.\n\n" % catalog["generated"])
    fh.write("## Estatisticas\n\n- Funcoes: %d\n- Strings: %d\n- Vtables: %d\n"
             "- Packet ids (push imm): %d\n\n" % (len(func_rows), len(str_rows),
                                                  len(vt_rows), len(imms_packets)))
    fh.write("## Ancoras conhecidas\n\n| Funcao | Label |\n|---|---|\n")
    for r in anch:
        fh.write("| `%08X` | %s |\n" % (r["va"], r["anchor"]))
    fh.write("\n## Funcoes mais referenciadas (top 40 por n callers)\n\n")
    fh.write("| VA | tam | callers | callees | label |\n|---|---|---|---|---|\n")
    for r in top:
        fh.write("| `%08X` | %d | %d | %d | %s |\n" % (r["va"], r["size"], r["ncallers"],
                                                       len(r["callees"]), r["anchor"] or ""))
    fh.write("\n## Packet ids com push imm (candidatos)\n\n| id | funcoes |\n|---|---|\n")
    for pid, fas in pk[:400]:
        fl = sorted(fas)[:6]
        fh.write("| 0x%03X | %s |\n" % (pid, ", ".join("`%08X`" % f for f in fl)))
print("md: %s.md" % OUT)
print("concluido em %.0fs" % (time.time() - t0))
