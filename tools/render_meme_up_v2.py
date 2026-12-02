# -*- coding: utf-8 -*-
"""Versao v2 do meme 'voce esta atrapalhando meu up': mesma cena nas tres
variantes de piso, mas com outra cabeca e outra cor de cabelo no High
Priest (cabeca 35, cabelo cor 6 — a v1 usa cabeca 28, cor 1).

Gera as tres saidas sem tocar nas v1:
  media/baphomet-up-bg-v2.png       (piso procedural, igual a v1)
  media/baphomet-up-prtmaze-v2.png  (grama real do Prontera Maze)
  media/baphomet-up-glast-v2.png    (pedra com musgo de Glast Heim)

Uso (do root do repo): python tools/render_meme_up_v2.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "media", "_src"))
os.chdir(ROOT)

import render_meme_up as R

B = chr(92)
HEAD_N = 35   # cabeca diferente da v1 (28); legiveis neste GRF: 13 e 28..42
HAIR_COLOR = 6  # cor de cabelo diferente da v1 (1)

FLOOR_V1 = None  # procedural
FLOOR_MAZE = os.path.join(R.SRC, "prtmaze_tex", "pron-dun-02.bmp")
FLOOR_GLAST = os.path.join(ROOT, "media", "_src", "salvage", "texture",
                           "필드바닥", "글래스트바닥05.bmp")

_floor_bg_original = R.floor_bg


def main():
    # troca cabeca/cor ANTES de extrair (FILES referencia as constantes)
    R.HEAD_N = HEAD_N
    R.HAIR_COLOR = HAIR_COLOR
    R.FILES = [
        B.join(["data", "sprite", "인간족", "몸통", "남", "하이프리_남.spr"]),
        B.join(["data", "sprite", "인간족", "몸통", "남", "하이프리_남.act"]),
        B.join(["data", "sprite", "인간족", "머리통", "남", f"{HEAD_N}_남.spr"]),
        B.join(["data", "sprite", "인간족", "머리통", "남", f"{HEAD_N}_남.act"]),
        B.join(["data", "palette", "몸", "하이프리스트_남_0.pal"]),
        B.join(["data", "palette", "머리", f"머리{HEAD_N}_남_{HAIR_COLOR}.pal"]),
        B.join(["data", "sprite", "몬스터", "baphomet.spr"]),
        B.join(["data", "sprite", "몬스터", "baphomet.act"]),
        B.join(["data", "texture", "prontera", "pd_bot01.bmp"]),
    ]
    R.extract_all()

    body = R.load_actor(f"{R.SRC}/sprite/인간족/몸통/남/하이프리_남.spr",
                        f"{R.SRC}/palette/몸/하이프리스트_남_0.pal")
    head = R.load_actor(f"{R.SRC}/sprite/인간족/머리통/남/{HEAD_N}_남.spr",
                        f"{R.SRC}/palette/머리/머리{HEAD_N}_남_{HAIR_COLOR}.pal")
    baph = R.load_actor(f"{R.SRC}/sprite/몬스터/baphomet.spr")

    cenas = [
        (None, "media/baphomet-up-bg-v2.png"),
        (FLOOR_MAZE, "media/baphomet-up-prtmaze-v2.png"),
        (FLOOR_GLAST, "media/baphomet-up-glast-v2.png"),
    ]
    for tex, out in cenas:
        if tex is None:
            R.floor_bg = _floor_bg_original  # procedural, igual a v1
        else:
            R.floor_bg = (lambda t: (lambda w, h, tex_path=None:
                                     _floor_bg_original(w, h, tex_path=t)))(tex)
        R.compose(body, head, baph, hp_dir=0, baph_dir=2, out=out)


if __name__ == "__main__":
    main()
