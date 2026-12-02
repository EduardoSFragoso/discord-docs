# -*- coding: utf-8 -*-
"""Variante do meme 'voce esta atrapalhando meu up' com o piso REAL do
Prontera Maze (필드바닥/pron-dun-02.bmp, extraido do classic_decoded.grf).

Nao altera media/baphomet-up-bg.png (versao original, piso procedural).
Saida: media/baphomet-up-prtmaze.png

Uso (do root do repo): python tools/render_meme_up_prtmaze.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "media", "_src"))
os.chdir(ROOT)

import render_meme_up as R

FLOOR_TEX = os.path.join(R.SRC, "prtmaze_tex", "pron-dun-02.bmp")
OUT = "media/baphomet-up-prtmaze.png"

_floor_bg_original = R.floor_bg


def floor_bg_prtmaze(w, h, tex_path=None):
    return _floor_bg_original(w, h, tex_path=FLOOR_TEX)


R.floor_bg = floor_bg_prtmaze


def main():
    R.extract_all()
    body = R.load_actor(f"{R.SRC}/sprite/인간족/몸통/남/하이프리_남.spr",
                        f"{R.SRC}/palette/몸/하이프리스트_남_0.pal")
    head = R.load_actor(f"{R.SRC}/sprite/인간족/머리통/남/{R.HEAD_N}_남.spr",
                        f"{R.SRC}/palette/머리/머리{R.HEAD_N}_남_{R.HAIR_COLOR}.pal")
    baph = R.load_actor(f"{R.SRC}/sprite/몬스터/baphomet.spr")
    R.compose(body, head, baph, hp_dir=0, baph_dir=2, out=OUT)


if __name__ == "__main__":
    main()
