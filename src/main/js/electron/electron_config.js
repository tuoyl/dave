var path = require('path');
var fs = require('fs');
var HttpClient = require('./http_client');
var ServerRuntime = require('./server_runtime');

var DEFAULT_SPLASH_PATH = '/../../resources/templates/splash_page.html';
var DEFAULT_CONNECTION_RETRY_INTERVAL_MS = 500;
var DEFAULT_HTTP_TIMEOUT_MS = HttpClient.DEFAULT_TIMEOUT_MS;
var DEFAULT_MAX_CONNECTION_RETRIES = null;


function toBoolean(value) {
  return value === true || value === 'true';
}


function parsePositiveInteger(value, defaultValue, fieldName) {
  if (value === undefined || value === null || value === '') {
    return defaultValue;
  }
  var parsed = Number(value);
  if (!isFinite(parsed) || Math.floor(parsed) !== parsed || parsed <= 0) {
    throw new Error('Invalid positive integer for ' + fieldName + ': ' + value);
  }
  return parsed;
}


function resolveFromBase(baseDir, value) {
  if (typeof value !== 'string') {
    return value;
  }
  if (value.length === 0) {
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
    pythonScriptDir: resolveFromBase(baseDir, rawConfig.python && rawConfig.python.scriptDir),
    pythonUrl: rawConfig.python && rawConfig.python.url,
    buildVersion: rawConfig.buildVersion,
    logDebugMode: toBoolean(rawConfig.logDebugMode),
    splash_path: rawConfig.splash_path,
    logsPath: rawConfig.logsPath,
    connectionRetryIntervalMs: parsePositiveInteger(
      rawConfig.connectionRetryIntervalMs,
      DEFAULT_CONNECTION_RETRY_INTERVAL_MS,
      'connectionRetryIntervalMs'
    ),
    httpTimeoutMs: parsePositiveInteger(
      rawConfig.httpTimeoutMs,
      DEFAULT_HTTP_TIMEOUT_MS,
      'httpTimeoutMs'
    ),
    maxConnectionRetries: parsePositiveInteger(
      rawConfig.maxConnectionRetries,
      DEFAULT_MAX_CONNECTION_RETRIES,
      'maxConnectionRetries'
    ),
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
    pythonScriptDir: config.pythonScriptDir,
    pythonUrl: config.pythonUrl,
    buildVersion: config.buildVersion,
    logDebugMode: config.logDebugMode,
    splash_path: config.splash_path,
    logsPath: config.logsPath,
    connectionRetryIntervalMs: config.connectionRetryIntervalMs,
    httpTimeoutMs: config.httpTimeoutMs,
    maxConnectionRetries: config.maxConnectionRetries,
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


function requireNonEmptyString(value, fieldName) {
  if (!hasValue(value)) {
    throw new Error('Missing required Electron config value: ' + fieldName);
  }
}


function requireExistingPath(value, fieldName) {
  requireNonEmptyString(value, fieldName);
  if (!fs.existsSync(value)) {
    throw new Error('Missing Electron config path: ' + fieldName + ' (' + value + ')');
  }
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
  if (hasValue(source.DAVE_ELECTRON_PYTHON_SCRIPT_DIR)) {
    updated.pythonScriptDir = resolveFromBase(baseDir, source.DAVE_ELECTRON_PYTHON_SCRIPT_DIR);
  }
  if (hasValue(source.DAVE_ELECTRON_PYTHON_URL)) {
    updated.pythonUrl = source.DAVE_ELECTRON_PYTHON_URL;
  }
  if (hasValue(source.DAVE_ELECTRON_BUILD_VERSION)) {
    updated.buildVersion = source.DAVE_ELECTRON_BUILD_VERSION;
  }
  if (hasValue(source.DAVE_ELECTRON_LOG_DEBUG_MODE)) {
    updated.logDebugMode = toBoolean(source.DAVE_ELECTRON_LOG_DEBUG_MODE);
  }
  if (hasValue(source.DAVE_ELECTRON_LOG_PATH)) {
    updated.logsPath = source.DAVE_ELECTRON_LOG_PATH;
  }
  if (hasValue(source.DAVE_ELECTRON_RETRY_INTERVAL_MS)) {
    updated.connectionRetryIntervalMs = parsePositiveInteger(
      source.DAVE_ELECTRON_RETRY_INTERVAL_MS,
      DEFAULT_CONNECTION_RETRY_INTERVAL_MS,
      'DAVE_ELECTRON_RETRY_INTERVAL_MS'
    );
  }
  if (hasValue(source.DAVE_ELECTRON_HTTP_TIMEOUT_MS)) {
    updated.httpTimeoutMs = parsePositiveInteger(
      source.DAVE_ELECTRON_HTTP_TIMEOUT_MS,
      DEFAULT_HTTP_TIMEOUT_MS,
      'DAVE_ELECTRON_HTTP_TIMEOUT_MS'
    );
  }
  if (hasValue(source.DAVE_ELECTRON_MAX_CONNECTION_RETRIES)) {
    updated.maxConnectionRetries = parsePositiveInteger(
      source.DAVE_ELECTRON_MAX_CONNECTION_RETRIES,
      DEFAULT_MAX_CONNECTION_RETRIES,
      'DAVE_ELECTRON_MAX_CONNECTION_RETRIES'
    );
  }

  return updated;
}


function validateConfig(config) {
  ServerRuntime.getPythonServerPort(config.pythonUrl);
  if (config.pythonEnabled) {
    requireExistingPath(config.pythonPath, 'python.path');
  } else if (config.envEnabled) {
    requireExistingPath(config.envScriptPath, 'environment.path');
  }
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
  DEFAULT_CONNECTION_RETRY_INTERVAL_MS: DEFAULT_CONNECTION_RETRY_INTERVAL_MS,
  DEFAULT_HTTP_TIMEOUT_MS: DEFAULT_HTTP_TIMEOUT_MS,
  DEFAULT_MAX_CONNECTION_RETRIES: DEFAULT_MAX_CONNECTION_RETRIES,
  DEFAULT_SPLASH_PATH: DEFAULT_SPLASH_PATH,
  getConfigPath: getConfigPath,
  loadConfig: loadConfig,
  normalizeConfig: normalizeConfig,
  parsePositiveInteger: parsePositiveInteger,
  requireExistingPath: requireExistingPath,
  requireNonEmptyString: requireNonEmptyString,
  toBoolean: toBoolean,
  validateConfig: validateConfig,
};
