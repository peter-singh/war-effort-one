"""Lift the hand-inked lettering off the title page as transparent PNGs.
usage: extract_lettering.py <3.JPG> <site/img>"""
import sys, numpy as np
from PIL import Image, ImageFilter
im = Image.open(sys.argv[1]).convert("RGB"); out = sys.argv[2]
def lift(box, name, lo, ink, wipe=()):
    c = im.crop(box); c = c.resize((c.width*2, c.height*2), Image.LANCZOS)
    a = np.asarray(c).astype(float)
    # blue ink absorbs red, so measure how far red falls below the local paper tone
    red = Image.fromarray(a[..., 0].astype("uint8"))
    paper = red.resize((red.width//8, red.height//8), Image.BOX).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(4))
    paper = np.asarray(paper.resize(red.size, Image.BICUBIC)).astype(float)
    al = np.clip(((paper - a[..., 0]) / paper - lo) / .22, 0, 1)
    for x0, y0, x1, y1 in wipe: al[(y0-box[1])*2:(y1-box[1])*2, (x0-box[0])*2:(x1-box[0])*2] = 0
    rgb = np.broadcast_to(ink, a.shape)
    Image.fromarray(np.dstack([rgb, al*255]).clip(0, 255).astype("uint8")).save(f"{out}/{name}.png", optimize=True)
lift((66, 180, 734, 276), "title", .22, (27, 38, 122))
lift((100, 795, 648, 1000), "byline", .13, (44, 98, 178), [(616, 795, 648, 944), (616, 991, 648, 1000)])
