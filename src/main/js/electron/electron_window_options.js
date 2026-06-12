var path = require('path');


function buildWindowOptions(baseDir, env) {
  var source = env || process.env;
  var options = {
    width: 1200,
    height: 700,
    minHeight: 300,
    minWidth: 768,
    icon: 'resources/resources/static/img/icon.png',
    webPreferences: {
      nodeIntegration: false,
      nodeIntegrationInWorker: false,
      enableRemoteModule: false,
      webSecurity: true,
      allowRunningInsecureContent: false,
      preload: path.join(baseDir, 'preload.js'),
    },
  };

  if (source.DAVE_ELECTRON_HIDE_WINDOW === '1') {
    options.show = false;
  }

  return options;
}


module.exports = {
  buildWindowOptions: buildWindowOptions,
};
