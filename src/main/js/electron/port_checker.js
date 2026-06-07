var net = require('net');


function checkPortInUse(port, callback) {
  var hosts = ['127.0.0.1', null];
  var index = 0;
  var finished = false;

  function finish(inUse, error) {
    if (finished) {
      return;
    }
    finished = true;
    callback(inUse, error || null);
  }

  function checkNextHost() {
    if (index >= hosts.length) {
      finish(false, null);
      return;
    }

    var host = hosts[index];
    index += 1;
    var server = net.createServer();

    server.once('error', function(error) {
      if (error.code === 'EADDRINUSE') {
        finish(true, null);
      } else {
        finish(false, error);
      }
    });

    server.once('listening', function() {
      server.close(checkNextHost);
    });

    if (host == null) {
      server.listen(port);
    } else {
      server.listen(port, host);
    }
  }

  checkNextHost();
}


module.exports = {
  checkPortInUse: checkPortInUse,
};
