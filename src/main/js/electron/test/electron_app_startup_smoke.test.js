var childProcess = require('child_process');
var fs = require('fs');
var http = require('http');
var os = require('os');
var path = require('path');

var ElectronTestEnv = require('./electron_test_env');


var electronBin = require('electron');
var appDir = path.join(__dirname, '..');
var tempDir = fs.mkdtempSync(path.join(os.tmpdir(), 'dave-electron-smoke-'));
var configPath = path.join(tempDir, 'config.js');
var rootRequests = 0;
var output = '';
var child = null;
var completed = false;
var stoppingAfterSuccess = false;
var timeout = null;

function writeSmokeConfig(port) {
  var config = [
    'module.exports = {',
    '  environment: { enabled: "false", path: "" },',
    '  python: { enabled: "false", path: "", url: "http://127.0.0.1:' + port + '" },',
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

function finish(code, server) {
  if (completed) {
    return;
  }
  completed = true;
  clearTimeout(timeout);

  var exited = false;
  function exitNow() {
    if (exited) {
      return;
    }
    exited = true;
    cleanup();
    if (code === 0) {
      console.log('electron app startup smoke passed');
    } else {
      console.error(output);
    }
    process.exit(code);
  }

  server.close(exitNow);
  setTimeout(exitNow, 1000);
}

function stopAfterSuccess(server) {
  if (stoppingAfterSuccess) {
    return;
  }
  stoppingAfterSuccess = true;
  output += 'Observed readiness probe and BrowserWindow load requests\n';
  child.kill();
  setTimeout(function() {
    finish(0, server);
  }, 5000);
}

if (!fs.existsSync(electronBin)) {
  console.error('Electron binary not found: ' + electronBin);
  process.exit(1);
}

var server = http.createServer(function(req, res) {
  if (req.url === '/') {
    rootRequests += 1;
    output += 'Fake server root request #' + rootRequests + '\n';
  }
  res.writeHead(200, { 'Content-Type': 'text/html' });
  res.end('<!doctype html><html><head><title>DAVE Smoke</title></head><body>ok</body></html>');

  if (rootRequests >= 2) {
    stopAfterSuccess(server);
  }
});

server.listen(0, '127.0.0.1', function() {
  var port = server.address().port;
  writeSmokeConfig(1);

  var env = ElectronTestEnv.buildElectronEnv();
  env.DAVE_ELECTRON_CONFIG_PATH = configPath;
  env.DAVE_ELECTRON_PYTHON_URL = 'http://127.0.0.1:' + port;
  env.DAVE_ELECTRON_HIDE_WINDOW = '1';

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
    finish(1, server);
  });
  child.on('close', function(code) {
    if (stoppingAfterSuccess) {
      finish(0, server);
      return;
    }
    output += 'Electron app startup smoke exited before success with code ' + code + '\n';
    output += 'Fake server root requests: ' + rootRequests + '\n';
    finish(code || 1, server);
  });
});

server.on('error', function(error) {
  output += error.stack || String(error);
  finish(1, server);
});

timeout = setTimeout(function() {
  output += 'Electron app startup smoke timed out\n';
  output += 'Fake server root requests: ' + rootRequests + '\n';
  if (child != null) {
    child.kill();
  }
  finish(2, server);
}, 30000);
