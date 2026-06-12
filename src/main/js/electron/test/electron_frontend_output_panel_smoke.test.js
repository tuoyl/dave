var path = require('path');

var SmokeChildRunner = require('./electron_smoke_child_runner');


SmokeChildRunner.runElectronSmokeChild({
  smokeMain: path.join(__dirname, 'frontend_output_panel_renderer_smoke_main.js'),
  successMessage: 'electron frontend OutputPanel smoke passed',
  timeoutMessage: 'Electron frontend OutputPanel smoke timed out\n',
});
