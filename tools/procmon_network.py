# -*- coding: utf-8 -*-
"""Passada 3 do Procmon: paquetes de rede do client com bytes e stack.

Next PML nomeia as ops de rede como Connect/Send/Receive/Reconnect/Disconnect.
Grava cada evento de rede do processo do client com os detalhes (data em hex)
e o stack trace resolvido para funcoes do catalogo.

Uso: python tools/procmon_network.py [caminho-do-pml]
Saida: tools/data/procmon_network.json
"""
import bisect
import json
import sys
import time

from procmon_parser import PMLStreamReader
from procmon_parser.consts import get_error_message

PML = sys.argv[1] if len(sys.argv) > 1 else "<caminhoabs>"
CATALOG = "tools/data/exe_catalog_2025-07-16.json"
OUT = "tools/data/procmon_network.json"
EXE_BASE = 0x400000
EXE_END = 0x400000 + 0xC00000
OPS = {"Connect", "Send", "Receive", "Reconnect", "Disconnect"}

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
        return v.hex()
    if isinstance(v, str):
        return v[:500]
    return v


records = []
t0 = time.time()
with open(PML, "rb") as f:
    reader = PMLStreamReader(f, should_get_stacktrace=True, should_get_details=True)
    total = reader.number_of_events
    print("eventos: %d" % total, flush=True)
    for i, off in enumerate(reader.events_offsets):
        if i and i % 500000 == 0:
            print("[%d/%d] %.0fs" % (i, total, time.time() - t0), flush=True)
        try:
            ev = reader.get_event_at_offset(off)
        except Exception:
            continue
        pn = (ev.process.process_name or "").lower()
        if "ragexe" not in pn and "clientinfo_patched" not in pn:
            continue
        if ev.operation.name not in OPS:
            continue
        records.append({
            "t": ev.date().isoformat(),
            "op": ev.operation.name,
            "path": ev.path,
            "result": get_error_message(ev.result) if ev.result else "SUCCESS",
            "details": {k: ser_detail(v) for k, v in (ev.details or {}).items()},
            "tid": ev.tid,
            "stack": [resolve_frame(a) for a in (ev.stacktrace or [])],
        })

json.dump({"pml": PML, "parse_seconds": round(time.time() - t0, 1),
           "n_records": len(records), "records": records},
          open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("resumo: %s (%d records)" % (OUT, len(records)), flush=True)
print("concluido em %.0fs" % (time.time() - t0), flush=True)
