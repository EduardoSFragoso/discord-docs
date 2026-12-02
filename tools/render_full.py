"""Composicao completa estilo in-game: corpo (cloth pal) + cabeca (hair pal).

Uso (do root do repo):
  python tools/render_full.py  # renderiza a cesta padrao de jobs

Corpo e cabelo sao dois atores no mesmo espaco de coordenadas: os layers
de cada .act apontam pros sprites do proprio .spr e as coords sao
relativas ao mesmo anchor (centro do personagem), entao basta compor no
mesmo canvas.
"""
import os
import sys

sys.path.insert(0, "tools")
import spr_reader as S
import act_reader as A

from PIL import Image

PY = r"C:/Users/Eduardo F/Downloads"
CELL = (160, 200)


def find(base_dir, subpath):
    """Path com nome possivelmente mojibake: tenta direto, senao casa por prefixo."""
    full = os.path.join(base_dir, subpath)
    if os.path.exists(full):
        return full
    cur = base_dir
    for part in subpath.replace("\\", "/").split("/"):
        cands = [p for p in os.listdir(cur) if p == part]
        if not cands:
            cands = [p for p in os.listdir(cur) if p[:3] == part[:3]]
        cur = os.path.join(cur, cands[0])
    return cur


def load_actor(spr_full, pal_full):
    pal = S.load_pal(pal_full) if pal_full else None
    spr = S.read_spr(spr_full, pal)
    act = A.read_act(spr_full[:-4] + ".act")
    return spr, act


def compose(body, head, ai, fi, origin=None):
    img = Image.new("RGBA", CELL, (0, 0, 0, 0))
    for actor in (body, head):
        spr, act = actor
        cx, cy = CELL[0] // 2, CELL[1] // 2
        if origin:
            cx, cy = origin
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
    return img


def sheet(frames, cols, out, scale=2):
    rows = (len(frames) + cols - 1) // cols
    im = Image.new("RGBA", (cols * CELL[0], rows * CELL[1]), (235, 235, 235, 255))
    for i, fr in enumerate(frames):
        im.alpha_composite(fr, ((i % cols) * CELL[0], (i // cols) * CELL[1]))
    im = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
    im.save(out)
    return im.size


JOBS = [
    # rotulo, spr(pasta job), corpo mojibake base, genero, pal files (cloth)
    ("ab_m", "아크비숍", "¾ÆÅ©ºñ¼ó_³²", "남", ["0", "2"]),
    ("ab_f", "아크비숍", "¾ÆÅ©ºñ¼ó_¿©", "여", ["0", "2"]),
    ("hp_m", "하이프리", "ÇÏÀÌÇÁ¸®½ºÆ®_³²", "남", ["0", "2"]),
]

HEAD_N = 2
HAIR_COLOR = 1

os.makedirs("tools/data", exist_ok=True)
for tag, job, body_base, gen, cloth in JOBS:
    body_spr = find(PY, f"sprite/인간족/몸통/{gen}/{job}_{gen}.spr")
    body_act = A.read_act(body_spr[:-4] + ".act")
    head_spr = find(PY, f"sprite/인간족/머리통/{gen}/{HEAD_N}_{gen}.spr")
    head_act = A.read_act(head_spr[:-4] + ".act")
    for ci in cloth:
        cloth_pal = find(PY, f"palette/¸ö/{body_base}_{ci}.pal")
        hair_pal = find(PY, f"palette/¸Ó¸®/¸Ó¸®{HEAD_N}_{gen}_{HAIR_COLOR}.pal")
        bs = S.read_spr(body_spr, S.load_pal(cloth_pal))
        hs = S.read_spr(head_spr, S.load_pal(hair_pal))
        # idle (actions 0-7 = 8 direcoes x 3 frames)
        frames, n = [], len(body_act["actions"][0]["frames"])
        for ai in range(8):
            for fi in range(min(n, len(body_act["actions"][ai]["frames"]))):
                frames.append(compose((bs, body_act), (hs, head_act), ai, fi))
        sheet(frames, n, f"tools/data/full-{tag}-pal{ci}.png")
        print(tag, f"pal{ci}", "ok:", len(bs["images"]), "imgs corpo,", len(hs["images"]), "cabeca")
