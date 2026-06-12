var assert = require('assert');
var fs = require('fs');
var os = require('os');
var path = require('path');

var TempDirHelpers = require('./temp_dir_helpers');


function testRemoveDirectoryRecursiveDeletesNestedFiles() {
  var tempDir = fs.mkdtempSync(path.join(os.tmpdir(), 'dave-temp-dir-helper-'));
  var nestedDir = path.join(tempDir, 'nested', 'deeper');

  fs.mkdirSync(path.join(tempDir, 'nested'));
  fs.mkdirSync(nestedDir);
  fs.writeFileSync(path.join(tempDir, 'top.txt'), 'top');
  fs.writeFileSync(path.join(nestedDir, 'nested.txt'), 'nested');

  TempDirHelpers.removeDirectoryRecursive(tempDir);

  assert.strictEqual(fs.existsSync(tempDir), false);
}


function testRemoveDirectoryRecursiveIgnoresMissingDirectory() {
  var tempDir = fs.mkdtempSync(path.join(os.tmpdir(), 'dave-temp-dir-helper-'));
  var missingDir = path.join(tempDir, 'missing');

  try {
    TempDirHelpers.removeDirectoryRecursive(missingDir);

    assert.strictEqual(fs.existsSync(missingDir), false);
  } finally {
    TempDirHelpers.removeDirectoryRecursive(tempDir);
  }
}


testRemoveDirectoryRecursiveDeletesNestedFiles();
testRemoveDirectoryRecursiveIgnoresMissingDirectory();

console.log('temp_dir_helpers tests passed');
