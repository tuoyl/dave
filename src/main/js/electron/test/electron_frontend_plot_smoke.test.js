var path = require('path');
var SmokeChildRunner = require('./electron_smoke_child_runner');


SmokeChildRunner.runElectronSmokeChild({
  smokeMain: path.join(__dirname, 'frontend_plot_renderer_smoke_main.js'),
  successMessage: 'electron frontend Plot smoke passed',
  timeoutMessage: 'Electron frontend Plot smoke timed out\n',
});
