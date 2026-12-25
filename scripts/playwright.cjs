// Resolve project dependencies first, then the Windows Codex runtime.
const path = require('node:path')
const {execFileSync} = require('node:child_process')
function resolvePlaywright() {
  try {
    return require.resolve('playwright', {paths: [__dirname, path.dirname(process.execPath)]})
  } catch (error) {
    if (process.platform !== 'win32' || error.code !== 'MODULE_NOT_FOUND') throw error
    const runtime = execFileSync('powershell.exe', ['-NoProfile','-Command',
      "(Get-AppxPackage 'OpenAI.CodexPrimaryRuntime*' | Sort-Object Version -Descending | Select-Object -First 1).InstallLocation"
    ], {encoding:'utf8', windowsHide:true}).trim()
    if (!runtime) throw error
    return require.resolve('playwright', {paths:[path.join(runtime,'dependencies','node')]})
  }
}
module.exports = require(resolvePlaywright())
