var assert = require('assert');
var fs = require('fs');
var path = require('path');
var vm = require('vm');


var servicePath = path.join(__dirname, '../../../resources/static/scripts/service.js');


function loadServiceHarness(options) {
  var opts = options || {};
  var ajaxCalls = [];
  var getCalls = [];
  var eventSources = [];
  var logs = [];
  var uploadProgressListeners = [];
  var source = fs.readFileSync(servicePath, 'utf8') + '\nthis.Service = Service;';

  function get(url, data) {
    var call = {
      url: url,
      data: data,
      doneCallback: null,
      failCallback: null,
    };
    getCalls.push(call);
    return {
      done: function(callback) {
        call.doneCallback = callback;
        return this;
      },
      fail: function(callback) {
        call.failCallback = callback;
        return this;
      },
    };
  }

  var context = {
    $: {
      ajax: opts.ajax || function(callOptions) {
        ajaxCalls.push(callOptions);
        return {abort: function() {}};
      },
      ajaxSettings: {
        xhr: function() {
          return {
            upload: {
              addEventListener: function(eventName, callback, useCapture) {
                uploadProgressListeners.push({
                  eventName: eventName,
                  callback: callback,
                  useCapture: useCapture,
                });
              },
            },
          };
        },
      },
      get: opts.get || get,
    },
    EventSource: opts.EventSource || function(url) {
      this.url = url;
      eventSources.push(this);
    },
    isNull: function(value) {
      return value === null || value === undefined;
    },
    log: function(message) {
      logs.push(message);
    },
  };

  vm.runInNewContext(source, context, {filename: servicePath});

  return {
    ajaxCalls: ajaxCalls,
    eventSources: eventSources,
    getCalls: getCalls,
    logs: logs,
    service: new context.Service('http://dave.test'),
    uploadProgressListeners: uploadProgressListeners,
  };
}


function testMakeAjaxCallInvokesAjaxWithJsonAndSuccessHandler() {
  var harness = loadServiceHarness();
  function success() {}
  function error() {}

  var result = harness.service.make_ajax_call('get_lightcurve', {dt: 1}, success, error);

  assert.strictEqual(harness.ajaxCalls.length, 1);
  assert.strictEqual(typeof result.abort, 'function');
  assert.strictEqual(harness.ajaxCalls[0].type, 'POST');
  assert.strictEqual(harness.ajaxCalls[0].url, 'http://dave.test/get_lightcurve');
  assert.strictEqual(harness.ajaxCalls[0].data, JSON.stringify({dt: 1}, null, '\t'));
  assert.strictEqual(harness.ajaxCalls[0].contentType, 'application/json;charset=UTF-8');
  assert.strictEqual(harness.ajaxCalls[0].success, success);
  assert.strictEqual(harness.ajaxCalls[0].error, error);
}


function testMakeAjaxCallFallsBackToSuccessHandlerForErrors() {
  var harness = loadServiceHarness();
  function success() {}

  harness.service.make_ajax_call('clear_cache', null, success);

  assert.strictEqual(harness.ajaxCalls.length, 1);
  assert.strictEqual(harness.ajaxCalls[0].success, success);
  assert.strictEqual(harness.ajaxCalls[0].error, success);
  assert.strictEqual(harness.ajaxCalls[0].data, 'null');
}


function testMakeAjaxCallForwardsSynchronousAjaxExceptionToErrorFn() {
  var ajaxError = new Error('ajax failed before request');
  var seenError = null;
  var harness = loadServiceHarness({
    ajax: function() {
      throw ajaxError;
    },
  });

  var result = harness.service.make_ajax_call('get_plot_data', {filename: 'x.evt'}, function() {
    throw new Error('success callback should not be called');
  }, function(response) {
    seenError = response.error;
  });

  assert.strictEqual(result, null);
  assert.strictEqual(seenError, ajaxError);
}


function testUploadFormDataWiresCallbacksAndProgress() {
  var harness = loadServiceHarness();
  var formData = {fixture: 'form-data'};
  function success() {}
  function progress() {}
  function error() {}

  harness.service.upload_form_data(success, progress, error, formData);

  assert.strictEqual(harness.ajaxCalls.length, 1);
  assert.strictEqual(harness.ajaxCalls[0].url, 'http://dave.test/upload');
  assert.strictEqual(harness.ajaxCalls[0].type, 'POST');
  assert.strictEqual(harness.ajaxCalls[0].success, success);
  assert.strictEqual(harness.ajaxCalls[0].error, error);
  assert.strictEqual(harness.ajaxCalls[0].data, formData);
  assert.strictEqual(harness.ajaxCalls[0].cache, false);
  assert.strictEqual(harness.ajaxCalls[0].contentType, false);
  assert.strictEqual(harness.ajaxCalls[0].processData, false);

  harness.ajaxCalls[0].xhr();
  assert.strictEqual(harness.uploadProgressListeners.length, 1);
  assert.strictEqual(harness.uploadProgressListeners[0].eventName, 'progress');
  assert.strictEqual(harness.uploadProgressListeners[0].callback, progress);
  assert.strictEqual(harness.uploadProgressListeners[0].useCapture, false);
}


function testDatasetSchemaWrapperForwardsParamsOnSuccessAndErrorFnOnFailure() {
  var harness = loadServiceHarness();
  var seenResponse = null;
  var seenParams = null;
  var params = {selected: 'spectrum'};
  function error() {}

  harness.service.get_dataset_schema('obs.evt', function(response, callbackParams) {
    seenResponse = response;
    seenParams = callbackParams;
  }, error, params);

  assert.strictEqual(harness.getCalls.length, 1);
  assert.strictEqual(harness.getCalls[0].url, 'http://dave.test/get_dataset_schema');
  assert.strictEqual(harness.getCalls[0].data.filename, 'obs.evt');
  assert.strictEqual(harness.getCalls[0].failCallback, error);

  harness.getCalls[0].doneCallback({columns: ['TIME']});
  assert.deepStrictEqual(seenResponse, {columns: ['TIME']});
  assert.strictEqual(seenParams, params);
}


function testDatasetHeaderWrapperUsesSameCallbackForSuccessAndFailure() {
  var harness = loadServiceHarness();
  function callback() {}

  harness.service.get_dataset_header('obs.evt', callback);

  assert.strictEqual(harness.getCalls.length, 1);
  assert.strictEqual(harness.getCalls[0].url, 'http://dave.test/get_dataset_header');
  assert.strictEqual(harness.getCalls[0].data.filename, 'obs.evt');
  assert.strictEqual(harness.getCalls[0].doneCallback, callback);
  assert.strictEqual(harness.getCalls[0].failCallback, callback);
}


function testAppendFileWrapperForwardsParamsOnSuccessAndErrorFnOnFailure() {
  var harness = loadServiceHarness();
  var seenResponse = null;
  var seenParams = null;
  var params = {appendIndex: 2};
  function error() {}

  harness.service.append_file_to_dataset('first.evt', 'next.evt', function(response, callbackParams) {
    seenResponse = response;
    seenParams = callbackParams;
  }, error, params);

  assert.strictEqual(harness.ajaxCalls.length, 1);
  assert.strictEqual(harness.ajaxCalls[0].url, 'http://dave.test/append_file_to_dataset');
  assert.strictEqual(harness.ajaxCalls[0].error, error);
  assert.strictEqual(harness.ajaxCalls[0].data, JSON.stringify({
    filename: 'first.evt',
    nextfile: 'next.evt',
  }, null, '\t'));

  harness.ajaxCalls[0].success({ok: true});
  assert.deepStrictEqual(seenResponse, {ok: true});
  assert.strictEqual(seenParams, params);
}


function testApplyRmfWrapperUsesSameCallbackForSuccessAndFailure() {
  var harness = loadServiceHarness();
  function callback() {}

  harness.service.apply_rmf_file_to_dataset('obs.evt', 'cal.rmf', 'PI', callback);

  assert.strictEqual(harness.getCalls.length, 1);
  assert.strictEqual(harness.getCalls[0].url, 'http://dave.test/apply_rmf_file_to_dataset');
  assert.strictEqual(harness.getCalls[0].data.filename, 'obs.evt');
  assert.strictEqual(harness.getCalls[0].data.rmf_filename, 'cal.rmf');
  assert.strictEqual(harness.getCalls[0].data.column, 'PI');
  assert.strictEqual(harness.getCalls[0].doneCallback, callback);
  assert.strictEqual(harness.getCalls[0].failCallback, callback);
}


function testSubscribeForwardsEventData() {
  var harness = loadServiceHarness();
  var seenMessage = null;

  harness.service.subscribe_to_server_messages(function(message) {
    seenMessage = message;
  });

  assert.strictEqual(harness.eventSources.length, 1);
  assert.strictEqual(harness.eventSources[0].url, '/subscribe');

  harness.eventSources[0].onmessage({data: 'server-ready'});
  assert.strictEqual(seenMessage, 'server-ready');
}


testMakeAjaxCallInvokesAjaxWithJsonAndSuccessHandler();
testMakeAjaxCallFallsBackToSuccessHandlerForErrors();
testMakeAjaxCallForwardsSynchronousAjaxExceptionToErrorFn();
testUploadFormDataWiresCallbacksAndProgress();
testDatasetSchemaWrapperForwardsParamsOnSuccessAndErrorFnOnFailure();
testDatasetHeaderWrapperUsesSameCallbackForSuccessAndFailure();
testAppendFileWrapperForwardsParamsOnSuccessAndErrorFnOnFailure();
testApplyRmfWrapperUsesSameCallbackForSuccessAndFailure();
testSubscribeForwardsEventData();

console.log('frontend_service_runtime tests passed');
