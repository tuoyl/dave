var childProcess = require('child_process');
var fs = require('fs');
var net = require('net');
var os = require('os');
var path = require('path');

var ElectronTestEnv = require('./electron_test_env');


var electronBin = require('electron');
var appDir = path.join(__dirname, '..');
var tempDir = fs.mkdtempSync(path.join(os.tmpdir(), 'dave-electron-port-smoke-'));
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
    '    enabled: "true",',
    '    command: "python",',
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

function finish(code, server) {
  if (completed) {
    return;
  }
  completed = true;
  clearTimeout(timeout);
  if (child != null && code !== 0) {
    child.kill();
  }
  server.close(function() {
    cleanup();
    if (code === 0) {
      console.log('electron port conflict smoke passed');
    } else {
      console.error(output);
    }
    process.exit(code);
  });
}

function startElectron(port, server) {
  writeSmokeConfig(port);

  var env = ElectronTestEnv.buildElectronEnv();
  env.DAVE_ELECTRON_CONFIG_PATH = configPath;
  env.DAVE_ELECTRON_HIDE_WINDOW = '1';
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
    finish(1, server);
  });
  child.on('close', function(code) {
    var expected = 'DAVE smoke observed error: Port ' + port + ' already in use!|';
    if (output.indexOf(expected) === -1) {
      output += 'Electron exited before reporting the expected port conflict\n';
      output += 'Expected diagnostic: ' + expected + '\n';
      finish(code || 1, server);
      return;
    }
    finish(code || 0, server);
  });
}

if (!fs.existsSync(electronBin)) {
  console.error('Electron binary not found: ' + electronBin);
  process.exit(1);
}

var server = net.createServer(function(socket) {
  socket.end();
});

server.listen(0, '127.0.0.1', function() {
  var port = server.address().port;
  startElectron(port, server);
});

server.on('error', function(error) {
  output += error.stack || String(error);
  finish(1, server);
});

timeout = setTimeout(function() {
  output += 'Electron port conflict smoke timed out\n';
  if (child != null) {
    child.kill();
  }
  finish(2, server);
}, 30000);
