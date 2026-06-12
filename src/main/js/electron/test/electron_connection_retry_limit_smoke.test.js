var childProcess = require('child_process');
var fs = require('fs');
var net = require('net');
var os = require('os');
var path = require('path');

var ElectronTestEnv = require('./electron_test_env');


var electronBin = require('electron');
var appDir = path.join(__dirname, '..');
var tempDir = fs.mkdtempSync(path.join(os.tmpdir(), 'dave-electron-retry-limit-smoke-'));
var configPath = path.join(tempDir, 'config.js');
var output = '';
var child = null;
var completed = false;
var timeout = null;


function writeSmokeConfig(port) {
  var config = [
    'module.exports = {',
    '  environment: { enabled: "false", path: "" },',
    '  python: {',
    '    enabled: "false",',
    '    command: "",',
    '    path: "",',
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


function finish(code) {
  if (completed) {
    return;
  }
  completed = true;
  clearTimeout(timeout);
  cleanup();
  if (code === 0) {
    console.log('electron connection retry limit smoke passed');
  } else {
    console.error(output);
  }
  process.exit(code);
}


function startElectron(port) {
  writeSmokeConfig(port);

  var env = ElectronTestEnv.buildElectronEnv();
  env.DAVE_ELECTRON_CONFIG_PATH = configPath;
  env.DAVE_ELECTRON_HIDE_WINDOW = '1';
  env.DAVE_ELECTRON_HTTP_TIMEOUT_MS = '25';
  env.DAVE_ELECTRON_MAX_CONNECTION_RETRIES = '2';
  env.DAVE_ELECTRON_RETRY_INTERVAL_MS = '25';
  env.DAVE_ELECTRON_SMOKE_EXIT_ON_ERROR = '1';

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
    var expected = 'DAVE smoke observed error: Error connecting to Python Server after 2 attempts|';
    if (output.indexOf(expected) === -1) {
      output += 'Electron exited before reporting the expected retry-limit error\n';
      output += 'Expected diagnostic: ' + expected + '\n';
      finish(code || 1);
      return;
    }
    finish(code || 0);
  });
}


if (!fs.existsSync(electronBin)) {
  console.error('Electron binary not found: ' + electronBin);
  process.exit(1);
}


var portSelector = net.createServer(function(socket) {
  socket.end();
});

portSelector.listen(0, '127.0.0.1', function() {
  var port = portSelector.address().port;
  portSelector.close(function() {
    startElectron(port);
  });
});

portSelector.on('error', function(error) {
  output += error.stack || String(error);
  finish(1);
});

timeout = setTimeout(function() {
  output += 'Electron connection retry limit smoke timed out\n';
  if (child != null) {
    child.kill();
  }
  finish(2);
}, 30000);
