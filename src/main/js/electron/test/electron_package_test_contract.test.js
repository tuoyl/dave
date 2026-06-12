var assert = require('assert');
var fs = require('fs');
var path = require('path');

var JavaScriptFiles = require('./js_file_helpers');
var Package = require('../package.json');
var TestRunner = require('./electron_test_runner');

var TESTING_ACCEPTANCE_HARNESS_MD = path.join(__dirname, '..', '..', '..', '..', '..', 'docs', 'testing_acceptance_harness.md');


function splitCommand(command) {
  return command.split(/\s+/);
}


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


function assertBuildScriptContract(scriptName, platform, iconRelativePath) {
  var rootDir = path.join(__dirname, '..');
  var script = Package.scripts[scriptName];
  var parts = splitCommand(script);

  assert.strictEqual(parts[0], 'electron-packager');
  assert.strictEqual(parts[1], '.');
  assert.strictEqual(parts[2], 'DAVEApp');
  assert.ok(parts.indexOf('--platform=' + platform) !== -1);
  assert.ok(parts.indexOf('--arch=x64') !== -1);
  assert.ok(parts.indexOf('--prune=true') !== -1);
  assert.ok(parts.indexOf('--overwrite') !== -1);
  assert.ok(parts.indexOf('--icon') !== -1);
  assert.ok(parts.indexOf('--out') !== -1);
  assert.strictEqual(parts[parts.indexOf('--icon') + 1], iconRelativePath);
  assert.strictEqual(parts[parts.indexOf('--out') + 1], '../../../../build');
  assert.ok(
    JavaScriptFiles.normalizePath(path.relative(rootDir, path.resolve(rootDir, iconRelativePath))).indexOf('../../resources/static/img/') === 0,
    scriptName + ' icon must remain under static img resources'
  );
  assert.ok(
    fs.existsSync(path.resolve(rootDir, iconRelativePath)),
    scriptName + ' icon path must exist'
  );
}


function testElectronBuildScriptsUsePackagerWithExistingIcons() {
  assertBuildScriptContract('build-linux', 'linux', '../../resources/static/img/icon/512x512.png');
  assertBuildScriptContract('build-darwin', 'darwin', '../../resources/static/img/icon.icns');
}


function testElectronPackagerDependencyIsDeclaredForBuildScripts() {
  assert.strictEqual(typeof Package.dependencies['electron-packager'], 'string');
  assert.notStrictEqual(Package.dependencies['electron-packager'], '');
}


function testReleaseBuildScriptsAreDocumentedInTestingHarness() {
  var testingHarness = fs.readFileSync(TESTING_ACCEPTANCE_HARNESS_MD, 'utf8');

  ['build-linux', 'build-darwin'].forEach(function(scriptName) {
    assert.ok(
      testingHarness.indexOf('npm --prefix src/main/js/electron run ' + scriptName) !== -1,
      'testing harness must document release build command: ' + scriptName
    );
  });
}


testPackageTestUsesElectronTestRunner();
testElectronTestRunnerSyntaxChecksEveryFirstPartyJavaScriptFile();
testElectronTestRunnerDefaultTestsIncludePackageContract();
testElectronTestRunnerExecutesEveryNonSmokeTestByDefault();
testElectronBuildScriptsUsePackagerWithExistingIcons();
testElectronPackagerDependencyIsDeclaredForBuildScripts();
testReleaseBuildScriptsAreDocumentedInTestingHarness();

console.log('electron_package_test_contract tests passed');
