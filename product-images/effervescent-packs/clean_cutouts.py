"""Clean BiRefNet cut-outs of the effervescent product photos.

Keeps the tube (only its own column in the upper part, which drops background
props such as silhouettes, molecules or glasses) plus whatever is attached to it
at the bottom (tablets, fruit). Writes <name>.png next to the *-bir.png inputs.
"""
import glob, os, sys
import numpy as np, cv2
from PIL import Image

def clean(path, out):
    im = Image.open(path).convert('RGBA'); a = np.array(im)
    alpha = a[..., 3]; H, W = alpha.shape
    solid = (alpha > 40).astype(np.uint8)
    # measure the tube just above the tablets, where nothing else touches it
    band = solid.copy(); band[:int(H * .58)] = 0; band[int(H * .64):] = 0
    n, lab, st, _ = cv2.connectedComponentsWithStats(band)
    k = 1 + np.argmax(st[1:, 4]); x0, w = st[k, 0], st[k, 2]
    keep = np.zeros_like(solid)
    split = int(H * .66)
    pad = int(w * .005)
    keep[:split, max(0, x0 - pad):x0 + w + pad] = 1           # upper part: tube column only
    keep[split:, max(0, int(x0 - 1.45 * w)):int(x0 + 2.45 * w)] = 1   # lower part: tube base, tablets, fruit
    m = solid & keep
    # thin glass/splash streaks: remove anything narrower than ~2.5% of the width below the split
    k = max(3, int(W * .025))
    low = cv2.morphologyEx(m[split:], cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
    m[split:] = low
    # drop pieces not connected to the tube
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    row = lab[int(H * .4), x0:x0 + w]; tube_lab = np.bincount(row[row > 0]).argmax()
    main = (lab == tube_lab)
    big = [i for i in range(1, n) if st[i, 4] > 0.012 * H * W]
    for i in big:
        main |= (lab == i)
    soft = cv2.GaussianBlur(main.astype(np.float32), (0, 0), 1.2)
    a[..., 3] = (alpha * np.clip(soft * 1.4, 0, 1)).astype(np.uint8)
    res = Image.fromarray(a, 'RGBA')
    res = res.crop(res.getchannel('A').point(lambda v: 255 if v > 8 else 0).getbbox())
    res.save(out)
    return res

if __name__ == '__main__':
    d = sys.argv[1]
    for p in sorted(glob.glob(os.path.join(d, '*-bir.png'))):
        r = clean(p, p.replace('-bir.png', '.png'))
        print(os.path.basename(p), '->', r.size)
