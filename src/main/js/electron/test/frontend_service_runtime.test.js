var assert = require('assert');
var fs = require('fs');
var path = require('path');
var vm = require('vm');


var servicePath = path.join(__dirname, '../../../resources/static/scripts/service.js');
var expectedPublicServiceMethods = [
  'append_file_to_dataset',
  'apply_rmf_file_to_dataset',
  'clear_cache',
  'get_dataset_header',
  'get_dataset_schema',
  'make_ajax_call',
  'request_bootstrap_results',
  'request_bulk_analisys',
  'request_covariance_spectrum',
  'request_cross_spectrum',
  'request_divided_lightcurve_ds',
  'request_divided_lightcurves_from_colors',
  'request_dynamical_spectrum',
  'request_fit_lomb_scargle_result',
  'request_fit_powerspectrum_result',
  'request_intermediate_files',
  'request_joined_lightcurves',
  'request_lightcurve',
  'request_lomb_scargle_results',
  'request_phase_lag_spectrum',
  'request_phaseogram',
  'request_plot_data',
  'request_plot_data_from_models',
  'request_power_density_spectrum',
  'request_pulse_search',
  'request_rms_spectrum',
  'request_rms_vs_countrate',
  'set_config',
  'subscribe_to_server_messages',
  'upload_form_data',
].sort();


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
    service: new context.Service(opts.baseUrl || 'http://dave.test'),
    uploadProgressListeners: uploadProgressListeners,
  };
}


function getPublicServiceMethods(service) {
  return Object.keys(service).filter(function(name) {
    return typeof service[name] === 'function';
  }).sort();
}


function testPublicServiceMethodsMatchRuntimeContract() {
  var harness = loadServiceHarness();

  assert.deepStrictEqual(getPublicServiceMethods(harness.service), expectedPublicServiceMethods);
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


function testServiceNormalizesTrailingSlashInBaseUrl() {
  var harness = loadServiceHarness({baseUrl: 'http://dave.test///'});
  function success() {}

  assert.strictEqual(harness.service.base_url, 'http://dave.test');

  harness.service.make_ajax_call('get_lightcurve', {dt: 1}, success);
  harness.service.get_dataset_header('obs.evt', success);
  harness.service.subscribe_to_server_messages(success);

  assert.strictEqual(harness.ajaxCalls[0].url, 'http://dave.test/get_lightcurve');
  assert.strictEqual(harness.getCalls[0].url, 'http://dave.test/get_dataset_header');
  assert.strictEqual(harness.eventSources[0].url, 'http://dave.test/subscribe');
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


function testMakeAjaxCallLogsRequestPayload() {
  var harness = loadServiceHarness();
  var payload = {filename: 'obs.evt', dt: 1};
  function success() {}

  harness.service.make_ajax_call('get_lightcurve', payload, success);

  assert.strictEqual(
    harness.logs[harness.logs.length - 1],
    'get_lightcurve ,data: ' + JSON.stringify(payload)
  );
}


function testMakeAjaxCallLogsXValuesPayloadSummary() {
  var harness = loadServiceHarness();
  var payload = {
    x_values: [1, 2, 3],
    models: [{type: 'Const'}],
    estimated: true,
  };
  function success() {}

  harness.service.make_ajax_call('get_plot_data_from_models', payload, success);

  assert.strictEqual(
    harness.logs[harness.logs.length - 1],
    'get_plot_data_from_models ,data: ' + JSON.stringify({
      x_values: 3,
      models: payload.models,
      estimated: true,
    })
  );
}


function testMakeAjaxCallDoesNotLogNullPayload() {
  var harness = loadServiceHarness();
  var initialLogCount = harness.logs.length;
  function success() {}

  harness.service.make_ajax_call('clear_cache', null, success);

  assert.strictEqual(harness.logs.length, initialLogCount);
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


function testMakeAjaxCallForwardsSynchronousAjaxExceptionToSuccessFnWhenErrorFnIsMissing() {
  var ajaxError = new Error('ajax failed before request');
  var seenError = null;
  var harness = loadServiceHarness({
    ajax: function() {
      throw ajaxError;
    },
  });

  var result = harness.service.make_ajax_call('get_plot_data', {filename: 'x.evt'}, function(response) {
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

  var result = harness.service.upload_form_data(success, progress, error, formData);

  assert.strictEqual(harness.ajaxCalls.length, 1);
  assert.strictEqual(typeof result.abort, 'function');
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

  var result = harness.service.get_dataset_schema('obs.evt', function(response, callbackParams) {
    seenResponse = response;
    seenParams = callbackParams;
  }, error, params);

  assert.strictEqual(harness.getCalls.length, 1);
  assert.strictEqual(typeof result.done, 'function');
  assert.strictEqual(typeof result.fail, 'function');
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

  var result = harness.service.get_dataset_header('obs.evt', callback);

  assert.strictEqual(harness.getCalls.length, 1);
  assert.strictEqual(typeof result.done, 'function');
  assert.strictEqual(typeof result.fail, 'function');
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

  var result = harness.service.apply_rmf_file_to_dataset('obs.evt', 'cal.rmf', 'PI', callback);

  assert.strictEqual(harness.getCalls.length, 1);
  assert.strictEqual(typeof result.done, 'function');
  assert.strictEqual(typeof result.fail, 'function');
  assert.strictEqual(harness.getCalls[0].url, 'http://dave.test/apply_rmf_file_to_dataset');
  assert.strictEqual(harness.getCalls[0].data.filename, 'obs.evt');
  assert.strictEqual(harness.getCalls[0].data.rmf_filename, 'cal.rmf');
  assert.strictEqual(harness.getCalls[0].data.column, 'PI');
  assert.strictEqual(harness.getCalls[0].doneCallback, callback);
  assert.strictEqual(harness.getCalls[0].failCallback, callback);
}


function assertAjaxJsonCall(call, endpoint, payload) {
  assert.strictEqual(call.type, 'POST');
  assert.strictEqual(call.url, 'http://dave.test/' + endpoint);
  assert.strictEqual(call.contentType, 'application/json;charset=UTF-8');
  assert.deepStrictEqual(JSON.parse(call.data), payload);
}


function testAjaxJsonRequestWrappersForwardEndpointAndPayload() {
  var harness = loadServiceHarness();
  var payload = {
    filename: 'obs.evt',
    dt: 1.5,
    nested: {
      keep: 'value',
    },
  };
  var configPayload = {
    display: {
      theme: 'legacy',
    },
  };
  var files = ['plot-a.json', 'plot-b.json'];
  function callback() {}

  var cases = [
    ['request_plot_data', 'get_plot_data', payload],
    ['request_lightcurve', 'get_lightcurve', payload],
    ['request_divided_lightcurves_from_colors', 'get_divided_lightcurves_from_colors', payload],
    ['request_joined_lightcurves', 'get_joined_lightcurves', payload],
    ['request_divided_lightcurve_ds', 'get_divided_lightcurve_ds', payload],
    ['request_power_density_spectrum', 'get_power_density_spectrum', payload],
    ['request_dynamical_spectrum', 'get_dynamical_spectrum', payload],
    ['request_cross_spectrum', 'get_cross_spectrum', payload],
    ['request_covariance_spectrum', 'get_covariance_spectrum', payload],
    ['request_phase_lag_spectrum', 'get_phase_lag_spectrum', payload],
    ['request_rms_spectrum', 'get_rms_spectrum', payload],
    ['request_rms_vs_countrate', 'get_rms_vs_countrate', payload],
    ['request_plot_data_from_models', 'get_plot_data_from_models', payload],
    ['request_fit_powerspectrum_result', 'get_fit_powerspectrum_result', payload],
    ['request_bootstrap_results', 'get_bootstrap_results', payload],
    ['request_bulk_analisys', 'bulk_analisys', payload],
    ['request_lomb_scargle_results', 'get_lomb_scargle_results', payload],
    ['request_fit_lomb_scargle_result', 'get_fit_lomb_scargle_result', payload],
    ['request_pulse_search', 'get_pulse_search', payload],
    ['request_phaseogram', 'get_phaseogram', payload],
  ];

  cases.forEach(function(testCase) {
    var result = harness.service[testCase[0]](testCase[2], callback);
    assert.strictEqual(typeof result.abort, 'function');
    assert.strictEqual(harness.ajaxCalls[harness.ajaxCalls.length - 1].success, callback);
    assertAjaxJsonCall(
      harness.ajaxCalls[harness.ajaxCalls.length - 1],
      testCase[1],
      testCase[2]
    );
  });

  harness.service.request_intermediate_files(files, callback);
  assertAjaxJsonCall(
    harness.ajaxCalls[harness.ajaxCalls.length - 1],
    'get_intermediate_files',
    {filepaths: files}
  );

  harness.service.set_config(configPayload, callback);
  assertAjaxJsonCall(
    harness.ajaxCalls[harness.ajaxCalls.length - 1],
    'set_config',
    configPayload
  );

  harness.service.clear_cache(callback);
  assertAjaxJsonCall(
    harness.ajaxCalls[harness.ajaxCalls.length - 1],
    'clear_cache',
    null
  );
}


function testSubscribeForwardsEventData() {
  var harness = loadServiceHarness();
  var seenMessage = null;

  var result = harness.service.subscribe_to_server_messages(function(message) {
    seenMessage = message;
  });

  assert.strictEqual(harness.eventSources.length, 1);
  assert.strictEqual(result, harness.eventSources[0]);
  assert.strictEqual(harness.eventSources[0].url, 'http://dave.test/subscribe');

  harness.eventSources[0].onmessage({data: 'server-ready'});
  assert.strictEqual(seenMessage, 'server-ready');
}


function testSubscribeLogsHandlerErrors() {
  var harness = loadServiceHarness();
  var callbackError = new Error('callback failed');

  harness.service.subscribe_to_server_messages(function() {
    throw callbackError;
  });

  harness.eventSources[0].onmessage({data: 'server-ready'});

  assert.ok(
    harness.logs[harness.logs.length - 1].indexOf('SERVER MSG ERROR: ') === 0
  );
  assert.ok(
    harness.logs[harness.logs.length - 1].indexOf('callback failed') !== -1
  );
}


testPublicServiceMethodsMatchRuntimeContract();
testMakeAjaxCallInvokesAjaxWithJsonAndSuccessHandler();
testServiceNormalizesTrailingSlashInBaseUrl();
testMakeAjaxCallFallsBackToSuccessHandlerForErrors();
testMakeAjaxCallLogsRequestPayload();
testMakeAjaxCallLogsXValuesPayloadSummary();
testMakeAjaxCallDoesNotLogNullPayload();
testMakeAjaxCallForwardsSynchronousAjaxExceptionToErrorFn();
testMakeAjaxCallForwardsSynchronousAjaxExceptionToSuccessFnWhenErrorFnIsMissing();
testUploadFormDataWiresCallbacksAndProgress();
testDatasetSchemaWrapperForwardsParamsOnSuccessAndErrorFnOnFailure();
testDatasetHeaderWrapperUsesSameCallbackForSuccessAndFailure();
testAppendFileWrapperForwardsParamsOnSuccessAndErrorFnOnFailure();
testApplyRmfWrapperUsesSameCallbackForSuccessAndFailure();
testAjaxJsonRequestWrappersForwardEndpointAndPayload();
testSubscribeForwardsEventData();
testSubscribeLogsHandlerErrors();

console.log('frontend_service_runtime tests passed');
