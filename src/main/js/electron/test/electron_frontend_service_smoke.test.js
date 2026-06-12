var path = require('path');

var SmokeChildRunner = require('./electron_smoke_child_runner');

SmokeChildRunner.runElectronSmokeChild({
  smokeMain: path.join(__dirname, 'frontend_service_renderer_smoke_main.js'),
  successMessage: 'electron frontend Service smoke passed',
  timeoutMessage: 'Electron frontend Service smoke runner timed out\n',
});
