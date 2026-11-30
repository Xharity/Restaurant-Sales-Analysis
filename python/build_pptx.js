// Build report/executive_brief.pptx from report/brief_content.json (written by build_brief.py).
// Every text box, KPI card and table is native and editable; charts are the validated chart images.
// Run: node python/build_pptx.js  (apply_theme.js writes the colour theme into the file)
const path = require("path");
const fs = require("fs");
const pptxgen = require("pptxgenjs");
const sharp = require("sharp");
const { applyTheme } = require(process.env.PPTX_SKILL ? process.env.PPTX_SKILL + "/scripts/apply_theme.js" : "./apply_theme.js");

const ROOT = path.resolve(__dirname, "..");
const D = JSON.parse(fs.readFileSync(path.join(ROOT, "report", "brief_content.json"), "utf8"));
const C = { basil: "2F5233", sage: "A9C29F", band: "E3ECDF", line: "D5E2CF", tint: "F1F6EF", tomato: "C8432F",
            tomatoTint: "FBEAE6", tomatoInk: "A3321F", ink: "1F2A1F", sub: "3F4B3D", white: "FFFFFF", iconAlert: "F6D5CD" };
const HEAD = "Cambria", BODY = "Calibri";
const THEME = { name: "Restaurant basil", headFontFace: HEAD, bodyFontFace: BODY,
  colors: { dk1: C.ink, lt1: C.white, dk2: C.basil, lt2: C.band, accent1: C.basil, accent2: C.sage, accent3: C.tomato,
            accent4: "6E8F62", accent5: C.line, accent6: C.sub, hlink: C.basil, folHlink: C.sub } };

const PW = 16, PH = 14.4, MX = 0.6, CW = PW - 2 * MX;

async function iconPng(name, color) {
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="256" height="256" fill="none" stroke="#${color}" ` +
              `stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">${D.icons[name]}</svg>`;
  const buf = await sharp(Buffer.from(svg)).png().toBuffer();
  return "image/png;base64," + buf.toString("base64");
}

function text(slide, t, o) {
  slide.addText(t, Object.assign({ isTextBox: true, margin: 0, fontFace: BODY, color: C.ink, valign: "top" }, o));
}

function bandAndTitle(slide, pg, h) {
  slide.addShape("rect", { x: 0, y: 0, w: PW, h, fill: { color: C.band }, line: { type: "none" }, objectName: "Top band" });
  text(slide, pg.where, { x: MX, y: 0.38, w: 8, h: 0.3, fontSize: 11, bold: true, color: C.basil });
  text(slide, [{ text: "Prepared by ", options: {} }, { text: "Charity Umoh", options: { bold: true, breakLine: true } },
               { text: "Business Analyst, Business Intelligence" }],
       { x: PW - MX - 4, y: 0.38, w: 4, h: 0.5, fontSize: 11, align: "right" });
  text(slide, pg.title, { x: MX, y: 0.92, w: 14, h: 1.05, fontFace: HEAD, fontSize: 28, bold: true, valign: "middle", objectName: "Headline" });
}

async function kpiRow(slide, kpis, y) {
  const gap = 0.12, w = (CW - gap * 5) / 6, h = 1.15;
  for (let i = 0; i < kpis.length; i++) {
    const k = kpis[i], x = MX + i * (w + gap);
    slide.addShape("roundRect", { x, y, w, h, rectRadius: 0.06, fill: { color: k.alert ? C.tomatoTint : C.white },
                                  line: { type: "none" }, objectName: `KPI ${k.label}` });
    slide.addShape("rect", { x, y, w: 0.07, h, fill: { color: k.alert ? C.tomato : C.basil }, line: { type: "none" } });
    slide.addShape("ellipse", { x: x + w - 0.5, y: y + 0.12, w: 0.36, h: 0.36, fill: { color: k.alert ? C.iconAlert : C.band }, line: { type: "none" } });
    slide.addImage({ data: await iconPng(k.icon, k.alert ? C.tomatoInk : C.basil), x: x + w - 0.44, y: y + 0.18, w: 0.24, h: 0.24,
                     altText: k.label });
    text(slide, k.label, { x: x + 0.22, y: y + 0.13, w: w - 0.8, h: 0.25, fontSize: 11, bold: true });
    text(slide, k.value, { x: x + 0.22, y: y + 0.4, w: w - 0.3, h: 0.42, fontSize: 24, bold: true, color: k.alert ? C.tomatoInk : C.basil });
    text(slide, k.sub, { x: x + 0.22, y: y + 0.82, w: w - 0.3, h: 0.25, fontSize: 10 });
  }
}

function cardGrid(slide, cards, y0) {
  const gap = 0.18, w = (CW - 2 * gap) / 3, h = 4.48, story = 1.12;
  cards.forEach((c, i) => {
    const x = MX + (i % 3) * (w + gap), y = y0 + Math.floor(i / 3) * (h + gap);
    slide.addShape("roundRect", { x, y, w, h, rectRadius: 0.08, fill: { color: C.white }, line: { color: C.line, width: 1.25 },
                                  objectName: `Visual ${c.kicker}` });
    slide.addShape("rect", { x: x + 0.02, y: y + h - story, w: w - 0.04, h: story - 0.03,
                             fill: { color: c.alert ? C.tomatoTint : C.tint }, line: { type: "none" } });
    text(slide, c.kicker, { x: x + 0.2, y: y + 0.15, w: w - 0.4, h: 0.22, fontSize: 10.5, bold: true, color: c.alert ? C.tomatoInk : C.basil });
    text(slide, c.title, { x: x + 0.2, y: y + 0.38, w: w - 0.4, h: 0.55, fontFace: HEAD, fontSize: 14.5, bold: true, valign: "middle" });
    text(slide, c.sub, { x: x + 0.2, y: y + 0.96, w: w - 0.4, h: 0.34, fontSize: 9.5, color: C.sub });
    const iw = w - 0.24, ih = Math.min(iw * c.aspect, h - story - 1.38);
    slide.addImage({ path: path.join(ROOT, "images", "dashboard", c.img), x: x + 0.12 + (iw - ih / c.aspect) / 2, y: y + 1.32,
                     w: ih / c.aspect, h: ih, altText: c.title });
    text(slide, c.story, { x: x + 0.2, y: y + h - story + 0.1, w: w - 0.4, h: story - 0.2, fontSize: 10.5, valign: "middle" });
  });
}

function footer(slide, t, n) {
  text(slide, t, { x: MX, y: PH - 0.42, w: 12.5, h: 0.25, fontSize: 9, color: C.sub });
  text(slide, `Page ${n} of 3`, { x: PW - MX - 1.5, y: PH - 0.42, w: 1.5, h: 0.25, fontSize: 9, color: C.sub, align: "right" });
}

(async () => {
  const pres = new pptxgen();
  pres.defineLayout({ name: "BRIEF", width: PW, height: PH });
  pres.layout = "BRIEF";
  pres.theme = { headFontFace: HEAD, bodyFontFace: BODY };
  pres.author = "Charity Umoh";
  pres.title = "Restaurant Menu and Sales Analytics";

  for (const n of [0, 1]) {
    const pg = D.pages[n], s = pres.addSlide();
    bandAndTitle(s, pg, 4.45);
    text(s, pg.lede, { x: MX, y: 2.05, w: 13.4, h: 0.85, fontSize: 12.5, lineSpacingMultiple: 1.15 });
    await kpiRow(s, pg.kpis, 3.05);
    cardGrid(s, pg.cards, 4.65);
    footer(s, D.footers[n], n + 1);
  }

  // Page 3: findings, actions, how it was built, data model, weakest dishes
  const pg = D.pages[2], s = pres.addSlide();
  bandAndTitle(s, pg, 2.1);
  text(s, "Finding", { x: MX + 0.2, y: 2.35, w: 4.5, h: 0.35, fontFace: HEAD, fontSize: 15, bold: true });
  text(s, "Proposed action", { x: MX + 5.25, y: 2.35, w: 6, h: 0.35, fontFace: HEAD, fontSize: 15, bold: true });
  let y = 2.78;
  for (const p of pg.pairs) {
    const h = 0.68;
    s.addShape("roundRect", { x: MX, y, w: CW, h, rectRadius: 0.06, fill: { color: C.white }, line: { color: C.line, width: 1.25 } });
    s.addShape("rect", { x: MX + 0.02, y: y + 0.02, w: 5.05, h: h - 0.04, fill: { color: p.alert ? C.tomatoTint : C.tint }, line: { type: "none" } });
    text(s, p.finding, { x: MX + 0.2, y, w: 4.7, h, fontSize: 11.5, bold: true, valign: "middle" });
    text(s, p.action, { x: MX + 5.25, y, w: CW - 5.45, h, fontSize: 11.5, valign: "middle" });
    y += h + 0.1;
  }
  const y2 = y + 0.2, colW = (CW - 0.3) / 2;
  text(s, "How I built it", { x: MX, y: y2, w: colW, h: 0.4, fontFace: HEAD, fontSize: 18, bold: true });
  text(s, pg.how.map((h, i) => ({ text: h, options: { breakLine: i < pg.how.length - 1, paraSpaceAfter: 6 } })),
       { x: MX, y: y2 + 0.48, w: colW, h: 1.35, fontSize: 11.5, lineSpacingMultiple: 1.1 });
  const ty = y2 + 1.95;
  text(s, "Seven dishes below the menu benchmarks", { x: MX, y: ty, w: colW, h: 0.32, fontFace: HEAD, fontSize: 14.5, bold: true });
  text(s, "Below 362 orders and $13.95, ranked by revenue", { x: MX, y: ty + 0.33, w: colW, h: 0.25, fontSize: 10, color: C.sub });
  const hdr = ["Dish", "Cuisine", "Price", "Orders", "Revenue"].map((t, i) => ({ text: t,
    options: { bold: true, fill: { color: C.band }, align: i > 1 ? "right" : "left" } }));
  const rows = pg.dogs.map(r => r.map((t, i) => ({ text: t, options: { align: i > 1 ? "right" : "left" } })));
  s.addTable([hdr, ...rows], { x: MX, y: ty + 0.65, w: colW, colW: [2.35, 1.4, 1.1, 1.1, 1.2].map(v => v * colW / 7.15),
    fontFace: BODY, fontSize: 10.5, color: C.ink, rowH: 0.3, margin: [0.03, 0.12, 0.03, 0.12],
    border: { type: "solid", color: C.line, pt: 0.75 }, objectName: "Seven dishes table" });

  const mx = MX + colW + 0.3, mw = colW - 0.5, mh = mw * D.model_aspect;
  s.addShape("roundRect", { x: mx, y: y2, w: colW, h: 1.2 + mh + 0.3, rectRadius: 0.08, fill: { color: C.white }, line: { color: C.line, width: 1.25 } });
  text(s, "Data model", { x: mx + 0.25, y: y2 + 0.18, w: colW - 0.5, h: 0.4, fontFace: HEAD, fontSize: 18, bold: true });
  text(s, "Star schema as it appears in Power BI model view: one fact table of order lines, three dimensions, one-to-many relationships.",
       { x: mx + 0.25, y: y2 + 0.62, w: colW - 0.5, h: 0.45, fontSize: 10, color: C.sub });
  s.addImage({ path: path.join(ROOT, "images", "model_restaurant.png"), x: mx + 0.25, y: y2 + 1.2, w: mw, h: mh, altText: "Data model" });
  footer(s, D.footers[2], 3);

  const out = path.join(ROOT, "report", "executive_brief.pptx");
  await pres.writeFile({ fileName: out });
  await applyTheme(out, THEME);
  console.log("wrote", out);
})();
