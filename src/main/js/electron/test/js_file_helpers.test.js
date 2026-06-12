var assert = require('assert');
var fs = require('fs');
var os = require('os');
var path = require('path');

var JavaScriptFiles = require('./js_file_helpers');
var TempDirHelpers = require('./temp_dir_helpers');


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
    TempDirHelpers.removeDirectoryRecursive(tempDir);
  }
}


function testNormalizePathUsesForwardSlashes() {
  assert.strictEqual(JavaScriptFiles.normalizePath(['test', 'file.js'].join(path.sep)), 'test/file.js');
}


testFirstPartyJavaScriptFilesSkipsNodeModulesAndNonJavaScriptFiles();
testNormalizePathUsesForwardSlashes();

console.log('js_file_helpers tests passed');
