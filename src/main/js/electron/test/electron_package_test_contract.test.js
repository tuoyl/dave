var assert = require('assert');
var path = require('path');

var JavaScriptFiles = require('./js_file_helpers');
var Package = require('../package.json');
var TestRunner = require('./electron_test_runner');


function testPackageTestUsesElectronTestRunner() {
  assert.strictEqual(Package.scripts.test, 'node test/electron_test_runner.js');
}


function testElectronTestRunnerSyntaxChecksEveryFirstPartyJavaScriptFile() {
  var rootDir = path.join(__dirname, '..');
  var files = JavaScriptFiles.firstPartyJavaScriptFiles(rootDir);
  var targets = TestRunner.syntaxCheckTargets(rootDir);

  files.forEach(function(filePath) {
    var relativePath = JavaScriptFiles.normalizePath(path.relative(rootDir, filePath));
    assert.ok(
      targets.indexOf(relativePath) !== -1,
      'electron test runner must syntax-check ' + relativePath
    );
  });
}


function testElectronTestRunnerDefaultTestsIncludePackageContract() {
  var rootDir = path.join(__dirname, '..');

  assert.ok(
    TestRunner.defaultTestScripts(rootDir).indexOf('test/electron_package_test_contract.test.js') !== -1,
    'electron test runner must execute the package contract test'
  );
}


function shouldRunByDefault(relativePath) {
  if (!/^test\/.*\.test\.js$/.test(relativePath)) {
    return false;
  }
  if (/_smoke\.test\.js$/.test(relativePath)) {
    return false;
  }
  return relativePath !== 'test/electron_phase4_smoke.test.js';
}


function testElectronTestRunnerExecutesEveryNonSmokeTestByDefault() {
  var rootDir = path.join(__dirname, '..');
  var files = JavaScriptFiles.firstPartyJavaScriptFiles(rootDir);
  var defaultTests = TestRunner.defaultTestScripts(rootDir);

  files.forEach(function(filePath) {
    var relativePath = JavaScriptFiles.normalizePath(path.relative(rootDir, filePath));
    if (shouldRunByDefault(relativePath)) {
      assert.ok(
        defaultTests.indexOf(relativePath) !== -1,
        'electron test runner must execute non-smoke test by default: ' + relativePath
      );
    }
  });
}


testPackageTestUsesElectronTestRunner();
testElectronTestRunnerSyntaxChecksEveryFirstPartyJavaScriptFile();
testElectronTestRunnerDefaultTestsIncludePackageContract();
testElectronTestRunnerExecutesEveryNonSmokeTestByDefault();

console.log('electron_package_test_contract tests passed');
