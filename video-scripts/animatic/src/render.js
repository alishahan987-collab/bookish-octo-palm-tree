// usage: node render.js <outdir> <fps> [times...]   (times given => stills only)
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const dir = __dirname;
const out = process.argv[2], fps = +process.argv[3] || 30, stills = process.argv.slice(4).map(Number);
const TL = JSON.parse(fs.readFileSync(path.join(dir, 'timeline.json')));
(async () => {
  fs.mkdirSync(out, { recursive: true });
  const browser = await chromium.launch();
  const mk = async () => { const p = await browser.newPage({ viewport: { width: 540, height: 960 }, deviceScaleFactor: 2 });
    const errs = []; p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); }); p.errs = errs;
    await p.goto('file://' + path.join(dir, 'animatic.html')); await p.evaluate(tl => window.init(tl), TL); return p; };
  if (stills.length) { const p = await mk();
    for (const T of stills) { await p.evaluate(T => window.render(T), T); await p.screenshot({ path: path.join(out, `still_${T.toFixed(2)}.png`) }); }
    if (p.errs.length) console.log('ERRORS', [...new Set(p.errs)].slice(0, 10));
    await browser.close(); return; }
  const p0 = await mk(); fs.writeFileSync(path.join(dir, 'sfx.json'), JSON.stringify(await p0.evaluate(() => window.sfxList()))); await p0.close();
  const N = Math.ceil(TL.total * fps), W = 4; let done = 0;
  await Promise.all([...Array(W)].map(async (_, w) => { const p = await mk();
    for (let i = w; i < N; i += W) { await p.evaluate(T => window.render(T), i / fps);
      await p.screenshot({ path: path.join(out, `f${String(i).padStart(5, '0')}.jpg`), type: 'jpeg', quality: 92 });
      if (++done % 300 === 0) console.log(done, '/', N); }
    if (p.errs.length) console.log('ERRORS', [...new Set(p.errs)].slice(0, 10)); }));
  await browser.close(); console.log('frames', N);
})();
