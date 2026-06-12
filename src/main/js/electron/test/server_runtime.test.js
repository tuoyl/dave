var assert = require('assert');
var fs = require('fs');
var os = require('os');
var path = require('path');
var Runtime = require('../server_runtime');
var TempDirHelpers = require('./temp_dir_helpers');


function testGetPythonServerPort() {
  assert.strictEqual(Runtime.getPythonServerPort('http://localhost:5000'), '5000');
  assert.strictEqual(Runtime.getPythonServerPort('http://localhost:5000/index.html'), '5000');
  assert.strictEqual(Runtime.getPythonServerPort('http://127.0.0.1'), '80');
  assert.strictEqual(Runtime.getPythonServerPort('https://example.org'), '443');
  assert.throws(function () {
    Runtime.getPythonServerPort('localhost:5000');
  }, /Invalid Python server URL/);
  assert.throws(function () {
    Runtime.getPythonServerPort('http://localhost:abc');
  }, /Invalid Python server URL/);
}


function testBuildServerUrl() {
  assert.strictEqual(
    Runtime.buildServerUrl('http://localhost:5000', '/shutdown'),
    'http://localhost:5000/shutdown'
  );
  assert.strictEqual(
    Runtime.buildServerUrl('http://localhost:5000/', '/shutdown'),
    'http://localhost:5000/shutdown'
  );
  assert.strictEqual(
    Runtime.buildServerUrl('http://localhost:5000/api/', 'shutdown'),
    'http://localhost:5000/api/shutdown'
  );
  assert.strictEqual(
    Runtime.buildServerUrl('http://localhost:5000', ''),
    'http://localhost:5000'
  );
  assert.throws(function () {
    Runtime.buildServerUrl('', '/shutdown');
  }, /Invalid Python server URL/);
}


function testBuildLocalFileUrl() {
  assert.strictEqual(
    Runtime.buildLocalFileUrl(
      '/opt/DAVE App/src/main/js/electron',
      '/../../resources/templates/splash_page.html'
    ),
    'file:///opt/DAVE%20App/src/main/resources/templates/splash_page.html'
  );
  assert.strictEqual(
    Runtime.buildLocalFileUrl('/opt/dave/electron', 'relative/splash page.html'),
    'file:///opt/dave/electron/relative/splash%20page.html'
  );
  assert.strictEqual(
    Runtime.buildLocalFileUrl('/opt/dave/electron', '\\..\\resources\\splash.html'),
    'file:///opt/dave/resources/splash.html'
  );
  assert.throws(function () {
    Runtime.buildLocalFileUrl('', '/splash.html');
  }, /Invalid base directory/);
  assert.throws(function () {
    Runtime.buildLocalFileUrl('/opt/dave/electron', '');
  }, /Invalid relative path/);
}


function testExpandHomePath() {
  assert.strictEqual(Runtime.expandHomePath('$HOME/dave.log', '/home/tester'), '/home/tester/dave.log');
  assert.strictEqual(Runtime.expandHomePath('/tmp/dave.log', '/home/tester'), '/tmp/dave.log');
  assert.strictEqual(Runtime.expandHomePath(null, '/home/tester'), null);
}


function testGetLogDirectory() {
  assert.strictEqual(Runtime.getLogDirectory('/tmp/flaskserver.log'), '/tmp');
  assert.strictEqual(Runtime.getLogDirectory('flaskserver.log'), '.');
  assert.strictEqual(Runtime.getLogDirectory(''), '.');
}


function testEnsureDirectoryExistsNoopsForEmptyAndCurrentDirectory() {
  assert.deepStrictEqual(Runtime.ensureDirectoryExists(''), {
    path: '',
    created: false,
  });
  assert.deepStrictEqual(Runtime.ensureDirectoryExists('.'), {
    path: '.',
    created: false,
  });
}


function testEnsureDirectoryExistsReturnsExistingDirectory() {
  var tempDir = fs.mkdtempSync(path.join(os.tmpdir(), 'dave-runtime-existing-log-dir-'));
  try {
    assert.deepStrictEqual(Runtime.ensureDirectoryExists(tempDir), {
      path: tempDir,
      created: false,
    });
  } finally {
    TempDirHelpers.removeDirectoryRecursive(tempDir);
  }
}


function testEnsureDirectoryExistsCreatesNestedDirectory() {
  var tempDir = fs.mkdtempSync(path.join(os.tmpdir(), 'dave-runtime-new-log-dir-'));
  var nestedDir = path.join(tempDir, 'logs', 'python');
  try {
    assert.deepStrictEqual(Runtime.ensureDirectoryExists(nestedDir), {
      path: nestedDir,
      created: true,
    });
    assert.strictEqual(fs.statSync(nestedDir).isDirectory(), true);
  } finally {
    TempDirHelpers.removeDirectoryRecursive(tempDir);
  }
}


function testEnsureDirectoryExistsRejectsFilePath() {
  var tempDir = fs.mkdtempSync(path.join(os.tmpdir(), 'dave-runtime-file-log-dir-'));
  var filePath = path.join(tempDir, 'not-a-directory');
  try {
    fs.writeFileSync(filePath, 'not a directory');
    assert.throws(function() {
      Runtime.ensureDirectoryExists(filePath);
    }, /Log directory path is not a directory/);
  } finally {
    TempDirHelpers.removeDirectoryRecursive(tempDir);
  }
}


function testBuildLogTailPlan() {
  assert.deepStrictEqual(Runtime.buildLogTailPlan('/tmp/flaskserver.log', true), {
    logMessage: 'Getting log info from: /tmp/flaskserver.log',
    command: 'tail',
    args: ['-10', '/tmp/flaskserver.log'],
    outputPrefix: 'LOGFILE: ',
  });
  assert.strictEqual(Runtime.buildLogTailPlan('/tmp/missing.log', false), null);
}


function testBuildPythonServerArgsUsesDefaults() {
  assert.deepStrictEqual(
    Runtime.buildPythonServerArgs({
      pythonPath: '/opt/dave/server.py',
    }, '5000'),
    ['/opt/dave/server.py', '.', '..', '5000', 'PY_ENV']
  );
}


function testBuildPythonServerArgsAcceptsOverrides() {
  assert.deepStrictEqual(
    Runtime.buildPythonServerArgs({
      pythonPath: '/opt/dave/server.py',
    }, '6789', {
      logPath: '/tmp/dave/flaskserver.log',
      scriptDir: '/opt/dave/src/main/python',
      buildVersion: 'dev-build',
    }),
    [
      '/opt/dave/server.py',
      '/tmp/dave',
      '/opt/dave/src/main/python',
      '6789',
      'dev-build',
    ]
  );
}


function testFormatCommandLine() {
  assert.strictEqual(
    Runtime.formatCommandLine('/opt/python', ['/opt/dave/server.py', '/tmp', '..', '5000']),
    '/opt/python /opt/dave/server.py /tmp .. 5000'
  );
  assert.strictEqual(
    Runtime.formatCommandLine('/opt/DAVE Python/bin/python', [
      '/opt/DAVE App/server.py',
      '/tmp/dave logs',
      '..',
      '5000',
      'dev"build',
    ]),
    '"/opt/DAVE Python/bin/python" "/opt/DAVE App/server.py" "/tmp/dave logs" .. 5000 "dev\\"build"'
  );
}


function testBuildPythonLaunchPlan() {
  var plan = Runtime.buildServerLaunchPlan({
    pythonUrl: 'http://localhost:5000',
    pythonEnabled: true,
    envEnabled: true,
    pythonPath: '/opt/dave/server.py',
    envScriptPath: '/opt/dave/env.bash',
  }, {
    logPath: '/tmp/flaskserver.log',
    pythonCommand: '/opt/conda/envs/dave/bin/python',
    scriptDir: '..',
    buildVersion: 'PY_ENV',
  });

  assert.deepStrictEqual(plan, {
    mode: 'python',
    port: '5000',
    command: '/opt/conda/envs/dave/bin/python',
    args: ['/opt/dave/server.py', '/tmp', '..', '5000', 'PY_ENV'],
    processName: 'Python',
  });
}


function testBuildEnvironmentLaunchPlan() {
  var plan = Runtime.buildServerLaunchPlan({
    pythonUrl: 'http://localhost:5050',
    pythonEnabled: false,
    envEnabled: true,
    pythonPath: '/opt/dave/server.py',
    envScriptPath: '/opt/dave/env.bash',
  });

  assert.deepStrictEqual(plan, {
    mode: 'environment',
    port: '5050',
    command: '/bin/bash',
    args: ['/opt/dave/env.bash'],
    processName: 'E&P',
  });
}


function testBuildDisabledLaunchPlan() {
  var plan = Runtime.buildServerLaunchPlan({
    pythonUrl: 'http://localhost:5000',
    pythonEnabled: false,
    envEnabled: false,
  });

  assert.deepStrictEqual(plan, {
    mode: 'disabled',
    port: '5000',
    command: null,
    args: [],
    processName: null,
  });
}


function testShouldCheckPortBeforeLaunch() {
  assert.strictEqual(Runtime.shouldCheckPortBeforeLaunch('python'), true);
  assert.strictEqual(Runtime.shouldCheckPortBeforeLaunch('environment'), true);
  assert.strictEqual(Runtime.shouldCheckPortBeforeLaunch('disabled'), false);
}


function testClassifyPortCheckResult() {
  assert.deepStrictEqual(Runtime.classifyPortCheckResult('5000', false, null), {
    inUse: false,
    logMessage: 'Port 5000 available!',
  });
  assert.deepStrictEqual(Runtime.classifyPortCheckResult('5000', true, null), {
    inUse: true,
    logMessage: 'Port 5000 is in use!',
  });
  assert.deepStrictEqual(Runtime.classifyPortCheckResult('5000', false, 'EACCES'), {
    inUse: false,
    logMessage: 'Port 5000 check failed: EACCES',
  });
}


function testShouldAttemptServerConnection() {
  assert.strictEqual(Runtime.shouldAttemptServerConnection(false, true), true);
  assert.strictEqual(Runtime.shouldAttemptServerConnection(true, true), false);
  assert.strictEqual(Runtime.shouldAttemptServerConnection(false, false), false);
}


function testBuildConnectionRetryLogMessage() {
  assert.strictEqual(
    Runtime.buildConnectionRetryLogMessage(0, 500),
    'Connecting to server..... 0s'
  );
  assert.strictEqual(Runtime.buildConnectionRetryLogMessage(1, 500), null);
  assert.strictEqual(
    Runtime.buildConnectionRetryLogMessage(10, 500),
    'Connecting to server..... 5s'
  );
  assert.strictEqual(
    Runtime.buildConnectionRetryLogMessage(20, 250),
    'Connecting to server..... 5s'
  );
}


function testBuildConnectionFailureAction() {
  assert.deepStrictEqual(Runtime.buildConnectionFailureAction(25, null), {
    retry: true,
    errorMessage: null,
  });
  assert.deepStrictEqual(Runtime.buildConnectionFailureAction(2, 3), {
    retry: true,
    errorMessage: null,
  });
  assert.deepStrictEqual(Runtime.buildConnectionFailureAction(3, 3), {
    retry: false,
    errorMessage: 'Error connecting to Python Server after 3 attempts|',
  });
  assert.deepStrictEqual(Runtime.buildConnectionFailureAction(4, 3), {
    retry: false,
    errorMessage: 'Error connecting to Python Server after 4 attempts|',
  });
}


function testBuildStopAction() {
  assert.strictEqual(Runtime.buildStopAction(false, false), 'ignore');
  assert.strictEqual(Runtime.buildStopAction(false, true), 'ignore');
  assert.strictEqual(Runtime.buildStopAction(true, false), 'quit');
  assert.strictEqual(Runtime.buildStopAction(true, true), 'shutdown-server');
}


function testSplitProcessOutputMessages() {
  assert.deepStrictEqual(
    Runtime.splitProcessOutputMessages('first\nsecond\\nthird\r\n'),
    ['first', 'second', 'third']
  );
  assert.deepStrictEqual(Runtime.splitProcessOutputMessages('\n\n'), []);
}


function testParseProcessOutput() {
  var events = Runtime.parseProcessOutput(
    'server ready\n@PROGRESS@|35|Installing miniconda|\\n@ERROR@|Missing file|',
    'Python'
  );

  assert.deepStrictEqual(events, [
    {
      type: 'log',
      message: 'Python: server ready',
    },
    {
      type: 'progress',
      progress: 35,
      message: 'Installing miniconda',
    },
    {
      type: 'error',
      message: 'Missing file|',
    },
  ]);
}


function testClassifyCleanProcessCloseWithoutConnection() {
  assert.deepStrictEqual(Runtime.classifyProcessClose(0, false, 'Python'), {
    tailLog: false,
    errorMessage: null,
    connectionLost: false,
    logMessage: 'Python server stopped!',
  });
}


function testClassifyCleanProcessCloseAfterConnection() {
  assert.deepStrictEqual(Runtime.classifyProcessClose(0, true, 'Python'), {
    tailLog: false,
    errorMessage: null,
    connectionLost: true,
    logMessage: 'Python server stopped!',
  });
}


function testClassifyEnvironmentCreationFailure() {
  assert.deepStrictEqual(Runtime.classifyProcessClose(10, false, 'E&P'), {
    tailLog: true,
    errorMessage: 'Error creating Python Environment|',
    connectionLost: false,
    logMessage: 'E&P server stopped with code: 10',
  });
}


function testClassifyLaunchFailureBeforeConnection() {
  assert.deepStrictEqual(Runtime.classifyProcessClose(1, false, 'Python'), {
    tailLog: true,
    errorMessage: 'Error launching Python Server|',
    connectionLost: false,
    logMessage: 'Python server stopped with code: 1',
  });
}


function testClassifyConnectionLossAfterStartup() {
  assert.deepStrictEqual(Runtime.classifyProcessClose(1, true, 'Python'), {
    tailLog: true,
    errorMessage: null,
    connectionLost: true,
    logMessage: 'Python server stopped with code: 1',
  });
}


function testClassifyProcessSpawnError() {
  assert.deepStrictEqual(Runtime.classifyProcessSpawnError(new Error('ENOENT'), 'Python'), {
    errorMessage: 'Error creating Python Environment|',
    logMessage: 'Python process spawn error: ENOENT',
  });
  assert.deepStrictEqual(Runtime.classifyProcessSpawnError('missing executable', 'E&P'), {
    errorMessage: 'Error creating Python Environment|',
    logMessage: 'E&P process spawn error: missing executable',
  });
}


function testClassifyProcessStderr() {
  assert.deepStrictEqual(Runtime.classifyProcessStderr('traceback', 'Python', true), {
    logMessage: 'Python Error: traceback',
  });
  assert.deepStrictEqual(Runtime.classifyProcessStderr(Buffer.from('line'), 'E&P', true), {
    logMessage: 'E&P Error: line',
  });
  assert.deepStrictEqual(Runtime.classifyProcessStderr('traceback', 'Python', false), {
    logMessage: null,
  });
}


function testNormalizeRendererMessage() {
  assert.strictEqual(Runtime.normalizeRendererMessage('line 1\nline 2\\nline 3'), 'line 1#line 2#line 3');
  assert.strictEqual(Runtime.normalizeRendererMessage(null), null);
  assert.strictEqual(Runtime.normalizeRendererMessage(5), 5);
}


function testBuildRendererFunctionCall() {
  assert.strictEqual(Runtime.isAllowedRendererFunction('showError'), true);
  assert.strictEqual(Runtime.isAllowedRendererFunction('arbitraryFunction'), false);
  assert.strictEqual(
    Runtime.buildRendererFunctionCall('showError', ['can\'t load\nfile']),
    'showError("can\'t load#file");'
  );
  assert.strictEqual(
    Runtime.buildRendererFunctionCall('setProgress', ['Installing', 35]),
    'setProgress("Installing", 35);'
  );
  assert.strictEqual(Runtime.buildRendererFunctionCall('connectionLost', []), 'connectionLost();');
  assert.strictEqual(Runtime.buildRendererFunctionCall('showAboutDialog', []), 'showAboutDialog();');
  assert.strictEqual(Runtime.buildRendererFunctionCall('logInfo', ['ready']), 'logInfo("ready");');
  assert.strictEqual(Runtime.buildRendererFunctionCall('logWarn', ['careful']), 'logWarn("careful");');
  assert.strictEqual(Runtime.buildRendererFunctionCall('logDebug', ['details']), 'logDebug("details");');
  assert.strictEqual(Runtime.buildRendererFunctionCall('logErr', ['failed']), 'logErr("failed");');
}


function testBuildRendererFunctionCallEscapesInjectedText() {
  assert.strictEqual(
    Runtime.buildRendererFunctionCall('showError', ['");alert(1);//']),
    'showError("\\");alert(1);//");'
  );
}


function testBuildRendererFunctionCallRejectsInvalidFunctionName() {
  assert.throws(function() {
    Runtime.buildRendererFunctionCall('showError;alert', ['message']);
  }, /Invalid renderer function name/);
}


function testBuildRendererFunctionCallRejectsUnsupportedFunctionName() {
  assert.throws(function() {
    Runtime.buildRendererFunctionCall('arbitraryFunction', ['message']);
  }, /Unsupported renderer function name/);
}


testGetPythonServerPort();
testBuildServerUrl();
testBuildLocalFileUrl();
testExpandHomePath();
testGetLogDirectory();
testEnsureDirectoryExistsNoopsForEmptyAndCurrentDirectory();
testEnsureDirectoryExistsReturnsExistingDirectory();
testEnsureDirectoryExistsCreatesNestedDirectory();
testEnsureDirectoryExistsRejectsFilePath();
testBuildLogTailPlan();
testBuildPythonServerArgsUsesDefaults();
testBuildPythonServerArgsAcceptsOverrides();
testFormatCommandLine();
testBuildPythonLaunchPlan();
testBuildEnvironmentLaunchPlan();
testBuildDisabledLaunchPlan();
testShouldCheckPortBeforeLaunch();
testClassifyPortCheckResult();
testShouldAttemptServerConnection();
testBuildConnectionRetryLogMessage();
testBuildConnectionFailureAction();
testBuildStopAction();
testSplitProcessOutputMessages();
testParseProcessOutput();
testClassifyCleanProcessCloseWithoutConnection();
testClassifyCleanProcessCloseAfterConnection();
testClassifyEnvironmentCreationFailure();
testClassifyLaunchFailureBeforeConnection();
testClassifyConnectionLossAfterStartup();
testClassifyProcessSpawnError();
testClassifyProcessStderr();
testNormalizeRendererMessage();
testBuildRendererFunctionCall();
testBuildRendererFunctionCallEscapesInjectedText();
testBuildRendererFunctionCallRejectsInvalidFunctionName();
testBuildRendererFunctionCallRejectsUnsupportedFunctionName();

console.log('server_runtime tests passed');
