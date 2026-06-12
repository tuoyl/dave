var assert = require('assert');
var path = require('path');

var JavaScriptFiles = require('./js_file_helpers');
var TestRunner = require('./electron_test_runner');


function captureStream() {
  return {
    text: '',
    write: function(value) {
      this.text += value;
    },
  };
}


function testSyntaxCheckTargetsIncludeEveryFirstPartyJavaScriptFile() {
  var rootDir = path.join(__dirname, '..');
  var expectedTargets = JavaScriptFiles.firstPartyJavaScriptFiles(rootDir)
    .map(function(filePath) {
      return JavaScriptFiles.normalizePath(path.relative(rootDir, filePath));
    })
    .sort();

  assert.deepStrictEqual(TestRunner.syntaxCheckTargets(rootDir), expectedTargets);
}


function testBuildCommandsRunsSyntaxChecksBeforeTests() {
  var rootDir = path.join(__dirname, '..');
  var commands = TestRunner.buildCommands(rootDir, 'node-bin', ['test/example.test.js']);
  var firstTestIndex = -1;

  commands.forEach(function(command, index) {
    if (command.name === 'test test/example.test.js') {
      firstTestIndex = index;
    }
  });

  assert.ok(firstTestIndex > 0);
  commands.slice(0, firstTestIndex).forEach(function(command) {
    assert.strictEqual(command.command, 'node-bin');
    assert.strictEqual(command.args[0], '--check');
  });
  assert.deepStrictEqual(commands[firstTestIndex], {
    name: 'test test/example.test.js',
    command: 'node-bin',
    args: ['test/example.test.js'],
  });
}


function testDefaultTestScriptsIncludeNonSmokeTestsOnly() {
  var rootDir = path.join(__dirname, '..');
  var expectedTests = TestRunner.syntaxCheckTargets(rootDir)
    .filter(TestRunner.shouldRunByDefault);

  assert.deepStrictEqual(TestRunner.defaultTestScripts(rootDir), expectedTests);
  assert.ok(expectedTests.indexOf('test/electron_package_test_contract.test.js') !== -1);
  assert.strictEqual(expectedTests.indexOf('test/electron_phase4_smoke.test.js'), -1);
  assert.strictEqual(expectedTests.indexOf('test/electron_app_startup_smoke.test.js'), -1);
}


function testBuildCommandsUsesDiscoveredDefaultTests() {
  var rootDir = path.join(__dirname, '..');
  var commands = TestRunner.buildCommands(rootDir, 'node-bin');
  var testCommands = commands.filter(function(command) {
    return command.name.indexOf('test ') === 0;
  }).map(function(command) {
    return command.args[0];
  });

  assert.deepStrictEqual(testCommands, TestRunner.defaultTestScripts(rootDir));
}


function testRunElectronTestsStopsOnFirstFailure() {
  var calls = [];
  var stdout = captureStream();
  var stderr = captureStream();
  var code = TestRunner.runElectronTests({
    rootDir: path.join(__dirname, '..'),
    nodePath: 'node-bin',
    testScripts: ['test/first.test.js', 'test/second.test.js'],
    stdout: stdout,
    stderr: stderr,
    spawnSync: function(command, args) {
      calls.push([command].concat(args).join(' '));
      if (args[args.length - 1] === 'test/first.test.js') {
        return {status: 7, stdout: '', stderr: ''};
      }
      return {status: 0, stdout: '', stderr: ''};
    },
  });

  assert.strictEqual(code, 7);
  assert.ok(stdout.text.indexOf('Running syntax ') !== -1);
  assert.ok(stderr.text.indexOf('test test/first.test.js failed with exit code 7') !== -1);
  assert.strictEqual(calls.indexOf('node-bin test/second.test.js'), -1);
}


testSyntaxCheckTargetsIncludeEveryFirstPartyJavaScriptFile();
testBuildCommandsRunsSyntaxChecksBeforeTests();
testDefaultTestScriptsIncludeNonSmokeTestsOnly();
testBuildCommandsUsesDiscoveredDefaultTests();
testRunElectronTestsStopsOnFirstFailure();

console.log('electron_test_runner tests passed');
