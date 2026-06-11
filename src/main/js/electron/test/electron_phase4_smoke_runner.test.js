var assert = require('assert');
var path = require('path');

var SmokeRunner = require('./electron_phase4_smoke_runner');


function makeWriter() {
  return {
    text: '',
    write: function(value) {
      this.text += value;
    },
  };
}


function testHasPythonCommand() {
  assert.strictEqual(SmokeRunner.hasPythonCommand({}), false);
  assert.strictEqual(SmokeRunner.hasPythonCommand({DAVE_PYTHON_COMMAND: '/env/bin/python'}), true);
  assert.strictEqual(SmokeRunner.hasPythonCommand({PYTHON: '/env/bin/python'}), true);
}


function testBuildSmokeEnvRemovesPythonForNonPythonChecks() {
  var env = SmokeRunner.buildSmokeEnv({
    DAVE_PYTHON_COMMAND: '/env/bin/python',
    PYTHON: '/legacy/python',
    KEEP_ME: 'yes',
  }, {
    name: 'smoke-spawn-error',
  });

  assert.deepStrictEqual(env, {
    KEEP_ME: 'yes',
  });
}


function testBuildSmokeEnvKeepsPythonForPythonServerCheck() {
  var env = SmokeRunner.buildSmokeEnv({
    DAVE_PYTHON_COMMAND: '/env/bin/python',
    PYTHON: '/legacy/python',
    KEEP_ME: 'yes',
  }, {
    name: 'smoke-python-server',
    usesPythonCommand: true,
  });

  assert.deepStrictEqual(env, {
    DAVE_PYTHON_COMMAND: '/env/bin/python',
    PYTHON: '/legacy/python',
    KEEP_ME: 'yes',
  });
}


function testCheckNamesReturnsConfiguredCheckNames() {
  assert.deepStrictEqual(SmokeRunner.checkNames([
    {name: 'first', script: 'first.js'},
    {name: 'second', script: 'second.js'},
  ]), ['first', 'second']);
}


function testListSmokeChecksPrintsConfiguredCheckNames() {
  var stdout = makeWriter();

  var status = SmokeRunner.listSmokeChecks({
    checks: [
      {name: 'first', script: 'first.js'},
      {name: 'second', script: 'second.js'},
    ],
    stdout: stdout,
  });

  assert.strictEqual(status, 0);
  assert.strictEqual(stdout.text, 'first\nsecond\n');
}


function testRunSmokeChecksFailsFastWithoutPython() {
  var stdout = makeWriter();
  var stderr = makeWriter();
  var calls = [];

  var status = SmokeRunner.runSmokeChecks({
    checks: [{name: 'unused', script: 'unused.js'}],
    env: {},
    nodePath: '/node',
    spawnSync: function() {
      calls.push(arguments);
      return {status: 0};
    },
    stderr: stderr,
    stdout: stdout,
    testDir: '/repo/test',
  });

  assert.strictEqual(status, 1);
  assert.strictEqual(calls.length, 0);
  assert.strictEqual(stdout.text, '');
  assert.ok(stderr.text.indexOf('requires DAVE_PYTHON_COMMAND or PYTHON') !== -1);
}


function testRunSmokeChecksUsesIsolatedEnvPerCheck() {
  var stdout = makeWriter();
  var stderr = makeWriter();
  var calls = [];

  var status = SmokeRunner.runSmokeChecks({
    checks: [
      {name: 'smoke-spawn-error', script: 'spawn.js'},
      {name: 'smoke-python-server', script: 'python.js', usesPythonCommand: true},
    ],
    env: {
      DAVE_PYTHON_COMMAND: '/env/bin/python',
      PYTHON: '/legacy/python',
      KEEP_ME: 'yes',
    },
    nodePath: '/node',
    spawnSync: function(command, args, options) {
      calls.push({
        command: command,
        args: args,
        env: options.env,
      });
      return {status: 0, stdout: '', stderr: ''};
    },
    stderr: stderr,
    stdout: stdout,
    testDir: '/repo/test',
  });

  assert.strictEqual(status, 0);
  assert.strictEqual(calls.length, 2);
  assert.strictEqual(calls[0].command, '/node');
  assert.deepStrictEqual(calls[0].args, [path.join('/repo/test', 'spawn.js')]);
  assert.deepStrictEqual(calls[0].env, {KEEP_ME: 'yes'});
  assert.deepStrictEqual(calls[1].env, {
    DAVE_PYTHON_COMMAND: '/env/bin/python',
    PYTHON: '/legacy/python',
    KEEP_ME: 'yes',
  });
  assert.strictEqual(stderr.text, '');
  assert.ok(stdout.text.indexOf('Running smoke-spawn-error') !== -1);
  assert.ok(stdout.text.indexOf('electron phase 4 smoke checks passed') !== -1);
}


testHasPythonCommand();
testBuildSmokeEnvRemovesPythonForNonPythonChecks();
testBuildSmokeEnvKeepsPythonForPythonServerCheck();
testCheckNamesReturnsConfiguredCheckNames();
testListSmokeChecksPrintsConfiguredCheckNames();
testRunSmokeChecksFailsFastWithoutPython();
testRunSmokeChecksUsesIsolatedEnvPerCheck();

console.log('electron_phase4_smoke_runner tests passed');
