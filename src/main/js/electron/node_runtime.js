var childProcess = require('child_process');


var DEFAULT_NODE_MINIMUM = '24.15.0';
var DEFAULT_NPM_MINIMUM = '11.0.0';


function parseVersion(value) {
  if (typeof value !== 'string') {
    return null;
  }

  var text = value.trim();
  var match = /^v?([0-9]+)\.([0-9]+)\.([0-9]+)(?:[-+].*)?$/.exec(text);
  if (!match) {
    return null;
  }

  return {
    major: parseInt(match[1], 10),
    minor: parseInt(match[2], 10),
    patch: parseInt(match[3], 10),
    raw: text,
  };
}


function compareParsedVersions(left, right) {
  var fields = ['major', 'minor', 'patch'];
  var index;
  var field;

  for (index = 0; index < fields.length; index += 1) {
    field = fields[index];
    if (left[field] > right[field]) {
      return 1;
    }
    if (left[field] < right[field]) {
      return -1;
    }
  }

  return 0;
}


function compareVersions(left, right) {
  var parsedLeft = parseVersion(left);
  var parsedRight = parseVersion(right);

  if (!parsedLeft || !parsedRight) {
    throw new Error('Invalid version comparison: ' + left + ' and ' + right);
  }

  return compareParsedVersions(parsedLeft, parsedRight);
}


function runVersionCommand(command, args) {
  try {
    return {
      ok: true,
      version: childProcess.execFileSync(command, args || [], {
        encoding: 'utf8',
      }).trim(),
    };
  } catch (error) {
    return {
      ok: false,
      error: error.message || String(error),
    };
  }
}


function normalizeVersionResult(value) {
  if (typeof value === 'string') {
    return {
      ok: true,
      version: value,
    };
  }

  if (value && typeof value === 'object') {
    return value;
  }

  return {
    ok: false,
    error: 'No version was reported',
  };
}


function evaluateVersionCheck(name, currentResult, minimum) {
  var normalized = normalizeVersionResult(currentResult);
  var currentVersion;
  var minimumVersion;
  var ok;

  if (!normalized.ok) {
    return {
      name: name,
      ok: false,
      current: null,
      minimum: minimum,
      reason: normalized.error,
    };
  }

  currentVersion = parseVersion(normalized.version);
  minimumVersion = parseVersion(minimum);

  if (!minimumVersion) {
    throw new Error('Invalid minimum ' + name + ' version: ' + minimum);
  }

  if (!currentVersion) {
    return {
      name: name,
      ok: false,
      current: normalized.version,
      minimum: minimum,
      reason: 'Could not parse ' + name + ' version: ' + normalized.version,
    };
  }

  ok = compareParsedVersions(currentVersion, minimumVersion) >= 0;
  return {
    name: name,
    ok: ok,
    current: currentVersion.raw,
    minimum: minimumVersion.raw,
    reason: ok ? null : name + ' ' + currentVersion.raw + ' is below required ' + minimumVersion.raw,
  };
}


function collectCurrentVersions() {
  return {
    node: runVersionCommand('node', ['--version']),
    npm: runVersionCommand('npm', ['--version']),
  };
}


function checkNodeRuntime(options) {
  var opts = options || {};
  var env = opts.env || process.env;
  var versions = opts.versions || collectCurrentVersions();
  var nodeMinimum = opts.nodeMinimum || env.DAVE_ELECTRON_TARGET_NODE_VERSION || DEFAULT_NODE_MINIMUM;
  var npmMinimum = opts.npmMinimum || env.DAVE_ELECTRON_TARGET_NPM_VERSION || DEFAULT_NPM_MINIMUM;
  var checks = [
    evaluateVersionCheck('node', versions.node, nodeMinimum),
    evaluateVersionCheck('npm', versions.npm, npmMinimum),
  ];

  return {
    ok: checks[0].ok && checks[1].ok,
    checks: checks,
    requirements: {
      node: nodeMinimum,
      npm: npmMinimum,
    },
  };
}


function formatCheck(check) {
  var status = check.ok ? 'PASS' : 'FAIL';
  var current = check.current || 'unavailable';
  var line = check.name + ': current ' + current + ', required >=' + check.minimum + ' [' + status + ']';

  if (check.reason) {
    line += ' - ' + check.reason;
  }

  return line;
}


function formatReport(result) {
  var lines = [
    'Electron upgrade Node runtime gate',
    'This gate is for the dedicated Electron dependency upgrade slice.',
    'The checked-in Electron 1.8 baseline remains legacy until that slice changes package metadata.',
    '',
  ];
  var index;

  for (index = 0; index < result.checks.length; index += 1) {
    lines.push(formatCheck(result.checks[index]));
  }

  return lines.join('\n');
}


function main() {
  var result = checkNodeRuntime();
  var report = formatReport(result);

  if (result.ok) {
    console.log(report);
    process.exit(0);
  }

  console.error(report);
  process.exit(1);
}


if (require.main === module) {
  main();
}


module.exports = {
  DEFAULT_NODE_MINIMUM: DEFAULT_NODE_MINIMUM,
  DEFAULT_NPM_MINIMUM: DEFAULT_NPM_MINIMUM,
  checkNodeRuntime: checkNodeRuntime,
  collectCurrentVersions: collectCurrentVersions,
  compareVersions: compareVersions,
  evaluateVersionCheck: evaluateVersionCheck,
  formatCheck: formatCheck,
  formatReport: formatReport,
  parseVersion: parseVersion,
  runVersionCommand: runVersionCommand,
};
