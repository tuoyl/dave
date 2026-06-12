var assert = require('assert');
var path = require('path');

var JavaScriptFiles = require('./js_file_helpers');
var Package = require('../package.json');


function testPackageTestSyntaxChecksEveryFirstPartyJavaScriptFile() {
  var rootDir = path.join(__dirname, '..');
  var files = JavaScriptFiles.firstPartyJavaScriptFiles(rootDir);

  files.forEach(function(filePath) {
    var relativePath = JavaScriptFiles.normalizePath(path.relative(rootDir, filePath));
    var expected = 'node --check ' + relativePath;
    assert.ok(
      Package.scripts.test.indexOf(expected) !== -1,
      'npm test must syntax-check ' + relativePath
    );
  });
}


testPackageTestSyntaxChecksEveryFirstPartyJavaScriptFile();

console.log('electron_package_test_contract tests passed');
