"""Corrige offsets de camadas num .act do Ragnarok (patch binario in-place).

Caminha a estrutura igual o act_reader (fomatos 2.0-2.5+) e soma (dx, dy)
nos OffsetX/OffsetY das camadas. Nao toca em ancoras nem em nada mais.

Uso:
  python tools/corrige_act.py entrada.act saida.act DX DY
  python tools/corrige_act.py entrada.act saida.act --acoes 0,1,2,3 DX DY
      (aplica so nas acoes listadas; sem --acoes aplica em todas)

Depois de gravar, o arquivo e relido com act_reader e conferido:
mesmo numero de acoes/frames e todos os offsets deslocados pelo delta.
"""
import struct
import sys

AQUI = __file__


def caminhar(b):
    """Percorre o act e devolve [(pos_x, pos_y, versao)] de cada camada."""
    if b[:2] != b"AC":
        raise ValueError("nao e um .act")
    major, minor = b[3], b[2]
    version = major + minor / 10.0
    is_25p = version >= 2.5
    (n_actions,) = struct.unpack_from("<H", b, 4)
    pos = 16
    pontos = []
    for _ in range(n_actions):
        (n_frames,) = struct.unpack_from("<I", b, pos)
        pos += 4
        for _f in range(n_frames):
            pos += 32  # ranges
            (n_layers,) = struct.unpack_from("<I", b, pos)
            pos += 4
            if n_layers < 0 or n_layers > 128:
                raise ValueError(f"nLayers suspeito ({n_layers})")
            for _l in range(n_layers):
                pontos.append((pos, pos + 4, version))
                pos += 16  # x, y, spr_index, mirror
                if version >= 2.0:
                    pos += 4 + 4  # color, scaleX
                if version >= 2.4:
                    pos += 4 + 4 + 4  # scaleY, rotation, sprType
                if is_25p:
                    pos += 8  # w/h duplicados
            if is_25p:
                pos += 4  # soundId
                (n_anchors,) = struct.unpack_from("<I", b, pos)
                pos += 4 + n_anchors * 16
            else:
                (sound_id,) = struct.unpack_from("<i", b, pos)
                pos += 4
                if version >= 2.4:
                    (n_anc,) = struct.unpack_from("<I", b, pos)
                    if n_anc == 1:
                        pos += 4 + 16
                    else:
                        pos += 20
                else:
                    pos += 8
                    if version >= 2.3:
                        (n_anchors,) = struct.unpack_from("<I", b, pos)
                        pos += 4 + n_anchors * 16
    return pontos, version, pos


def main(argv):
    if len(argv) < 4:
        print(__doc__)
        return 1
    entrada, saida = argv[1], argv[2]
    acoes_filtro = None
    i = 3
    if argv[i] == "--acoes":
        acoes_filtro = set(int(x) for x in argv[i + 1].split(","))
        i += 2
    dx, dy = int(argv[i]), int(argv[i + 1])
    b = bytearray(open(entrada, "rb").read())
    pontos, version, fim = caminhar(b)
    n_por_acao = None
    # recalcular indices de acao de cada ponto: caminhar de novo contando
    (n_actions,) = struct.unpack_from("<H", b, 4)
    is_25p = version >= 2.5
    pos = 16
    idx = 0
    feitos = 0
    for ai in range(n_actions):
        (n_frames,) = struct.unpack_from("<I", b, pos)
        pos += 4
        for _f in range(n_frames):
            pos += 32
            (n_layers,) = struct.unpack_from("<I", b, pos)
            pos += 4
            for _l in range(n_layers):
                px, py, _v = pontos[idx]
                idx += 1
                pos += 16
                if version >= 2.0:
                    pos += 8
                if version >= 2.4:
                    pos += 12
                if is_25p:
                    pos += 8
                if acoes_filtro is not None and ai not in acoes_filtro:
                    continue
                x, y = struct.unpack_from("<ii", b, px)
                struct.pack_into("<ii", b, px, x + dx, y + dy)
                feitos += 1
            if is_25p:
                pos += 4
                (n_anchors,) = struct.unpack_from("<I", b, pos)
                pos += 4 + n_anchors * 16
            else:
                pos += 4
                if version >= 2.4:
                    (n_anc,) = struct.unpack_from("<I", b, pos)
                    pos += 4 + 16 if n_anc == 1 else 20
                else:
                    pos += 8
                    if version >= 2.3:
                        (n_anchors,) = struct.unpack_from("<I", b, pos)
                        pos += 4 + n_anchors * 16

    open(saida, "wb").write(bytes(b))

    # conferencia: reler com act_reader e comparar
    sys.path.insert(0, AQUI[: AQUI.rfind("\\")])
    import act_reader as A

    ao, an = A.read_act(entrada), A.read_act(saida)
    assert len(ao["actions"]) == len(an["actions"]), "numero de acoes mudou"
    dif = 0
    for ai, (aco, acn) in enumerate(zip(ao["actions"], an["actions"])):
        pular = acoes_filtro is not None and ai not in acoes_filtro
        for fo, fn in zip(aco["frames"], acn["frames"]):
            for lo, ln in zip(fo["layers"], fn["layers"]):
                if pular:
                    if (lo["x"], lo["y"]) != (ln["x"], ln["y"]):
                        raise AssertionError(f"acao {ai} mudou sem permissao")
                else:
                    assert (ln["x"], ln["y"]) == (lo["x"] + dx, lo["y"] + dy), \
                        f"delta errado na acao {ai}"
                    dif += 1
    print(f"OK: {saida} | versao {version} | {feitos} camadas deslocadas "
          f"({dif} conferidas) | tamanho {len(b)} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
