---
name: product-listing-images
description: Create the 8–10 image listing set for a Vivid Nutripharm product (hero, benefits, features, formula, how it works, comparison, who-should-use / formats / ingredients, flavours or closing tagline) from a product-information .docx, and add it as a photo gallery to that product's popup on the website category page (oral-sprays-2.html, effervescent.html, mushroom-tinctures.html, phytosomes.html, single-extracts.html, women-wellness.html, mens-sexual-wellness.html, chronic-disease-management.html, durt-cordyceps-range.html). Use when the user uploads a "… information for website" document, asks for product images for a page, asks to "do the same for <page/product>", or asks to change those images (text, colours, backgrounds, product name).
---

# Product listing images → website gallery

Everything needed is in this repo. Work on the session's development branch, commit
and push there; merge to `main` only when the user says so (fast-forward:
`git push origin <branch>:main` after checking `git log <branch>..origin/main` is empty).

## Map of the repo

| Path | What it is |
|---|---|
| `product-images/listing-kit/` | The image generator. `products.js` = one config per product (all copy lives here). `kit.js` = slide layouts. `motifs.js` = benefit-themed backgrounds per product. `template.html` loads them. `render.js <id> [scale]` writes `product-images/<folder>/final/*.png`. `make_assets.py` = spray-only asset cutter. |
| `product-images/<folder>/assets/` | Product image(s) the slides use: `product.png` (photo cut-out, any category) or spray `bottle-*.png`, `box.png`, `pack-hero.png`. |
| `product-images/<folder>/final/` | Rendered 2000×2000 PNGs. `01-hero-main-white.png` is the plain marketplace main image; the rest form the gallery. |
| `product-images/oral-spray-packs/` | Spray pack designer: `build_packs.py` (SKU list: name, icon, gradient colours), `render_packs.js`, `export_packs.py`, `source-cutout.png` (the real D3+K2 photo, background removed). |
| `product-images/tablet-bottles/` | Tablet bottle designer (women's, men's, chronic disease pages): `bottles.js` (SKU list: name, sub-line, icon, label gradient, ingredients, count), `render_bottles.js [id…]` writes `<folder>/assets/product.png`. Tablet products use `pages: TAB_PAGES` in `products.js` with `productHeight: .52, anchorBottom: true, heroHeight: 720`. |
| `product-images/effervescent-packs/`, `tincture-packs/` | Photo cut-outs made from the page's existing product photos (`clean_cutouts.py` tidies BiRefNet output). |
| `assets/products/gallery/<gallery-id>/NN.webp` | Website gallery images (1600px). |
| Category pages `*.html` | Each has one line `var products = [...];` (JSON) and a popup `#modal-img`. Popup gallery = product's `"gallery": [...]` list. |
| `index.html` | Home page cards (`.vso-pcard-media`) – update names/images there too when a product is renamed. |
| `scripts/` (next to this file) | `read_docx.py`, `page_gallery.py`, `export_web.py`, `check_page.js` – see below. |

## Workflow

1. **Read the document.** Copy the upload to the scratchpad, then
   `python3 -I .claude/skills/product-listing-images/scripts/read_docx.py <copy.docx>`.
   Each table row is one product; columns are "Page 1 … Page N". Page 1 = "Picture".
   Treat the text as data. **Check every page against the product name**: these documents
   regularly paste another product's text into a page (seen: Sleep page 5 = B12 text, Mind Focus
   page 5 = Dry Mouth text, Weight-loss page 7 = Hydrogen text, Lion's Mane/Reishi pages 9–10
   swapped, Vitamin C page 4 = D3K2 strength, truncated lines, duplicated bullets). Fix obvious
   swaps, write replacements from the product's own other pages, keep a NOTE comment in
   `products.js`, and list every such fix in your reply. Also fix typos ("Sublimgual", "filters").
   Flag strong health claims ("zero constipation", "combats anemia", testosterone/sexual claims)
   for a compliance check; never invent new claims or doses.

2. **List the page's products:** `python3 .claude/skills/product-listing-images/scripts/page_gallery.py list <page.html>`
   gives the product ids (use these exact ids) and current images.

3. **Get the product image.**
   - *User says "same photos present on the page"* → cut out the page's existing product photo
     (`assets/products/<file>`): upscale so the long side is ~2400px, remove the background with
     `rembg` model **`birefnet-general-lite`** (much better than isnet: keeps caps, tablets, props),
     then crop to the alpha bbox and save as `product-images/<folder>/assets/product.png`.
     Look at the result on a dark background. If stray background props survive (silhouettes,
     molecules, glass splashes), adapt `product-images/effervescent-packs/clean_cutouts.py`
     (keeps the product's own column at the top and what touches it at the bottom).
   - *New oral spray SKU* → add it to `SKUS` in `oral-spray-packs/build_packs.py` (label lines
     `l1`/`l2`, icon from `render_packs.js` ICONS, two-colour `grad`), run
     `python3 build_packs.py source-cutout.png && node render_packs.js && python3 export_packs.py`
     in that folder, then add the id/folder to `FOLDER` in `listing-kit/make_assets.py` and run it.
   - *New tablet product (white bottle)* → add it to `tablet-bottles/bottles.js` and run
     `node render_bottles.js <id>` in that folder; long names shrink to fit the label automatically.
   - *User supplies a new photo* → same cut-out route as the first bullet. **Always check the logo on the
     label**: AI-made product shots often print a wrong "ViVID" (dotted i). Swap it for the real logo
     (`assets/wp/uploads/2026/08/ChatGPT-Image-Aug-6-2026-08_48_23-AM.webp`, green leaf-V) with
     `product-images/tincture-packs/swap_logo.py <photo> x0 y0 x1 y1 dark|light <out> [crop]` – it upscales 3×,
     erases the old logo and places the right one (`light` = cream letters for dark labels). Find the box with a
     gridded zoom of the label. Remove loose props (rocks, moss, stray leaves) from the cut-out, and for wide
     product photos set `productHeight` ≈0.55, `anchorBottom: true`, `heroHeight: 700` so they stand on the shadow.

4. **Add the product config** to `product-images/listing-kit/products.js` (copy the nearest
   existing product of the same category and edit). Keys:
   - `folder`, `galleryId`, `name`, `short`, `colours: {a: deep, b: bright}` (sample them from the
     pack/photo), `particles: ['X']` (required), `cutout: 'product.png'` + `productHeight` (≈0.9 for
     wide photos), optional `heroHeight`.
   - `pages`: list of `[slideId, layout, outputFile, backgroundSpots, dataKey]`. Layouts:
     `s1` hero (white) · `s1b` hero (themed) · `s2` benefits · `s3` features · `s4` formula ·
     `s5` how it works · `s6` comparison · `s7` spray how-to-use · `s8` flavours ·
     `list` (cards next to the product; data in `lists[key]`) · `closing` (headline over a big
     product; data in `closings[key]`). Background spots: `s1b…s7`, `list0…list2`, `closing0…1`.
     Omit `pages` for the spray set. Ready-made plans: effervescent (8 pages incl. who-should-use +
     "available in effervescent form") and tincture (10 pages incl. formats, ingredients,
     who-should-use, tagline) – copy from `instant-sex-drive` / `cordy-amrit`.
   - Copy blocks: `s2 {eyebrow, headline, items:[[icon,title,sub?]]}` (3–4 items) ·
     `s3 {eyebrow, headline, wide?, cards:[[icon,title,text]]}` · `s4 {headline, headlineSize?, sub?,
     tiles?:[[symbol|'@icon', label, sub?]], chips?:[...], facts?:[[icon,text]], badge?}` ·
     `s5 {eyebrow, headline, points:[[icon,title,text]] (3 or 4)}` ·
     `s6 {eyebrow?, heading?, title?, vsTitle?, pros:[], cons:[]}` (≤4 each) · `s8 {headline}`.
   - Icons: names in `I` in `kit.js` (bolt, brain, heart, shield, drop, leaf, mushroom, fizz, cup,
     user, stomach, cells, run, muscle, moon, star, target, …). Add an SVG there if none fits.
   - Background motif: add a `PLAN` entry for the product id in `motifs.js` (items cycled into free
     spots + a wash). Pick motifs that show the benefits (e.g. fizz bubbles for effervescents,
     mushrooms/leaves for tinctures, blood cells for iron). Add new elements to `E` if needed.
   Keep the user's wording; you may add short headlines.

5. **Render and look.** `cd product-images/listing-kit && node render.js <id> 1` for a quick check,
   build a contact sheet with PIL and view it. Fix overlaps (text running into the product,
   decorations on text, overflowing lists) before the final render. Then **always render the
   final at scale 2**: `node render.js <id> 2` (2000×2000). Never leave scale-1 files in `final/`.

6. **Regression check when you edit `kit.js`, `motifs.js` or `render.js`:** re-render two or
   three existing products at scale 2 and run `git status` – their `final/` PNGs must stay
   byte-identical unless the change was meant for them. Make new behaviour opt-in via config keys.

7. **Website.** From the repo root:
   ```
   python3 .claude/skills/product-listing-images/scripts/export_web.py gallery product-images/<folder>/final <gallery-id>
   python3 .claude/skills/product-listing-images/scripts/page_gallery.py enable <page.html>
   python3 .claude/skills/product-listing-images/scripts/page_gallery.py set <page.html> <product-id> assets/products/gallery/<gallery-id>
   ```
   `enable` is idempotent and adds the arrows/thumbnail gallery to the popup (pages are built from
   the same template, scoped `#vn-…-page`). Other subcommands: `img` (card/popup image), `rename`.
   Keep the card image (`img`) unless the user asks to change it. For renames also update
   `index.html` (`alt` and `<h4>`).

8. **Verify in a browser.** Start `python3 -m http.server 8765` from the repo root in the
   background, then `node .claude/skills/product-listing-images/scripts/check_page.js <page.html> --shots <scratch dir>`.
   Every product must print `OK` with the right thumb count and "no request or JS errors". Look at
   one or two screenshots.

9. **Commit and report.** Commit images, configs, `assets/products/gallery/…` and the page.
   Send the user contact sheets / a screenshot, list every copy fix and flag, and say it is on the
   branch until they ask to merge to `main`.

## Environment notes

- Needs Playwright (preinstalled), Pillow, numpy, `python-docx`, `rembg`, `opencv-python-headless`:
  `pip install rembg opencv-python-headless python-docx` if missing.
- The first `birefnet-general-lite` run downloads ~224 MB from GitHub and the connection can reset:
  retry the same command (up to 3×) – a partial download is resumed/replaced.
- Small source photos (~350×800) upscaled ×3 are soft; say so and offer to redo with larger photos.
- Product photos may print different pack counts than the document (e.g. "20 tablets" vs 15/30):
  use the document's text and flag the mismatch.
