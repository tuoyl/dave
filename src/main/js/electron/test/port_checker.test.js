var assert = require('assert');
var net = require('net');
var PortChecker = require('../port_checker');


function checkPort(port) {
  return new Promise(function(resolve, reject) {
    PortChecker.checkPortInUse(port, function(inUse, error) {
      if (error != null) {
        reject(error);
        return;
      }
      resolve(inUse);
    });
  });
}


function testAvailablePort() {
  return checkPort(0).then(function(inUse) {
    assert.strictEqual(inUse, false);
  });
}


function testPortInUse() {
  var server = net.createServer();

  return new Promise(function(resolve, reject) {
    server.listen(0, function() {
      var port = server.address().port;
      checkPort(port)
        .then(function(inUse) {
          assert.strictEqual(inUse, true);
          server.close(resolve);
        })
        .catch(function(error) {
          server.close(function() {
            reject(error);
          });
        });
    });
  });
}


function testLoopbackPortInUse() {
  var server = net.createServer();

  return new Promise(function(resolve, reject) {
    server.listen(0, '127.0.0.1', function() {
      var port = server.address().port;
      checkPort(port)
        .then(function(inUse) {
          assert.strictEqual(inUse, true);
          server.close(resolve);
        })
        .catch(function(error) {
          server.close(function() {
            reject(error);
          });
        });
    });
  });
}


testAvailablePort()
  .then(testPortInUse)
  .then(testLoopbackPortInUse)
  .then(function() {
    console.log('port_checker tests passed');
  })
  .catch(function(error) {
    console.error(error.stack || error);
    process.exit(1);
  });
