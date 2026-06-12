var assert = require('assert');
var http = require('http');
var HttpClient = require('../http_client');


var server = http.createServer(function(req, res) {
  if (req.url === '/ok') {
    res.writeHead(200, { 'Content-Type': 'text/plain' });
    res.end('ready');
    return;
  }

  res.writeHead(503, { 'Content-Type': 'text/plain' });
  res.end('busy');
});


var hangingServer = http.createServer(function(req, res) {
  if (req.url === '/hang') {
    return;
  }
  res.writeHead(404, { 'Content-Type': 'text/plain' });
  res.end('missing');
});


function closeServerAndFail(error) {
  hangingServer.close(function() {
    server.close(function() {
      console.error(error.stack || error);
      process.exit(1);
    });
  });
}


function closeServersAndPass() {
  hangingServer.close(function() {
    server.close(function() {
      console.log('http_client tests passed');
    });
  });
}


function closePrimaryServerAndFail(error) {
  server.close(function() {
    console.error(error.stack || error);
    process.exit(1);
  });
}


function assertCallbackGet(baseUrl) {
  return new Promise(function(resolve, reject) {
    HttpClient.get(baseUrl + '/ok', function(error, response, body) {
      try {
        assert.ifError(error);
        assert.strictEqual(response.statusCode, 200);
        assert.strictEqual(body, 'ready');
        resolve();
      } catch (ex) {
        reject(ex);
      }
    });
  });
}


function assertTimeoutRejects(baseUrl) {
  return HttpClient.getText(baseUrl + '/hang', {timeoutMs: 25})
    .then(function() {
      throw new Error('Expected hanging response to time out');
    })
    .catch(function(error) {
      assert.strictEqual(error.code, 'ETIMEDOUT');
      assert.strictEqual(error.timeoutMs, 25);
      assert.ok(error.message.indexOf('timed out after 25 ms') !== -1);
    });
}


function assertCallbackTimeout(baseUrl) {
  return new Promise(function(resolve, reject) {
    HttpClient.get(baseUrl + '/hang', function(error, response, body) {
      try {
        assert(error);
        assert.strictEqual(error.code, 'ETIMEDOUT');
        assert.strictEqual(response, null);
        assert.strictEqual(body, null);
        resolve();
      } catch (ex) {
        reject(ex);
      }
    }, {timeoutMs: 25});
  });
}


server.listen(0, '127.0.0.1', function() {
  var baseUrl = 'http://127.0.0.1:' + server.address().port;

  assert.strictEqual(HttpClient.DEFAULT_TIMEOUT_MS, 10000);

  HttpClient.getText(baseUrl + '/ok')
    .then(function(body) {
      assert.strictEqual(body, 'ready');
      return HttpClient.getText(baseUrl + '/busy')
        .then(function() {
          throw new Error('Expected non-2xx response to reject');
        })
        .catch(function(error) {
          assert.strictEqual(error.statusCode, 503);
          assert.strictEqual(error.body, 'busy');
        });
    })
    .then(function() {
      return assertCallbackGet(baseUrl);
    })
    .then(function() {
      return new Promise(function(resolve) {
        hangingServer.listen(0, '127.0.0.1', resolve);
      });
    })
    .then(function() {
      var hangingBaseUrl = 'http://127.0.0.1:' + hangingServer.address().port;
      return assertTimeoutRejects(hangingBaseUrl)
        .then(function() {
          return assertCallbackTimeout(hangingBaseUrl);
        });
    })
    .then(closeServersAndPass)
    .catch(function(error) {
      if (hangingServer.listening) {
        closeServerAndFail(error);
      } else {
        closePrimaryServerAndFail(error);
      }
    });
});
