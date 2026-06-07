var path = require('path');
var electron = require('electron');

if (!process.versions.electron || typeof electron !== 'object' || !electron.app) {
  console.error(
    'Expected to run under Electron with main-process APIs, but got node ' +
    process.version + ' and electron export type ' + typeof electron
  );
  process.exit(3);
}

var app = electron.app;
var BrowserWindow = electron.BrowserWindow;
var ipcMain = electron.ipcMain;
var windowRef = null;


function finish(code) {
  if (windowRef != null) {
    windowRef.close();
    windowRef = null;
  }
  app.exit(code);
}


function createSmokeWindow() {
  windowRef = new BrowserWindow({
    show: false,
    width: 400,
    height: 300,
    webPreferences: {
      nodeIntegration: false,
      preload: path.join(__dirname, '..', 'preload.js'),
    },
  });

  ipcMain.once('preload-smoke-ok', function() {
    finish(0);
  });
  ipcMain.once('preload-smoke-fail-require-available', function() {
    console.error('Renderer can still access require');
    finish(1);
  });
  ipcMain.once('preload-smoke-fail-missing-bridge', function() {
    console.error('Renderer cannot access window.daveElectron');
    finish(1);
  });

  windowRef.loadURL(
    'data:text/html;charset=utf-8,' + encodeURIComponent(
      '<!doctype html><html><body><script>' +
      'if (typeof require !== "undefined") {' +
      '  window.daveElectron.send("preload-smoke-fail-require-available");' +
      '} else if (!window.daveElectron || typeof window.daveElectron.send !== "function" ||' +
      '           typeof window.daveElectron.copyToClipboard !== "function") {' +
      '  window.daveElectron.send("preload-smoke-fail-missing-bridge");' +
      '} else {' +
      '  window.daveElectron.send("preload-smoke-ok");' +
      '}' +
      '</script></body></html>'
    )
  );
}


app.on('ready', createSmokeWindow);

setTimeout(function() {
  console.error('Preload smoke timed out');
  finish(2);
}, 15000);
