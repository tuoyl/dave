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


function testNoDeprecatedRequestDirectDependencies() {
  var dependencies = Package.dependencies || {};
  var devDependencies = Package.devDependencies || {};

  assert.strictEqual(dependencies.request, undefined);
  assert.strictEqual(dependencies['request-promise'], undefined);
  assert.strictEqual(devDependencies.request, undefined);
  assert.strictEqual(devDependencies['request-promise'], undefined);
}


function testFirstPartyCodeDoesNotRequireDeprecatedRequestPackages() {
  var rootDir = path.join(__dirname, '..');
  var files = [];
  walkJavaScriptFiles(rootDir, files);

  files.forEach(function(filePath) {
    var source = fs.readFileSync(filePath, 'utf8');
    assert.strictEqual(
      /require\(['"]request(?:-promise)?['"]\)/.test(source),
      false,
      path.relative(rootDir, filePath) + ' must not require request or request-promise'
    );
  });
}


testNoDeprecatedRequestDirectDependencies();
testFirstPartyCodeDoesNotRequireDeprecatedRequestPackages();

console.log('electron_dependency_contract tests passed');
