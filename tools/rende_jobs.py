"""Rende sprites de corpo de job com paleta externa (rode do root do repo)."""
import os
import sys

sys.path.insert(0, "tools")
import spr_reader as S

PY_BASE = r"C:\Users\<usuario>\Downloads"
WORK = [
    # (spr, pasta de paletas, sufixo do nome das paletas, saida)
    (r"sprite\인간족\몸통\남\아크비숍_남.spr", r"palette",
     [r"¸ö\¾ÆÅ©ºñ¼ó_³²_0.pal", r"¸ö\¾ÆÅ©ºñ¼ó_³²_2.pal"], "ab_m"),
    (r"sprite\인간족\몸통\여\아크비숍_여.spr", r"palette",
     [r"¸ö\¾ÆÅ©ºñ¼ó_¿©_0.pal", r"¸ö\¾ÆÅ©ºñ¼ó_¿©_2.pal"], "ab_f"),
    (r"sprite\인간족\몸통\남\하이프리_남.spr", r"palette",
     [r"¸ö\ÇÏÀÌÇÁ¸®½ºÆ®_³²_0.pal", r"¸ö\ÇÏÀÌÇÁ¸®½ºÆ®_³²_2.pal"], "hp_m"),
]


def find(base_dir, subpath):
    """Encontra path com nome mojibake: tenta direto, senao casa 'smart'."""
    full = os.path.join(base_dir, subpath)
    if os.path.exists(full):
        return full
    # fallback: casa por tamanho/nome base em cada nivel
    cur = base_dir
    parts = subpath.replace("\\", "/").split("/")
    for i, part in enumerate(parts):
        cands = [p for p in os.listdir(cur) if p == part]
        if not cands:
            # casa por prefixo: diferenca pode ser so codepage
            import unicodedata
            cands = [p for p in os.listdir(cur)
                     if len(p) >= len(part) - 2
                     and p[:3] == part[:3]]
        cur = os.path.join(cur, cands[0])
    return cur


os.makedirs("tools/data", exist_ok=True)
for spr_rel, pal_dir, pals, nome in WORK:
    spr = find(os.path.join(PY_BASE, "sprite"), spr_rel.split("sprite\\", 1)[1])
    print(nome, "spr:", spr, os.path.exists(spr))
    for j, pal_rel in enumerate(pals):
        pal = find(os.path.join(PY_BASE, "palette"), pal_rel)
        print("   pal:", pal, os.path.exists(pal))
        try:
            n, w, h = S.export_sprite_frame(spr, f"tools/data/{nome}-pal{j}.png",
                                            scale=1, pal_path=pal)
            print(f"   {nome} pal{j}: {n} imagens")
        except Exception as e:
            print(f"   FALHOU {nome} pal{j}: {e}")
