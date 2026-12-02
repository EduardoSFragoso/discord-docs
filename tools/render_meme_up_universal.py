# -*- coding: utf-8 -*-
"""Gerador universal do meme 'voce esta atrapalhando meu up' (Baphomet).

Parametros configuraveis por linha de comando:
  --head N      numero da cabeca (legiveis neste GRF: 13 e 28..42; padrao 28)
  --hair C      cor de cabelo 0..7 (padrao 1)
  --floor X     piso: 'v1' (procedural), 'prtmaze', 'glast' ou caminho de
                um .bmp qualquer (padrao v1)
  --out ARQ     imagem de saida (padrao media/baphomet-up-custom.png)
  --listar      mostra as opcoes validas de cabeca/cor/piso e sai

Exemplos:
  python tools/render_meme_up_universal.py --head 35 --hair 6 --floor prtmaze
  python tools/render_meme_up_universal.py --head 40 --hair 3 \
      --floor tools/data/salvage/texture/필드바닥/글래스트바닥05.bmp \
      --out media/baphomet-up-meu.png
"""
import argparse
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

import render_meme_up as R

B = chr(92)

# presets de piso embutidos
FLOORS = {
    "v1": None,  # procedural (igual a v1)
    "prtmaze": os.path.join(R.SRC, "prtmaze_tex", "pron-dun-02.bmp"),
    "glast": os.path.join(ROOT, "tools", "data", "salvage", "texture",
                          "필드바닥", "글래스트바닥05.bmp"),
}
HEADS_OK = [13] + list(range(28, 43))
HAIRS_OK = list(range(8))


def montar_files(head, hair):
    return [
        B.join(["data", "sprite", "인간족", "몸통", "남", "하이프리_남.spr"]),
        B.join(["data", "sprite", "인간족", "몸통", "남", "하이프리_남.act"]),
        B.join(["data", "sprite", "인간족", "머리통", "남", f"{head}_남.spr"]),
        B.join(["data", "sprite", "인간족", "머리통", "남", f"{head}_남.act"]),
        B.join(["data", "palette", "몸", "하이프리스트_남_0.pal"]),
        B.join(["data", "palette", "머리", f"머리{head}_남_{hair}.pal"]),
        B.join(["data", "sprite", "몬스터", "baphomet.spr"]),
        B.join(["data", "sprite", "몬스터", "baphomet.act"]),
        B.join(["data", "texture", "prontera", "pd_bot01.bmp"]),
    ]


def listar():
    print("cabecas legiveis neste GRF:", ", ".join(map(str, HEADS_OK)))
    print("cores de cabelo 0..7 (paletas 머리N_남_C):", ", ".join(map(str, HAIRS_OK)))
    print("pisos preset:")
    for k, v in FLOORS.items():
        print(f"   {k:8s} -> {v or 'procedural (igual a v1)'}")
    print("ou passe o caminho de qualquer .bmp")


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(add_help=False)
    ap.add_argument("--head", type=int, default=28)
    ap.add_argument("--hair", type=int, default=1)
    ap.add_argument("--floor", default="v1")
    ap.add_argument("--out", default="media/baphomet-up-custom.png")
    ap.add_argument("--listar", action="store_true")
    args, extras = ap.parse_known_args()

    if args.listar or extras and extras[0] in ("-h", "--help"):
        listar()
        return

    if args.head not in HEADS_OK:
        print(f"cabeca {args.head} nao legivel neste GRF; use --listar")
        sys.exit(1)
    if args.hair not in HAIRS_OK:
        print(f"cor de cabelo {args.hair} fora de 0..7")
        sys.exit(1)

    floor = FLOORS.get(args.floor, args.floor)
    if floor is not None and not os.path.exists(floor):
        print(f"piso nao encontrado: {floor}")
        sys.exit(1)

    R.HEAD_N = args.head
    R.HAIR_COLOR = args.hair
    R.FILES = montar_files(args.head, args.hair)
    R.extract_all()

    body = R.load_actor(f"{R.SRC}/sprite/인간족/몸통/남/하이프리_남.spr",
                        f"{R.SRC}/palette/몸/하이프리스트_남_0.pal")
    head = R.load_actor(f"{R.SRC}/sprite/인간족/머리통/남/{args.head}_남.spr",
                        f"{R.SRC}/palette/머리/머리{args.head}_남_{args.hair}.pal")
    baph = R.load_actor(f"{R.SRC}/sprite/몬스터/baphomet.spr")

    _orig = R.floor_bg
    if floor is not None:
        R.floor_bg = lambda w, h, tex_path=None: _orig(w, h, tex_path=floor)
    try:
        R.compose(body, head, baph, hp_dir=0, baph_dir=2, out=args.out)
    finally:
        R.floor_bg = _orig
    print(f"cabeca {args.head}, cabelo {args.hair}, piso "
          f"{args.floor if floor is None else floor}")


if __name__ == "__main__":
    main()
