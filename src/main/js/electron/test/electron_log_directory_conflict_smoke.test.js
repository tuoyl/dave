var childProcess = require('child_process');
var fs = require('fs');
var os = require('os');
var path = require('path');

var ElectronTestEnv = require('./electron_test_env');
var TempDirHelpers = require('./temp_dir_helpers');


var electronBin = require('electron');
var appDir = path.join(__dirname, '..');
var tempDir = fs.mkdtempSync(path.join(os.tmpdir(), 'dave-electron-log-dir-conflict-smoke-'));
var configPath = path.join(tempDir, 'config.js');
var logDirectoryPath = path.join(tempDir, 'not-a-directory');
var output = '';
var child = null;
var completed = false;
var timeout = null;


function writeSmokeConfig() {
  fs.writeFileSync(logDirectoryPath, 'not a directory');

  var config = [
    'module.exports = {',
    '  environment: { enabled: "false", path: "" },',
    '  python: {',
    '    enabled: "true",',
    '    command: "python",',
    '    path: "../../python/server.py",',
    '    url: "http://127.0.0.1:59999"',
    '  },',
    '  logDebugMode: "true",',
    '  logsPath: ' + JSON.stringify(path.join(logDirectoryPath, 'flaskserver.log')) + ',',
    '  splash_path: "/../../resources/templates/splash_page.html"',
    '};',
    ''
  ].join('\n');
  fs.writeFileSync(configPath, config);
}


function cleanup() {
  try {
    TempDirHelpers.removeDirectoryRecursive(tempDir);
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
    console.log('electron log directory conflict smoke passed');
  } else {
    console.error(output);
  }
  process.exit(code);
}


if (!fs.existsSync(electronBin)) {
  console.error('Electron binary not found: ' + electronBin);
  process.exit(1);
}

writeSmokeConfig();

var env = ElectronTestEnv.buildElectronEnv();
env.DAVE_ELECTRON_CONFIG_PATH = configPath;
env.DAVE_ELECTRON_HIDE_WINDOW = '1';
env.DAVE_ELECTRON_SMOKE_EXIT_ON_ERROR = '1';

child = childProcess.spawn(electronBin, ['.'], {
  cwd: appDir,
  env: env,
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
  if (output.indexOf('DAVE smoke observed error: Error creating log directory|') === -1) {
    output += 'Electron did not report the expected log directory error\n';
    finish(1);
    return;
  }
  if (output.indexOf('Log directory path is not a directory: ' + logDirectoryPath) === -1) {
    output += 'Electron did not log the log directory conflict detail\n';
    finish(1);
    return;
  }
  finish(code || 0);
});

timeout = setTimeout(function() {
  output += 'Electron log directory conflict smoke timed out\n';
  if (child != null) {
    child.kill();
  }
  finish(2);
}, 30000);
