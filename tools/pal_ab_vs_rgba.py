import sys, os
sys.path.insert(0, 'tools/' if os.path.isdir('tools') else '../tools')
import spr_reader as S

SPR = r'C:/Users/<usuario>/Downloads/sprite/인간족/몸통/남/아크비숍_남.spr'
PALDIR = r'C:/Users/<usuario>/Downloads/palette/¸ö'

raw = open(SPR, 'rb').read()
emb = S._parse_palette(raw[-1024:])

def dist(a, b):
    return sum(abs(p[0]-q[0])+abs(p[1]-q[1])+abs(p[2]-q[2])
               for p, q in zip(a, b)) / len(a)

import glob
for pal in sorted(glob.glob(PALDIR + '/¾ÆÅ©ºñ¼ó_³²_*.pal')):
    ext = S.load_pal(pal)
    print(os.path.basename(pal), 'dist vs embutida:', round(dist(emb, ext)))

print()
print('embutida, primeiros 16:')
for i in range(16):
    e = emb[i]
    print(f'{i:3d} | {e[0]:3d},{e[1]:3d},{e[2]:3d}')
