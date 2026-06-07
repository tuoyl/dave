var electron = require('electron');
var PreloadBridge = require('./preload_bridge');


PreloadBridge.installDaveElectronApi(window, electron);
