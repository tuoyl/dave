var path = require('path');

var DEFAULT_CHECKS = [
  {
    name: 'check-electron-runtime',
    script: 'electron_runtime_check.test.js',
  },
  {
    name: 'smoke-preload',
    script: 'electron_preload_smoke.test.js',
  },
  {
    name: 'smoke-app-startup',
    script: 'electron_app_startup_smoke.test.js',
  },
  {
    name: 'smoke-config-error',
    script: 'electron_config_error_smoke.test.js',
  },
  {
    name: 'smoke-connection-retry-limit',
    script: 'electron_connection_retry_limit_smoke.test.js',
  },
  {
    name: 'smoke-environment-startup-path-error',
    script: 'electron_environment_startup_path_error_smoke.test.js',
  },
  {
    name: 'smoke-frontend-file-selector',
    script: 'electron_frontend_file_selector_smoke.test.js',
  },
  {
    name: 'smoke-frontend-output-panel',
    script: 'electron_frontend_output_panel_smoke.test.js',
  },
  {
    name: 'smoke-frontend-plot',
    script: 'electron_frontend_plot_smoke.test.js',
  },
  {
    name: 'smoke-frontend-service',
    script: 'electron_frontend_service_smoke.test.js',
  },
  {
    name: 'smoke-frontend-slider-selector',
    script: 'electron_frontend_slider_selector_smoke.test.js',
  },
  {
    name: 'smoke-log-directory-conflict',
    script: 'electron_log_directory_conflict_smoke.test.js',
  },
  {
    name: 'smoke-port-conflict',
    script: 'electron_port_conflict_smoke.test.js',
  },
  {
    name: 'smoke-spawn-error',
    script: 'electron_spawn_error_smoke.test.js',
  },
  {
    name: 'smoke-startup-path-error',
    script: 'electron_startup_path_error_smoke.test.js',
  },
  {
    name: 'smoke-python-server',
    script: 'electron_python_server_smoke.test.js',
    usesPythonCommand: true,
  },
];

var DEFAULT_SMOKE_TIMEOUT_MS = 120000;


function hasPythonCommand(env) {
  return Boolean(env.DAVE_PYTHON_COMMAND || env.PYTHON);
}


function needsPythonCommand(checks) {
  return (checks || DEFAULT_CHECKS).some(function(check) {
    return Boolean(check.usesPythonCommand);
  });
}


function copyEnvironment(source) {
  var env = {};
  Object.keys(source || {}).forEach(function(key) {
    env[key] = source[key];
  });
  return env;
}


function buildSmokeEnv(baseEnv, check) {
  var env = copyEnvironment(baseEnv);
  delete env.ELECTRON_RUN_AS_NODE;
  if (!check.usesPythonCommand) {
    delete env.DAVE_PYTHON_COMMAND;
    delete env.PYTHON;
  }
  return env;
}


function checkNames(checks) {
  return (checks || DEFAULT_CHECKS).map(function(check) {
    return check.name;
  });
}


function listSmokeChecks(options) {
  var opts = options || {};
  var stdout = opts.stdout || process.stdout;
  var checks = opts.checks || DEFAULT_CHECKS;
  checkNames(checks).forEach(function(name) {
    stdout.write(name + '\n');
  });
  return 0;
}


function parseTimeoutMs(value, fallback) {
  var parsed = parseInt(value, 10);
  if (!isNaN(parsed) && parsed > 0) {
    return parsed;
  }
  return fallback;
}


function runSmokeChecks(options) {
  var opts = options || {};
  var env = opts.env || process.env;
  var checks = opts.checks || DEFAULT_CHECKS;
  var testDir = opts.testDir || __dirname;
  var cwd = opts.cwd || path.join(testDir, '..');
  var nodePath = opts.nodePath || process.execPath;
  var spawnSync = opts.spawnSync;
  var stdout = opts.stdout || process.stdout;
  var stderr = opts.stderr || process.stderr;
  var timeoutMs = parseTimeoutMs(opts.timeoutMs || env.DAVE_PHASE4_SMOKE_TIMEOUT_MS, DEFAULT_SMOKE_TIMEOUT_MS);

  if (needsPythonCommand(checks) && !hasPythonCommand(env)) {
    stderr.write(
      'smoke-phase4 requires DAVE_PYTHON_COMMAND or PYTHON to point at the DAVE development Python.\n'
    );
    return 1;
  }

  for (var i = 0; i < checks.length; i += 1) {
    var check = checks[i];
    stdout.write('Running ' + check.name + '...\n');
    var result = spawnSync(
      nodePath,
      [path.join(testDir, check.script)],
      {
        cwd: cwd,
        env: buildSmokeEnv(env, check),
        encoding: 'utf8',
        timeout: timeoutMs,
      }
    );

    if (result.stdout) {
      stdout.write(result.stdout);
    }
    if (result.stderr) {
      stderr.write(result.stderr);
    }
    if (result.error) {
      if (result.error.code === 'ETIMEDOUT') {
        stderr.write(check.name + ' timed out after ' + timeoutMs + ' ms\n');
        return 1;
      }
      stderr.write(check.name + ' failed to start: ' + (result.error.stack || result.error) + '\n');
      return 1;
    }
    if (result.signal) {
      stderr.write(check.name + ' terminated by signal ' + result.signal + '\n');
      return 1;
    }
    if (result.status !== 0) {
      stderr.write(check.name + ' failed with exit code ' + result.status + '\n');
      return result.status || 1;
    }
  }

  stdout.write('electron phase 4 smoke checks passed\n');
  return 0;
}


module.exports = {
  DEFAULT_CHECKS: DEFAULT_CHECKS,
  DEFAULT_SMOKE_TIMEOUT_MS: DEFAULT_SMOKE_TIMEOUT_MS,
  buildSmokeEnv: buildSmokeEnv,
  checkNames: checkNames,
  hasPythonCommand: hasPythonCommand,
  needsPythonCommand: needsPythonCommand,
  listSmokeChecks: listSmokeChecks,
  parseTimeoutMs: parseTimeoutMs,
  runSmokeChecks: runSmokeChecks,
};
