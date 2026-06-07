var net = require('net');


function checkPortInUse(port, callback) {
  var server = net.createServer();
  var finished = false;

  function finish(inUse, error) {
    if (finished) {
      return;
    }
    finished = true;
    callback(inUse, error || null);
  }

  server.once('error', function(error) {
    if (error.code === 'EADDRINUSE') {
      finish(true, null);
    } else {
      finish(false, error);
    }
  });

  server.once('listening', function() {
    server.close(function() {
      finish(false, null);
    });
  });

  server.listen(port);
}


module.exports = {
  checkPortInUse: checkPortInUse,
};
