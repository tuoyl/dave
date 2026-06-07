var childProcess = require('child_process');
var fs = require('fs');
var http = require('http');
var os = require('os');
var path = require('path');

var ElectronTestEnv = require('./electron_test_env');


var electronBin = require('electron');
var appDir = path.join(__dirname, '..');
var tempDir = fs.mkdtempSync(path.join(os.tmpdir(), 'dave-electron-python-smoke-'));
var configPath = path.join(tempDir, 'config.js');
var pythonCommand = process.env.DAVE_PYTHON_COMMAND || process.env.PYTHON || 'python';
var output = '';
var child = null;
var completed = false;
var workflowStarted = false;
var workflowCompleted = false;
var timeout = null;
var selectedPort = null;

function writeSmokeConfig(port) {
  var config = [
    'module.exports = {',
    '  environment: { enabled: "false", path: "" },',
    '  python: {',
    '    enabled: "true",',
    '    command: ' + JSON.stringify(pythonCommand) + ',',
    '    path: "../../python/server.py",',
    '    url: "http://127.0.0.1:' + port + '"',
    '  },',
    '  logDebugMode: "true",',
    '  logsPath: ' + JSON.stringify(path.join(tempDir, 'flaskserver.log')) + ',',
    '  splash_path: "/../../resources/templates/splash_page.html"',
    '};',
    ''
  ].join('\n');
  fs.writeFileSync(configPath, config);
}

function cleanup() {
  try {
    fs.readdirSync(tempDir).forEach(function(filename) {
      fs.unlinkSync(path.join(tempDir, filename));
    });
    fs.rmdirSync(tempDir);
  } catch (ex) {
    output += 'Cleanup failed: ' + ex + '\n';
  }
}

function exitWith(code) {
  cleanup();
  if (code === 0) {
    console.log('electron python server smoke passed');
  } else {
    console.error(output);
  }
  process.exit(code);
}

function isPortClosed(port, callback) {
  var done = false;
  function finishClosed(closed) {
    if (done) {
      return;
    }
    done = true;
    callback(closed);
  }

  var req = http.get({
    hostname: '127.0.0.1',
    port: port,
    path: '/',
    timeout: 1000
  }, function(res) {
    res.resume();
    finishClosed(false);
  });

  req.on('timeout', function() {
    req.abort();
    finishClosed(true);
  });
  req.on('error', function() {
    finishClosed(true);
  });
}

function finish(code) {
  if (completed) {
    return;
  }
  completed = true;
  clearTimeout(timeout);

  if (child != null && code !== 0) {
    child.kill();
  }

  if (selectedPort == null) {
    exitWith(code);
    return;
  }

  setTimeout(function() {
    isPortClosed(selectedPort, function(closed) {
      if (code === 0 && !closed) {
        output += 'Python server port still responds after Electron shutdown: ' + selectedPort + '\n';
        if (child != null) {
          child.kill();
        }
        exitWith(1);
        return;
      }
      if (child != null) {
        child.kill();
      }
      exitWith(code);
    });
  }, 1000);
}

function request(options) {
  return new Promise(function(resolve, reject) {
    var body = options.body || '';
    var req = http.request({
      hostname: '127.0.0.1',
      port: selectedPort,
      path: options.path,
      method: options.method,
      headers: Object.assign({
        'Content-Length': Buffer.byteLength(body),
      }, options.headers || {}),
      timeout: 10000,
    }, function(res) {
      var chunks = [];
      res.setEncoding('utf8');
      res.on('data', function(chunk) {
        chunks.push(chunk);
      });
      res.on('end', function() {
        var text = chunks.join('');
        if (res.statusCode < 200 || res.statusCode >= 300) {
          reject(new Error(options.method + ' ' + options.path + ' returned HTTP ' + res.statusCode + ': ' + text.slice(0, 500)));
          return;
        }
        resolve(text);
      });
    });

    req.on('timeout', function() {
      req.abort();
      reject(new Error(options.method + ' ' + options.path + ' timed out'));
    });
    req.on('error', reject);
    req.end(body);
  });
}

function getJson(pathname) {
  return request({
    method: 'GET',
    path: pathname,
  }).then(JSON.parse);
}

function postJson(pathname, payload) {
  return request({
    method: 'POST',
    path: pathname,
    body: JSON.stringify(payload),
    headers: {
      'Content-Type': 'application/json',
    },
  }).then(JSON.parse);
}

function eventFilePath() {
  return path.resolve(appDir, '../../../test/resources/pytest/test.evt');
}

function eventAxis() {
  return [
    { table: 'EVENTS', column: 'TIME' },
    { table: 'EVENTS', column: 'PHA' },
  ];
}

function plotDataPayload() {
  return {
    filename: eventFilePath(),
    bck_filename: '',
    gti_filename: '',
    filters: [],
    styles: { type: 'scatter' },
    axis: eventAxis(),
  };
}

function lightcurvePayload() {
  return {
    filename: eventFilePath(),
    bck_filename: '',
    gti_filename: '',
    filters: [],
    axis: eventAxis(),
    dt: '16',
    baseline_opts: { niter: 10, lam: 1000, p: 0.01 },
    meanflux_opts: { niter: 10, lam: 1000, p: 0.01 },
  };
}

function assertWorkflowResponses(schema, plotData, lightcurve) {
  if (!schema.EVENTS || !schema.EVENTS.TIME || !schema.EVENTS.PHA) {
    throw new Error('Schema response is missing EVENTS TIME/PHA columns');
  }
  if (!(schema.EVENTS.TIME.count > 0) || !(schema.EVENTS.PHA.count > 0)) {
    throw new Error('Schema response has empty EVENTS TIME/PHA columns');
  }
  if (!Array.isArray(plotData) || plotData.length !== 5 || !plotData[0].values || plotData[0].values.length === 0) {
    throw new Error('Plot data response has an unexpected shape');
  }
  if (!Array.isArray(lightcurve) || lightcurve.length < 7 || !lightcurve[0].values || lightcurve[0].values.length === 0) {
    throw new Error('Lightcurve response has an unexpected shape');
  }
}

function runWorkflowAndShutdown() {
  if (workflowStarted || selectedPort == null) {
    return;
  }
  if (output.indexOf('Server started!') === -1 || output.indexOf('Electron Version:') === -1) {
    return;
  }

  workflowStarted = true;
  output += 'Starting Electron Python server workflow smoke requests\n';

  getJson('/get_dataset_schema?filename=' + encodeURIComponent(eventFilePath()))
    .then(function(schema) {
      return postJson('/get_plot_data', plotDataPayload()).then(function(plotData) {
        return { schema: schema, plotData: plotData };
      });
    })
    .then(function(state) {
      return postJson('/get_lightcurve', lightcurvePayload()).then(function(lightcurve) {
        assertWorkflowResponses(state.schema, state.plotData, lightcurve);
      });
    })
    .then(function() {
      output += 'Electron Python server workflow smoke requests passed\n';
      workflowCompleted = true;
      child.kill('SIGUSR2');
    })
    .catch(function(error) {
      output += error.stack || String(error);
      finish(1);
    });
}

function startElectron(port) {
  selectedPort = port;
  writeSmokeConfig(port);

  var env = ElectronTestEnv.buildElectronEnv();
  env.DAVE_ELECTRON_CONFIG_PATH = configPath;
  env.DAVE_ELECTRON_HIDE_WINDOW = '1';
  env.DAVE_ELECTRON_SMOKE_STOP_ON_SIGNAL = '1';

  child = childProcess.spawn(electronBin, ['.'], {
    cwd: appDir,
    env: env
  });

  child.stdout.on('data', function(data) {
    output += String(data);
    runWorkflowAndShutdown();
  });
  child.stderr.on('data', function(data) {
    output += String(data);
    runWorkflowAndShutdown();
  });
  child.on('error', function(error) {
    output += error.stack || String(error);
    finish(1);
  });
  child.on('close', function(code) {
    if (output.indexOf('Server started!') === -1) {
      output += 'Electron exited before reporting server startup\n';
      finish(code || 1);
      return;
    }
    if (!workflowStarted || !workflowCompleted) {
      output += 'Electron exited before workflow smoke requests completed\n';
      finish(code || 1);
      return;
    }
    finish(code || 0);
  });
}

function reservePort(callback) {
  var server = http.createServer();
  server.listen(0, '127.0.0.1', function() {
    var port = server.address().port;
    server.close(function() {
      callback(port);
    });
  });
}

if (!fs.existsSync(electronBin)) {
  console.error('Electron binary not found: ' + electronBin);
  process.exit(1);
}

reservePort(startElectron);

timeout = setTimeout(function() {
  output += 'Electron Python server smoke timed out\n';
  if (selectedPort != null) {
    output += 'Selected port: ' + selectedPort + '\n';
  }
  finish(2);
}, 60000);
