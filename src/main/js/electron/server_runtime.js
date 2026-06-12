var fs = require('fs');
var path = require('path');

var ALLOWED_RENDERER_FUNCTIONS = [
  "connectionLost",
  "logDebug",
  "logErr",
  "logError",
  "logInfo",
  "logWarn",
  "setProgress",
  "showAboutDialog",
  "showError",
];


function getPythonServerPort(pythonUrl) {
  var match = /^(https?):\/\/[^/:?#]+(?::([0-9]+))?(?:[/?#]|$)/.exec(pythonUrl || "");
  if (match == null) {
    throw new Error("Invalid Python server URL: " + pythonUrl);
  }
  if (match[2]) {
    return match[2];
  }
  return match[1] === "https" ? "443" : "80";
}


function buildServerUrl(baseUrl, endpointPath) {
  if (typeof baseUrl !== "string" || baseUrl.length === 0) {
    throw new Error("Invalid Python server URL: " + baseUrl);
  }
  if (typeof endpointPath !== "string" || endpointPath.length === 0) {
    return baseUrl;
  }
  return baseUrl.replace(/\/+$/, "") + "/" + endpointPath.replace(/^\/+/, "");
}


function encodeFileUrlPath(filePath) {
  var normalized = filePath.replace(/\\/g, "/");
  var encoded = normalized.split("/").map(function(part) {
    return encodeURIComponent(part);
  }).join("/");
  return encoded.replace(/^\/?([A-Za-z])%3A\//, "/$1:/");
}


function buildLocalFileUrl(baseDir, relativePath) {
  if (typeof baseDir !== "string" || baseDir.length === 0) {
    throw new Error("Invalid base directory for file URL: " + baseDir);
  }
  if (typeof relativePath !== "string" || relativePath.length === 0) {
    throw new Error("Invalid relative path for file URL: " + relativePath);
  }

  var relativePathFromBase = relativePath.replace(/\\/g, "/").replace(/^\/+/, "");
  var filePath = path.resolve(baseDir, relativePathFromBase);
  var encodedPath = encodeFileUrlPath(filePath);
  if (encodedPath.charAt(0) !== "/") {
    encodedPath = "/" + encodedPath;
  }
  return "file://" + encodedPath;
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


function directoryExists(directoryPath, fsModule) {
  var fsImpl = fsModule || fs;
  try {
    var stat = fsImpl.statSync(directoryPath);
    if (!stat.isDirectory()) {
      throw new Error("Log directory path is not a directory: " + directoryPath);
    }
    return true;
  } catch (ex) {
    if (ex && ex.code === "ENOENT") {
      return false;
    }
    throw ex;
  }
}


function ensureDirectoryExists(directoryPath, fsModule) {
  var fsImpl = fsModule || fs;
  if (typeof directoryPath !== "string" || directoryPath.length === 0 || directoryPath === ".") {
    return {
      path: directoryPath,
      created: false,
    };
  }

  if (directoryExists(directoryPath, fsImpl)) {
    return {
      path: directoryPath,
      created: false,
    };
  }

  var parentPath = path.dirname(directoryPath);
  if (parentPath && parentPath !== directoryPath && !directoryExists(parentPath, fsImpl)) {
    ensureDirectoryExists(parentPath, fsImpl);
  }
  fsImpl.mkdirSync(directoryPath);
  return {
    path: directoryPath,
    created: true,
  };
}


function buildLogTailPlan(logFilePath, logFileExists) {
  if (!logFileExists) {
    return null;
  }
  return {
    logMessage: "Getting log info from: " + logFilePath,
    command: "tail",
    args: ["-10", logFilePath],
    outputPrefix: "LOGFILE: ",
  };
}


function buildPythonServerArgs(config, port, options) {
  var opts = options || {};
  return [
    config.pythonPath,
    getLogDirectory(opts.logPath),
    opts.scriptDir || "..",
    port,
    opts.buildVersion || "PY_ENV",
  ];
}


function quoteCommandPart(value) {
  var text = String(value);
  if (!/[ \t\n"'\\]/.test(text)) {
    return text;
  }
  return '"' + text.replace(/(["\\$`])/g, "\\$1") + '"';
}


function formatCommandLine(command, args) {
  return [command].concat(args || []).map(quoteCommandPart).join(" ");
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
      args: buildPythonServerArgs(config, port, opts),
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


function shouldCheckPortBeforeLaunch(launchMode) {
  return launchMode !== "disabled";
}


function classifyPortCheckResult(port, inUse, error) {
  if (error != null) {
    return {
      inUse: false,
      logMessage: "Port " + port + " check failed: " + error,
    };
  }
  if (inUse) {
    return {
      inUse: true,
      logMessage: "Port " + port + " is in use!",
    };
  }
  return {
    inUse: false,
    logMessage: "Port " + port + " available!",
  };
}


function shouldAttemptServerConnection(connected, serverConnectionAllowed) {
  return !connected && serverConnectionAllowed;
}


function buildConnectionRetryLogMessage(retries, retryIntervalMs) {
  if (retries % 10 !== 0) {
    return null;
  }
  var seconds = retries * (retryIntervalMs / 1000);
  return "Connecting to server..... " + Math.ceil(seconds) + "s";
}


function buildConnectionFailureAction(failedAttempts, maxConnectionRetries) {
  if (maxConnectionRetries == null || failedAttempts < maxConnectionRetries) {
    return {
      retry: true,
      errorMessage: null,
    };
  }
  return {
    retry: false,
    errorMessage: "Error connecting to Python Server after " + failedAttempts + " attempts|",
  };
}


function buildStopAction(hasMainWindow, hasServerProcess) {
  if (!hasMainWindow) {
    return "ignore";
  }
  if (hasServerProcess) {
    return "shutdown-server";
  }
  return "quit";
}


function splitProcessOutputMessages(data) {
  return String(data)
    .replace(/\r?\n/g, "#")
    .replace(/\\n/g, "#")
    .split("#")
    .filter(function(message) {
      return message !== "";
    });
}


function parseProcessOutput(data, processName) {
  return splitProcessOutputMessages(data).map(function(message) {
    var parts;
    if (message.indexOf("@PROGRESS@") === 0) {
      parts = message.split("|");
      return {
        type: "progress",
        progress: parseInt(parts[1], 10),
        message: parts[2],
      };
    }
    if (message.indexOf("@ERROR@") === 0) {
      parts = message.split("|");
      return {
        type: "error",
        message: parts[1] + "|",
      };
    }
    return {
      type: "log",
      message: processName + ": " + message,
    };
  });
}


function classifyProcessClose(code, hadConnection, processName) {
  if (code == 0) {
    return {
      tailLog: false,
      errorMessage: null,
      connectionLost: Boolean(hadConnection),
      logMessage: processName + " server stopped!",
    };
  }

  var errorMessage = null;
  var connectionLost = false;
  if (parseInt(code, 10) === 10) {
    errorMessage = "Error creating Python Environment|";
  } else if (!hadConnection) {
    errorMessage = "Error launching Python Server|";
  } else {
    connectionLost = true;
  }

  return {
    tailLog: true,
    errorMessage: errorMessage,
    connectionLost: connectionLost,
    logMessage: processName + " server stopped with code: " + code,
  };
}


function classifyProcessSpawnError(error, processName) {
  return {
    errorMessage: "Error creating Python Environment|",
    logMessage: processName + " process spawn error: " + (error && error.message ? error.message : error),
  };
}


function classifyProcessStderr(data, processName, logDebugMode) {
  return {
    logMessage: logDebugMode ? processName + " Error: " + String(data) : null,
  };
}


function normalizeRendererMessage(text) {
  if (text == null || text.replace == null) {
    return text;
  }
  return text.replace(/\r?\n/g, "#")
             .replace(/\\n/g, "#")
             .replace(/\\'/g, "")
             .replace(/\\"/g, "")
             .replace(/\\&/g, "")
             .replace(/\\r/g, "")
             .replace(/\\t/g, "")
             .replace(/\\b/g, "")
             .replace(/\\f/g, "");
}


function toRendererLiteral(value) {
  if (typeof value === "string") {
    return JSON.stringify(normalizeRendererMessage(value));
  }
  if (typeof value === "number") {
    return String(value);
  }
  if (typeof value === "undefined") {
    return "undefined";
  }
  return JSON.stringify(value);
}


function isAllowedRendererFunction(functionName) {
  return ALLOWED_RENDERER_FUNCTIONS.indexOf(functionName) !== -1;
}


function buildRendererFunctionCall(functionName, args) {
  if (!/^[A-Za-z_$][0-9A-Za-z_$]*$/.test(functionName)) {
    throw new Error("Invalid renderer function name: " + functionName);
  }
  if (!isAllowedRendererFunction(functionName)) {
    throw new Error("Unsupported renderer function name: " + functionName);
  }
  return functionName + "(" + (args || []).map(toRendererLiteral).join(", ") + ");";
}


module.exports = {
  ALLOWED_RENDERER_FUNCTIONS: ALLOWED_RENDERER_FUNCTIONS,
  buildRendererFunctionCall: buildRendererFunctionCall,
  buildConnectionRetryLogMessage: buildConnectionRetryLogMessage,
  buildConnectionFailureAction: buildConnectionFailureAction,
  buildLogTailPlan: buildLogTailPlan,
  buildPythonServerArgs: buildPythonServerArgs,
  directoryExists: directoryExists,
  ensureDirectoryExists: ensureDirectoryExists,
  buildLocalFileUrl: buildLocalFileUrl,
  buildServerUrl: buildServerUrl,
  buildServerLaunchPlan: buildServerLaunchPlan,
  buildStopAction: buildStopAction,
  classifyPortCheckResult: classifyPortCheckResult,
  classifyProcessClose: classifyProcessClose,
  classifyProcessSpawnError: classifyProcessSpawnError,
  classifyProcessStderr: classifyProcessStderr,
  expandHomePath: expandHomePath,
  formatCommandLine: formatCommandLine,
  getLogDirectory: getLogDirectory,
  getPythonServerPort: getPythonServerPort,
  isAllowedRendererFunction: isAllowedRendererFunction,
  normalizeRendererMessage: normalizeRendererMessage,
  parseProcessOutput: parseProcessOutput,
  shouldAttemptServerConnection: shouldAttemptServerConnection,
  shouldCheckPortBeforeLaunch: shouldCheckPortBeforeLaunch,
  splitProcessOutputMessages: splitProcessOutputMessages,
};
