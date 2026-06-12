var childProcess = require('child_process');
var fs = require('fs');
var os = require('os');
var path = require('path');

var ElectronTestEnv = require('./electron_test_env');
var TempDirHelpers = require('./temp_dir_helpers');


var electronBin = require('electron');
var appDir = path.join(__dirname, '..');
var tempDir = fs.mkdtempSync(path.join(os.tmpdir(), 'dave-electron-config-error-smoke-'));
var missingConfigPath = path.join(tempDir, 'missing-config.js');
var output = '';
var child = null;
var completed = false;
var timeout = null;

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
    console.log('electron config error smoke passed');
  } else {
    console.error(output);
  }
  process.exit(code);
}

if (!fs.existsSync(electronBin)) {
  console.error('Electron binary not found: ' + electronBin);
  process.exit(1);
}

var env = ElectronTestEnv.buildElectronEnv();
env.DAVE_ELECTRON_CONFIG_PATH = missingConfigPath;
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
  if (output.indexOf('DAVE smoke observed error: Error loading DAVE configuration') === -1) {
    output += 'Electron did not report the expected config error\n';
    finish(1);
    return;
  }
  finish(code || 0);
});

timeout = setTimeout(function() {
  output += 'Electron config error smoke timed out\n';
  if (child != null) {
    child.kill();
  }
  finish(2);
}, 30000);
