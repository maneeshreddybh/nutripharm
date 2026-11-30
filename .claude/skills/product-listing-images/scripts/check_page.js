// Open each product popup on a page and check its images load.
// Serve the repo first:  python3 -m http.server 8765  (from the repo root, in the background)
// Usage: node check_page.js <page.html> [product-id ...] [--shots <dir>]
// With no ids, every product on the page is checked.
const { chromium } = require('playwright');
const args = process.argv.slice(2);
const page = args.shift();
const si = args.indexOf('--shots');
const shots = si >= 0 ? args.splice(si, 2)[1] : null;
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1440, height: 1000 } });
  const errs = [];
  p.on('pageerror', e => errs.push('JS ' + e.message));
  p.on('response', r => { if (r.status() >= 400 && r.url().includes('localhost')) errs.push(r.status() + ' ' + r.url()); });
  const base = 'http://localhost:8765/' + page;
  await p.goto(base, { waitUntil: 'networkidle' });
  // `products` is private to the page script, so read the ids from the file itself
  const src = require('fs').readFileSync(page, 'utf8').match(/var products = (\[.*?\]);\n/s);
  const ids = args.length ? args : JSON.parse(src[1]).map(x => x.id);
  let bad = 0;
  for (const id of ids) {
    await p.goto(base + '#' + id, { waitUntil: 'networkidle' });
    await p.waitForTimeout(1200);
    const st = await p.evaluate(async () => {
      const imgs = [...document.querySelectorAll('.modal-img img, #modal-img')];
      await Promise.all(imgs.map(i => (i.loading = 'eager', i.decode().catch(() => {}))));
      return { title: document.getElementById('modal-title').textContent,
               open: document.querySelector('.overlay.active') !== null,
               thumbs: document.querySelectorAll('#modal-thumbs button').length,
               broken: [...new Set(imgs.filter(i => !i.naturalWidth).map(i => i.getAttribute('src')))] };
    });
    if (!st.open || st.broken.length) bad++;
    console.log((st.open && !st.broken.length ? 'OK  ' : 'FAIL') + ' ' + id, JSON.stringify(st));
    if (shots) await p.screenshot({ path: `${shots}/${id}.png` });
  }
  console.log(errs.length ? 'errors: ' + JSON.stringify(errs) : 'no request or JS errors');
  await b.close();
  process.exit(bad || errs.length ? 1 : 0);
})();
