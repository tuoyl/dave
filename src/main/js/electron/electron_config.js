var path = require('path');
var ServerRuntime = require('./server_runtime');

var DEFAULT_SPLASH_PATH = '/../../resources/templates/splash_page.html';


function toBoolean(value) {
  return value === true || value === 'true';
}


function resolveFromBase(baseDir, value) {
  if (typeof value !== 'string') {
    return value;
  }
  if (path.isAbsolute(value)) {
    return value;
  }
  return path.join(baseDir, value);
}


function loadRawConfig(configPath) {
  var resolvedPath = path.resolve(configPath);
  delete require.cache[resolvedPath];
  return require(resolvedPath);
}


function getConfigPath(defaultConfigPath, env) {
  var source = env || process.env;
  if (source.DAVE_ELECTRON_CONFIG_PATH) {
    return source.DAVE_ELECTRON_CONFIG_PATH;
  }
  return defaultConfigPath;
}


function normalizeConfig(rawConfig, baseDir) {
  return {
    error: null,
    envEnabled: toBoolean(rawConfig.environment && rawConfig.environment.enabled),
    envScriptPath: resolveFromBase(baseDir, rawConfig.environment && rawConfig.environment.path),
    pythonEnabled: toBoolean(rawConfig.python && rawConfig.python.enabled),
    pythonCommand: rawConfig.python && rawConfig.python.command,
    pythonPath: resolveFromBase(baseDir, rawConfig.python && rawConfig.python.path),
    pythonUrl: rawConfig.python && rawConfig.python.url,
    logDebugMode: toBoolean(rawConfig.logDebugMode),
    splash_path: rawConfig.splash_path,
    logsPath: rawConfig.logsPath,
  };
}


function copyConfig(config) {
  return {
    error: config.error,
    envEnabled: config.envEnabled,
    envScriptPath: config.envScriptPath,
    pythonEnabled: config.pythonEnabled,
    pythonCommand: config.pythonCommand,
    pythonPath: config.pythonPath,
    pythonUrl: config.pythonUrl,
    logDebugMode: config.logDebugMode,
    splash_path: config.splash_path,
    logsPath: config.logsPath,
  };
}


function buildErrorConfig(error) {
  return {
    error: error,
    splash_path: DEFAULT_SPLASH_PATH,
  };
}


function hasValue(value) {
  return typeof value === 'string' && value.length > 0;
}


function applyEnvironmentOverrides(config, env, baseDir) {
  var source = env || {};
  var updated = copyConfig(config);

  if (hasValue(source.DAVE_ELECTRON_ENV_ENABLED)) {
    updated.envEnabled = toBoolean(source.DAVE_ELECTRON_ENV_ENABLED);
  }
  if (hasValue(source.DAVE_ELECTRON_ENV_SCRIPT_PATH)) {
    updated.envScriptPath = resolveFromBase(baseDir, source.DAVE_ELECTRON_ENV_SCRIPT_PATH);
  }
  if (hasValue(source.DAVE_ELECTRON_PYTHON_ENABLED)) {
    updated.pythonEnabled = toBoolean(source.DAVE_ELECTRON_PYTHON_ENABLED);
  }
  if (hasValue(source.DAVE_PYTHON_COMMAND)) {
    updated.pythonCommand = source.DAVE_PYTHON_COMMAND;
  }
  if (hasValue(source.DAVE_ELECTRON_PYTHON_COMMAND)) {
    updated.pythonCommand = source.DAVE_ELECTRON_PYTHON_COMMAND;
  }
  if (hasValue(source.DAVE_ELECTRON_PYTHON_PATH)) {
    updated.pythonPath = resolveFromBase(baseDir, source.DAVE_ELECTRON_PYTHON_PATH);
  }
  if (hasValue(source.DAVE_ELECTRON_PYTHON_URL)) {
    updated.pythonUrl = source.DAVE_ELECTRON_PYTHON_URL;
  }
  if (hasValue(source.DAVE_ELECTRON_LOG_DEBUG_MODE)) {
    updated.logDebugMode = toBoolean(source.DAVE_ELECTRON_LOG_DEBUG_MODE);
  }
  if (hasValue(source.DAVE_ELECTRON_LOG_PATH)) {
    updated.logsPath = source.DAVE_ELECTRON_LOG_PATH;
  }

  return updated;
}


function validateConfig(config) {
  ServerRuntime.getPythonServerPort(config.pythonUrl);
  return config;
}


function loadConfig(configPath, baseDir, env) {
  try {
    return validateConfig(
      applyEnvironmentOverrides(
        normalizeConfig(loadRawConfig(configPath), baseDir),
        env || process.env,
        baseDir
      )
    );
  } catch (ex) {
    return buildErrorConfig(ex);
  }
}


module.exports = {
  applyEnvironmentOverrides: applyEnvironmentOverrides,
  buildErrorConfig: buildErrorConfig,
  DEFAULT_SPLASH_PATH: DEFAULT_SPLASH_PATH,
  getConfigPath: getConfigPath,
  loadConfig: loadConfig,
  normalizeConfig: normalizeConfig,
  toBoolean: toBoolean,
  validateConfig: validateConfig,
};
