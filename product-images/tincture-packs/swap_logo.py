"""Replace the logo printed on the tincture photos with the real Vivid Nutripharm logo.

  python3 swap_logo.py <photo> <x0> <y0> <x1> <y1> <dark|light> <out.png> [crop x0 y0 x1 y1]

(x0..y1) = old logo box in photo pixels. The photo is upscaled 3x first so the new
logo stays sharp; the result is written at 3x. 'dark' = black lettering (light
labels), 'light' = cream lettering (dark labels); the green V and leaf keep their colour.
"""
import sys
import numpy as np, cv2
from PIL import Image

LOGO = 'assets/wp/uploads/2026/08/ChatGPT-Image-Aug-6-2026-08_48_23-AM.webp'
S = 3


def logo_variant(mode):
    im = Image.open(LOGO).convert('RGBA')
    im = im.crop(im.getchannel('A').point(lambda v: 255 if v > 20 else 0).getbbox())
    a = np.array(im).astype(float)
    if mode == 'light':
        r, g, b = a[..., 0], a[..., 1], a[..., 2]
        # green zone = convex hull of each green part (the V incl. its dark shading, and the leaf)
        strong = ((g > r + 30) & (a[..., 3] > 128)).astype(np.uint8)
        strong = cv2.dilate(strong, np.ones((5, 5), np.uint8))
        zone = np.zeros(strong.shape, np.uint8)
        n, lab, st, _ = cv2.connectedComponentsWithStats(strong)
        for k in range(1, n):
            if st[k, 4] > 200:
                pts = cv2.findNonZero((lab == k).astype(np.uint8))
                cv2.fillConvexPoly(zone, cv2.convexHull(pts), 1)
        zone = zone.astype(bool)
        cream = np.array([250, 244, 232], float)
        lum = (0.3 * r + 0.59 * g + 0.11 * b)[..., None]
        deep = np.array([34, 96, 30], float)
        t = np.clip((100 - lum) / 100, 0, 1)                 # darkest shading -> deep green
        green = a[..., :3] * (1 - t) + deep * t
        a[..., :3] = np.where(zone[..., None], green, cream)
    return Image.fromarray(a.clip(0, 255).astype(np.uint8), 'RGBA')


def main(photo, x0, y0, x1, y1, mode, out, crop=None):
    src = Image.open(photo).convert('RGB')
    if crop:
        src = src.crop(crop); x0 -= crop[0]; x1 -= crop[0]; y0 -= crop[1]; y1 -= crop[1]
    big = src.resize((src.width * S, src.height * S), Image.LANCZOS)
    a = np.array(big)
    X0, Y0, X1, Y1 = [v * S for v in (x0, y0, x1, y1)]
    pad = 6 * S
    reg = a[Y0 - pad:Y1 + pad, X0 - pad:X1 + pad]
    bg = cv2.medianBlur(reg, 2 * (9 * S) + 1)
    diff = np.abs(reg.astype(int) - bg.astype(int)).max(-1)
    m = (diff > 28).astype(np.uint8) * 255
    m[:pad // 2] = 0; m[-pad // 2:] = 0; m[:, :pad // 2] = 0; m[:, -pad // 2:] = 0
    m = cv2.dilate(m, np.ones((3 * S, 3 * S), np.uint8))
    mask = np.zeros(a.shape[:2], np.uint8); mask[Y0 - pad:Y1 + pad, X0 - pad:X1 + pad] = m
    a = cv2.inpaint(a, mask, 5 * S, cv2.INPAINT_TELEA)
    blur = cv2.GaussianBlur(a, (0, 0), 3 * S)
    soft = (cv2.GaussianBlur(mask, (0, 0), 2 * S) / 255.0)[..., None]
    a = (a * (1 - soft) + blur * soft).astype(np.uint8)       # hide inpaint streaks
    res = Image.fromarray(a)
    lg = logo_variant(mode)
    w = X1 - X0; h = int(w * lg.height / lg.width)
    lg = lg.resize((w, h), Image.LANCZOS)
    # keep the new logo's vertical centre where the old one was
    res.paste(lg, (X0, (Y0 + Y1) // 2 - h // 2 + S), lg)
    res.save(out)
    print(out, res.size)


if __name__ == '__main__':
    v = sys.argv
    crop = tuple(int(t) for t in v[8:12]) if len(v) > 8 else None
    main(v[1], *[int(t) for t in v[2:6]], v[6], v[7], crop)
