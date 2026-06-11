var childProcess = require('child_process');
var path = require('path');

var SmokeRunner = require('./electron_phase4_smoke_runner');

process.exit(SmokeRunner.runSmokeChecks({
  cwd: path.join(__dirname, '..'),
  env: process.env,
  nodePath: process.execPath,
  spawnSync: childProcess.spawnSync,
  stderr: process.stderr,
  stdout: process.stdout,
  testDir: __dirname,
}));
