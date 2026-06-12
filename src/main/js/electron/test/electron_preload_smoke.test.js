var path = require('path');

var SmokeChildRunner = require('./electron_smoke_child_runner');

SmokeChildRunner.runElectronSmokeChild({
  smokeMain: path.join(__dirname, 'preload_smoke_main.js'),
  successMessage: 'electron preload smoke passed',
  timeoutMessage: 'Electron preload smoke runner timed out\n',
});
