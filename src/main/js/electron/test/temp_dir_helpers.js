var fs = require('fs');
var path = require('path');


function removeDirectoryRecursive(directoryPath) {
  if (!fs.existsSync(directoryPath)) {
    return;
  }

  fs.readdirSync(directoryPath).forEach(function(name) {
    var filePath = path.join(directoryPath, name);
    var stat = fs.statSync(filePath);
    if (stat.isDirectory()) {
      removeDirectoryRecursive(filePath);
      return;
    }
    fs.unlinkSync(filePath);
  });
  fs.rmdirSync(directoryPath);
}


module.exports = {
  removeDirectoryRecursive: removeDirectoryRecursive,
};
