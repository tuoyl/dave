var assert = require('assert');
var NodeRuntime = require('../node_runtime');


function testParseVersion() {
  assert.deepStrictEqual(NodeRuntime.parseVersion('v24.15.0'), {
    major: 24,
    minor: 15,
    patch: 0,
    raw: 'v24.15.0',
  });
  assert.deepStrictEqual(NodeRuntime.parseVersion('11.2.3'), {
    major: 11,
    minor: 2,
    patch: 3,
    raw: '11.2.3',
  });
  assert.strictEqual(NodeRuntime.parseVersion('24'), null);
  assert.strictEqual(NodeRuntime.parseVersion(null), null);
}


function testCompareVersions() {
  assert.strictEqual(NodeRuntime.compareVersions('24.15.0', '24.15.0'), 0);
  assert.strictEqual(NodeRuntime.compareVersions('24.16.0', '24.15.0'), 1);
  assert.strictEqual(NodeRuntime.compareVersions('24.14.9', '24.15.0'), -1);
  assert.throws(function() {
    NodeRuntime.compareVersions('bad', '24.15.0');
  }, /Invalid version comparison/);
}


function testPassingRuntimeCheck() {
  var result = NodeRuntime.checkNodeRuntime({
    nodeMinimum: '24.15.0',
    npmMinimum: '11.0.0',
    versions: {
      node: 'v24.15.0',
      npm: '11.5.1',
    },
  });

  assert.strictEqual(result.ok, true);
  assert.strictEqual(result.checks[0].ok, true);
  assert.strictEqual(result.checks[1].ok, true);
}


function testFailingRuntimeCheck() {
  var result = NodeRuntime.checkNodeRuntime({
    nodeMinimum: '24.15.0',
    npmMinimum: '11.0.0',
    versions: {
      node: 'v7.9.0',
      npm: '4.2.0',
    },
  });

  assert.strictEqual(result.ok, false);
  assert.strictEqual(result.checks[0].name, 'node');
  assert.strictEqual(result.checks[0].ok, false);
  assert.strictEqual(result.checks[1].name, 'npm');
  assert.strictEqual(result.checks[1].ok, false);
  assert.ok(result.checks[0].reason.indexOf('below required') !== -1);
}


function testMissingRuntimeCheck() {
  var result = NodeRuntime.checkNodeRuntime({
    nodeMinimum: '24.15.0',
    npmMinimum: '11.0.0',
    versions: {
      node: {
        ok: false,
        error: 'node not found',
      },
      npm: '11.0.0',
    },
  });

  assert.strictEqual(result.ok, false);
  assert.strictEqual(result.checks[0].current, null);
  assert.strictEqual(result.checks[0].reason, 'node not found');
}


function testEnvironmentOverride() {
  var result = NodeRuntime.checkNodeRuntime({
    env: {
      DAVE_ELECTRON_TARGET_NODE_VERSION: '7.9.0',
      DAVE_ELECTRON_TARGET_NPM_VERSION: '4.2.0',
    },
    versions: {
      node: 'v7.9.0',
      npm: '4.2.0',
    },
  });

  assert.strictEqual(result.ok, true);
  assert.strictEqual(result.requirements.node, '7.9.0');
  assert.strictEqual(result.requirements.npm, '4.2.0');
}


function testFormatReport() {
  var result = NodeRuntime.checkNodeRuntime({
    nodeMinimum: '24.15.0',
    npmMinimum: '11.0.0',
    versions: {
      node: 'v7.9.0',
      npm: '4.2.0',
    },
  });
  var report = NodeRuntime.formatReport(result);

  assert.ok(report.indexOf('Electron upgrade Node runtime gate') !== -1);
  assert.ok(report.indexOf('FAIL') !== -1);
  assert.ok(report.indexOf('node: current v7.9.0') !== -1);
}


testParseVersion();
testCompareVersions();
testPassingRuntimeCheck();
testFailingRuntimeCheck();
testMissingRuntimeCheck();
testEnvironmentOverride();
testFormatReport();

console.log('node_runtime tests passed');
