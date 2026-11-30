#!/usr/bin/env python3
"""Export images for the website as WebP.

  export_web.py gallery <final-dir> <gallery-id>
      every final/*.png except 01-hero-main-white.png (2000px), in file-name order
      -> assets/products/gallery/<gallery-id>/01.webp, 02.webp, ... (1600px)
  export_web.py pack <transparent.png> <out.webp>
      pack cut-out -> card image, fit inside 1000x900, transparent background kept

Run from the repo root.
"""
import os, sys
from PIL import Image

def gallery(final_dir, gid):
    out = f'assets/products/gallery/{gid}'
    os.makedirs(out, exist_ok=True)
    names = sorted(f[:-4] for f in os.listdir(final_dir)
                   if f.endswith('.png') and f != '01-hero-main-white.png')
    for old in os.listdir(out):            # drop images left over from a longer set
        if old.endswith('.webp') and int(old[:2]) > len(names):
            os.remove(os.path.join(out, old))
    total = 0
    for i, name in enumerate(names, 1):
        im = Image.open(os.path.join(final_dir, name + '.png')).convert('RGB')
        if im.size != (2000, 2000):
            sys.exit(f'{name}.png is {im.size}; render at scale 2 first (node render.js <id> 2)')
        path = f'{out}/{i:02d}.webp'
        im.resize((1600, 1600), Image.LANCZOS).save(path, 'WEBP', quality=84, method=6)
        total += os.path.getsize(path)
    print(f'{out}: {len(names)} images, {total // 1024} KB')


def pack(src, dst):
    im = Image.open(src).convert('RGBA')
    im = im.crop(im.getchannel('A').point(lambda v: 255 if v > 8 else 0).getbbox())
    im.thumbnail((1000, 900), Image.LANCZOS)
    im.save(dst, 'WEBP', quality=88, method=6)
    print(f'{dst}: {im.size}, {os.path.getsize(dst) // 1024} KB')


if __name__ == '__main__':
    if len(sys.argv) != 4 or sys.argv[1] not in ('gallery', 'pack'):
        sys.exit(__doc__)
    (gallery if sys.argv[1] == 'gallery' else pack)(sys.argv[2], sys.argv[3])
