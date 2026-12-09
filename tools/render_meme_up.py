# -*- coding: utf-8 -*-
"""Re-gera o meme 'voce esta atrapalhando meu up' com sprites do GRF do jogo.

Fontes:
  - G:/Ragnarok/data.grf via indice tools/data/grf_index/game.json
    (High Priest 하이프리_남 + cabeca/paletas, Baphomet, piso 프론테라/pron-flo-f.bmp)
  - fallback: frames do Baphomet em tools/data/parts_baph2/ e piso procedural

Uso (do root do repo): python tools/render_meme_up.py
Saida: media/baphomet-up-bg.png (+ arquivos extraidos em tools/data/meme_src/)
"""
import os
import random
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
os.chdir(ROOT)

import spr_reader as S
import act_reader as A
from grf_extract import Grf
from PIL import Image, ImageDraw, ImageFilter, ImageFont

# data.grf do Latam ("Event Horizon" instalado) — aponte para o seu data.grf
GAME = "data.grf do Latam"
SRC = "tools/data/meme_src"
OUT = "media/baphomet-up-bg.png"
CELL = (200, 240)
HEAD_N = 28          # unicas que leem deste GRF: 13 e 28..42
HAIR_COLOR = 1
HP_DEAD_DIR = 6      # 64+6 = morto deitado na horizontal, cabeca a esquerda (270)

# paths montados com chr(92): a camada de escape do shell corrompe "\2" etc.
B = chr(92)
FILES = [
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
BAPH_FALLBACK = "tools/data/parts_baph2/f021_y308_x351.png"
DEAD_ACT = 64  # acao 64..71 = pose de morto (8 direcoes) no ACT do corpo


def extract_all():
    # game.json (indice salvo) e a lista de nomes; a leitura usa a classe
    # Grf, que resolve GRFs repack com tabela partida em snapshots
    g = Grf(GAME)
    for name in FILES:
        data = g.read(name)
        rel = name.split("\\", 1)[1]
        out = os.path.join(SRC, *rel.split("\\"))
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, "wb") as f:
            f.write(data)
    print("extraidos", len(FILES), "arquivos ->", SRC)


def load_actor(spr_path, pal_path=None):
    pal = S.load_pal(pal_path) if pal_path else None
    spr = S.read_spr(spr_path, pal)
    act = A.read_act(spr_path[:-4] + ".act")
    return spr, act


def draw_frame(img, spr, act, ai, fi, cx, cy):
    for layer in act["actions"][ai]["frames"][fi]["layers"]:
        idx = layer["spr_index"]
        if idx < 0 or idx >= len(spr["images"]):
            continue
        sp = spr["images"][idx]
        if layer["mirror"]:
            sp = sp.transpose(Image.FLIP_LEFT_RIGHT)
        if layer["rotation"]:
            sp = sp.rotate(-layer["rotation"], expand=True)
        sx, sy = layer["scale_x"], layer["scale_y"]
        if (sx, sy) != (1.0, 1.0):
            sp = sp.resize((max(1, int(sp.width * sx)),
                            max(1, int(sp.height * sy))), Image.NEAREST)
        img.alpha_composite(sp, (int(cx + layer["x"] - sp.width / 2),
                                 int(cy + layer["y"] - sp.height / 2)))


_ref_head_cache = {}  # (ai, fi) -> bbox do conteudo da cabeca 28 (referencia)

# Correcoes manuais (dx, dy) calibradas visualmente sobre o lock de ancoras,
# para cabecas cujo ACT do repack nao foi afinado para este corpo. Tem
# prioridade sobre a heuristica da borda direita.
HEAD_FIX = {
    35: (2.0, 1.0),
    38: (3.0, -2.0),
    39: (3.0, -3.0),
    41: (0.0, 1.0),
    42: (3.0, 0.5),
}

# Mesmo esquema para o corpo feminino (하이프리_여), calibrado na pose morta
# deitada contra a cabeca 28 feminina. A 32 tem ACT de geracao trocada
# (ancora estilo masculino) e a 31/32 precisaram de dy bem fora do padrao.
HEAD_FIX_FEM = {
    30: (-1.5, 0.0),
    31: (2.0, -5.0),
    32: (2.0, -5.0),
    37: (0.5, -1.5),
    38: (2.5, 0.5),
    39: (2.5, 1.0),
    40: (1.5, -0.5),
}


def _content_bbox(spr, act, ai, fi):
    """BBox do conteudo visivel do frame da cabeca desenhado sozinho
    (centrado na celula), com a mesma matematica do draw_frame."""
    tmp = Image.new("RGBA", CELL, (0, 0, 0, 0))
    draw_frame(tmp, spr, act, ai, fi, CELL[0] // 2, CELL[1] // 2)
    return tmp.getbbox()


def render_person(body, head, ai, fi, head_no=None, gender="m"):
    """Corpo + cabeca costurados por ancora (formula validada do render_all_jobs).
    Cabecas cujo ACT nao foi afinado para este corpo sao realinhadas na
    posicao da cabeca 28 (referencia visual validada): o lado direito do
    conteudo (onde fica o pescoco, na pose deitada) encosta no mesmo ponto.
    head_no permite override manual via HEAD_FIX/HEAD_FIX_FEM (padrao:
    HEAD_N global); gender escolhe o conjunto de fix e a referencia 28."""
    img = Image.new("RGBA", CELL, (0, 0, 0, 0))
    cx, cy = CELL[0] // 2, CELL[1] // 2 + 40
    bspr, bact = body
    bframe = bact["actions"][ai]["frames"][fi]
    anchors = bframe.get("anchors") or []
    draw_frame(img, bspr, bact, ai, fi, cx, cy)
    hframe = head[1]["actions"][ai]["frames"][fi]
    hanchors = hframe.get("anchors") or []
    if anchors and hanchors:
        ba, ha = anchors[0], hanchors[0]
        # correcao por cabeca: tabela manual (calibrada) tem prioridade;
        # sem entrada, alinha a borda direita/centro-vertical do conteudo
        # da cabeca no ponto de encaixe da cabeca 28
        if head_no is None:
            head_no = HEAD_N
        fix = (HEAD_FIX_FEM if gender == "f" else HEAD_FIX).get(head_no)
        if fix is not None:
            dx, dy = fix
        else:
            suf = "여" if gender == "f" else "남"
            key = (gender, ai, fi)
            if key not in _ref_head_cache:
                try:
                    ref_spr = S.read_spr(f"{SRC}/sprite/인간족/머리통/{suf}/28_{suf}.spr")
                    ref_act = A.read_act(f"{SRC}/sprite/인간족/머리통/{suf}/28_{suf}.act")
                    _ref_head_cache[key] = _content_bbox(ref_spr, ref_act, ai, fi)
                except Exception:
                    _ref_head_cache[key] = None
            bb_ref = _ref_head_cache[key]
            dx = dy = 0.0
            if bb_ref is not None:
                bb_h = _content_bbox(head[0], head[1], ai, fi)
                if bb_h:
                    # mesmo ponto de encaixe: borda direita e centro vertical
                    dx = bb_ref[2] - bb_h[2]
                    dy = ((bb_ref[1] + bb_ref[3]) - (bb_h[1] + bb_h[3])) / 2
        for layer in hframe["layers"]:
            idx = layer["spr_index"]
            if idx < 0 or idx >= len(head[0]["images"]):
                continue
            sp = head[0]["images"][idx]
            if layer["mirror"]:
                sp = sp.transpose(Image.FLIP_LEFT_RIGHT)
            if layer["rotation"]:
                sp = sp.rotate(-layer["rotation"], expand=True)
            lx = ba["x"] - ha["x"] + layer["x"] + dx
            ly = ba["y"] - ha["y"] + layer["y"] + dy
            img.alpha_composite(sp, (int(cx + lx - sp.width / 2),
                                     int(cy + ly - sp.height / 2)))
    else:
        draw_frame(img, head[0], head[1], ai, fi, cx, cy)
    return img


def cobblestone(w, h, seed=7, persp=True):
    """Piso de paralelepipedos estilo Prontera (textura de piso do GRF esta
    corrompida neste repack; paleta aproximada da pedra de Prontera).
    persp=True: pedras crescem em direcao a base (leitura de chao)."""
    rnd = random.Random(seed)
    img = Image.new("RGB", (w, h), (96, 88, 78))  # rejunte
    d = ImageDraw.Draw(img)
    paleta = [(172, 172, 166), (154, 154, 148), (182, 182, 175),
              (144, 144, 138), (162, 162, 156), (132, 132, 127)]
    row = 0
    y = -12
    while y < h:
        t = max(0.0, min(1.0, y / h))
        sh = int(14 + 16 * t) if persp else 26
        sw = int(28 + 24 * t) if persp else 46
        gap = 4 if persp else 5
        x = -sw + (sw // 2 if row % 2 else 0)
        while x < w + sw:
            c = list(rnd.choice(paleta))
            v = rnd.randint(-12, 12)
            c = tuple(max(0, min(255, ch + v)) for ch in c)
            d.rounded_rectangle([x, y, x + sw - gap, y + sh - gap],
                                radius=5, fill=c)
            d.line([x + 3, y + sh - gap - 2, x + sw - gap - 3, y + sh - gap - 2],
                   fill=tuple(max(0, ch - 28) for ch in c))
            d.line([x + sw - gap - 2, y + 3, x + sw - gap - 2, y + sh - gap - 3],
                   fill=tuple(max(0, ch - 22) for ch in c))
            x += sw
        y += sh
        row += 1
    img = img.filter(ImageFilter.GaussianBlur(0.6))
    return img


def _persp_coeffs(dst, src):
    """Coeffs de Image.transform(PERSPECTIVE): mapeia dst -> src."""
    n = 8
    M = []
    for (dx, dy), (sx, sy) in zip(dst, src):
        M.append([dx, dy, 1, 0, 0, 0, -sx * dx, -sx * dy, sx])
        M.append([0, 0, 0, dx, dy, 1, -sy * dx, -sy * dy, sy])
    for i in range(n):
        p = max(range(i, n), key=lambda r: abs(M[r][i]))
        M[i], M[p] = M[p], M[i]
        for r in range(n):
            if r != i and M[i][i]:
                f = M[r][i] / M[i][i]
                M[r] = [a - f * b for a, b in zip(M[r], M[i])]
    return [M[i][n] / M[i][i] for i in range(n)] + [1.0]


def floor_bg(w, h, tex_path=None):
    """Fundo: cobblestone cinza (estilo praca de Prontera) escurecido +
    degradê no topo + vinheta. tex_path opcional usa textura real do GRF."""
    if tex_path and os.path.exists(tex_path):
        tex = Image.open(tex_path).convert("RGB")
        bg = Image.new("RGB", (w, h))
        ty = 0
        while ty < h:
            tx = 0
            while tx < w:
                bg.paste(tex, (tx, ty))
                tx += tex.width
            ty += tex.height
    else:
        bg = cobblestone(w, h)
    bg = ImageEnhance_darken(bg, 0.62).convert("RGBA")
    # degradê: topo mais escuro (distancia)
    gtop = Image.new("L", (w, h), 0)
    gd = ImageDraw.Draw(gtop)
    for y in range(h):
        gd.line([(0, y), (w, y)], fill=int(120 * max(0.0, 1 - y / (h * 0.75))))
    dark = Image.new("RGBA", (w, h), (16, 13, 22, 255))
    bg = Image.composite(dark, bg, gtop)
    grad = Image.new("L", (w, h), 120)
    gd = ImageDraw.Draw(grad)
    gd.ellipse([-w // 3, -h // 3, w + w // 3, h + h // 3], fill=0)
    grad = grad.filter(ImageFilter.GaussianBlur(70))
    dark = Image.new("RGBA", (w, h), (14, 12, 20, 255))
    return Image.composite(dark, bg, grad)


def ImageEnhance_darken(img, factor):
    from PIL import ImageEnhance
    return ImageEnhance.Brightness(img).enhance(factor)


def shadow(w, h, alpha=110):
    s = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(s)
    d.ellipse([0, 0, w - 1, h - 1], fill=(10, 8, 14, alpha))
    return s.filter(ImageFilter.GaussianBlur(3))


CAPTION = "você está atrapalhando meu up"


def compose(body, head, baph, hp_dir=0, baph_dir=2, out=OUT):
    """Cena final: piso de Prontera, HP deitado a esquerda, Baphomet a direita."""
    W, H = 552, 440
    floor = 356  # linha do chao

    scene = floor_bg(W, H)

    # --- High Priest morto (pose real de caido, vista de cima, cabeca a esq.)
    hp = render_person(body, head, DEAD_ACT + HP_DEAD_DIR, 0)
    hp = hp.crop(hp.getbbox())
    hp = hp.resize((hp.width * 2, hp.height * 2), Image.NEAREST)
    lx, ly = 150 - hp.width // 2, floor - hp.height + 10  # base encosta no chao
    scene.alpha_composite(shadow(int(hp.width * 0.9), 26), (lx + 6, floor - 10))
    scene.alpha_composite(hp, (lx, ly))

    # --- Baphomet (dir voltada para a esquerda), ~1.8x
    bimg = Image.new("RGBA", CELL, (0, 0, 0, 0))
    draw_frame(bimg, baph[0], baph[1], 0, baph_dir, CELL[0] // 2, CELL[1] // 2 + 40)
    bimg = bimg.crop(bimg.getbbox())
    bimg = bimg.resize((int(bimg.width * 1.8), int(bimg.height * 1.8)), Image.NEAREST)
    bx, by = 415 - bimg.width // 2, floor - bimg.height + 14
    scene.alpha_composite(shadow(int(bimg.width * 0.7), 30), (bx + 20, floor - 14))
    scene.alpha_composite(bimg, (bx, by))

    # --- legenda
    font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 30)
    d = ImageDraw.Draw(scene)
    tw = d.textlength(CAPTION, font=font)
    tx, ty = (W - tw) / 2, H - 46
    d.text((tx, ty), CAPTION, font=font, fill=(255, 255, 255, 255),
           stroke_width=3, stroke_fill=(0, 0, 0, 255))

    scene.convert("RGB").save(out)
    print("salvo", out)


def main():
    extract_all()

    body = load_actor(f"{SRC}/sprite/인간족/몸통/남/하이프리_남.spr",
                      f"{SRC}/palette/몸/하이프리스트_남_0.pal")
    head = load_actor(f"{SRC}/sprite/인간족/머리통/남/{HEAD_N}_남.spr",
                      f"{SRC}/palette/머리/머리{HEAD_N}_남_{HAIR_COLOR}.pal")
    baph = load_actor(f"{SRC}/sprite/몬스터/baphomet.spr")

    # celulas de debug: 8 direcoes (idle) de cada um
    for d in range(8):
        try:
            render_person(body, head, d, 0).save(f"{SRC}/hp_dir{d}.png")
            img = Image.new("RGBA", CELL, (0, 0, 0, 0))
            draw_frame(img, baph[0], baph[1], 0, d, CELL[0] // 2, CELL[1] // 2 + 40)
            img.save(f"{SRC}/baph_dir{d}.png")
        except Exception as e:
            print("dir", d, "erro:", e)
    print("celulas de debug em", SRC)
    compose(body, head, baph, hp_dir=0, baph_dir=2)


if __name__ == "__main__":
    main()
