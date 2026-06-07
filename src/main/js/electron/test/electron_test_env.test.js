var assert = require('assert');

var ElectronTestEnv = require('./electron_test_env');


function testBuildElectronEnvRemovesNodeModeFlag() {
  var input = {
    ELECTRON_RUN_AS_NODE: '1',
    KEEP_ME: 'yes'
  };

  var output = ElectronTestEnv.buildElectronEnv(input);

  assert.strictEqual(output.KEEP_ME, 'yes');
  assert.strictEqual(output.ELECTRON_RUN_AS_NODE, undefined);
  assert.strictEqual(input.ELECTRON_RUN_AS_NODE, '1');
}


testBuildElectronEnvRemovesNodeModeFlag();

console.log('electron_test_env tests passed');
