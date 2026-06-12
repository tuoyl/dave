var path = require('path');

var SmokeChildRunner = require('./electron_smoke_child_runner');


SmokeChildRunner.runElectronSmokeChild({
  smokeMain: path.join(__dirname, 'frontend_file_selector_renderer_smoke_main.js'),
  successMessage: 'electron frontend fileSelector smoke passed',
  timeoutMessage: 'Electron frontend fileSelector smoke timed out\n',
});
