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


function closeServerAndFail(error) {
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


server.listen(0, '127.0.0.1', function() {
  var baseUrl = 'http://127.0.0.1:' + server.address().port;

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
      server.close(function() {
        console.log('http_client tests passed');
      });
    })
    .catch(closeServerAndFail);
});
