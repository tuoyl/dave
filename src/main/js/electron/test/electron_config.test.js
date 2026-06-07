var assert = require('assert');
var path = require('path');
var ElectronConfig = require('../electron_config');


function testBooleanConversion() {
  assert.strictEqual(ElectronConfig.toBoolean('true'), true);
  assert.strictEqual(ElectronConfig.toBoolean(true), true);
  assert.strictEqual(ElectronConfig.toBoolean('false'), false);
  assert.strictEqual(ElectronConfig.toBoolean(false), false);
  assert.strictEqual(ElectronConfig.toBoolean(null), false);
}


function testNormalizeConfig() {
  var baseDir = '/opt/dave/electron';
  var config = ElectronConfig.normalizeConfig({
    environment: {
      enabled: 'true',
      path: '../../resources/bash/activate_and_launch_dev.bash',
    },
    python: {
      enabled: 'false',
      command: '/opt/conda/envs/dave/bin/python',
      path: '../../python/server.py',
      url: 'http://localhost:5000',
    },
    logDebugMode: 'true',
    logsPath: '$HOME/dave/flaskserver.log',
    splash_path: '/../../resources/templates/splash_page.html',
  }, baseDir);

  assert.strictEqual(config.error, null);
  assert.strictEqual(config.envEnabled, true);
  assert.strictEqual(config.pythonEnabled, false);
  assert.strictEqual(config.logDebugMode, true);
  assert.strictEqual(config.pythonCommand, '/opt/conda/envs/dave/bin/python');
  assert.strictEqual(config.envScriptPath, path.join(baseDir, '../../resources/bash/activate_and_launch_dev.bash'));
  assert.strictEqual(config.pythonPath, path.join(baseDir, '../../python/server.py'));
  assert.strictEqual(config.pythonUrl, 'http://localhost:5000');
  assert.strictEqual(config.logsPath, '$HOME/dave/flaskserver.log');
  assert.strictEqual(config.splash_path, '/../../resources/templates/splash_page.html');
}


function testGetConfigPath() {
  assert.strictEqual(
    ElectronConfig.getConfigPath('/opt/dave/config.js', {}),
    '/opt/dave/config.js'
  );
  assert.strictEqual(
    ElectronConfig.getConfigPath('/opt/dave/config.js', {
      DAVE_ELECTRON_CONFIG_PATH: '/tmp/dave-smoke-config.js',
    }),
    '/tmp/dave-smoke-config.js'
  );
}


function testLoadConfigFromCurrentFile() {
  var baseDir = path.resolve(__dirname, '..');
  var config = ElectronConfig.loadConfig(path.join(baseDir, 'config.js'), baseDir);

  assert.strictEqual(config.error, null);
  assert.strictEqual(config.envEnabled, true);
  assert.strictEqual(config.pythonEnabled, true);
  assert.strictEqual(config.pythonUrl, 'http://localhost:5000');
  assert.strictEqual(config.logDebugMode, true);
  assert.strictEqual(config.logsPath, '/tmp/flaskserver.log');
}


function testLoadConfigReturnsErrorForMissingFile() {
  var config = ElectronConfig.loadConfig('/no/such/electron-config.js', __dirname);

  assert(config.error instanceof Error);
}


testBooleanConversion();
testNormalizeConfig();
testGetConfigPath();
testLoadConfigFromCurrentFile();
testLoadConfigReturnsErrorForMissingFile();

console.log('electron_config tests passed');
