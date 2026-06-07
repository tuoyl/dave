var path = require('path');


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


function normalizeConfig(rawConfig, baseDir) {
  return {
    error: null,
    envEnabled: toBoolean(rawConfig.environment && rawConfig.environment.enabled),
    envScriptPath: resolveFromBase(baseDir, rawConfig.environment && rawConfig.environment.path),
    pythonEnabled: toBoolean(rawConfig.python && rawConfig.python.enabled),
    pythonPath: resolveFromBase(baseDir, rawConfig.python && rawConfig.python.path),
    pythonUrl: rawConfig.python && rawConfig.python.url,
    logDebugMode: toBoolean(rawConfig.logDebugMode),
    splash_path: rawConfig.splash_path,
    logsPath: rawConfig.logsPath,
  };
}


function loadConfig(configPath, baseDir) {
  try {
    return normalizeConfig(loadRawConfig(configPath), baseDir);
  } catch (ex) {
    return { error: ex };
  }
}


module.exports = {
  loadConfig: loadConfig,
  normalizeConfig: normalizeConfig,
  toBoolean: toBoolean,
};
