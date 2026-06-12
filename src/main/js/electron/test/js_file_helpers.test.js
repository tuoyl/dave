var assert = require('assert');
var fs = require('fs');
var os = require('os');
var path = require('path');

var JavaScriptFiles = require('./js_file_helpers');


function cleanupDirectory(directoryPath) {
  fs.readdirSync(directoryPath).forEach(function(name) {
    var filePath = path.join(directoryPath, name);
    var stat = fs.statSync(filePath);
    if (stat.isDirectory()) {
      cleanupDirectory(filePath);
      fs.rmdirSync(filePath);
    } else {
      fs.unlinkSync(filePath);
    }
  });
}


function testFirstPartyJavaScriptFilesSkipsNodeModulesAndNonJavaScriptFiles() {
  var tempDir = fs.mkdtempSync(path.join(os.tmpdir(), 'dave-js-file-helper-'));
  var srcDir = path.join(tempDir, 'src');
  var nodeModulesDir = path.join(tempDir, 'node_modules');
  var nestedNodeModulesDir = path.join(srcDir, 'node_modules');

  try {
    fs.mkdirSync(srcDir);
    fs.mkdirSync(nodeModulesDir);
    fs.mkdirSync(nestedNodeModulesDir);
    fs.writeFileSync(path.join(tempDir, 'main.js'), '');
    fs.writeFileSync(path.join(tempDir, 'README.md'), '');
    fs.writeFileSync(path.join(srcDir, 'nested.js'), '');
    fs.writeFileSync(path.join(nodeModulesDir, 'ignored.js'), '');
    fs.writeFileSync(path.join(nestedNodeModulesDir, 'also_ignored.js'), '');

    var files = JavaScriptFiles.firstPartyJavaScriptFiles(tempDir)
      .map(function(filePath) {
        return JavaScriptFiles.normalizePath(path.relative(tempDir, filePath));
      })
      .sort();

    assert.deepStrictEqual(files, ['main.js', 'src/nested.js']);
  } finally {
    cleanupDirectory(tempDir);
    fs.rmdirSync(tempDir);
  }
}


function testNormalizePathUsesForwardSlashes() {
  assert.strictEqual(JavaScriptFiles.normalizePath(['test', 'file.js'].join(path.sep)), 'test/file.js');
}


testFirstPartyJavaScriptFilesSkipsNodeModulesAndNonJavaScriptFiles();
testNormalizePathUsesForwardSlashes();

console.log('js_file_helpers tests passed');
