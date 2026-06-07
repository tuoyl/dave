var childProcess = require('child_process');
var fs = require('fs');
var http = require('http');
var os = require('os');
var path = require('path');

var ElectronTestEnv = require('./electron_test_env');


var electronBin = require('electron');
var appDir = path.join(__dirname, '..');
var tempDir = fs.mkdtempSync(path.join(os.tmpdir(), 'dave-electron-python-smoke-'));
var configPath = path.join(tempDir, 'config.js');
var pythonCommand = process.env.DAVE_PYTHON_COMMAND || process.env.PYTHON || 'python';
var output = '';
var child = null;
var completed = false;
var timeout = null;
var selectedPort = null;

function writeSmokeConfig(port) {
  var config = [
    'module.exports = {',
    '  environment: { enabled: "false", path: "" },',
    '  python: {',
    '    enabled: "true",',
    '    command: ' + JSON.stringify(pythonCommand) + ',',
    '    path: "../../python/server.py",',
    '    url: "http://127.0.0.1:' + port + '"',
    '  },',
    '  logDebugMode: "true",',
    '  logsPath: ' + JSON.stringify(path.join(tempDir, 'flaskserver.log')) + ',',
    '  splash_path: "/../../resources/templates/splash_page.html"',
    '};',
    ''
  ].join('\n');
  fs.writeFileSync(configPath, config);
}

function cleanup() {
  try {
    fs.readdirSync(tempDir).forEach(function(filename) {
      fs.unlinkSync(path.join(tempDir, filename));
    });
    fs.rmdirSync(tempDir);
  } catch (ex) {
    output += 'Cleanup failed: ' + ex + '\n';
  }
}

function exitWith(code) {
  cleanup();
  if (code === 0) {
    console.log('electron python server smoke passed');
  } else {
    console.error(output);
  }
  process.exit(code);
}

function isPortClosed(port, callback) {
  var req = http.get({
    hostname: '127.0.0.1',
    port: port,
    path: '/',
    timeout: 1000
  }, function(res) {
    res.resume();
    callback(false);
  });

  req.on('timeout', function() {
    req.abort();
    callback(true);
  });
  req.on('error', function() {
    callback(true);
  });
}

function finish(code) {
  if (completed) {
    return;
  }
  completed = true;
  clearTimeout(timeout);

  if (child != null && code !== 0) {
    child.kill();
  }

  if (selectedPort == null) {
    exitWith(code);
    return;
  }

  setTimeout(function() {
    isPortClosed(selectedPort, function(closed) {
      if (code === 0 && !closed) {
        output += 'Python server port still responds after Electron shutdown: ' + selectedPort + '\n';
        exitWith(1);
        return;
      }
      exitWith(code);
    });
  }, 1000);
}

function startElectron(port) {
  selectedPort = port;
  writeSmokeConfig(port);

  var env = ElectronTestEnv.buildElectronEnv();
  env.DAVE_ELECTRON_CONFIG_PATH = configPath;
  env.DAVE_ELECTRON_HIDE_WINDOW = '1';
  env.DAVE_ELECTRON_SMOKE_EXIT_AFTER_LOAD = '1';

  child = childProcess.spawn(electronBin, ['.'], {
    cwd: appDir,
    env: env
  });

  child.stdout.on('data', function(data) {
    output += String(data);
  });
  child.stderr.on('data', function(data) {
    output += String(data);
  });
  child.on('error', function(error) {
    output += error.stack || String(error);
    finish(1);
  });
  child.on('close', function(code) {
    if (output.indexOf('Server started!') === -1) {
      output += 'Electron exited before reporting server startup\n';
      finish(code || 1);
      return;
    }
    if (output.indexOf('DAVE smoke exit after load') === -1) {
      output += 'Electron exited before smoke shutdown hook ran\n';
      finish(code || 1);
      return;
    }
    finish(code || 0);
  });
}

function reservePort(callback) {
  var server = http.createServer();
  server.listen(0, '127.0.0.1', function() {
    var port = server.address().port;
    server.close(function() {
      callback(port);
    });
  });
}

if (!fs.existsSync(electronBin)) {
  console.error('Electron binary not found: ' + electronBin);
  process.exit(1);
}

reservePort(startElectron);

timeout = setTimeout(function() {
  output += 'Electron Python server smoke timed out\n';
  if (selectedPort != null) {
    output += 'Selected port: ' + selectedPort + '\n';
  }
  finish(2);
}, 60000);
