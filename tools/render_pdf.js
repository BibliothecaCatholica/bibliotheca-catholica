// node tools/render_pdf.js <in.html> <out.pdf>: prints an HTML file to an A5 PDF with headless Chromium (Playwright).
const { chromium } = require('playwright');
(async () => {
  const [, , inp, out, nofooter] = process.argv;
  const br = await chromium.launch();
  const pg = await br.newPage();
  await pg.goto('file://' + require('path').resolve(inp));
  await pg.evaluate(() => document.fonts.ready);
  await pg.pdf({ path: out, width: '148mm', height: '210mm', printBackground: true, preferCSSPageSize: true,
    displayHeaderFooter: !nofooter, headerTemplate: '<span></span>',
    footerTemplate: '<div style="font:8pt Georgia,serif;width:100%;text-align:center;color:#6b5f55"><span class="pageNumber"></span></div>',
    tagged: true, outline: true });
  await br.close();
})();
