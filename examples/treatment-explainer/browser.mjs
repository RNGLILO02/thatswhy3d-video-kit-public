import puppeteer from 'puppeteer-core'
import os from 'node:os'
import path from 'node:path'
import fs from 'node:fs'
import {pathToFileURL} from 'node:url'
import {chromePath, launchArgs} from '../../scripts/chrome.mjs'

export async function open(dir) {
  const profileRoot = process.env.KIT_PROFILE_DIR || os.tmpdir()
  const browser = await puppeteer.launch({
    executablePath: chromePath(),
    userDataDir: fs.mkdtempSync(path.join(profileRoot, 'treatment-explainer-')),
    args: launchArgs(),
    pipe: true,
    headless: true,
  })
  const page = await browser.newPage()
  await page.setViewport({width: 1080, height: 1920})
  if (process.env.KIT_OFFLINE === '1') await page.setOfflineMode(true)
  page.on('pageerror', console.error)
  await page.goto(pathToFileURL(dir + '/index.html').href)
  await page.evaluate(async () => { await document.fonts.ready })
  return {browser, page}
}
