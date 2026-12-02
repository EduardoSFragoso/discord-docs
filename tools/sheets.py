"""Faciona sheets de RO em frames individuais (componentes conexos por alpha)."""
import sys, os, glob
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data"))

def slice_sheet(src, outdir, merge=2, minpix=300):
    os.makedirs(outdir, exist_ok=True)
    for f in glob.glob(f"{outdir}/*"):
        os.remove(f)
    im = Image.open(src).convert("RGBA")
    a = np.array(im)
    alpha = a[..., 3] > 20
    dil = ndimage.binary_dilation(alpha, iterations=merge)
    lab, n = ndimage.label(dil)
    objs = ndimage.find_objects(lab)
    count = 0
    for i, sl in enumerate(objs, 1):
        mask = (lab[sl] == i) & alpha[sl]
        npix = int(mask.sum())
        if npix < minpix:
            continue
        sub = a[sl].copy()
        sub[..., 3] = np.where(lab[sl] == i, sub[..., 3], 0)
        y0, x0 = sl[0].start, sl[1].start
        Image.fromarray(sub).save(f"{outdir}/f{i:03d}_y{y0}_x{x0}.png")
        count += 1
    print(src, "->", count, "frames")

def contact(partsdir, outpng, cols=10, cw=90, ch=110):
    files = sorted(glob.glob(f"{partsdir}/*.png"))
    rows = (len(files) + cols - 1) // cols
    sheet = Image.new("RGBA", (cols * cw, rows * ch), (40, 40, 40, 255))
    d = ImageDraw.Draw(sheet)
    for i, f in enumerate(files):
        im = Image.open(f)
        im.thumbnail((cw - 12, ch - 22))
        r, c = divmod(i, cols)
        sheet.paste(im, (c * cw + 6, r * ch + 18), im)
        d.text((c * cw + 3, r * ch + 3), os.path.basename(f).split("_")[0], fill=(255, 255, 0, 255))
    sheet.save(outpng)
    print(outpng, len(files))

if __name__ == "__main__":
    slice_sheet("novice-body-sheet.png", "parts_novice")
    slice_sheet("heads-sheet.png", "parts_heads")
    slice_sheet("baphomet-v2.png", "parts_baph2")
    contact("parts_novice", "ab-contact.png")
    contact("parts_heads", "heads-contact.png")
    contact("parts_baph2", "baph2-contact.png")
