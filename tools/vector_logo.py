import sys, numpy as np, potrace
from PIL import Image
src, out = sys.argv[1], sys.argv[2]
im = Image.open(src).convert('RGBA')
S = 4
im = im.resize((im.width*S, im.height*S), Image.LANCZOS)
a = np.asarray(im).astype(int)
def mask(rgb, tol=90):
    d = np.sqrt(((a[...,:3]-np.array(rgb))**2).sum(-1))
    return (d < tol) & (a[...,3] > 128)
def path_d(m):
    bm = potrace.Bitmap(~m)
    pl = bm.trace(turdsize=20, alphamax=1.0, opticurve=True, opttolerance=0.3)
    d = []
    for c in pl:
        f = lambda p: f'{p.x/S:.2f} {p.y/S:.2f}'
        d.append('M' + f(c.start_point))
        for seg in c.segments:
            if seg.is_corner: d.append('L' + f(seg.c) + 'L' + f(seg.end_point))
            else: d.append('C' + f(seg.c1) + ' ' + f(seg.c2) + ' ' + f(seg.end_point))
        d.append('Z')
    return ''.join(d)
W,H = im.width//S, im.height//S
g = path_d(mask((0,151,70))); o = path_d(mask((234,91,33)))
# crop to content bbox
m = mask((0,151,70)) | mask((234,91,33)); ys,xs = np.where(m)
x0,y0,x1,y1 = xs.min()/S-2, ys.min()/S-2, xs.max()/S+2, ys.max()/S+2
svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0:.1f} {y0:.1f} {x1-x0:.1f} {y1-y0:.1f}"><path fill="#009746" fill-rule="evenodd" d="{g}"/><path fill="#EA5B21" fill-rule="evenodd" d="{o}"/></svg>'
open(out,'w').write(svg); print(len(svg), x0,y0,x1-x0,y1-y0)
