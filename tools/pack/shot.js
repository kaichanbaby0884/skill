// 保存した HTML を 3840x2160 の PNG にする(Playwright 版): node shot.js <html> <png> [bars]
const {chromium} = require('playwright');
const [, , html, png, bars] = process.argv;
(async () => {
  const b = await chromium.launch({ignoreDefaultArgs: bars === 'bars' ? ['--hide-scrollbars'] : []});
  const p = await b.newPage({viewport: {width: 1920, height: 1080}, deviceScaleFactor: 2});
  await p.goto('file://' + html, {waitUntil: 'load', timeout: 90000});
  await p.waitForLoadState('networkidle', {timeout: 60000}).catch(() => {});
  await p.waitForTimeout(3000);
  await p.screenshot({path: png});
  await b.close();
})();
