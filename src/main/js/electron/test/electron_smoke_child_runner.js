var childProcess = require('child_process');
var fs = require('fs');
var path = require('path');

var ElectronTestEnv = require('./electron_test_env');


function electronBinaryPath(rootDir) {
  return path.join(
    rootDir,
    'node_modules',
    '.bin',
    process.platform === 'win32' ? 'electron.cmd' : 'electron'
  );
}


function runElectronSmokeChild(options) {
  var opts = options || {};
  var testDir = opts.testDir || __dirname;
  var rootDir = opts.rootDir || path.join(testDir, '..');
  var smokeMain = opts.smokeMain;
  var electronBin = opts.electronBin || electronBinaryPath(rootDir);
  var fsExistsSync = opts.fsExistsSync || fs.existsSync;
  var spawn = opts.spawn || childProcess.spawn;
  var stdout = opts.stdout || process.stdout;
  var stderr = opts.stderr || process.stderr;
  var exit = opts.exit || process.exit;
  var setTimer = opts.setTimeout || setTimeout;
  var clearTimer = opts.clearTimeout || clearTimeout;
  var timeoutMs = opts.timeoutMs || 20000;
  var timeoutMessage = opts.timeoutMessage || 'Electron smoke runner timed out\n';
  var successMessage = opts.successMessage || 'electron smoke passed';
  var output = '';
  var completed = false;
  var timeout = null;
  var child = null;

  function finish(code) {
    if (completed) {
      return;
    }
    completed = true;
    clearTimer(timeout);
    if (code === 0) {
      stdout.write(successMessage + '\n');
    } else {
      stderr.write(output);
    }
    exit(code);
  }

  if (!fsExistsSync(electronBin)) {
    stderr.write('Electron binary not found: ' + electronBin + '\n');
    exit(1);
    return null;
  }

  child = spawn(electronBin, [smokeMain], {
    cwd: rootDir,
    env: opts.env || ElectronTestEnv.buildElectronEnv(),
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
    finish(code);
  });

  timeout = setTimer(function() {
    output += timeoutMessage;
    child.kill();
    finish(2);
  }, timeoutMs);

  return child;
}


module.exports = {
  electronBinaryPath: electronBinaryPath,
  runElectronSmokeChild: runElectronSmokeChild,
};
