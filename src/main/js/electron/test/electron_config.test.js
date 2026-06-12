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


function testPositiveIntegerParsing() {
  assert.strictEqual(ElectronConfig.parsePositiveInteger(undefined, 500, 'test'), 500);
  assert.strictEqual(ElectronConfig.parsePositiveInteger('', 500, 'test'), 500);
  assert.strictEqual(ElectronConfig.parsePositiveInteger('250', 500, 'test'), 250);
  assert.strictEqual(ElectronConfig.parsePositiveInteger(750, 500, 'test'), 750);
  assert.throws(function () {
    ElectronConfig.parsePositiveInteger('0', 500, 'test');
  }, /Invalid positive integer/);
  assert.throws(function () {
    ElectronConfig.parsePositiveInteger('1.5', 500, 'test');
  }, /Invalid positive integer/);
}


function testRequiredStringValidation() {
  ElectronConfig.requireNonEmptyString('/opt/dave/server.py', 'python.path');
  assert.throws(function () {
    ElectronConfig.requireNonEmptyString('', 'python.path');
  }, /Missing required Electron config value: python.path/);
  assert.throws(function () {
    ElectronConfig.requireNonEmptyString(undefined, 'environment.path');
  }, /Missing required Electron config value: environment.path/);
}


function testExistingPathValidation() {
  var currentFile = __filename;

  assert.strictEqual(ElectronConfig.requireExistingPath(currentFile, 'python.path'), undefined);
  assert.throws(function () {
    ElectronConfig.requireExistingPath('', 'python.path');
  }, /Missing required Electron config value: python.path/);
  assert.throws(function () {
    ElectronConfig.requireExistingPath('/no/such/dave/server.py', 'python.path');
  }, /Missing Electron config path: python\.path/);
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
      scriptDir: '../../python',
      url: 'http://localhost:5000',
    },
    buildVersion: 'DEV_BUILD',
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
  assert.strictEqual(config.pythonScriptDir, path.join(baseDir, '../../python'));
  assert.strictEqual(config.pythonUrl, 'http://localhost:5000');
  assert.strictEqual(config.buildVersion, 'DEV_BUILD');
  assert.strictEqual(config.logsPath, '$HOME/dave/flaskserver.log');
  assert.strictEqual(config.splash_path, '/../../resources/templates/splash_page.html');
  assert.strictEqual(config.connectionRetryIntervalMs, ElectronConfig.DEFAULT_CONNECTION_RETRY_INTERVAL_MS);
  assert.strictEqual(config.httpTimeoutMs, ElectronConfig.DEFAULT_HTTP_TIMEOUT_MS);
  assert.strictEqual(config.maxConnectionRetries, ElectronConfig.DEFAULT_MAX_CONNECTION_RETRIES);
}


function testNormalizeConfigUsesExplicitConnectionRetryInterval() {
  var config = ElectronConfig.normalizeConfig({
    environment: {
      enabled: 'false',
      path: '',
    },
    python: {
      enabled: 'true',
      command: '/opt/conda/envs/dave/bin/python',
      path: '../../python/server.py',
      url: 'http://localhost:5000',
    },
    logDebugMode: 'true',
    logsPath: '/tmp/flaskserver.log',
    splash_path: '/../../resources/templates/splash_page.html',
    connectionRetryIntervalMs: '1250',
  }, '/opt/dave/electron');

  assert.strictEqual(config.connectionRetryIntervalMs, 1250);
}


function testNormalizeConfigUsesExplicitHttpTimeout() {
  var config = ElectronConfig.normalizeConfig({
    environment: {
      enabled: 'false',
      path: '',
    },
    python: {
      enabled: 'true',
      command: '/opt/conda/envs/dave/bin/python',
      path: '../../python/server.py',
      url: 'http://localhost:5000',
    },
    logDebugMode: 'true',
    logsPath: '/tmp/flaskserver.log',
    splash_path: '/../../resources/templates/splash_page.html',
    httpTimeoutMs: '2500',
  }, '/opt/dave/electron');

  assert.strictEqual(config.httpTimeoutMs, 2500);
}


function testNormalizeConfigUsesExplicitMaxConnectionRetries() {
  var config = ElectronConfig.normalizeConfig({
    environment: {
      enabled: 'false',
      path: '',
    },
    python: {
      enabled: 'true',
      command: '/opt/conda/envs/dave/bin/python',
      path: '../../python/server.py',
      url: 'http://localhost:5000',
    },
    logDebugMode: 'true',
    logsPath: '/tmp/flaskserver.log',
    splash_path: '/../../resources/templates/splash_page.html',
    maxConnectionRetries: '4',
  }, '/opt/dave/electron');

  assert.strictEqual(config.maxConnectionRetries, 4);
}


function testNormalizeConfigPreservesEmptyPaths() {
  var config = ElectronConfig.normalizeConfig({
    environment: {
      enabled: 'false',
      path: '',
    },
    python: {
      enabled: 'false',
      command: '',
      path: '',
      url: 'http://localhost:5000',
    },
    logDebugMode: 'false',
    logsPath: '/tmp/flaskserver.log',
    splash_path: '/../../resources/templates/splash_page.html',
  }, '/opt/dave/electron');

  assert.strictEqual(config.envScriptPath, '');
  assert.strictEqual(config.pythonPath, '');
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


function testApplyEnvironmentOverrides() {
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

  var updated = ElectronConfig.applyEnvironmentOverrides(config, {
    DAVE_ELECTRON_ENV_ENABLED: 'false',
    DAVE_ELECTRON_ENV_SCRIPT_PATH: '../env/launch.bash',
    DAVE_ELECTRON_PYTHON_ENABLED: 'true',
    DAVE_PYTHON_COMMAND: '/legacy/python',
    DAVE_ELECTRON_PYTHON_COMMAND: '/modern/python',
    DAVE_ELECTRON_PYTHON_PATH: '../server.py',
    DAVE_ELECTRON_PYTHON_SCRIPT_DIR: '../python',
    DAVE_ELECTRON_PYTHON_URL: 'http://127.0.0.1:6111',
    DAVE_ELECTRON_BUILD_VERSION: 'smoke-build',
    DAVE_ELECTRON_LOG_DEBUG_MODE: 'false',
    DAVE_ELECTRON_LOG_PATH: '/tmp/dave-custom.log',
    DAVE_ELECTRON_RETRY_INTERVAL_MS: '1250',
    DAVE_ELECTRON_HTTP_TIMEOUT_MS: '2500',
    DAVE_ELECTRON_MAX_CONNECTION_RETRIES: '4',
  }, baseDir);

  assert.strictEqual(updated.envEnabled, false);
  assert.strictEqual(updated.envScriptPath, path.join(baseDir, '../env/launch.bash'));
  assert.strictEqual(updated.pythonEnabled, true);
  assert.strictEqual(updated.pythonCommand, '/modern/python');
  assert.strictEqual(updated.pythonPath, path.join(baseDir, '../server.py'));
  assert.strictEqual(updated.pythonScriptDir, path.join(baseDir, '../python'));
  assert.strictEqual(updated.pythonUrl, 'http://127.0.0.1:6111');
  assert.strictEqual(updated.buildVersion, 'smoke-build');
  assert.strictEqual(updated.logDebugMode, false);
  assert.strictEqual(updated.logsPath, '/tmp/dave-custom.log');
  assert.strictEqual(updated.connectionRetryIntervalMs, 1250);
  assert.strictEqual(updated.httpTimeoutMs, 2500);
  assert.strictEqual(updated.maxConnectionRetries, 4);
  assert.strictEqual(config.envEnabled, true);
  assert.strictEqual(config.pythonCommand, '/opt/conda/envs/dave/bin/python');
  assert.strictEqual(config.connectionRetryIntervalMs, ElectronConfig.DEFAULT_CONNECTION_RETRY_INTERVAL_MS);
  assert.strictEqual(config.httpTimeoutMs, ElectronConfig.DEFAULT_HTTP_TIMEOUT_MS);
  assert.strictEqual(config.maxConnectionRetries, ElectronConfig.DEFAULT_MAX_CONNECTION_RETRIES);
}


function testLegacyPythonCommandOverride() {
  var config = ElectronConfig.normalizeConfig({
    environment: {
      enabled: 'false',
      path: '',
    },
    python: {
      enabled: 'true',
      command: '/opt/conda/envs/dave/bin/python',
      path: '../../python/server.py',
      url: 'http://localhost:5000',
    },
    logDebugMode: 'true',
    logsPath: '/tmp/flaskserver.log',
    splash_path: '/../../resources/templates/splash_page.html',
  }, '/opt/dave/electron');

  var updated = ElectronConfig.applyEnvironmentOverrides(config, {
    DAVE_PYTHON_COMMAND: '/legacy/python',
  }, '/opt/dave/electron');

  assert.strictEqual(updated.pythonCommand, '/legacy/python');
}


function testBuildErrorConfigUsesDefaultSplashPath() {
  var error = new Error('missing config');
  var config = ElectronConfig.buildErrorConfig(error);

  assert.strictEqual(config.error, error);
  assert.strictEqual(config.splash_path, ElectronConfig.DEFAULT_SPLASH_PATH);
}


function testValidateConfigRejectsInvalidPythonUrl() {
  assert.throws(function () {
    ElectronConfig.validateConfig({
      pythonUrl: 'http://localhost:not-a-port',
    });
  }, /Invalid Python server URL/);
}


function testValidateConfigRequiresPythonPathWhenPythonEnabled() {
  assert.throws(function () {
    ElectronConfig.validateConfig({
      pythonUrl: 'http://localhost:5000',
      pythonEnabled: true,
      envEnabled: true,
      pythonPath: '',
      envScriptPath: '/opt/dave/env.bash',
    });
  }, /Missing required Electron config value: python.path/);
}


function testValidateConfigRequiresExistingPythonPathWhenPythonEnabled() {
  assert.throws(function () {
    ElectronConfig.validateConfig({
      pythonUrl: 'http://localhost:5000',
      pythonEnabled: true,
      envEnabled: true,
      pythonPath: '/no/such/dave/server.py',
      envScriptPath: __filename,
    });
  }, /Missing Electron config path: python\.path/);
}


function testValidateConfigRequiresEnvironmentPathWhenOnlyEnvironmentEnabled() {
  assert.throws(function () {
    ElectronConfig.validateConfig({
      pythonUrl: 'http://localhost:5000',
      pythonEnabled: false,
      envEnabled: true,
      pythonPath: '',
      envScriptPath: '',
    });
  }, /Missing required Electron config value: environment.path/);
}


function testValidateConfigRequiresExistingEnvironmentPathWhenOnlyEnvironmentEnabled() {
  assert.throws(function () {
    ElectronConfig.validateConfig({
      pythonUrl: 'http://localhost:5000',
      pythonEnabled: false,
      envEnabled: true,
      pythonPath: '',
      envScriptPath: '/no/such/dave/env.bash',
    });
  }, /Missing Electron config path: environment\.path/);
}


function testValidateConfigAllowsDisabledServerModes() {
  var config = {
    pythonUrl: 'http://localhost:5000',
    pythonEnabled: false,
    envEnabled: false,
    pythonPath: '',
    envScriptPath: '',
  };

  assert.strictEqual(ElectronConfig.validateConfig(config), config);
}


function testValidateConfigAllowsExistingStartupPath() {
  var config = {
    pythonUrl: 'http://localhost:5000',
    pythonEnabled: true,
    envEnabled: false,
    pythonPath: __filename,
    envScriptPath: '',
  };

  assert.strictEqual(ElectronConfig.validateConfig(config), config);
}


function testLoadConfigFromCurrentFile() {
  var baseDir = path.resolve(__dirname, '..');
  var config = ElectronConfig.loadConfig(path.join(baseDir, 'config.js'), baseDir, {});

  assert.strictEqual(config.error, null);
  assert.strictEqual(config.envEnabled, true);
  assert.strictEqual(config.pythonEnabled, true);
  assert.strictEqual(config.pythonUrl, 'http://localhost:5000');
  assert.strictEqual(config.logDebugMode, true);
  assert.strictEqual(config.logsPath, '/tmp/flaskserver.log');
  assert.strictEqual(config.httpTimeoutMs, ElectronConfig.DEFAULT_HTTP_TIMEOUT_MS);
  assert.strictEqual(config.maxConnectionRetries, ElectronConfig.DEFAULT_MAX_CONNECTION_RETRIES);
}


function testLoadConfigReturnsErrorForMissingFile() {
  var config = ElectronConfig.loadConfig('/no/such/electron-config.js', __dirname);

  assert(config.error instanceof Error);
  assert.strictEqual(config.splash_path, ElectronConfig.DEFAULT_SPLASH_PATH);
}


function testLoadConfigReturnsErrorForInvalidPythonUrlOverride() {
  var baseDir = path.resolve(__dirname, '..');
  var config = ElectronConfig.loadConfig(path.join(baseDir, 'config.js'), baseDir, {
    DAVE_ELECTRON_PYTHON_URL: 'http://localhost:not-a-port',
  });

  assert(config.error instanceof Error);
  assert.ok(String(config.error).indexOf('Invalid Python server URL') !== -1);
  assert.strictEqual(config.splash_path, ElectronConfig.DEFAULT_SPLASH_PATH);
}


function testLoadConfigReturnsErrorForInvalidRetryIntervalOverride() {
  var baseDir = path.resolve(__dirname, '..');
  var config = ElectronConfig.loadConfig(path.join(baseDir, 'config.js'), baseDir, {
    DAVE_ELECTRON_RETRY_INTERVAL_MS: '0',
  });

  assert(config.error instanceof Error);
  assert.ok(String(config.error).indexOf('Invalid positive integer') !== -1);
  assert.strictEqual(config.splash_path, ElectronConfig.DEFAULT_SPLASH_PATH);
}


function testLoadConfigReturnsErrorForInvalidHttpTimeoutOverride() {
  var baseDir = path.resolve(__dirname, '..');
  var config = ElectronConfig.loadConfig(path.join(baseDir, 'config.js'), baseDir, {
    DAVE_ELECTRON_HTTP_TIMEOUT_MS: '-1',
  });

  assert(config.error instanceof Error);
  assert.ok(String(config.error).indexOf('Invalid positive integer') !== -1);
  assert.strictEqual(config.splash_path, ElectronConfig.DEFAULT_SPLASH_PATH);
}


function testLoadConfigReturnsErrorForInvalidMaxConnectionRetriesOverride() {
  var baseDir = path.resolve(__dirname, '..');
  var config = ElectronConfig.loadConfig(path.join(baseDir, 'config.js'), baseDir, {
    DAVE_ELECTRON_MAX_CONNECTION_RETRIES: '0',
  });

  assert(config.error instanceof Error);
  assert.ok(String(config.error).indexOf('Invalid positive integer') !== -1);
  assert.strictEqual(config.splash_path, ElectronConfig.DEFAULT_SPLASH_PATH);
}


function testLoadConfigReturnsErrorForMissingPythonPathOverride() {
  var baseDir = path.resolve(__dirname, '..');
  var config = ElectronConfig.loadConfig(path.join(baseDir, 'config.js'), baseDir, {
    DAVE_ELECTRON_PYTHON_PATH: '/no/such/dave/server.py',
  });

  assert(config.error instanceof Error);
  assert.ok(String(config.error).indexOf('Missing Electron config path: python.path') !== -1);
  assert.strictEqual(config.splash_path, ElectronConfig.DEFAULT_SPLASH_PATH);
}


testBooleanConversion();
testPositiveIntegerParsing();
testRequiredStringValidation();
testExistingPathValidation();
testNormalizeConfig();
testNormalizeConfigUsesExplicitConnectionRetryInterval();
testNormalizeConfigUsesExplicitHttpTimeout();
testNormalizeConfigUsesExplicitMaxConnectionRetries();
testNormalizeConfigPreservesEmptyPaths();
testGetConfigPath();
testApplyEnvironmentOverrides();
testLegacyPythonCommandOverride();
testBuildErrorConfigUsesDefaultSplashPath();
testValidateConfigRejectsInvalidPythonUrl();
testValidateConfigRequiresPythonPathWhenPythonEnabled();
testValidateConfigRequiresExistingPythonPathWhenPythonEnabled();
testValidateConfigRequiresEnvironmentPathWhenOnlyEnvironmentEnabled();
testValidateConfigRequiresExistingEnvironmentPathWhenOnlyEnvironmentEnabled();
testValidateConfigAllowsDisabledServerModes();
testValidateConfigAllowsExistingStartupPath();
testLoadConfigFromCurrentFile();
testLoadConfigReturnsErrorForMissingFile();
testLoadConfigReturnsErrorForMissingPythonPathOverride();
testLoadConfigReturnsErrorForInvalidPythonUrlOverride();
testLoadConfigReturnsErrorForInvalidRetryIntervalOverride();
testLoadConfigReturnsErrorForInvalidHttpTimeoutOverride();
testLoadConfigReturnsErrorForInvalidMaxConnectionRetriesOverride();

console.log('electron_config tests passed');
