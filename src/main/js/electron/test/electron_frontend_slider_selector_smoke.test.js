var path = require('path');

var SmokeChildRunner = require('./electron_smoke_child_runner');


SmokeChildRunner.runElectronSmokeChild({
  smokeMain: path.join(__dirname, 'frontend_slider_selector_renderer_smoke_main.js'),
  successMessage: 'electron frontend sliderSelector smoke passed',
  timeoutMessage: 'Electron frontend sliderSelector smoke timed out\n',
});
