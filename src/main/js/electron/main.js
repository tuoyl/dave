const electron = require('electron');
const {ipcMain} = require('electron')
const app = electron.app;
const BrowserWindow = electron.BrowserWindow;

var cp = require('child_process');
var fs = require('fs');
var ElectronConfig = require('./electron_config');
var ElectronMenu = require('./electron_menu');
var ElectronWindowOptions = require('./electron_window_options');
var HttpClient = require('./http_client');
var PortChecker = require('./port_checker');
var ServerRuntime = require('./server_runtime');

let mainWindow;
var retryInterval = ElectronConfig.DEFAULT_CONNECTION_RETRY_INTERVAL_MS;
var httpTimeoutMs = ElectronConfig.DEFAULT_HTTP_TIMEOUT_MS;
var maxConnectionRetries = ElectronConfig.DEFAULT_MAX_CONNECTION_RETRIES;
var retries = 0;
var connected = false;
var subpy = null;
var serverConnectionAllowed = false;
var logEnabled = true;
var logDebugMode = false;
var errorShown = false;
var mainConfig = null;
var LOGS_PATH = "";
var PYTHON_URL = "";

app.on('ready', function() {

  mainConfig = loadConfig();
  console.log('mainConfig: ' + JSON.stringify(mainConfig));

  createWindow(mainConfig.splash_path);

  if (mainConfig.error == null) {

    logDebugMode = mainConfig.logDebugMode;
    retryInterval = mainConfig.connectionRetryIntervalMs;
    httpTimeoutMs = mainConfig.httpTimeoutMs;
    maxConnectionRetries = mainConfig.maxConnectionRetries;
    PYTHON_URL = mainConfig.pythonUrl;
    LOGS_PATH = ServerRuntime.expandHomePath(mainConfig.logsPath, require('os').homedir());

  } else {

    log(formatConfigError(mainConfig));
  }
});

ipcMain.on('onBrowserReady', function(){

  //Browser is loaded and ready, launch Python server.
  if (mainConfig.error != null) {
    sendErrorToWindow(formatConfigError(mainConfig));
    return;
  }
  launchPythonServer(mainConfig, function() {
    console.log('Connecting to server... URL: ' + PYTHON_URL);
    connectToServer ();
  });

});

function loadConfig(){
  return ElectronConfig.loadConfig(ElectronConfig.getConfigPath(__dirname + '/config.js', process.env), __dirname);
}

function formatConfigError(config) {
  return 'Error loading DAVE configuration: </br> ERROR: ' + config.error +  '</br> CWD: ' + __dirname;
}

function launchPythonServer(config, callback) {

  var launchPlan = ServerRuntime.buildServerLaunchPlan(config, {
    logPath: LOGS_PATH,
    pythonCommand: config.pythonCommand,
    scriptDir: config.pythonScriptDir,
    buildVersion: config.buildVersion,
  });
  var port = launchPlan.port;
  if (!ServerRuntime.shouldCheckPortBeforeLaunch(launchPlan.mode)) {
    log('All server modes are disabled on configuration. Connecting anyways...');
    serverConnectionAllowed = true;
    if (callback != null) {
      callback();
    }
    return;
  }

  if (launchPlan.mode === "python") {
    try {
      ServerRuntime.ensureDirectoryExists(ServerRuntime.getLogDirectory(LOGS_PATH));
    } catch (ex) {
      sendErrorToWindow("Error creating log directory|");
      log('Error creating log directory </br> ERROR: ' + ex +  '</br> PATH: ' + LOGS_PATH);
      return;
    }
  }

  checkPortInUse(port, function (inUse) {
    if (!inUse) {
      launchProcess(launchPlan.command, launchPlan.args, launchPlan.processName);

      if (callback != null) {
        callback();
      }
    } else {
      sendErrorToWindow("Port " + port + " already in use!|");
    }
  });

}

function launchProcess(process, argument, processName) {
  try {
    if (logDebugMode) {
      log('Launching ' + processName + '... </br> CMD: ' + ServerRuntime.formatCommandLine(process, argument) + '</br> CWD: ' + __dirname );
    }

    subpy = cp.spawn(process, argument);
    serverConnectionAllowed = true;

    subpy.stdout.on('data', (data) => {
      ServerRuntime.parseProcessOutput(data, processName).forEach(function(event) {
        if (event.type === "progress") {
          sendProgress(event.message, event.progress);
        } else if (event.type === "error") {
          sendErrorToWindow(event.message);
        } else {
          log(event.message);
        }
      });
    });

    subpy.stderr.on('data', (data) => {
      var stderrAction = ServerRuntime.classifyProcessStderr(data, processName, logDebugMode);
      if (stderrAction.logMessage) {
        log(stderrAction.logMessage);
      }
    });

    subpy.on('error', (error) => {
      serverConnectionAllowed = false;
      var spawnErrorAction = ServerRuntime.classifyProcessSpawnError(error, processName);
      sendErrorToWindow(spawnErrorAction.errorMessage);
      log(spawnErrorAction.logMessage);
    });

    subpy.on('close', (code) => {

      serverConnectionAllowed = false;
      var hadConnection = connected;
      connected = false;
      subpy = null;
      retries = 0;

      var closeAction = ServerRuntime.classifyProcessClose(code, hadConnection, processName);
      if (closeAction.tailLog) {
        getTailFromLogFile(LOGS_PATH);
      }
      if (closeAction.errorMessage != null) {
        sendErrorToWindow(closeAction.errorMessage);
      }
      if (closeAction.connectionLost) {
        connectionLost();
      }
      log(closeAction.logMessage);
    });

  } catch (ex) {
    sendErrorToWindow("Error creating environment|");
    log('Error on launchProcess </br> ERROR: ' + ex +  '</br> CWD: ' + __dirname);
    return false;
  }
}

function connectToServer (){

  if (ServerRuntime.shouldAttemptServerConnection(connected, serverConnectionAllowed)) {

    var retryLogMessage = ServerRuntime.buildConnectionRetryLogMessage(retries, retryInterval);
    if (retryLogMessage != null){
      log(retryLogMessage);
    }

    HttpClient.getText(PYTHON_URL, {timeoutMs: httpTimeoutMs})
      .then(function(htmlString){

        connected = true;
        console.log('Server started!');
        loadDaveContents(PYTHON_URL);
        if (!logDebugMode){
          //If app is not in debug mode, show app menu, reload page and dev tools are disbled.
          prepareMenu();
        }
      })
      .catch(function(err){

        console.log('Connection error: ' + err);
        retries ++;
        var failureAction = ServerRuntime.buildConnectionFailureAction(retries, maxConnectionRetries);
        if (!failureAction.retry) {
          serverConnectionAllowed = false;
          sendErrorToWindow(failureAction.errorMessage);
          return;
        }
        setTimeout (function(){
                                console.log('...');
                                connectToServer();
                              }, retryInterval);
      });
    } else if (serverConnectionAllowed) {

      console.log('Just connected');
    }
}

function createWindow (splash_path){
  console.log('Creating splash: ' + splash_path);
  mainWindow = new BrowserWindow(ElectronWindowOptions.buildWindowOptions(__dirname, process.env));
  mainWindow.loadURL(ServerRuntime.buildLocalFileUrl(__dirname, splash_path));
  mainWindow.on('closed', function() { stop(); });
  //mainWindow.webContents.openDevTools();
}

function loadDaveContents (url){
  mainWindow.loadURL(url);
  if (logDebugMode){
    //If app is in debug mode, clears browser cache
    mainWindow.webContents.session.clearCache(function(){})
  }
  mainWindow.webContents.on('did-finish-load', function() {
    log("Electron Version: " + process.versions.electron +
        ", Chrome Version: " + process.versions.chrome +
        ", NODE Version: " + process.version +
        ", Platform: " + process.platform, "Info");
    if (process.env.DAVE_ELECTRON_SMOKE_EXIT_AFTER_LOAD === '1') {
      console.log('DAVE smoke exit after load');
      stop();
    }
  });
}

function log (msg, mode){
  if (logEnabled){
    console.log(msg);
    logToWindow(msg, mode);
  }
}

function logToWindow (msg, mode){
  if (mainWindow != null) {
    var logCmd = "logError";
    if (!isNull(mode)) {
      //Supported modes: Debug, Info, Warn, Err
      logCmd = "log" + mode;
    }
    executeRendererFunction(logCmd, [msg]);
  }
}

function sendErrorToWindow (msg){
  if (mainWindow != null) {
    if (!errorShown) {
      errorShown = true;
      executeRendererFunction("showError", [msg]);
      if (process.env.DAVE_ELECTRON_SMOKE_EXIT_ON_ERROR === '1') {
        console.log('DAVE smoke observed error: ' + msg);
        app.quit();
      }
    } else {
      log(msg);
    }
  }
}

function sendProgress (msg, progress){
  if (mainWindow != null) {
    executeRendererFunction("setProgress", [msg, progress]);
  }
}

function connectionLost (){
  if (mainWindow != null) {
    executeRendererFunction("connectionLost", []);
  }
}

function executeRendererFunction(functionName, args) {
  mainWindow.webContents.executeJavaScript(ServerRuntime.buildRendererFunctionCall(functionName, args));
}

function getTailFromLogFile (logFilePath) {
  var tailPlan = ServerRuntime.buildLogTailPlan(logFilePath, fs.existsSync(logFilePath));
  if (tailPlan != null) {
    log(tailPlan.logMessage, "Warn");
    var tailProc = cp.spawn(tailPlan.command, tailPlan.args);
    var stdout = "";
    tailProc.stdout.on('data', (data) => {
      stdout += data;
    });
    tailProc.on('close', (code) => {
      log(tailPlan.outputPrefix + stdout);
    });
  }
}

app.on('window-all-closed', function() {
    stop();
});

if (process.env.DAVE_ELECTRON_SMOKE_STOP_ON_SIGNAL === '1' && process.platform !== 'win32') {
  process.on('SIGUSR2', function() {
    console.log('DAVE smoke stop signal received');
    stop();
  });
}

ipcMain.on('relaunchServer', function(){
  if (logDebugMode) {
    log('Relaunching Python Server...', "Warn");
  }
  launchPythonServer(mainConfig, null);
});

ipcMain.on('connectedToServer', function(){
  if (logDebugMode) {
    log('DAVE connected to Python Server...', "Info");
  }
  connected = true;
});

ipcMain.on('enableLogError', function(){
  logEnabled = true;
});

ipcMain.on('disableLogError', function(){
  logEnabled = false;
});

function stop (){
  var stopAction = ServerRuntime.buildStopAction(mainWindow != null, subpy != null);
  if (stopAction === "ignore") {
    return;
  }
  mainWindow = null;
  if (stopAction === "shutdown-server") {
    console.log('Stopping server!');
    sendkillToServer ();
  } else {
    app.quit();
  }
}

function sendkillToServer (){
  connected = false;
  try {
    HttpClient.get(ServerRuntime.buildServerUrl(PYTHON_URL, '/shutdown'), function (error, response, body) {
      setTimeout (function(){
                    killServer();
                    delayedQuit();
                  }
                  , retryInterval);
    }, {timeoutMs: httpTimeoutMs});
  } catch (ex) {
    killServer();
    delayedQuit();
  }
}

function killServer (){
  if (subpy != null) {
    subpy.kill('SIGINT');
  }
}

function delayedQuit(){
  setTimeout (function(){ app.quit(); }, retryInterval);
}

function showAbout(){
  if (mainWindow != null) {
    executeRendererFunction("showAboutDialog", []);
  }
}

function prepareMenu (){

    electron.Menu.setApplicationMenu(electron.Menu.buildFromTemplate(
      ElectronMenu.buildMenuTemplate({
        showAbout: function() { showAbout(); },
        quit: function() { stop(); },
      })
    ));
}

function checkPortInUse(port, callback) {
  PortChecker.checkPortInUse(port, function(inUse, error) {
     var portCheckAction = ServerRuntime.classifyPortCheckResult(port, inUse, error);
     console.log(portCheckAction.logMessage);
     callback(portCheckAction.inUse);
  });
}

function isNull (value) {
  return (value === undefined) || (value == null);
}
