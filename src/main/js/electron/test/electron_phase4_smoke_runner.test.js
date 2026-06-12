var assert = require('assert');
var fs = require('fs');
var path = require('path');

var Package = require('../package.json');
var SmokeRunner = require('./electron_phase4_smoke_runner');
var TestRunner = require('./electron_test_runner');

var DOCS_ROOT = path.join(__dirname, '..', '..', '..', '..', '..', 'docs');
var AGENTS_MD = path.join(__dirname, '..', '..', '..', '..', '..', 'AGENTS.md');
var DOCS_README_MD = path.join(DOCS_ROOT, 'README.md');


function makeWriter() {
  return {
    text: '',
    write: function(value) {
      this.text += value;
    },
  };
}


function testHasPythonCommand() {
  assert.strictEqual(SmokeRunner.hasPythonCommand({}), false);
  assert.strictEqual(SmokeRunner.hasPythonCommand({DAVE_PYTHON_COMMAND: '/env/bin/python'}), true);
  assert.strictEqual(SmokeRunner.hasPythonCommand({PYTHON: '/env/bin/python'}), true);
}


function testNeedsPythonCommandOnlyWhenAnyCheckUsesPython() {
  assert.strictEqual(SmokeRunner.needsPythonCommand([
    {name: 'smoke-preload', script: 'preload.js'},
  ]), false);
  assert.strictEqual(SmokeRunner.needsPythonCommand([
    {name: 'smoke-preload', script: 'preload.js'},
    {name: 'smoke-python-server', script: 'python.js', usesPythonCommand: true},
  ]), true);
  assert.strictEqual(SmokeRunner.needsPythonCommand(), true);
}


function testBuildSmokeEnvRemovesPythonForNonPythonChecks() {
  var source = {
    DAVE_PYTHON_COMMAND: '/env/bin/python',
    ELECTRON_RUN_AS_NODE: '1',
    PYTHON: '/legacy/python',
    KEEP_ME: 'yes',
  };

  var env = SmokeRunner.buildSmokeEnv(source, {
    name: 'smoke-spawn-error',
  });

  assert.deepStrictEqual(env, {
    KEEP_ME: 'yes',
  });
  assert.strictEqual(source.ELECTRON_RUN_AS_NODE, '1');
}


function testBuildSmokeEnvKeepsPythonForPythonServerCheck() {
  var env = SmokeRunner.buildSmokeEnv({
    DAVE_PYTHON_COMMAND: '/env/bin/python',
    ELECTRON_RUN_AS_NODE: '1',
    PYTHON: '/legacy/python',
    KEEP_ME: 'yes',
  }, {
    name: 'smoke-python-server',
    usesPythonCommand: true,
  });

  assert.deepStrictEqual(env, {
    DAVE_PYTHON_COMMAND: '/env/bin/python',
    PYTHON: '/legacy/python',
    KEEP_ME: 'yes',
  });
  assert.strictEqual(env.ELECTRON_RUN_AS_NODE, undefined);
}


function testCheckNamesReturnsConfiguredCheckNames() {
  assert.deepStrictEqual(SmokeRunner.checkNames([
    {name: 'first', script: 'first.js'},
    {name: 'second', script: 'second.js'},
  ]), ['first', 'second']);
}


function testListSmokeChecksPrintsConfiguredCheckNames() {
  var stdout = makeWriter();

  var status = SmokeRunner.listSmokeChecks({
    checks: [
      {name: 'first', script: 'first.js'},
      {name: 'second', script: 'second.js'},
    ],
    stdout: stdout,
  });

  assert.strictEqual(status, 0);
  assert.strictEqual(stdout.text, 'first\nsecond\n');
}


function testParseTimeoutMsUsesPositiveIntegersOnly() {
  assert.strictEqual(SmokeRunner.parseTimeoutMs('3000', 120000), 3000);
  assert.strictEqual(SmokeRunner.parseTimeoutMs(4500, 120000), 4500);
  assert.strictEqual(SmokeRunner.parseTimeoutMs('0', 120000), 120000);
  assert.strictEqual(SmokeRunner.parseTimeoutMs('-1', 120000), 120000);
  assert.strictEqual(SmokeRunner.parseTimeoutMs('not-a-number', 120000), 120000);
}


function testDefaultChecksHaveUniqueNames() {
  var names = SmokeRunner.checkNames();
  var uniqueNames = {};
  names.forEach(function(name) {
    assert.strictEqual(uniqueNames[name], undefined, name);
    uniqueNames[name] = true;
  });
}


function testDefaultCheckScriptsExist() {
  SmokeRunner.DEFAULT_CHECKS.forEach(function(check) {
    assert.ok(fs.existsSync(path.join(__dirname, check.script)), check.script);
  });
}


function testDefaultChecksMatchPackageSmokeScripts() {
  SmokeRunner.DEFAULT_CHECKS.forEach(function(check) {
    assert.strictEqual(
      Package.scripts[check.name],
      'node test/' + check.script,
      check.name
    );
  });
}


function testDefaultChecksIncludePortConflictSmoke() {
  var matches = SmokeRunner.DEFAULT_CHECKS.filter(function(check) {
    return check.name === 'smoke-port-conflict';
  });

  assert.strictEqual(matches.length, 1);
  assert.strictEqual(matches[0].script, 'electron_port_conflict_smoke.test.js');
}


function testDefaultChecksIncludePythonServerShutdownSmoke() {
  var matches = SmokeRunner.DEFAULT_CHECKS.filter(function(check) {
    return check.name === 'smoke-python-server';
  });

  assert.strictEqual(matches.length, 1);
  assert.strictEqual(matches[0].script, 'electron_python_server_smoke.test.js');
  assert.strictEqual(matches[0].usesPythonCommand, true);
}


function testDefaultChecksIncludeFrontendServiceSmoke() {
  var matches = SmokeRunner.DEFAULT_CHECKS.filter(function(check) {
    return check.name === 'smoke-frontend-service';
  });

  assert.strictEqual(matches.length, 1);
  assert.strictEqual(matches[0].script, 'electron_frontend_service_smoke.test.js');
}


function testDefaultChecksIncludeFrontendFileSelectorSmoke() {
  var matches = SmokeRunner.DEFAULT_CHECKS.filter(function(check) {
    return check.name === 'smoke-frontend-file-selector';
  });

  assert.strictEqual(matches.length, 1);
  assert.strictEqual(matches[0].script, 'electron_frontend_file_selector_smoke.test.js');
}


function testDefaultChecksIncludeFrontendPlotSmoke() {
  var matches = SmokeRunner.DEFAULT_CHECKS.filter(function(check) {
    return check.name === 'smoke-frontend-plot';
  });

  assert.strictEqual(matches.length, 1);
  assert.strictEqual(matches[0].script, 'electron_frontend_plot_smoke.test.js');
}


function testDefaultChecksIncludeFrontendOutputPanelSmoke() {
  var matches = SmokeRunner.DEFAULT_CHECKS.filter(function(check) {
    return check.name === 'smoke-frontend-output-panel';
  });

  assert.strictEqual(matches.length, 1);
  assert.strictEqual(matches[0].script, 'electron_frontend_output_panel_smoke.test.js');
}


function testDefaultChecksIncludeFrontendSliderSelectorSmoke() {
  var matches = SmokeRunner.DEFAULT_CHECKS.filter(function(check) {
    return check.name === 'smoke-frontend-slider-selector';
  });

  assert.strictEqual(matches.length, 1);
  assert.strictEqual(matches[0].script, 'electron_frontend_slider_selector_smoke.test.js');
}


function testFrontendRendererSmokeWrappersWaitForChildRunnerExit() {
  [
    'electron_frontend_file_selector_smoke.test.js',
    'electron_frontend_output_panel_smoke.test.js',
    'electron_frontend_plot_smoke.test.js',
    'electron_frontend_service_smoke.test.js',
    'electron_frontend_slider_selector_smoke.test.js',
  ].forEach(function(scriptName) {
    var source = fs.readFileSync(path.join(__dirname, scriptName), 'utf8');

    assert.ok(
      source.indexOf('SmokeChildRunner.runElectronSmokeChild({') !== -1,
      scriptName + ' must delegate to the shared Electron smoke child runner'
    );
    assert.strictEqual(
      /process\.exit\([^)]*runElectronSmokeChild|process\.exit\(result\.exitCode\)/.test(source),
      false,
      scriptName + ' must let the child runner exit asynchronously'
    );
  });
}


function testDefaultChecksIncludeEnvironmentStartupPathErrorSmoke() {
  var matches = SmokeRunner.DEFAULT_CHECKS.filter(function(check) {
    return check.name === 'smoke-environment-startup-path-error';
  });

  assert.strictEqual(matches.length, 1);
  assert.strictEqual(matches[0].script, 'electron_environment_startup_path_error_smoke.test.js');
}


function testDefaultChecksIncludeStartupPathErrorSmoke() {
  var matches = SmokeRunner.DEFAULT_CHECKS.filter(function(check) {
    return check.name === 'smoke-startup-path-error';
  });

  assert.strictEqual(matches.length, 1);
  assert.strictEqual(matches[0].script, 'electron_startup_path_error_smoke.test.js');
}


function testPythonServerSmokeVerifiesShutdownPortClosure() {
  var smokeSource = fs.readFileSync(
    path.join(__dirname, 'electron_python_server_smoke.test.js'),
    'utf8'
  );

  assert.ok(
    smokeSource.indexOf('Python server port still responds after Electron shutdown') !== -1,
    'python-server smoke must verify the server port closes after Electron shutdown'
  );
}


function testPackageTestSyntaxChecksElectronMainEntrypoint() {
  var rootDir = path.join(__dirname, '..');
  var targets = TestRunner.syntaxCheckTargets(rootDir);

  assert.ok(
    targets.indexOf('main.js') !== -1,
    'electron test runner must syntax-check the Electron main process entrypoint'
  );
}


function testPackageTestSyntaxChecksDefaultSmokeScripts() {
  var rootDir = path.join(__dirname, '..');
  var targets = TestRunner.syntaxCheckTargets(rootDir);

  SmokeRunner.DEFAULT_CHECKS.forEach(function(check) {
    var expected = 'test/' + check.script;
    assert.ok(
      targets.indexOf(expected) !== -1,
      'electron test runner must syntax-check default smoke script: ' + check.script
    );
  });
}


function testSmokeTimeoutOverrideIsDocumented() {
  var testingHarness = fs.readFileSync(
    path.join(DOCS_ROOT, 'testing_acceptance_harness.md'),
    'utf8'
  );
  var agents = fs.readFileSync(AGENTS_MD, 'utf8');
  var defaultTimeout = String(SmokeRunner.DEFAULT_SMOKE_TIMEOUT_MS);

  assert.ok(testingHarness.indexOf('DAVE_PHASE4_SMOKE_TIMEOUT_MS') !== -1);
  assert.ok(testingHarness.indexOf(defaultTimeout) !== -1);
  assert.ok(agents.indexOf('DAVE_PHASE4_SMOKE_TIMEOUT_MS') !== -1);
  assert.ok(agents.indexOf(defaultTimeout) !== -1);
}


function testDefaultSmokeChecksAreDocumented() {
  var testingHarness = fs.readFileSync(
    path.join(DOCS_ROOT, 'testing_acceptance_harness.md'),
    'utf8'
  );

  SmokeRunner.DEFAULT_CHECKS.forEach(function(check) {
    var command = 'npm --prefix src/main/js/electron run ' + check.name;
    assert.ok(
      testingHarness.indexOf(command) !== -1,
      'testing harness must document command: ' + command
    );
    assert.ok(
      testingHarness.indexOf('`' + check.name + '`') !== -1,
      'testing harness must describe check: ' + check.name
    );
  });
}


function testPhase4EntrypointsAreDocumentedInDocsReadme() {
  var docsReadme = fs.readFileSync(DOCS_README_MD, 'utf8');

  assert.ok(
    docsReadme.indexOf('DAVE_PYTHON_COMMAND=/path/to/dave-python npm --prefix src/main/js/electron run smoke-phase4') !== -1,
    'docs README must document the aggregate Phase 4 smoke command'
  );
  assert.ok(
    docsReadme.indexOf('npm --prefix src/main/js/electron run check-node-runtime') !== -1,
    'docs README must document the Electron runtime upgrade gate'
  );
}


function testPhase4EntrypointsAreDocumentedInAgentsGuide() {
  var agentsGuide = fs.readFileSync(AGENTS_MD, 'utf8');

  assert.ok(
    agentsGuide.indexOf('DAVE_PYTHON_COMMAND=/path/to/dave-python npm --prefix src/main/js/electron run smoke-phase4') !== -1,
    'AGENTS.md must document the aggregate Phase 4 smoke command'
  );
  assert.ok(
    agentsGuide.indexOf('npm --prefix src/main/js/electron run check-node-runtime') !== -1,
    'AGENTS.md must document the Electron runtime upgrade gate'
  );
}


function testRunSmokeChecksFailsFastWithoutPythonWhenNeeded() {
  var stdout = makeWriter();
  var stderr = makeWriter();
  var calls = [];

  var status = SmokeRunner.runSmokeChecks({
    checks: [{name: 'smoke-python-server', script: 'python.js', usesPythonCommand: true}],
    env: {},
    nodePath: '/node',
    spawnSync: function() {
      calls.push(arguments);
      return {status: 0};
    },
    stderr: stderr,
    stdout: stdout,
    testDir: '/repo/test',
  });

  assert.strictEqual(status, 1);
  assert.strictEqual(calls.length, 0);
  assert.strictEqual(stdout.text, '');
  assert.ok(stderr.text.indexOf('requires DAVE_PYTHON_COMMAND or PYTHON') !== -1);
}


function testRunSmokeChecksAllowsNonPythonSubsetWithoutPython() {
  var stdout = makeWriter();
  var stderr = makeWriter();
  var calls = [];

  var status = SmokeRunner.runSmokeChecks({
    checks: [{name: 'smoke-preload', script: 'preload.js'}],
    env: {},
    nodePath: '/node',
    spawnSync: function(command, args, options) {
      calls.push({
        command: command,
        args: args,
        env: options.env,
        timeout: options.timeout,
      });
      return {status: 0, stdout: '', stderr: ''};
    },
    stderr: stderr,
    stdout: stdout,
    testDir: '/repo/test',
  });

  assert.strictEqual(status, 0);
  assert.strictEqual(calls.length, 1);
  assert.deepStrictEqual(calls[0].args, [path.join('/repo/test', 'preload.js')]);
  assert.deepStrictEqual(calls[0].env, {});
  assert.strictEqual(calls[0].timeout, SmokeRunner.DEFAULT_SMOKE_TIMEOUT_MS);
  assert.strictEqual(stderr.text, '');
  assert.ok(stdout.text.indexOf('Running smoke-preload') !== -1);
  assert.ok(stdout.text.indexOf('electron phase 4 smoke checks passed') !== -1);
}


function testRunSmokeChecksUsesIsolatedEnvPerCheck() {
  var stdout = makeWriter();
  var stderr = makeWriter();
  var calls = [];

  var status = SmokeRunner.runSmokeChecks({
    checks: [
      {name: 'smoke-spawn-error', script: 'spawn.js'},
      {name: 'smoke-python-server', script: 'python.js', usesPythonCommand: true},
    ],
    env: {
      DAVE_PYTHON_COMMAND: '/env/bin/python',
      ELECTRON_RUN_AS_NODE: '1',
      PYTHON: '/legacy/python',
      KEEP_ME: 'yes',
    },
    nodePath: '/node',
    spawnSync: function(command, args, options) {
      calls.push({
        command: command,
        args: args,
        env: options.env,
      });
      return {status: 0, stdout: '', stderr: ''};
    },
    stderr: stderr,
    stdout: stdout,
    testDir: '/repo/test',
  });

  assert.strictEqual(status, 0);
  assert.strictEqual(calls.length, 2);
  assert.strictEqual(calls[0].command, '/node');
  assert.deepStrictEqual(calls[0].args, [path.join('/repo/test', 'spawn.js')]);
  assert.deepStrictEqual(calls[0].env, {KEEP_ME: 'yes'});
  assert.deepStrictEqual(calls[1].env, {
    DAVE_PYTHON_COMMAND: '/env/bin/python',
    PYTHON: '/legacy/python',
    KEEP_ME: 'yes',
  });
  assert.strictEqual(stderr.text, '');
  assert.ok(stdout.text.indexOf('Running smoke-spawn-error') !== -1);
  assert.ok(stdout.text.indexOf('electron phase 4 smoke checks passed') !== -1);
}


function testRunSmokeChecksUsesConfiguredTimeout() {
  var stdout = makeWriter();
  var stderr = makeWriter();
  var calls = [];

  var status = SmokeRunner.runSmokeChecks({
    checks: [{name: 'smoke-preload', script: 'preload.js'}],
    env: {
      DAVE_PHASE4_SMOKE_TIMEOUT_MS: '1234',
    },
    nodePath: '/node',
    spawnSync: function(command, args, options) {
      calls.push(options.timeout);
      return {status: 0, stdout: '', stderr: ''};
    },
    stderr: stderr,
    stdout: stdout,
    testDir: '/repo/test',
  });

  assert.strictEqual(status, 0);
  assert.deepStrictEqual(calls, [1234]);
  assert.strictEqual(stderr.text, '');
}


function testRunSmokeChecksReportsTimeoutError() {
  var stdout = makeWriter();
  var stderr = makeWriter();
  var timeoutError = new Error('spawn timed out');
  timeoutError.code = 'ETIMEDOUT';

  var status = SmokeRunner.runSmokeChecks({
    checks: [{name: 'smoke-preload', script: 'preload.js'}],
    env: {},
    nodePath: '/node',
    spawnSync: function() {
      return {status: null, error: timeoutError, stdout: '', stderr: ''};
    },
    stderr: stderr,
    stdout: stdout,
    testDir: '/repo/test',
    timeoutMs: 99,
  });

  assert.strictEqual(status, 1);
  assert.ok(stderr.text.indexOf('smoke-preload timed out after 99 ms') !== -1);
  assert.ok(stdout.text.indexOf('Running smoke-preload') !== -1);
  assert.strictEqual(stdout.text.indexOf('electron phase 4 smoke checks passed'), -1);
}


function testRunSmokeChecksReportsSignalTermination() {
  var stdout = makeWriter();
  var stderr = makeWriter();

  var status = SmokeRunner.runSmokeChecks({
    checks: [{name: 'smoke-preload', script: 'preload.js'}],
    env: {
      DAVE_PYTHON_COMMAND: '/env/bin/python',
    },
    nodePath: '/node',
    spawnSync: function() {
      return {status: null, signal: 'SIGTERM', stdout: '', stderr: ''};
    },
    stderr: stderr,
    stdout: stdout,
    testDir: '/repo/test',
  });

  assert.strictEqual(status, 1);
  assert.ok(stderr.text.indexOf('smoke-preload terminated by signal SIGTERM') !== -1);
  assert.ok(stdout.text.indexOf('Running smoke-preload') !== -1);
  assert.strictEqual(stdout.text.indexOf('electron phase 4 smoke checks passed'), -1);
}


function testRunSmokeChecksStopsAfterFirstNonZeroExit() {
  var stdout = makeWriter();
  var stderr = makeWriter();
  var calls = [];

  var status = SmokeRunner.runSmokeChecks({
    checks: [
      {name: 'smoke-preload', script: 'preload.js'},
      {name: 'smoke-app-startup', script: 'startup.js'},
    ],
    env: {
      DAVE_PYTHON_COMMAND: '/env/bin/python',
    },
    nodePath: '/node',
    spawnSync: function(command, args) {
      calls.push(args[0]);
      return {status: 7, stdout: '', stderr: ''};
    },
    stderr: stderr,
    stdout: stdout,
    testDir: '/repo/test',
  });

  assert.strictEqual(status, 7);
  assert.deepStrictEqual(calls, [path.join('/repo/test', 'preload.js')]);
  assert.ok(stderr.text.indexOf('smoke-preload failed with exit code 7') !== -1);
  assert.strictEqual(stdout.text.indexOf('Running smoke-app-startup'), -1);
}


testHasPythonCommand();
testNeedsPythonCommandOnlyWhenAnyCheckUsesPython();
testBuildSmokeEnvRemovesPythonForNonPythonChecks();
testBuildSmokeEnvKeepsPythonForPythonServerCheck();
testCheckNamesReturnsConfiguredCheckNames();
testListSmokeChecksPrintsConfiguredCheckNames();
testParseTimeoutMsUsesPositiveIntegersOnly();
testDefaultChecksHaveUniqueNames();
testDefaultCheckScriptsExist();
testDefaultChecksMatchPackageSmokeScripts();
testDefaultChecksIncludePortConflictSmoke();
testDefaultChecksIncludePythonServerShutdownSmoke();
testDefaultChecksIncludeFrontendServiceSmoke();
testDefaultChecksIncludeFrontendFileSelectorSmoke();
testDefaultChecksIncludeFrontendPlotSmoke();
testDefaultChecksIncludeFrontendOutputPanelSmoke();
testDefaultChecksIncludeFrontendSliderSelectorSmoke();
testFrontendRendererSmokeWrappersWaitForChildRunnerExit();
testDefaultChecksIncludeEnvironmentStartupPathErrorSmoke();
testDefaultChecksIncludeStartupPathErrorSmoke();
testPythonServerSmokeVerifiesShutdownPortClosure();
testPackageTestSyntaxChecksElectronMainEntrypoint();
testPackageTestSyntaxChecksDefaultSmokeScripts();
testSmokeTimeoutOverrideIsDocumented();
testDefaultSmokeChecksAreDocumented();
testPhase4EntrypointsAreDocumentedInDocsReadme();
testPhase4EntrypointsAreDocumentedInAgentsGuide();
testRunSmokeChecksFailsFastWithoutPythonWhenNeeded();
testRunSmokeChecksAllowsNonPythonSubsetWithoutPython();
testRunSmokeChecksUsesIsolatedEnvPerCheck();
testRunSmokeChecksUsesConfiguredTimeout();
testRunSmokeChecksReportsTimeoutError();
testRunSmokeChecksReportsSignalTermination();
testRunSmokeChecksStopsAfterFirstNonZeroExit();

console.log('electron_phase4_smoke_runner tests passed');
