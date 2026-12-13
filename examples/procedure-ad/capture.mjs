import puppeteer from 'puppeteer-core'
import fs from 'node:fs'
import os from 'node:os'
import path from 'node:path'
import {pathToFileURL} from 'node:url'
import {chromePath, launchArgs} from '../../scripts/chrome.mjs'

const profileRoot = process.env.KIT_PROFILE_DIR || os.tmpdir()
const browser = await puppeteer.launch({
  userDataDir: fs.mkdtempSync(path.join(profileRoot, 'procedure-ad-')),
  executablePath: chromePath(),
  pipe: true,
  headless: true,
  args: launchArgs(),
})
try {
  const page = await browser.newPage()
  page.on('pageerror', console.error)
  page.on('console', (message) => console.log(message.text().slice(0, 2000)))
  if (process.env.KIT_OFFLINE === '1') await page.setOfflineMode(true)
  await page.setViewport({width: 1080, height: 1920})
  const html = process.env.DEST ? 'index.html' : 'passes/plates.html'
  const width = process.env.W || 720
  await page.goto(pathToFileURL(path.join(process.cwd(), 'film', html)).href + '?w=' + width)
  await page.evaluate(async () => { await document.fonts.ready; await window.ready })
  const start = Date.now()
  let count = 0
  const frames = process.argv.slice(2).flatMap((spec) => {
    const [a, b] = spec.split('-').map(Number)
    return b ? Array.from({length: b - a + 1}, (_, j) => j + a) : [a]
  })
  for (const frame of frames) {
    const file = path.join(process.env.DEST || 'frames', String(frame).padStart(4, '0') + '.jpg')
    if (process.env.RESUME && fs.existsSync(file)) continue
    const jpeg = await page.evaluate((f) => window.frame(f), frame)
    fs.writeFileSync(file, Buffer.from(jpeg.split(',')[1], 'base64'))
    count++
    if (count < 10 || count % 15 === 0) {
      const elapsed = (Date.now() - start) / 1000
      console.log(frame, elapsed.toFixed(2), (elapsed / count * 1000).toFixed(1) + ' ms/frame')
    }
  }
} finally {
  await browser.close()
}
