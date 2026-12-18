# -*- coding: utf-8 -*-
"""Passada 2 do Procmon: eventos de EFEITO do client com stack trace.

Filtra o processo do client e mantém apenas operacoes que alteram o mundo
externo (escrita de arquivo, registro, rede, mutex, load de DLL), ignorando
o ruido de sondagem de textura (CreateFile em data\\texture) e drivers.
Para cada evento grava o stack trace (enderecos brutos) e resolve os frames
que caem no .text do exe para a funcao do catalogo (bisect em fvas).

Uso: python tools/procmon_stacktrace.py [caminho-do-pml]
Saida: tools/data/procmon_stacktrace.json
"""
import bisect
import json
import sys
import time
from collections import Counter

from procmon_parser import PMLStreamReader
from procmon_parser.consts import get_error_message

PML = sys.argv[1] if len(sys.argv) > 1 else "<caminhoabs>"
CATALOG = "tools/data/exe_catalog_2025-07-16.json"
OUT = "tools/data/procmon_stacktrace.json"
EXE_BASE = 0x400000
EXE_END = 0x400000 + 0xC00000

OPS = {
    "WriteFile", "SetInformationFile", "DeleteFile", "CreateDirectory",
    "RemoveDirectory", "RegSetValue", "RegSetInfoKey", "RegCreateKey",
    "RegDeleteValue", "TcpConnect", "TcpDisconnect", "Load_Image",
    "CreateMutant", "OpenMutant",
}
MAX_RECORDS = 20000

cat = json.load(open(CATALOG, encoding="utf-8"))
fvas = sorted(f["va"] for f in cat["functions"])


def resolve_frame(addr):
    if EXE_BASE <= addr < EXE_END:
        i = bisect.bisect_right(fvas, addr) - 1
        if i >= 0:
            return "exe+0x%X @func 0x%08X" % (addr - EXE_BASE, fvas[i])
        return "exe+0x%X" % (addr - EXE_BASE)
    return "0x%08X" % addr


def ser_detail(v):
    if isinstance(v, bytes):
        h = v[:64].hex()
        return h + ("..." if len(v) > 64 else "")
    if isinstance(v, str):
        return v[:300]
    return v


records = []
ops_count = Counter()
skipped = 0
t0 = time.time()
with open(PML, "rb") as f:
    reader = PMLStreamReader(f, should_get_stacktrace=True, should_get_details=True)
    total = reader.number_of_events
    print("eventos: %d" % total, flush=True)
    for i, off in enumerate(reader.events_offsets):
        if i and i % 250000 == 0:
            print("[%d/%d] %.0fs" % (i, total, time.time() - t0), flush=True)
        try:
            ev = reader.get_event_at_offset(off)
        except Exception:
            skipped += 1
            continue
        pn = (ev.process.process_name or "").lower()
        if "ragexe" not in pn and "clientinfo_patched" not in pn:
            continue
        op = ev.operation.name
        if op not in OPS:
            continue
        path = ev.path or ""
        if "texture" in path.lower() or "driverstore" in path.lower() \
                or "programdata" in path.lower():
            continue
        ops_count[op] += 1
        if len(records) >= MAX_RECORDS:
            continue
        records.append({
            "t": ev.date().isoformat(),
            "op": op,
            "path": path,
            "result": get_error_message(ev.result) if ev.result else "SUCCESS",
            "details": {k: ser_detail(v) for k, v in (ev.details or {}).items()},
            "tid": ev.tid,
            "stack": [resolve_frame(a) for a in (ev.stacktrace or [])],
        })

json.dump({
    "pml": PML,
    "parse_seconds": round(time.time() - t0, 1),
    "ops_count": ops_count.most_common(),
    "n_records": len(records),
    "records_truncated": len(records) >= MAX_RECORDS,
    "events_skipped_parser_error": skipped,
    "records": records,
}, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("resumo: %s" % OUT, flush=True)
print("ops: %s" % dict(ops_count), flush=True)
print("concluido em %.0fs (pulados: %d)" % (time.time() - t0, skipped), flush=True)
