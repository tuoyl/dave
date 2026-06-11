var childProcess = require('child_process');
var path = require('path');

var checks = [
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
    name: 'smoke-port-conflict',
    script: 'electron_port_conflict_smoke.test.js',
  },
  {
    name: 'smoke-spawn-error',
    script: 'electron_spawn_error_smoke.test.js',
  },
  {
    name: 'smoke-python-server',
    script: 'electron_python_server_smoke.test.js',
    usesPythonCommand: true,
  },
];

if (!process.env.DAVE_PYTHON_COMMAND && !process.env.PYTHON) {
  console.error(
    'smoke-phase4 requires DAVE_PYTHON_COMMAND or PYTHON to point at the DAVE development Python.'
  );
  process.exit(1);
}

function buildSmokeEnv(check) {
  var env = {};
  Object.keys(process.env).forEach(function(key) {
    env[key] = process.env[key];
  });
  if (!check.usesPythonCommand) {
    delete env.DAVE_PYTHON_COMMAND;
    delete env.PYTHON;
  }
  return env;
}

checks.forEach(function(check) {
  console.log('Running ' + check.name + '...');
  var result = childProcess.spawnSync(
    process.execPath,
    [path.join(__dirname, check.script)],
    {
      cwd: path.join(__dirname, '..'),
      env: buildSmokeEnv(check),
      encoding: 'utf8',
    }
  );

  if (result.stdout) {
    process.stdout.write(result.stdout);
  }
  if (result.stderr) {
    process.stderr.write(result.stderr);
  }
  if (result.error) {
    console.error(check.name + ' failed to start: ' + (result.error.stack || result.error));
    process.exit(1);
  }
  if (result.status !== 0) {
    console.error(check.name + ' failed with exit code ' + result.status);
    process.exit(result.status || 1);
  }
});

console.log('electron phase 4 smoke checks passed');
