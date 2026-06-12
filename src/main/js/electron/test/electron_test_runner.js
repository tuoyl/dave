var childProcess = require('child_process');
var path = require('path');

var JavaScriptFiles = require('./js_file_helpers');


function syntaxCheckTargets(rootDir) {
  return JavaScriptFiles.firstPartyJavaScriptFiles(rootDir)
    .map(function(filePath) {
      return JavaScriptFiles.normalizePath(path.relative(rootDir, filePath));
    })
    .sort();
}


function shouldRunByDefault(relativePath) {
  if (!/^test\/.*\.test\.js$/.test(relativePath)) {
    return false;
  }
  if (/_smoke\.test\.js$/.test(relativePath)) {
    return false;
  }
  return relativePath !== 'test/electron_phase4_smoke.test.js';
}


function defaultTestScripts(rootDir) {
  return syntaxCheckTargets(rootDir).filter(shouldRunByDefault);
}


function buildCommands(rootDir, nodePath, testScripts) {
  var nodeBinary = nodePath || process.execPath;
  var commands = [];
  syntaxCheckTargets(rootDir).forEach(function(relativePath) {
    commands.push({
      name: 'syntax ' + relativePath,
      command: nodeBinary,
      args: ['--check', relativePath],
    });
  });
  (testScripts || defaultTestScripts(rootDir)).forEach(function(relativePath) {
    commands.push({
      name: 'test ' + relativePath,
      command: nodeBinary,
      args: [relativePath],
    });
  });
  return commands;
}


function runCommand(command, options) {
  var opts = options || {};
  var spawnSync = opts.spawnSync || childProcess.spawnSync;
  var stdout = opts.stdout || process.stdout;
  var stderr = opts.stderr || process.stderr;
  stdout.write('Running ' + command.name + '\n');

  var result = spawnSync(command.command, command.args, {
    cwd: opts.cwd,
    env: opts.env || process.env,
    encoding: 'utf8',
  });

  if (result.stdout) {
    stdout.write(result.stdout);
  }
  if (result.stderr) {
    stderr.write(result.stderr);
  }
  if (result.error) {
    stderr.write(command.name + ' failed to start: ' + (result.error.stack || result.error) + '\n');
    return 1;
  }
  if (result.signal) {
    stderr.write(command.name + ' terminated by signal ' + result.signal + '\n');
    return 1;
  }
  if (result.status !== 0) {
    stderr.write(command.name + ' failed with exit code ' + result.status + '\n');
    return result.status || 1;
  }
  return 0;
}


function runElectronTests(options) {
  var opts = options || {};
  var rootDir = opts.rootDir || path.join(__dirname, '..');
  var commands = buildCommands(rootDir, opts.nodePath, opts.testScripts);

  for (var i = 0; i < commands.length; i += 1) {
    var code = runCommand(commands[i], {
      cwd: rootDir,
      env: opts.env,
      spawnSync: opts.spawnSync,
      stderr: opts.stderr,
      stdout: opts.stdout,
    });
    if (code !== 0) {
      return code;
    }
  }

  (opts.stdout || process.stdout).write('electron test runner passed\n');
  return 0;
}


if (require.main === module) {
  process.exit(runElectronTests());
}


module.exports = {
  buildCommands: buildCommands,
  defaultTestScripts: defaultTestScripts,
  runCommand: runCommand,
  runElectronTests: runElectronTests,
  shouldRunByDefault: shouldRunByDefault,
  syntaxCheckTargets: syntaxCheckTargets,
};
