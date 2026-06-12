var childProcess = require('child_process');
var fs = require('fs');
var path = require('path');

var ElectronTestEnv = require('./electron_test_env');

var electronBin = path.join(__dirname, '..', 'node_modules', '.bin', process.platform === 'win32' ? 'electron.cmd' : 'electron');
var smokeMain = path.join(__dirname, 'frontend_service_renderer_smoke_main.js');

if (!fs.existsSync(electronBin)) {
  console.error('Electron binary not found: ' + electronBin);
  process.exit(1);
}

var child = childProcess.spawn(electronBin, [smokeMain], {
  cwd: path.join(__dirname, '..'),
  env: ElectronTestEnv.buildElectronEnv(),
});
var output = '';
var completed = false;


function finish(code) {
  if (completed) {
    return;
  }
  completed = true;
  clearTimeout(timeout);
  if (code === 0) {
    console.log('electron frontend Service smoke passed');
  } else {
    console.error(output);
  }
  process.exit(code);
}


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

var timeout = setTimeout(function() {
  output += 'Electron frontend Service smoke runner timed out\n';
  child.kill();
  finish(2);
}, 20000);
