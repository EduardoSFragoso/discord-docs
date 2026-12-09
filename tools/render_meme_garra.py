# -*- coding: utf-8 -*-
"""Meme 'cade a garra?': Freyja _r (valquiria) na sala da instancia,
cercada pelos corpos mortos de 9 jogadores (2 Cardeais, 1 Executor,
1 Elementalista, 1 Inquisidor, 1 Hiper-Aprendiz, 1 Magus e 2 Mestres
Celestiais).

Sprites: G:/Ragnarok/data.grf (indice em tools/data/grf_index/game.json).
Mapeamento de classes bRO -> sprite kRO deste GRF:
  Cardeal         -> cardinal
  Executor        -> shadow_cross
  Elementalista   -> elemetal_master
  Inquisidor      -> inquisitor
  Hiper-Aprendiz  -> hyper_novice
  Magus           -> arch_mage (sprite mais proximo neste GRF)
  Mestre Celestial-> sky_emperor

Uso (do root do repo): python tools/render_meme_garra.py
Saida: media/freyja-garra.png
"""
import math
import os
import random
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, os.path.join(ROOT, "media", "_src"))
os.chdir(ROOT)

from PIL import Image, ImageDraw, ImageFont, ImageFilter

import render_meme_up as R
import spr_reader as S
import act_reader as A

B = chr(92)
G = R.SRC  # tools/data/meme_src (pasta de extracao)
OUT = "media/freyja-garra.png"
W, H = 960, 680
FLOOR = 640  # centro vertical da "sala"
DEAD = 64    # acao de morte no ACT do corpo

BOSS = "ep18_md_demi_freyja_r"
# (classe kRO, cabeca, cor de cabelo)
CORPSES = [
    ("cardinal_남", 29, 0),
    ("elemetal_master_남", 36, 2),
    ("shadow_cross_남", 28, 1),
    ("cardinal_남", 33, 4),
    ("sky_emperor_남", 41, 3),
    ("hyper_novice_남", 13, 1),
    ("arch_mage_남", 38, 6),
    ("inquisitor_남", 30, 0),
    ("sky_emperor_남", 35, 7),
]
CAPTION = "cadê a garra?"


def grf_to(name):
    rel = name.split(B, 1)[1]
    out = os.path.join(G, *rel.split(B))
    if not os.path.exists(out):
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, "wb") as f:
            f.write(R.Grfa.read(name))
    return out


def load_actor(cls):
    p = grf_to(B.join(["data", "sprite", "인간족", "몸통", "남", cls + ".spr"]))
    grf_to(B.join(["data", "sprite", "인간족", "몸통", "남", cls + ".act"]))
    pal = grf_to(B.join(["data", "palette", "몸", cls + "_0.pal"]))
    return S.read_spr(p, S.load_pal(pal)), A.read_act(p[:-4] + ".act")


def load_head(num, color):
    p = grf_to(B.join(["data", "sprite", "인간족", "머리통", "남", f"{num}_남.spr"]))
    grf_to(B.join(["data", "sprite", "인간족", "머리통", "남", f"{num}_남.act"]))
    pal = grf_to(B.join(["data", "palette", "머리", f"머리{num}_남_{color}.pal"]))
    return S.read_spr(p, S.load_pal(pal)), A.read_act(p[:-4] + ".act")


FLOOR_TEX = os.path.join(G, "advs_tex", "graywolf_gray_d_00.bmp")  # losango com estrelas: piso real da sala do boss (1@advs)


def scene_bg(w, h):
    """Sala da instancia (Villa of Deception): piso losango com estrelas
    do mapa real, tom quente levemente escurecido + vinheta."""
    tex = Image.open(FLOOR_TEX).convert("RGB")
    tiles = Image.new("RGB", (w, h))
    for y in range(0, h, tex.height):
        for x in range(0, w, tex.width):
            tiles.paste(tex, (x, y))
    bg = R.ImageEnhance_darken(tiles, 0.78).convert("RGBA")
    tint = Image.new("RGBA", (w, h), (52, 30, 68, 255))
    bg = Image.blend(bg, tint, 0.10)
    # vinheta radial
    grad = Image.new("L", (w, h), 150)
    d = ImageDraw.Draw(grad)
    d.ellipse([-w // 4, -h // 4, w + w // 4, h + h // 4], fill=0)
    grad = grad.filter(ImageFilter.GaussianBlur(90))
    dark = Image.new("RGBA", (w, h), (10, 6, 14, 255))
    return Image.composite(dark, bg, grad)


def main():
    # ---- Freyja no centro
    # prioridade: frame com asas de cristal vermelho extraido do spritesheet
    # do Divine-Pride (o data.grf local tem o sprite antigo, sem as asas)
    asas = os.path.join(G, "freyja_wings_dp.png")
    if os.path.exists(asas):
        bimg = Image.open(asas).convert("RGBA")
        sc = 1.75
    else:
        bimg = Image.new("RGBA", R.CELL, (0, 0, 0, 0))
        R.draw_frame(bimg, BOSS_SPR, BOSS_ACT, 0, 0, R.CELL[0] // 2, R.CELL[1] // 2 + 40)
        bimg = bimg.crop(bimg.getbbox())
        sc = 2.3
    bimg = bimg.resize((int(bimg.width * sc), int(bimg.height * sc)), Image.NEAREST)

    scene = scene_bg(W, H)
    cx, cy = W // 2, 330

    # sombra da boss
    scene.alpha_composite(R.shadow(int(bimg.width * 0.7), 34, alpha=130),
                          (cx - int(bimg.width * 0.35) + 6, cy + bimg.height // 2 - 30))
    scene.alpha_composite(bimg, (cx - bimg.width // 2, cy - bimg.height // 2))

    # ---- 9 corpos mortos em elipse ao redor
    rnd = random.Random(42)
    rx, ry = 375, 215
    n = len(CORPSES)
    for i, (cls, head_n, hair) in enumerate(CORPSES):
        body = load_actor(cls)
        head = load_head(head_n, hair)
        cell = R.render_person(body, head, DEAD + 6, 0, head_no=head_n)  # dir6 = cabeca a esquerda
        cell = cell.crop(cell.getbbox())
        k = 1.7
        cell = cell.resize((int(cell.width * k), int(cell.height * k)), Image.NEAREST)
        ang = 2 * math.pi * i / n - math.pi / 2 + rnd.uniform(-0.12, 0.12)
        px = cx + rx * math.cos(ang)
        py = cy + ry * math.sin(ang) * 0.92
        # mortos estirados na horizontal, com leve variacao de angulo
        rot = rnd.uniform(-10, 10)
        if rnd.random() < 0.35:
            cell = cell.transpose(Image.FLIP_LEFT_RIGHT)  # alguns com cabeca a direita
        cell = cell.rotate(rot, expand=True, resample=Image.NEAREST)
        px, py = int(px), int(py)
        scene.alpha_composite(R.shadow(int(cell.width * 0.85), 20, alpha=90),
                              (px - cell.width // 2 + 4, py - cell.height // 2 + 10))
        scene.alpha_composite(cell, (px - cell.width // 2, py - cell.height // 2))

    # ---- legenda
    font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 34)
    d = ImageDraw.Draw(scene)
    tw = d.textlength(CAPTION, font=font)
    d.text(((W - tw) / 2, H - 56), CAPTION, font=font, fill=(255, 255, 255, 255),
           stroke_width=3, stroke_fill=(0, 0, 0, 255))

    scene.convert("RGB").save(OUT)
    print("salvo", OUT)


if __name__ == "__main__":
    # extrai o boss antes de montar
    # data.grf do Latam ("Event Horizon" instalado) — aponte para o seu data.grf
    R.Grfa = R.Grf("data.grf do Latam")
    ps = grf_to(B.join(["data", "sprite", "몬스터", BOSS + ".spr"]))
    pa = grf_to(B.join(["data", "sprite", "몬스터", BOSS + ".act"]))
    BOSS_SPR = S.read_spr(ps)
    BOSS_ACT = A.read_act(pa)
    main()
