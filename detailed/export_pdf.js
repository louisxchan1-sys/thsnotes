// 用法：node detailed/export_pdf.js <print_page 網址> <輸出 PDF>
const { chromium } = require('playwright');
(async () => {
  const [url, out] = process.argv.slice(2);
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 794, height: 1123 } });
  await p.goto(url, { waitUntil: 'networkidle' });
  await p.waitForTimeout(5000);
  await p.pdf({ path: out, format: 'A4', printBackground: true, preferCSSPageSize: true });
  await b.close();
})();
