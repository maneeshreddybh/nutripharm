// Draws a white HDPE tablet bottle (ribbed white cap, coloured wrap-around label) for each SKU
// in bottles.js and writes product-images/<folder>/assets/product.png (transparent, cropped).
// Usage: node render_bottles.js [id ...]      (no ids = all)
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const DIR = __dirname;
const SKUS = require('./bottles.js');

// reuse the listing-kit icon set (48x48 stroke paths)
const kit = fs.readFileSync(path.join(DIR, '..', 'listing-kit', 'kit.js'), 'utf8');
const I = eval('(' + kit.slice(kit.indexOf('const I = {') + 10, kit.indexOf('const icon =')).trim().replace(/;\s*$/, '') + ')');
const LOGO = 'data:image/png;base64,' + fs.readFileSync(path.join(DIR, 'logo.png')).toString('base64');

const W = 900, H = 1300;
// geometry
const BX0 = 130, BX1 = 770, BY0 = 330, BY1 = 1250;          // body
const CX0 = 200, CX1 = 700, CY0 = 40, CY1 = 255;             // cap
const LY0 = 450, LY1 = 1130;                                 // label

function bottleSVG(s) {
  const ribs = [];
  for (let x = CX0 + 8; x < CX1 - 4; x += 11) ribs.push(`<rect x="${x}" y="${CY0 + 22}" width="5" height="${CY1 - CY0 - 52}" rx="2.5" fill="url(#rib)"/>`);
  const nL = CX0 + 30, nR = CX1 - 30, nY = BY0 - 40;
  const body = `M${BX0} ${BY0 + 110} C${BX0} ${BY0 + 5} ${nL - 40} ${nY + 12} ${nL} ${nY} L${nR} ${nY} C${nR + 40} ${nY + 12} ${BX1} ${BY0 + 5} ${BX1} ${BY0 + 110} L${BX1} ${BY1 - 50} Q${BX1} ${BY1} ${BX1 - 60} ${BY1} L${BX0 + 60} ${BY1} Q${BX0} ${BY1} ${BX0} ${BY1 - 50} Z`;
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}">
  <defs>
    <linearGradient id="cyl" x1="0" x2="1">
      <stop offset="0" stop-color="#c9ccd2"/><stop offset=".08" stop-color="#e9ebee"/><stop offset=".22" stop-color="#ffffff"/>
      <stop offset=".3" stop-color="#fbfbfc"/><stop offset=".62" stop-color="#f1f2f4"/><stop offset=".9" stop-color="#d9dce1"/><stop offset="1" stop-color="#b9bdc5"/>
    </linearGradient>
    <linearGradient id="capg" x1="0" x2="1">
      <stop offset="0" stop-color="#cfd2d7"/><stop offset=".12" stop-color="#f2f3f5"/><stop offset=".3" stop-color="#ffffff"/>
      <stop offset=".7" stop-color="#eef0f2"/><stop offset=".92" stop-color="#d6d9de"/><stop offset="1" stop-color="#bfc3ca"/>
    </linearGradient>
    <linearGradient id="rib" x1="0" x2="1"><stop offset="0" stop-color="#000" stop-opacity=".05"/><stop offset=".5" stop-color="#fff" stop-opacity=".7"/><stop offset="1" stop-color="#000" stop-opacity=".04"/></linearGradient>
    <linearGradient id="shade" x1="0" x2="1">
      <stop offset="0" stop-color="#000" stop-opacity=".38"/><stop offset=".1" stop-color="#000" stop-opacity=".12"/><stop offset=".22" stop-color="#fff" stop-opacity=".16"/>
      <stop offset=".3" stop-color="#fff" stop-opacity=".05"/><stop offset=".6" stop-color="#000" stop-opacity="0"/><stop offset=".88" stop-color="#000" stop-opacity=".16"/><stop offset="1" stop-color="#000" stop-opacity=".42"/>
    </linearGradient>
    <linearGradient id="lab" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="${s.a}"/><stop offset="1" stop-color="${s.b}"/></linearGradient>
    <clipPath id="bodyclip"><path d="${body}"/></clipPath>
  </defs>
  <!-- neck -->
  <rect x="${CX0 + 30}" y="${CY1 - 10}" width="${CX1 - CX0 - 60}" height="${BY0 - CY1}" fill="url(#cyl)"/>
  <rect x="${CX0 + 30}" y="${CY1 + 22}" width="${CX1 - CX0 - 60}" height="10" fill="#000" opacity=".05"/>
  <!-- body -->
  <path d="${body}" fill="url(#cyl)"/>
  <g clip-path="url(#bodyclip)">
    <ellipse cx="${(BX0 + BX1) / 2}" cy="${BY0 + 10}" rx="${(BX1 - BX0) / 2}" ry="40" fill="#fff" opacity=".55"/>
    <rect x="${BX0 + 135}" y="${BY0 + 20}" width="34" height="${BY1 - BY0 - 70}" rx="17" fill="#fff" opacity=".5"/>
  </g>
  <!-- cap -->
  <rect x="${CX0}" y="${CY0}" width="${CX1 - CX0}" height="${CY1 - CY0}" rx="22" fill="url(#capg)"/>
  ${ribs.join('')}
  <rect x="${CX0}" y="${CY0}" width="${CX1 - CX0}" height="22" rx="14" fill="#fff"/>
  <rect x="${CX0}" y="${CY0 + 16}" width="${CX1 - CX0}" height="6" fill="#000" opacity=".05"/>
  <rect x="${CX0 - 6}" y="${CY1 - 30}" width="${CX1 - CX0 + 12}" height="30" rx="10" fill="url(#capg)"/>
  <rect x="${CX0 - 6}" y="${CY1 - 30}" width="${CX1 - CX0 + 12}" height="3" fill="#000" opacity=".08"/>
  <rect x="${CX0}" y="${CY0}" width="${CX1 - CX0}" height="${CY1 - CY0}" rx="22" fill="url(#shade)" opacity=".32"/>
  <!-- bottom shade -->
  <g clip-path="url(#bodyclip)"><rect x="${BX0}" y="${BY1 - 40}" width="${BX1 - BX0}" height="40" fill="#000" opacity=".06"/></g>
  </svg>`;
}

function page(s) {
  const lw = BX1 - BX0, lh = LY1 - LY0;
  const name = s.name.length > 9 ? 104 : 124;
  return `<!doctype html><html><head><meta charset="utf-8"><style>
  *{margin:0;padding:0;box-sizing:border-box}
  html,body{background:transparent}
  #b{position:relative;width:${W}px;height:${H}px;font-family:"Inter","Montserrat",sans-serif}
  #b>svg{position:absolute;inset:0}
  #lab{position:absolute;left:${BX0}px;top:${LY0}px;width:${lw}px;height:${lh}px;overflow:hidden;background:#fff}
  .top{height:150px;display:flex;align-items:center;justify-content:center;background:#fff}
  .top img{height:104px}
  .panel{position:absolute;left:0;right:0;top:150px;bottom:0;background:linear-gradient(150deg,${s.a} 0%,${s.b} 100%);color:#fff;text-align:center;padding-top:34px}
  .panel:before{content:"";position:absolute;inset:0;background:radial-gradient(circle at 78% 8%,rgba(255,255,255,.28),rgba(255,255,255,0) 45%),radial-gradient(circle at 10% 100%,rgba(0,0,0,.18),rgba(0,0,0,0) 55%)}
  .wave{position:absolute;left:-2px;right:-2px;top:142px;height:40px}
  .ic{position:relative;width:96px;height:96px;margin:0 auto;border-radius:50%;border:3px solid rgba(255,255,255,.85);display:grid;place-items:center}
  .ic svg{width:54px;height:54px;stroke:#fff;fill:none;stroke-width:2.4;stroke-linecap:round;stroke-linejoin:round}
  .nm{position:relative;font-size:${name}px;font-weight:900;letter-spacing:-.02em;line-height:1;margin-top:14px;text-shadow:0 4px 18px rgba(0,0,0,.18)}
  .sb{position:relative;font-size:30px;font-weight:700;letter-spacing:.12em;text-transform:uppercase;margin-top:16px;opacity:.95}
  .ln{position:relative;width:90px;height:3px;background:rgba(255,255,255,.7);margin:20px auto}
  .ing{position:relative;font-size:22px;font-weight:600;line-height:1.4;padding:0 58px;opacity:.95}
  .ft{position:absolute;left:0;right:0;bottom:0;height:84px;background:rgba(0,0,0,.18);display:flex;align-items:center;justify-content:center;gap:22px;font-weight:800;font-size:28px;letter-spacing:.14em;text-transform:uppercase}
  .ft i{width:7px;height:7px;border-radius:50%;background:#fff;display:block;opacity:.8}
  .ft span{font-weight:600;opacity:.9;font-size:22px}
  #shade{position:absolute;left:${BX0}px;top:${LY0}px;width:${lw}px;height:${lh}px;
    background:linear-gradient(90deg,rgba(0,0,0,.36) 0%,rgba(0,0,0,.1) 8%,rgba(255,255,255,.14) 20%,rgba(255,255,255,.24) 24%,rgba(255,255,255,.04) 30%,rgba(0,0,0,0) 58%,rgba(0,0,0,.12) 86%,rgba(0,0,0,.38) 100%)}
  #edge{position:absolute;left:${BX0}px;width:${lw}px;height:2px;background:rgba(0,0,0,.12)}
  </style></head><body><div id="b">${bottleSVG(s)}
  <div id="lab">
    <div class="top"><img src="${LOGO}"></div>
    <div class="panel">
      <div class="ic"><svg viewBox="0 0 48 48">${I[s.icon]}</svg></div>
      <div class="nm">${s.name}</div>
      <div class="sb">${s.sub}</div>
      <div class="ln"></div>
      <div class="ing">${s.ingr}</div>
      <div class="ft">${s.count} ${s.unit || 'Tablets'} <i></i> <span>Dietary Supplement</span></div>
    </div>
  </div>
  <div id="shade"></div><div id="edge" style="top:${LY0}px"></div><div id="edge" style="top:${LY1 - 2}px"></div>
  </div></body></html>`;
}

(async () => {
  const want = process.argv.slice(2);
  const list = want.length ? SKUS.filter(s => want.includes(s.id)) : SKUS;
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 2 });
  for (const s of list) {
    await p.setContent(page(s));
    await p.evaluate(() => Promise.all([...document.images].map(i => i.decode().catch(() => {}))));
    await p.evaluate(() => { const n = document.querySelector('.nm'); let f = parseFloat(getComputedStyle(n).fontSize);
      n.style.whiteSpace = 'nowrap'; n.style.display = 'inline-block';
      while (n.scrollWidth > 580 && f > 60) { f -= 2; n.style.fontSize = f + 'px'; } n.style.display = 'block'; });
    const dir = path.join(DIR, '..', s.folder, 'assets');
    fs.mkdirSync(dir, { recursive: true });
    await (await p.$('#b')).screenshot({ path: path.join(dir, 'product.png'), omitBackground: true });
    console.log('bottle', s.id, '->', path.relative(path.join(DIR, '..'), dir));
  }
  await b.close();
})();
