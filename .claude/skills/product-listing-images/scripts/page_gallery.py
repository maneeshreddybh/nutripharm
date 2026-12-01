#!/usr/bin/env python3
"""Manage product images on a product-category page (oral-sprays-2.html, effervescent.html, ...).

Every category page keeps its products in one line `var products = [...];` and shows
them in a popup (#modal-img). This tool edits that data and adds the image gallery.

  page_gallery.py list    <page.html>
  page_gallery.py enable  <page.html>                    add gallery markup/CSS/JS (idempotent)
  page_gallery.py set     <page.html> <product-id> <dir> gallery = <dir>/01.webp .. NN.webp
  page_gallery.py img     <page.html> <product-id> <path> main card/popup image
  page_gallery.py rename  <page.html> <product-id> <new name>

Paths are relative to the repo root, which is where the page and assets live.
"""
import json, os, re, sys

PRODUCTS_RE = re.compile(r'(var products = )(\[.*?\])(;\n)', re.S)


def load(page):
    s = open(page, encoding='utf-8').read()
    m = PRODUCTS_RE.search(s)
    if not m:
        sys.exit(f'{page}: no "var products = [...];" line found')
    return s, m, json.loads(m.group(2))


def save(page, s, m, products):
    # json.dumps with default separators reproduces the page's existing formatting
    s = s[:m.start(2)] + json.dumps(products, ensure_ascii=False) + s[m.end(2):]
    open(page, 'w', encoding='utf-8').write(s)


def find(products, pid):
    for p in products:
        if p['id'] == pid:
            return p
    sys.exit(f'no product with id "{pid}". ids: ' + ', '.join(p['id'] for p in products))


def scope_of(s):
    m = re.search(r'id="(vn-[a-z0-9-]+-page)"', s)
    if not m:
        sys.exit('page scope id (vn-...-page) not found')
    return '#' + m.group(1)


def rep(s, old, new, what):
    if s.count(old) != 1:
        sys.exit(f'cannot add gallery: expected exactly one {what}, found {s.count(old)}')
    return s.replace(old, new)


def enable(page):
    s = open(page, encoding='utf-8').read()
    if 'id="modal-gallery"' in s:
        print(f'{page}: gallery already enabled')
        return
    sc = scope_of(s)
    s = rep(s, '      <div class="modal-img"><img decoding="async" id="modal-img" src="" alt=""></div>\n',
'''      <div class="modal-img" id="modal-gallery">
        <div class="modal-main">
          <button type="button" class="g-nav g-prev" id="g-prev" aria-label="Previous image">&#8249;</button>
          <img decoding="async" id="modal-img" src="" alt="">
          <button type="button" class="g-nav g-next" id="g-next" aria-label="Next image">&#8250;</button>
        </div>
        <div class="modal-thumbs" id="modal-thumbs" role="list"></div>
      </div>
''', 'modal image block')
    css = '''  /* ---------- product popup gallery (products with a "gallery" list) ---------- */
  SC .modal-img{flex-direction:column;gap:14px;}
  SC .modal-main{position:relative;width:100%;display:flex;align-items:center;justify-content:center;}
  SC .g-nav{display:none;position:absolute;top:50%;transform:translateY(-50%);width:36px;height:36px;border-radius:50%;
    border:1px solid var(--line);background:rgba(255,255,255,.92);color:var(--ink);font-size:22px;line-height:1;cursor:pointer;
    align-items:center;justify-content:center;padding:0 0 3px;}
  SC .g-nav:hover{background:var(--ink);color:#fff;}
  SC .g-prev{left:0;}
  SC .g-next{right:0;}
  SC .modal-img.has-gallery .g-nav{display:flex;}
  SC .modal-img.has-gallery .modal-main img{border-radius:6px;}
  SC .modal-thumbs{display:none;grid-template-columns:repeat(4,1fr);gap:8px;width:100%;}
  SC .modal-img.has-gallery .modal-thumbs{display:grid;}
  SC .modal-thumbs button{padding:0;border:2px solid transparent;border-radius:6px;background:#fff;cursor:pointer;
    overflow:hidden;aspect-ratio:1;opacity:.75;transition:opacity .2s,border-color .2s;}
  SC .modal-thumbs button:hover{opacity:1;}
  SC .modal-thumbs button.active{border-color:var(--ink);opacity:1;}
  SC .modal-thumbs img{width:100%;height:100%;object-fit:cover;display:block;}
'''.replace('SC', sc)
    anchor = f'  {sc} .modal-info{{padding:40px 36px;}}\n'
    s = rep(s, anchor, css + anchor, '.modal-info CSS rule')
    # pages either set p.img directly or pass it through popupImg() (cropped popup images)
    for src in ('p.img', 'popupImg(p.img)'):
        a = f"    document.getElementById('modal-img').src = {src};\n    document.getElementById('modal-img').alt = p.name;\n"
        if s.count(a) == 1:
            s = s.replace(a, "    setGallery(p);\n")
            break
    else:
        sys.exit('cannot add gallery: expected exactly one modal-img assignment in openProductModal')
    s = rep(s, "  function openProductModal(id){", """  // ---- product image gallery ----
  var galleryImgs = [], galleryIdx = 0, galleryName = '';
  function showGalleryImg(i){
    if(!galleryImgs.length) return;
    galleryIdx = (i + galleryImgs.length) % galleryImgs.length;
    var main = document.getElementById('modal-img');
    main.src = galleryImgs[galleryIdx];
    main.alt = galleryName + (galleryImgs.length > 1 ? ' – image ' + (galleryIdx + 1) + ' of ' + galleryImgs.length : '');
    var thumbs = document.querySelectorAll('#modal-thumbs button');
    for(var k = 0; k < thumbs.length; k++){
      thumbs[k].classList.toggle('active', k === galleryIdx);
      thumbs[k].setAttribute('aria-current', k === galleryIdx ? 'true' : 'false');
    }
  }
  function setGallery(p){
    var wrap = document.getElementById('modal-gallery');
    var thumbs = document.getElementById('modal-thumbs');
    galleryName = p.name;
    galleryImgs = (p.gallery && p.gallery.length) ? p.gallery.slice() : [typeof popupImg === 'function' ? popupImg(p.img) : p.img];
    wrap.classList.toggle('has-gallery', galleryImgs.length > 1);
    thumbs.innerHTML = galleryImgs.length > 1 ? galleryImgs.map(function(src, i){
      return '<button type="button" role="listitem" data-i="'+i+'" aria-label="Show image '+(i+1)+'">'+
             '<img src="'+src+'" alt="" loading="lazy" decoding="async"></button>';
    }).join('') : '';
    showGalleryImg(0);
  }
  document.getElementById('modal-thumbs').addEventListener('click', function(e){
    var b = e.target.closest('button[data-i]');
    if(b) showGalleryImg(parseInt(b.getAttribute('data-i'), 10));
  });
  document.getElementById('g-prev').addEventListener('click', function(){ showGalleryImg(galleryIdx - 1); });
  document.getElementById('g-next').addEventListener('click', function(){ showGalleryImg(galleryIdx + 1); });
  document.addEventListener('keydown', function(e){
    if(!productOverlay.classList.contains('active') || galleryImgs.length < 2) return;
    if(e.key === 'ArrowLeft') showGalleryImg(galleryIdx - 1);
    if(e.key === 'ArrowRight') showGalleryImg(galleryIdx + 1);
  });

  function openProductModal(id){""", 'openProductModal function')
    if 'var productOverlay' not in s:
        sys.exit('page has no productOverlay variable; adapt the keydown handler by hand')
    open(page, 'w', encoding='utf-8').write(s)
    print(f'{page}: gallery enabled (scope {sc})')


def main(a):
    if len(a) < 2:
        sys.exit(__doc__)
    cmd, page = a[0], a[1]
    if cmd == 'enable':
        return enable(page)
    s, m, P = load(page)
    if cmd == 'list':
        for p in P:
            print(f"{p['id']:28} {p['name']:36} img={p.get('img')}  gallery={len(p.get('gallery') or [])}")
        return
    p = find(P, a[2])
    if cmd == 'set':
        d = a[3].rstrip('/')
        files = sorted(f for f in os.listdir(d) if re.fullmatch(r'\d\d\.webp', f))
        if not files:
            sys.exit(f'no NN.webp files in {d}')
        p['gallery'] = [f'{d}/{f}' for f in files]
    elif cmd == 'img':
        if not os.path.exists(a[3]):
            sys.exit(f'{a[3]} does not exist')
        p['img'] = a[3]
    elif cmd == 'rename':
        p['name'] = a[3]
    else:
        sys.exit(__doc__)
    save(page, s, m, P)
    print(f"{page}: {cmd} {p['id']} ok")


if __name__ == '__main__':
    main(sys.argv[1:])
