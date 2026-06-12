var assert = require('assert');
var fs = require('fs');
var path = require('path');

var Package = require('../package.json');


function walkJavaScriptFiles(directoryPath, files) {
  fs.readdirSync(directoryPath).forEach(function(name) {
    var filePath = path.join(directoryPath, name);
    var stat = fs.statSync(filePath);
    if (stat.isDirectory()) {
      if (name !== 'node_modules') {
        walkJavaScriptFiles(filePath, files);
      }
      return;
    }
    if (/\.js$/.test(name)) {
      files.push(filePath);
    }
  });
}


function normalizePath(filePath) {
  return filePath.split(path.sep).join('/');
}


function testPackageTestSyntaxChecksEveryFirstPartyJavaScriptFile() {
  var rootDir = path.join(__dirname, '..');
  var files = [];
  walkJavaScriptFiles(rootDir, files);

  files.forEach(function(filePath) {
    var relativePath = normalizePath(path.relative(rootDir, filePath));
    var expected = 'node --check ' + relativePath;
    assert.ok(
      Package.scripts.test.indexOf(expected) !== -1,
      'npm test must syntax-check ' + relativePath
    );
  });
}


testPackageTestSyntaxChecksEveryFirstPartyJavaScriptFile();

console.log('electron_package_test_contract tests passed');
