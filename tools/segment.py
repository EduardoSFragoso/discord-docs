"""Segmenta a sheet do baphomet em frames individuais por componentes conexos."""
import os
import numpy as np
from PIL import Image
from scipy import ndimage

os.makedirs(os.path.join(os.path.dirname(os.path.abspath(__file__)), "parts"), exist_ok=True)
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data"))

im = Image.open("baphomet-sheet.png")
a = np.array(im)
alpha = a[..., 3] > 20

# dilata um pouco para conectar cabeca/corpo/foice do mesmo frame
dil = ndimage.binary_dilation(alpha, iterations=2)
lab, n = ndimage.label(dil)
objs = ndimage.find_objects(lab)

big = []
for i, sl in enumerate(objs, 1):
    mask = (lab[sl] == i) & alpha[sl]
    npix = int(mask.sum())
    if npix > 2000:  # ignora migalhas e maos soltas pequenas
        big.append((npix, i, sl))
big.sort(reverse=True)
print(len(big), "componentes grandes")

for npix, i, sl in big:
    sub = a[sl].copy()
    m = lab[sl] == i
    sub[..., 3] = np.where(m, sub[..., 3], 0)
    Image.fromarray(sub).save(f"parts/big_{i}_y{sl[0].start}_x{sl[1].start}.png")
print("partes grandes:", len(big))
