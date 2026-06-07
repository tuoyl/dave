var path = require('path');


function getPythonServerPort(pythonUrl) {
  var match = /^(https?):\/\/[^/:]+(?::([0-9]+))?/.exec(pythonUrl || "");
  if (match == null) {
    throw new Error("Invalid Python server URL: " + pythonUrl);
  }
  if (match[2]) {
    return match[2];
  }
  return match[1] === "https" ? "443" : "80";
}


function expandHomePath(value, homeDir) {
  if (typeof value !== "string") {
    return value;
  }
  return value.replace("$HOME", homeDir);
}


function getLogDirectory(logPath) {
  if (typeof logPath !== "string" || logPath.length === 0) {
    return ".";
  }
  return path.dirname(logPath);
}


function buildServerLaunchPlan(config, options) {
  var opts = options || {};
  var port = getPythonServerPort(config.pythonUrl);

  if (!config.pythonEnabled && !config.envEnabled) {
    return {
      mode: "disabled",
      port: port,
      command: null,
      args: [],
      processName: null,
    };
  }

  if (config.pythonEnabled) {
    return {
      mode: "python",
      port: port,
      command: opts.pythonCommand || "python",
      args: [
        config.pythonPath,
        getLogDirectory(opts.logPath),
        opts.scriptDir || "..",
        port,
        opts.buildVersion || "PY_ENV",
      ],
      processName: "Python",
    };
  }

  return {
    mode: "environment",
    port: port,
    command: opts.shell || "/bin/bash",
    args: [config.envScriptPath],
    processName: "E&P",
  };
}


module.exports = {
  buildServerLaunchPlan: buildServerLaunchPlan,
  expandHomePath: expandHomePath,
  getLogDirectory: getLogDirectory,
  getPythonServerPort: getPythonServerPort,
};
