var assert = require('assert');
var ElectronMenu = require('../electron_menu');


function noop() {}


function testBuildMenuTemplate() {
  var template = ElectronMenu.buildMenuTemplate({
    showAbout: noop,
    quit: noop,
  });

  assert.strictEqual(template.length, 2);
  assert.strictEqual(template[0].label, 'DAVE');
  assert.strictEqual(template[0].submenu[0].label, 'About DAVE');
  assert.strictEqual(template[0].submenu[0].click, noop);
  assert.strictEqual(template[0].submenu[2].label, 'Quit');
  assert.strictEqual(template[0].submenu[2].accelerator, 'Command+Q');
  assert.strictEqual(template[0].submenu[2].click, noop);
  assert.strictEqual(template[1].label, 'Edit');
}


function testEditMenuUsesModernRoles() {
  var template = ElectronMenu.buildMenuTemplate({
    showAbout: noop,
    quit: noop,
  });
  var copy = template[1].submenu[0];
  var paste = template[1].submenu[1];

  assert.strictEqual(copy.role, 'copy');
  assert.strictEqual(copy.selector, undefined);
  assert.strictEqual(paste.role, 'paste');
  assert.strictEqual(paste.selector, undefined);
}


testBuildMenuTemplate();
testEditMenuUsesModernRoles();

console.log('electron_menu tests passed');
