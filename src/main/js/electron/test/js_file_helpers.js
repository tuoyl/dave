var fs = require('fs');
var path = require('path');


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


function firstPartyJavaScriptFiles(rootDir) {
  var files = [];
  walkJavaScriptFiles(rootDir, files);
  return files;
}


module.exports = {
  firstPartyJavaScriptFiles: firstPartyJavaScriptFiles,
  normalizePath: normalizePath,
  walkJavaScriptFiles: walkJavaScriptFiles,
};
