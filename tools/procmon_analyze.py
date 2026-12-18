# -*- coding: utf-8 -*-
"""Analisa um .PML do Procmon (formato binário) com procmon-parser.

O trace capturado pode vir filtrado ou não; este script:
- conta eventos por processo (para conferir o filtro);
- isola o processo do client Ragnarok (nome/image path);
- agrega operacoes de arquivo, registro e rede do client;
- grava os eventos de interesse (escrita/criacao/delecao de arquivo,
  registro, rede, mutex) com timestamp para cruzar com o catalogo RE.

Uso: python tools/procmon_analyze.py [caminho-do-pml]
Saida: tools/data/procmon_trace_summary.json
"""
import json
import sys
import time
from collections import Counter

from procmon_parser import PMLStreamReader
from procmon_parser.consts import get_error_message

PML = sys.argv[1] if len(sys.argv) > 1 else "<caminhoabs>"
OUT = "tools/data/procmon_trace_summary.json"

INTERESTING = {
    "CreateFile", "WriteFile", "ReadFile", "SetInformationFile", "DeleteFile",
    "CreateDirectory", "RemoveDirectory", "QueryDirectory", "CloseFile",
    "RegOpenKey", "RegCloseKey", "RegQueryValue", "RegSetValue", "RegCreateKey",
    "RegDeleteValue", "RegEnumerateKey", "RegEnumerateValue",
    "TcpConnect", "TcpDisconnect", "UdpSend", "UdpRecv", "Send", "Recv",
    "CreateMutant", "OpenMutant", "Load Image", "MapViewOfFile",
}
MAX_RECORDS = 60000

procs = Counter()
game_procs = Counter()
game_ops = Counter()
file_paths = Counter()
reg_paths = Counter()
net_endpoints = Counter()
records = []
net_records = []

def ser_detail(v):
    if isinstance(v, bytes):
        h = v[:64].hex()
        return h + ("..." if len(v) > 64 else "")
    if isinstance(v, str):
        return v[:300]
    return v


t0 = time.time()
skipped = 0
with open(PML, "rb") as f:
    reader = PMLStreamReader(f, should_get_stacktrace=False, should_get_details=True)
    total = reader.number_of_events
    print("eventos anunciados: %d" % total, flush=True)
    # iteracao por offset em bytes com try/except por evento: o parser 0.4.0
    # crash em alguns eventos (extra_detail_io None); pulamos apenas esses
    for i, off in enumerate(reader.events_offsets):
        if i and i % 250000 == 0:
            print("[%d/%d] %.0fs (pulados: %d)" % (i, total, time.time() - t0, skipped),
                  flush=True)
        try:
            ev = reader.get_event_at_offset(off)
        except Exception:
            skipped += 1
            continue
        pn = (ev.process.process_name or "").lower()
        image = (ev.process.image_path or "").lower()
        is_game = "ragexe" in pn or "clientinfo_patched" in pn or "warpgate" in image
        procs[ev.process.process_name] += 1
        if not is_game:
            continue
        game_procs[ev.process.process_name] += 1
        op = ev.operation.name
        game_ops[op] += 1
        if op not in INTERESTING:
            continue
        # contadores independem do cap de records
        if op in ("CreateFile", "OpenFile", "QueryDirectory", "ReadFile", "CloseFile",
                  "MapViewOfFile", "Load_Image", "Load Image"):
            if ev.path:
                file_paths[ev.path] += 1
        elif op.startswith("Reg"):
            if ev.path:
                reg_paths[ev.path] += 1
        elif op in ("TcpConnect", "UdpSend", "UdpRecv", "Send", "Recv"):
            net_endpoints[ev.path] += 1
            if len(net_records) < 5000:
                net_records.append({
                    "t": ev.date().isoformat(), "op": op, "path": ev.path,
                    "result": get_error_message(ev.result) if ev.result else "SUCCESS",
                })
        if len(records) >= MAX_RECORDS:
            continue
        rec = {
            "t": ev.date().isoformat(),
            "op": op,
            "path": ev.path,
            "result": get_error_message(ev.result) if ev.result else "SUCCESS",
            "details": {k: ser_detail(v) for k, v in (ev.details or {}).items()},
            "tid": ev.tid,
        }
        records.append(rec)

summary = {
    "pml": PML,
    "total_events": total,
    "parse_seconds": round(time.time() - t0, 1),
    "processes": procs.most_common(30),
    "game_processes": game_procs.most_common(),
    "game_operations": game_ops.most_common(),
    "game_file_paths": file_paths.most_common(200),
    "game_registry_paths": reg_paths.most_common(200),
    "game_network_endpoints": net_endpoints.most_common(50),
    "network_records": net_records,
    "n_records": len(records),
    "records_truncated": len(records) >= MAX_RECORDS,
    "events_skipped_parser_error": skipped,
    "records": records,
}
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(summary, fh, ensure_ascii=False, indent=1)
print("resumo: %s" % OUT, flush=True)
print("processos no trace: %d; eventos do client: %d; records: %d"
      % (len(procs), sum(game_procs.values()), len(records)), flush=True)
print("concluido em %.0fs" % (time.time() - t0), flush=True)
