"""Oraculo de canal: corpo do novico (tem pele de fora) com a paleta nos
dois sentidos (BGRA atual vs RGBA trocado). O certo e o que mostra PELE."""
import os
import struct
import sys

sys.path.insert(0, "tools")
import spr_reader as S

BASE = r"C:\Users\Eduardo F\Downloads"
spr = os.path.join(BASE, "sprite", "인간족", "몸통", "남", "초보자_남.spr")

def indices(path):
    """Devolve a lista [(w, h, bytes%)...] crua (indices de paleta)."""
    b = open(path, "rb").read()
    if b[:4] == b"SP\x01\x02":
        rle = True
    elif b[:4] == b"SP\x00\x02":
        rle = False
    else:
        raise ValueError(b[:4])
    n = struct.unpack_from("<H", b, 4)[0]
    pos = 8
    out = []
    for _ in range(n):
        if rle:
            w, h, clen = struct.unpack_from("<HHH", b, pos)
            data = b[pos + 6: pos + 6 + clen]
            pos += 6 + clen
        else:
            w, h = struct.unpack_from("<HH", b, pos)
            data = b[pos + 4: pos + 4 + w * h]
            pos += 4 + w * h
        out.append((w, h, bytes(S.rle_expand(data, w * h) if rle else data)))
    return out

pal_path = os.path.join(BASE, "palette", "¸ö", "ÃÊº¸ÀÚ_³²_0.pal")
if not os.path.exists(pal_path):
    import glob
    print("pal ausente. candidatos:", glob.glob(
        os.path.join(BASE, "palette", "¸ö", "*_³²_0.pal"))[:5])
    sys.exit(1)

raw = open(pal_path, "rb").read()
pal_bgra = S._parse_palette(raw)
pal_rgba = [(p[2], p[1], p[0], 255) for p in pal_bgra]

imgs = indices(spr)
img0 = imgs[0]
print(f"{len(imgs)} imagens, frame 0: {img0[0]}x{img0[1]}")

from PIL import Image
out = Image.new("RGBA", (img0[0] * 2 + 24, img0[1] + 16), (255, 0, 255, 255))
for k, pal in enumerate((pal_bgra, pal_rgba)):
    im = Image.new("RGBA", (img0[0], img0[1]), (0, 0, 0, 0))
    im.putdata([(0, 0, 0, 0) if i == 0 else pal[i]
                for i in img0[2]])
    out.alpha_composite(im, (8 + k * (img0[0] + 8), 8))
out = out.resize((out.width * 3, out.height * 3), Image.NEAREST)
out.save("tools/data/pal_oracle.png")
print("salvo: tools/data/pal_oracle.png (esq=BGRA atual, dir=RGBA trocado)")
