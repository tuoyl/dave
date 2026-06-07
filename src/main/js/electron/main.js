const electron = require('electron');
const {ipcMain} = require('electron')
const app = electron.app;
const BrowserWindow = electron.BrowserWindow;

var cp = require('child_process');
var fs = require('fs');
var ElectronConfig = require('./electron_config');
var HttpClient = require('./http_client');
var PortChecker = require('./port_checker');
var ServerRuntime = require('./server_runtime');

let mainWindow,
    windowParams = {
        width:1200,
        height: 700,
        minHeight: 300,
        minWidth: 768,
        icon: "resources/resources/static/img/icon.png",
        webPreferences: {
          nodeIntegration: false,
          preload: __dirname + "/preload.js"
        }
    };
if (process.env.DAVE_ELECTRON_HIDE_WINDOW === '1') {
  windowParams.show = false;
}
var retryInterval = 0.5 * 1000;
var retries = 0;
var connected = false;
var subpy = null;
var processRunning = false;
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
    PYTHON_URL = mainConfig.pythonUrl;
    LOGS_PATH = ServerRuntime.expandHomePath(mainConfig.logsPath, require('os').homedir());

  } else {

    log('Error loading DAVE configuration: </br> ERROR: ' + mainConfig.error +  '</br> CWD: ' + __dirname);
  }
});

ipcMain.on('onBrowserReady', function(){

  //Browser is loaded and ready, launch Python server.
  launchPythonServer(mainConfig, function() {
    console.log('Connecting to server... URL: ' + PYTHON_URL);
    connectToServer ();
  });

});

function loadConfig(){
  return ElectronConfig.loadConfig(ElectronConfig.getConfigPath(__dirname + '/config.js', process.env), __dirname);
}

function launchPythonServer(config, callback) {

  var launchPlan = ServerRuntime.buildServerLaunchPlan(config, {
    logPath: LOGS_PATH,
    pythonCommand: config.pythonCommand,
    scriptDir: '..',
    buildVersion: 'PY_ENV'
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
      log('Launching ' + processName + '... </br> CMD: ' + process + " " + argument + '</br> CWD: ' + __dirname );
    }

    subpy = cp.spawn(process, argument);
    processRunning = true;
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
      if (logDebugMode) {
        log(processName + ' Error: ' + data);
      }
    });

    subpy.on('close', (code) => {

      processRunning = false;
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

    if (retries % 10 == 0){
      var seconds = (retries  * (retryInterval/1000));
      log('Connecting to server..... ' + Math.ceil(seconds) + 's');
    }

    HttpClient.getText(PYTHON_URL)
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
  mainWindow = new BrowserWindow(windowParams);
  mainWindow.loadURL("file://" + __dirname + splash_path);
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
  if (fs.existsSync(logFilePath)) {
    log('Getting log info from: ' + logFilePath, "Warn");
    var tailProc = cp.spawn("tail", [ "-10", logFilePath ]);
    var stdout = "";
    tailProc.stdout.on('data', (data) => {
      stdout += data;
    });
    tailProc.on('close', (code) => {
      log("LOGFILE: " + stdout);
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
  if (mainWindow != null){
    mainWindow = null;
    if (subpy != null) {
      console.log('Stopping server!');
      sendkillToServer ();
    } else {
      app.quit();
    }
  }
}

function sendkillToServer (){
  connected = false;
  try {
    HttpClient.get(PYTHON_URL + '/shutdown', function (error, response, body) {
      setTimeout (function(){
                    killServer();
                    delayedQuit();
                  }
                  , retryInterval);
    });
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

    // Create the Application's main menu
    var template = [{
        label: "DAVE",
        submenu: [
            { label: "About DAVE", click: function() { showAbout(); } },
            { type: "separator" },
            { label: "Quit", accelerator: "Command+Q", click: function() { stop(); }}
        ]}, {
        label: "Edit",
        submenu: [
            { label: "Copy", accelerator: "CmdOrCtrl+C", selector: "copy:" },
            { label: "Paste", accelerator: "CmdOrCtrl+V", selector: "paste:" }
        ]}
    ];

    electron.Menu.setApplicationMenu(electron.Menu.buildFromTemplate(template));
}

function checkPortInUse(port, callback) {
  PortChecker.checkPortInUse(port, function(inUse, error) {
     if (error != null) {
       console.log('Port ' + port + ' check failed: ' + error);
       callback(false);
       return;
     }
     if (inUse) {
       console.log('Port ' + port + ' is in use!');
     } else {
       console.log('Port ' + port + ' available!');
     }
     callback(inUse);
  });
}

function isNull (value) {
  return (value === undefined) || (value == null);
}
