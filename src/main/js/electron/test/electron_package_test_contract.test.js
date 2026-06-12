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
  assert.ok(
    TestRunner.DEFAULT_TEST_SCRIPTS.indexOf('test/electron_package_test_contract.test.js') !== -1,
    'electron test runner must execute the package contract test'
  );
}


testPackageTestUsesElectronTestRunner();
testElectronTestRunnerSyntaxChecksEveryFirstPartyJavaScriptFile();
testElectronTestRunnerDefaultTestsIncludePackageContract();

console.log('electron_package_test_contract tests passed');
