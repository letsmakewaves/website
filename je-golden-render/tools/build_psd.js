// Build a layered PSD from a flyer SVG: the background and the 3D chrome headline are image layers;
// every piece of text is a real, editable Photoshop type layer (font, size, tracking, colour, alignment set).
// usage: NODE_PATH=<dir with ag-psd + pngjs> node build_psd.js FLYER.svg OUT.psd
const { chromium } = require('playwright');
const { writePsdBuffer } = require('ag-psd');
const { PNG } = require('pngjs');
const fs = require('fs'); const path = require('path');
const [svgPath, outPath] = process.argv.slice(2);
const S = 2; // 1760x2200 layout -> 3520x4400 document

const PS_FONT = (family, weight) => {
  family = family.replace(/["']/g, '').split(',')[0].trim();
  if (family === 'Cinzel') return { 400: 'Cinzel-Regular', 500: 'Cinzel-Medium', 600: 'Cinzel-SemiBold', 700: 'Cinzel-Bold' }[weight] || 'Cinzel-Regular';
  if (family === 'Prida65') return 'Prida65';
  if (family === 'Times New Roman') return weight >= 700 ? 'TimesNewRomanPS-BoldMT' : 'TimesNewRomanPSMT';
  return family;
};
const hex = h => ({ r: parseInt(h.slice(1, 3), 16), g: parseInt(h.slice(3, 5), 16), b: parseInt(h.slice(5, 7), 16) });
const INK = '#3A3E45'; // solid stand-in for the graphite gradient used in the SVG

function crop(png) { // -> {left, top, imageData} trimmed to non-transparent pixels
  const { width: w, height: h, data } = png;
  let x0 = w, y0 = h, x1 = -1, y1 = -1;
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) if (data[(y * w + x) * 4 + 3]) {
    if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y;
  }
  if (x1 < 0) return null;
  const cw = x1 - x0 + 1, ch = y1 - y0 + 1, out = new Uint8ClampedArray(cw * ch * 4);
  for (let y = 0; y < ch; y++) out.set(data.subarray(((y0 + y) * w + x0) * 4, ((y0 + y) * w + x1 + 1) * 4), y * cw * 4);
  return { left: x0, top: y0, imageData: { width: cw, height: ch, data: out } };
}

(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1760, height: 2200 }, deviceScaleFactor: S });
  await p.goto('file://' + path.resolve(svgPath)); await p.waitForTimeout(2500);
  const full = PNG.sync.read(await p.screenshot());

  // describe every element we turn into a layer
  const items = await p.evaluate(() => {
    const els = [...document.querySelectorAll('#key-visual, #anniversary-3d, text, rect')];
    return els.map((e, i) => {
      e.dataset.layerIdx = i;
      const cs = getComputedStyle(e);
      const d = { i, tag: e.tagName, id: e.id || '' };
      if (e.tagName === 'text') {
        const m = e.getCTM(), x = +e.getAttribute('x'), y = +e.getAttribute('y');
        Object.assign(d, {
          text: e.textContent.replace(/\s+/g, ' ').trim(),
          x: m.a * x + m.c * y + m.e, y: m.b * x + m.d * y + m.f,
          family: cs.fontFamily, weight: +cs.fontWeight, size: parseFloat(cs.fontSize),
          ls: parseFloat(e.getAttribute('letter-spacing') || e.closest('[letter-spacing]')?.getAttribute('letter-spacing') || 0),
          anchor: cs.textAnchor, fill: e.closest('[fill]').getAttribute('fill'),
        });
      }
      return d;
    });
  });
  // raster of each element on its own (preview pixels for the layer)
  async function solo(i) {
    await p.evaluate(i => {
      document.querySelectorAll('svg *').forEach(e => e.style.visibility = 'hidden');
      const t = document.querySelector(`[data-layer-idx="${i}"]`);
      [t, ...t.querySelectorAll('*')].forEach(x => x.style.visibility = 'visible');
    }, i);
    return crop(PNG.sync.read(await p.screenshot({ omitBackground: true })));
  }

  const bg = [], art = [], lines = [], texts = [];
  for (const it of items) {
    const r = await solo(it.i); if (!r) continue;
    if (it.id === 'key-visual') { bg.push({ name: 'Background', ...r }); continue; }
    if (it.id === 'anniversary-3d') { art.push({ name: '1ST YEAR ANNIVERSARY (3D chrome render)', ...r }); continue; }
    if (it.tag === 'rect') { lines.push({ name: `Line ${lines.length + 1}`, ...r }); continue; }
    const color = (it.fill || '').startsWith('#') ? it.fill : INK;
    texts.push({
      name: it.text, left: r.left, top: r.top, imageData: r.imageData,
      text: {
        text: it.text,
        transform: [1, 0, 0, 1, it.x * S, it.y * S],
        antiAlias: 'smooth',
        style: { font: { name: PS_FONT(it.family, it.weight) }, fontSize: it.size * S, tracking: Math.round(it.ls / it.size * 1000), fillColor: hex(color) },
        paragraphStyle: { justification: it.anchor === 'middle' ? 'center' : it.anchor === 'end' ? 'right' : 'left' },
      },
    });
  }
  await b.close();
  // editable stand-in for the 3D headline (hidden): same words in Cinzel Bold, sized to the render
  for (const a of art) {
    const w = a.imageData.width, h = a.imageData.height, size = Math.round(h / 1.85);
    texts.unshift({
      name: '1ST YEAR ANNIVERSARY (editable text, hidden)', hidden: true,
      text: {
        text: '1ST YEAR\rANNIVERSARY', transform: [1, 0, 0, 1, a.left + w / 2, a.top + h - Math.round(1.15 * size) - Math.round(0.03 * h)],
        antiAlias: 'smooth',
        style: { font: { name: 'Cinzel-Bold' }, fontSize: size, leading: Math.round(1.15 * size), tracking: 200, fillColor: hex('#9AA1AB') },
        paragraphStyle: { justification: 'center' },
      },
    });
  }

  const psd = {
    width: full.width, height: full.height,
    imageData: { width: full.width, height: full.height, data: new Uint8ClampedArray(full.data) },
    children: [
      ...bg,
      ...art,
      { name: 'Lines', opened: true, children: lines },
      { name: 'Text (editable)', opened: true, children: texts },
    ],
  };
  fs.writeFileSync(outPath, Buffer.from(writePsdBuffer(psd, { generateThumbnail: false, invalidateTextLayers: true })));
  console.log('saved', outPath, (fs.statSync(outPath).size / 1048576).toFixed(1) + ' MB');
  texts.forEach(t => console.log(' text:', t.text.text, '|', t.text.style.font.name, t.text.style.fontSize, 'tracking', t.text.style.tracking));
})();
