import {execFileSync} from 'node:child_process'
import fs from 'node:fs'

export function chromePath() {
  const fromEnv = process.env.CHROME_BIN || process.env.PUPPETEER_EXECUTABLE_PATH || process.env.HYPERFRAMES_BROWSER_PATH
  if (fromEnv && fs.existsSync(fromEnv)) return fromEnv
  for (const name of ['google-chrome', 'google-chrome-stable', 'chromium', 'chromium-browser']) {
    try {
      const found = execFileSync('bash', ['-lc', `command -v ${name}`], {encoding: 'utf8'}).trim()
      if (found) return found
    } catch {
      /* try the next name */
    }
  }
  throw new Error('Chrome or Chromium was not found. Set CHROME_BIN to the executable.')
}

export function launchArgs() {
  const args = [
    '--disable-dev-shm-usage',
    '--no-sandbox',
    '--disable-crash-reporter',
    '--allow-file-access-from-files',
    '--disable-gpu-watchdog',
    '--disable-background-networking',
  ]
  if ((process.env.CHROME_GL || 'swiftshader') === 'swiftshader') {
    args.push('--enable-unsafe-swiftshader', '--use-gl=angle', '--use-angle=swiftshader')
  }
  if (process.env.KIT_OFFLINE === '1') {
    args.push('--host-resolver-rules=MAP * ~NOTFOUND')
  }
  return args
}
