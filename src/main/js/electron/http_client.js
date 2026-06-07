var http = require('http');
var https = require('https');
var urlParser = require('url');


function getClient(protocol) {
  if (protocol === 'http:') {
    return http;
  }
  if (protocol === 'https:') {
    return https;
  }
  return null;
}


function getText(targetUrl) {
  return new Promise(function(resolve, reject) {
    var parsedUrl = urlParser.parse(targetUrl);
    var client = getClient(parsedUrl.protocol);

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

    req.on('error', reject);
  });
}


function get(targetUrl, callback) {
  getText(targetUrl)
    .then(function(body) {
      callback(null, { statusCode: 200 }, body);
    })
    .catch(function(error) {
      callback(error, error.response || null, error.body || null);
    });
}


module.exports = {
  get: get,
  getText: getText,
};
