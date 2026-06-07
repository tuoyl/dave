var electron = require('electron');


function buildDiagnostic(status) {
  var hasElectronObject = typeof electron === 'object' && electron !== null;
  return {
    status: status,
    nodeVersion: process.version,
    electronVersion: process.versions.electron || null,
    chromeVersion: process.versions.chrome || null,
    electronExportType: typeof electron,
    electronExportValue: typeof electron === 'string' ? electron : null,
    hasApp: Boolean(hasElectronObject && electron.app),
    hasBrowserWindow: Boolean(hasElectronObject && electron.BrowserWindow),
    hasIpcMain: Boolean(hasElectronObject && electron.ipcMain)
  };
}


if (!process.versions.electron || typeof electron !== 'object' || !electron.app) {
  console.error(
    'Expected an Electron main-process runtime, but got node ' +
    process.version + ' and electron export type ' + typeof electron
  );
  console.error(JSON.stringify(buildDiagnostic('failed'), null, 2));
  process.exit(3);
}

console.log(JSON.stringify(buildDiagnostic('ok'), null, 2));
electron.app.exit(0);
