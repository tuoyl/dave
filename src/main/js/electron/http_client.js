var http = require('http');
var https = require('https');
var urlParser = require('url');

var DEFAULT_TIMEOUT_MS = 10000;


function getClient(protocol) {
  if (protocol === 'http:') {
    return http;
  }
  if (protocol === 'https:') {
    return https;
  }
  return null;
}


function getTimeoutMs(options) {
  if (options && typeof options.timeoutMs === 'number' && options.timeoutMs > 0) {
    return options.timeoutMs;
  }
  return DEFAULT_TIMEOUT_MS;
}


function buildTimeoutError(targetUrl, timeoutMs) {
  var error = new Error('HTTP request timed out after ' + timeoutMs + ' ms for ' + targetUrl);
  error.code = 'ETIMEDOUT';
  error.timeoutMs = timeoutMs;
  return error;
}


function getText(targetUrl, options) {
  return new Promise(function(resolve, reject) {
    var parsedUrl = urlParser.parse(targetUrl);
    var client = getClient(parsedUrl.protocol);
    var settled = false;
    var timeoutMs = getTimeoutMs(options);

    if (client == null) {
      reject(new Error('Unsupported URL protocol: ' + parsedUrl.protocol));
      return;
    }

    var req = client.get(parsedUrl, function(res) {
      var chunks = [];
      var responseInfo = {
        statusCode: res.statusCode,
        headers: res.headers,
      };

      res.setEncoding('utf8');
      res.on('data', function(chunk) {
        chunks.push(chunk);
      });
      res.on('end', function() {
        if (settled) {
          return;
        }
        settled = true;
        var body = chunks.join('');
        if (res.statusCode >= 200 && res.statusCode < 300) {
          resolve(body);
        } else {
          var error = new Error('HTTP ' + res.statusCode + ' for ' + targetUrl);
          error.statusCode = res.statusCode;
          error.response = responseInfo;
          error.body = body;
          reject(error);
        }
      });
    });

    req.setTimeout(timeoutMs, function() {
      if (settled) {
        return;
      }
      settled = true;
      req.abort();
      reject(buildTimeoutError(targetUrl, timeoutMs));
    });

    req.on('error', function(error) {
      if (settled) {
        return;
      }
      settled = true;
      reject(error);
    });
  });
}


function get(targetUrl, callback, options) {
  getText(targetUrl, options)
    .then(function(body) {
      callback(null, { statusCode: 200 }, body);
    })
    .catch(function(error) {
      callback(error, error.response || null, error.body || null);
    });
}


module.exports = {
  DEFAULT_TIMEOUT_MS: DEFAULT_TIMEOUT_MS,
  get: get,
  getText: getText,
};
