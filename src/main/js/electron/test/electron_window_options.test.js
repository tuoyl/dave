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
  assert.strictEqual(options.webPreferences.nodeIntegrationInWorker, false);
  assert.strictEqual(options.webPreferences.enableRemoteModule, false);
  assert.strictEqual(options.webPreferences.webSecurity, true);
  assert.strictEqual(options.webPreferences.allowRunningInsecureContent, false);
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


function testBuildWindowOptionsDoesNotAllowSecurityEnvOverrides() {
  var options = WindowOptions.buildWindowOptions('/opt/dave/electron', {
    DAVE_ELECTRON_HIDE_WINDOW: '1',
    DAVE_ELECTRON_NODE_INTEGRATION: '1',
    DAVE_ELECTRON_ENABLE_REMOTE_MODULE: '1',
    DAVE_ELECTRON_ALLOW_INSECURE_CONTENT: '1',
  });

  assert.strictEqual(options.webPreferences.nodeIntegration, false);
  assert.strictEqual(options.webPreferences.enableRemoteModule, false);
  assert.strictEqual(options.webPreferences.allowRunningInsecureContent, false);
}


testBuildWindowOptionsDefaults();
testBuildWindowOptionsCanHideWindow();
testBuildWindowOptionsReturnsFreshObjects();
testBuildWindowOptionsDoesNotAllowSecurityEnvOverrides();

console.log('electron_window_options tests passed');
