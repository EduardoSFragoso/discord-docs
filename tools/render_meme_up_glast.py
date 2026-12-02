# -*- coding: utf-8 -*-
"""Variante do meme 'voce esta atrapalhando meu up' com piso de Glast Heim
(글래스트바닥05.bmp, resgatado do classic_decoded.grf — o game.grf tem essa
textura corrompida).

Saida: media/baphomet-up-glast.png (as demais versoes ficam intocadas)

Uso (do root do repo): python tools/render_meme_up_glast.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "media", "_src"))
os.chdir(ROOT)

import render_meme_up as R

FLOOR_TEX = os.path.join(R.SRC, "..", "salvage", "texture", "필드바닥",
                         "글래스트바닥05.bmp")
OUT = "media/baphomet-up-glast.png"

_floor_bg_original = R.floor_bg


def floor_bg_glast(w, h, tex_path=None):
    return _floor_bg_original(w, h, tex_path=os.path.normpath(FLOOR_TEX))


R.floor_bg = floor_bg_glast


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
