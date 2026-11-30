"""Repaint the tablet count printed on the effervescent tube photos (e.g. "20" -> "15").

  python3 set_tablet_count.py 15 assets/products/eff-*.png

Works at 4x internally and writes the photo back at its original size.
The digits are found as the tall bright blobs inside each photo's count area (AREAS).
"""
import sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FONT = '/usr/share/fonts/opentype/inter/InterDisplay-SemiBold.otf'
# where the printed count sits on each photo (x0, y0, x1, y1 in source pixels, a few px of margin)
AREAS = {'eff-instant-sex-drive': (138, 580, 181, 617), 'eff-gut-health-probiotics': (149, 576, 191, 614),
         'eff-weight-loss-probiotics': (144, 580, 186, 620), 'eff-molecular-hydrogen': (175, 575, 217, 614)}
K = 4


def repaint(path, text):
    src = Image.open(path).convert('RGB')
    W, H = src.size
    big = np.array(src.resize((W * K, H * K), Image.LANCZOS))
    key = path.rsplit('/', 1)[-1].rsplit('.', 1)[0]
    x0, y0, x1, y1 = [v * K for v in AREAS[key]]
    reg = big[y0:y1, x0:x1].astype(int)
    mx, mn = reg.max(-1), reg.min(-1)
    digits = ((mx > 185) & (mx - mn < 70)).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(digits)
    tallest = max(st[i, 3] for i in range(1, n))
    boxes = [st[i] for i in range(1, n) if st[i, 3] > .6 * tallest and st[i, 4] > 20 * K]
    if len(boxes) < 2:
        sys.exit(f'{path}: digits not found')
    bx0 = min(b[0] for b in boxes); by0 = min(b[1] for b in boxes)
    bx1 = max(b[0] + b[2] for b in boxes); by1 = max(b[1] + b[3] for b in boxes)
    colour = tuple(int(c) for c in reg[digits > 0].mean(0))
    mask = np.zeros(big.shape[:2], np.uint8)
    mask[y0 + by0 - 2 * K:y0 + by1 + 2 * K, x0 + bx0 - 2 * K:x0 + bx1 + 2 * K] = 255
    big = cv2.inpaint(big, mask, 9, cv2.INPAINT_TELEA)
    # draw the new number to the same height and width, centred on the old one
    h, w = by1 - by0, bx1 - bx0
    font = ImageFont.truetype(FONT, int(h * 1.38))
    tmp = Image.new('L', (w * 3, h * 3), 0)
    ImageDraw.Draw(tmp).text((w * 1.5, h * 1.5), text, font=font, fill=255, anchor='mm')
    tmp = tmp.crop(tmp.getbbox()).resize((w, h), Image.LANCZOS)
    layer = Image.new('RGB', (w, h), colour)
    out = Image.fromarray(big)
    out.paste(layer, (x0 + bx0, y0 + by0), tmp.filter(ImageFilter.GaussianBlur(K * .35)))
    out.resize((W, H), Image.LANCZOS).save(path)
    print(f'{path}: {text} at {(x0 + bx0) // K},{(y0 + by0) // K} size {w // K}x{h // K}')


if __name__ == '__main__':
    for p in sys.argv[2:]:
        repaint(p, sys.argv[1])
