var assert = require('assert');
var path = require('path');
var WindowOptions = require('../electron_window_options');


function testBuildWindowOptionsDefaults() {
  var options = WindowOptions.buildWindowOptions('/opt/dave/electron', {});

  assert.strictEqual(options.width, 1200);
  assert.strictEqual(options.height, 700);
  assert.strictEqual(options.minHeight, 300);
  assert.strictEqual(options.minWidth, 768);
  assert.strictEqual(options.icon, 'resources/resources/static/img/icon.png');
  assert.strictEqual(options.show, undefined);
  assert.strictEqual(options.webPreferences.nodeIntegration, false);
  assert.strictEqual(options.webPreferences.preload, path.join('/opt/dave/electron', 'preload.js'));
}


function testBuildWindowOptionsCanHideWindow() {
  var options = WindowOptions.buildWindowOptions('/opt/dave/electron', {
    DAVE_ELECTRON_HIDE_WINDOW: '1',
  });

  assert.strictEqual(options.show, false);
}


function testBuildWindowOptionsReturnsFreshObjects() {
  var first = WindowOptions.buildWindowOptions('/opt/dave/electron', {});
  var second = WindowOptions.buildWindowOptions('/opt/dave/electron', {});

  first.webPreferences.nodeIntegration = true;

  assert.strictEqual(second.webPreferences.nodeIntegration, false);
}


testBuildWindowOptionsDefaults();
testBuildWindowOptionsCanHideWindow();
testBuildWindowOptionsReturnsFreshObjects();

console.log('electron_window_options tests passed');
