"""Crop each painting from its page photo, neutralise the colour cast, save web sizes.
usage: prepare_images.py <folder of original photos> <site/img>"""
import sys, os
import numpy as np
from PIL import Image
src, out = sys.argv[1:3]
# hand corrections (L, T, R, B) where the frame is black-bordered or faint
FIX = {20: (76, 14, 874, 1096), 31: (74, 14, 874, 1081), 36: (108, 0, 0, 0), 38: (0, 0, 846, 0)}
def edge(profile, lo, hi, first):
    """outermost strongly dark line within [lo,hi)"""
    p = np.convolve(profile, np.ones(5), "same")   # tolerate slight tilt
    seg = p[lo:hi]
    if seg.max() < .35: return None
    hits = np.where(seg >= seg.max()*.7 if seg.max() < 1 else seg >= .7)[0]
    return int(lo + (hits[0] if first else hits[-1]))
for i in range(1, 40):
    im = Image.open(os.path.join(src, f"Book ({i}).JPG")).convert("RGB")
    a = np.asarray(im).astype(float); h, w, _ = a.shape; g = a.mean(2)
    # local darkness: darker than the surrounding card
    dark = g < 105
    col = dark[int(h*.08):int(h*.8)].mean(0); row = dark[:, int(w*.15):int(w*.83)].mean(1)
    L = edge(col, 60, 170, True); R = edge(col, w-160, w-103, False)
    T = edge(row, 30, 110, True); B = edge(row, int(h*.8), int(h*.88), False)
    miss = [n for n, v in zip("LRTB", (L, R, T, B)) if v is None]
    L = 108 if L is None else L; R = w-122 if R is None else R
    T = 58 if T is None else T; B = int(h*.837) if B is None else B
    if i in FIX: L, T, R, B = [f or v for f, v in zip(FIX[i], (L, T, R, B))]
    card = a[B+25:B+50, L+20:R-20].reshape(-1, 3); white = np.median(card, 0)
    a = np.clip(a * (np.array([243, 241, 235]) / white), 0, 255)
    p = 9
    c = Image.fromarray(a.astype("uint8")).crop((max(L-p,0), max(T-p,0), R+p, B+p))
    c.save(f"{out}/{i:02d}.jpg", quality=88, optimize=True, progressive=True)
    t = c.copy(); t.thumbnail((240, 340)); t.save(f"{out}/{i:02d}-t.jpg", quality=80, optimize=True)
    print(i, (L, T, R, B), c.size, white.astype(int), miss or "")
