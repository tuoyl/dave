var childProcess = require('child_process');
var path = require('path');

var JavaScriptFiles = require('./js_file_helpers');


var DEFAULT_TEST_SCRIPTS = [
  'test/electron_runtime_check.test.js',
  'test/server_runtime.test.js',
  'test/http_client.test.js',
  'test/port_checker.test.js',
  'test/electron_config.test.js',
  'test/electron_dependency_contract.test.js',
  'test/electron_package_test_contract.test.js',
  'test/js_file_helpers.test.js',
  'test/temp_dir_helpers.test.js',
  'test/electron_test_runner.test.js',
  'test/electron_test_env.test.js',
  'test/electron_phase4_smoke_runner.test.js',
  'test/preload_bridge.test.js',
  'test/electron_menu.test.js',
  'test/electron_window_options.test.js',
  'test/node_runtime.test.js',
];


function syntaxCheckTargets(rootDir) {
  return JavaScriptFiles.firstPartyJavaScriptFiles(rootDir)
    .map(function(filePath) {
      return JavaScriptFiles.normalizePath(path.relative(rootDir, filePath));
    })
    .sort();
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
  (testScripts || DEFAULT_TEST_SCRIPTS).forEach(function(relativePath) {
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
  DEFAULT_TEST_SCRIPTS: DEFAULT_TEST_SCRIPTS,
  buildCommands: buildCommands,
  runCommand: runCommand,
  runElectronTests: runElectronTests,
  syntaxCheckTargets: syntaxCheckTargets,
};
