var assert = require('assert');
var events = require('events');
var path = require('path');

var SmokeChildRunner = require('./electron_smoke_child_runner');


function makeWriter() {
  return {
    text: '',
    write: function(value) {
      this.text += value;
    },
  };
}


function makeFakeChild() {
  var child = new events.EventEmitter();
  child.stdout = new events.EventEmitter();
  child.stderr = new events.EventEmitter();
  child.killCalled = false;
  child.kill = function() {
    child.killCalled = true;
  };
  return child;
}


function testElectronBinaryPathUsesPackageRoot() {
  assert.strictEqual(
    SmokeChildRunner.electronBinaryPath('/repo/src/main/js/electron'),
    path.join('/repo/src/main/js/electron', 'node_modules', '.bin', process.platform === 'win32' ? 'electron.cmd' : 'electron')
  );
}


function testMissingElectronBinaryExitsWithDiagnostic() {
  var stderr = makeWriter();
  var exitCode = null;

  var child = SmokeChildRunner.runElectronSmokeChild({
    electronBin: '/missing/electron',
    exit: function(code) {
      exitCode = code;
    },
    fsExistsSync: function() {
      return false;
    },
    stderr: stderr,
  });

  assert.strictEqual(child, null);
  assert.strictEqual(exitCode, 1);
  assert.ok(stderr.text.indexOf('Electron binary not found: /missing/electron') !== -1);
}


function testSpawnUsesElectronBinaryMainScriptRootAndEnv() {
  var fakeChild = makeFakeChild();
  var calls = [];
  var env = {DAVE_TEST: '1'};

  SmokeChildRunner.runElectronSmokeChild({
    electronBin: '/bin/electron',
    env: env,
    exit: function() {},
    fsExistsSync: function() {
      return true;
    },
    rootDir: '/repo/electron',
    smokeMain: '/repo/electron/test/main.js',
    spawn: function(command, args, options) {
      calls.push({command: command, args: args, options: options});
      return fakeChild;
    },
    setTimeout: function() {
      return 'timer';
    },
  });

  assert.strictEqual(calls.length, 1);
  assert.strictEqual(calls[0].command, '/bin/electron');
  assert.deepStrictEqual(calls[0].args, ['/repo/electron/test/main.js']);
  assert.strictEqual(calls[0].options.cwd, '/repo/electron');
  assert.strictEqual(calls[0].options.env, env);
}


function testSuccessWritesSuccessMessageAndClearsTimer() {
  var fakeChild = makeFakeChild();
  var stdout = makeWriter();
  var clearedTimer = null;
  var exitCode = null;

  SmokeChildRunner.runElectronSmokeChild({
    electronBin: '/bin/electron',
    exit: function(code) {
      exitCode = code;
    },
    fsExistsSync: function() {
      return true;
    },
    clearTimeout: function(timer) {
      clearedTimer = timer;
    },
    setTimeout: function() {
      return 'timer';
    },
    smokeMain: '/main.js',
    spawn: function() {
      return fakeChild;
    },
    stdout: stdout,
    successMessage: 'success smoke',
  });

  fakeChild.emit('close', 0);

  assert.strictEqual(exitCode, 0);
  assert.strictEqual(clearedTimer, 'timer');
  assert.strictEqual(stdout.text, 'success smoke\n');
}


function testFailureWritesCollectedOutput() {
  var fakeChild = makeFakeChild();
  var stderr = makeWriter();
  var exitCode = null;

  SmokeChildRunner.runElectronSmokeChild({
    electronBin: '/bin/electron',
    exit: function(code) {
      exitCode = code;
    },
    fsExistsSync: function() {
      return true;
    },
    setTimeout: function() {
      return 'timer';
    },
    clearTimeout: function() {},
    smokeMain: '/main.js',
    spawn: function() {
      return fakeChild;
    },
    stderr: stderr,
  });

  fakeChild.stdout.emit('data', 'stdout text\n');
  fakeChild.stderr.emit('data', 'stderr text\n');
  fakeChild.emit('close', 7);

  assert.strictEqual(exitCode, 7);
  assert.strictEqual(stderr.text, 'stdout text\nstderr text\n');
}


function testTimeoutKillsChildAndExits() {
  var fakeChild = makeFakeChild();
  var stderr = makeWriter();
  var exitCode = null;
  var timeoutCallback = null;

  SmokeChildRunner.runElectronSmokeChild({
    electronBin: '/bin/electron',
    exit: function(code) {
      exitCode = code;
    },
    fsExistsSync: function() {
      return true;
    },
    setTimeout: function(callback) {
      timeoutCallback = callback;
      return 'timer';
    },
    clearTimeout: function() {},
    smokeMain: '/main.js',
    spawn: function() {
      return fakeChild;
    },
    stderr: stderr,
    timeoutMessage: 'timed out\n',
  });

  timeoutCallback();

  assert.strictEqual(fakeChild.killCalled, true);
  assert.strictEqual(exitCode, 2);
  assert.strictEqual(stderr.text, 'timed out\n');
}


testElectronBinaryPathUsesPackageRoot();
testMissingElectronBinaryExitsWithDiagnostic();
testSpawnUsesElectronBinaryMainScriptRootAndEnv();
testSuccessWritesSuccessMessageAndClearsTimer();
testFailureWritesCollectedOutput();
testTimeoutKillsChildAndExits();

console.log('electron_smoke_child_runner tests passed');
