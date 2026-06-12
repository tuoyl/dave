
function normalize_service_base_url(base_url) {
  return String(base_url).replace(/\/+$/, "");
}


function build_service_url(base_url, endpoint) {
  return normalize_service_base_url(base_url) + "/" + String(endpoint).replace(/^\/+/, "");
}


function format_service_log_payload(data) {
  if (isNull(data)){
    return data;
  }
  if (isNull(data.x_values)){
    return data;
  }
  return {
    x_values: data.x_values.length,
    models: data.models,
    estimated: data.estimated,
  };
}


function make_service_get_call(base_url, callName, data, fn, errorFn) {
  return $.get(build_service_url(base_url, callName), data)
    .done(fn)
    .fail(errorFn);
}


function make_service_form_upload(base_url, callName, successFn, progressFn, errorFn, formData) {
  return $.ajax({
     url: build_service_url(base_url, callName),
     type: 'POST',
     //Ajax events
     success: successFn,
     error: errorFn,
     // Form data
     data: formData,
     //Options to tell jQuery not to process data or worry about content-type.
     cache: false,
     contentType: false,
     processData: false,

     // Custom XMLHttpRequest
      xhr: function() {
          var myXhr = $.ajaxSettings.xhr();
          if (myXhr.upload) {
              // For handling the progress of the upload
              myXhr.upload.addEventListener('progress', progressFn, false);
          }
          return myXhr;
      }
   });
}


function make_service_event_source_subscription(base_url, callName, fn) {
  var evtSrc = new EventSource(build_service_url(base_url, callName));
  evtSrc.onmessage = function(e) {
      try {
        fn(e.data);
      } catch (ex){
        log("SERVER MSG ERROR: " + e + ", error: " + ex);
      }
  };
  return evtSrc;
}


function resolve_service_error_handler(fn, errorFn) {
  return isNull(errorFn) ? fn : errorFn;
}


function notify_service_ajax_exception(e, fn, errorFn) {
  resolve_service_error_handler(fn, errorFn)({ "error" : e });
}


function build_service_json_ajax_options(base_url, callName, data, fn, errorFn) {
  return {
     type : "POST",
     url : build_service_url(base_url, callName),
     data: JSON.stringify(data, null, '\t'),
     contentType: 'application/json;charset=UTF-8',
     success: fn,
     error: resolve_service_error_handler(fn, errorFn)
  };
}


function forward_service_response_with_params(fn, params) {
  return function(res){fn(res, params);};
}


function make_service_json_request(service, callName, data, fn) {
  return service.make_ajax_call(callName, data, fn);
}


function build_intermediate_files_payload(filepaths) {
  return { filepaths: filepaths };
}


function empty_service_payload() {
  return null;
}


function Service (base_url) {

  var thisService = this;

  this.base_url = normalize_service_base_url(base_url);

  this.upload_form_data = function (successFn, progressFn, errorFn, formData) {
    return make_service_form_upload(thisService.base_url,
                                    "upload",
                                    successFn,
                                    progressFn,
                                    errorFn,
                                    formData);
  };

  this.get_dataset_schema  = function ( filename, fn, errorFn, params ) {
    return make_service_get_call(thisService.base_url,
                                 "get_dataset_schema",
                                 { filename: filename },
                                 forward_service_response_with_params(fn, params),
                                 errorFn);
  };

  this.get_dataset_header  = function ( filename, fn ) {
    return make_service_get_call(thisService.base_url,
                                 "get_dataset_header",
                                 { filename: filename },
                                 fn,
                                 fn);
  };

  this.append_file_to_dataset  = function ( filename, nextfile, fn, errorFn, params ) {
    return thisService.make_ajax_call("append_file_to_dataset",
                                      { filename: filename, nextfile: nextfile },
                                        forward_service_response_with_params(fn, params),
                                        errorFn);
  };

  this.apply_rmf_file_to_dataset  = function ( filename, rmf_filename, column, fn ) {
    return make_service_get_call(thisService.base_url,
                                 "apply_rmf_file_to_dataset",
                                 { filename: filename,
                                   rmf_filename: rmf_filename,
                                   column: column },
                                 fn,
                                 fn);
  };

  this.make_ajax_call = function (callName, data, fn, errorFn) {
    if (!isNull(data)){
      log(callName + " ,data: " + JSON.stringify(format_service_log_payload(data)));
    }
    try {
      return $.ajax(build_service_json_ajax_options(thisService.base_url, callName, data, fn, errorFn));
    } catch (e) {
      notify_service_ajax_exception(e, fn, errorFn);
      return null;
    }
  };

  this.request_plot_data = function (data, fn) {
    return make_service_json_request(thisService, "get_plot_data", data, fn);
  };

  this.request_lightcurve = function (data, fn) {
    return make_service_json_request(thisService, "get_lightcurve", data, fn);
  };

  this.request_divided_lightcurves_from_colors = function (data, fn) {
    return make_service_json_request(thisService, "get_divided_lightcurves_from_colors", data, fn);
  };

  this.request_joined_lightcurves = function (data, fn) {
    return make_service_json_request(thisService, "get_joined_lightcurves", data, fn);
  };

  this.request_divided_lightcurve_ds = function (data, fn) {
    return make_service_json_request(thisService, "get_divided_lightcurve_ds", data, fn);
  };

  this.request_power_density_spectrum = function (data, fn) {
    return make_service_json_request(thisService, "get_power_density_spectrum", data, fn);
  };

  this.request_dynamical_spectrum = function (data, fn) {
    return make_service_json_request(thisService, "get_dynamical_spectrum", data, fn);
  };

  this.request_cross_spectrum = function (data, fn) {
    return make_service_json_request(thisService, "get_cross_spectrum", data, fn);
  };

  this.request_covariance_spectrum  = function ( data, fn ) {
    return make_service_json_request(thisService, "get_covariance_spectrum", data, fn);
  };

  this.request_phase_lag_spectrum  = function ( data, fn ) {
    return make_service_json_request(thisService, "get_phase_lag_spectrum", data, fn);
  };

  this.request_rms_spectrum  = function ( data, fn ) {
    return make_service_json_request(thisService, "get_rms_spectrum", data, fn);
  };

  this.request_rms_vs_countrate  = function ( data, fn ) {
    return make_service_json_request(thisService, "get_rms_vs_countrate", data, fn);
  };

  this.request_plot_data_from_models  = function ( data, fn ) {
    return make_service_json_request(thisService, "get_plot_data_from_models", data, fn);
  };

  this.request_fit_powerspectrum_result = function (data, fn) {
    return make_service_json_request(thisService, "get_fit_powerspectrum_result", data, fn);
  };

  this.request_bootstrap_results  = function ( data, fn ) {
    return make_service_json_request(thisService, "get_bootstrap_results", data, fn);
  };

  this.request_intermediate_files = function (filepaths, fn) {
     return thisService.make_ajax_call("get_intermediate_files", build_intermediate_files_payload(filepaths), fn);
  };

  this.request_bulk_analisys  = function ( data, fn ) {
    return make_service_json_request(thisService, "bulk_analisys", data, fn);
  };

  this.set_config = function (config, fn) {
     return make_service_json_request(thisService, "set_config", config, fn);
  };

  this.clear_cache = function (fn) {
     return thisService.make_ajax_call("clear_cache", empty_service_payload(), fn);
  };

  this.request_lomb_scargle_results  = function ( data, fn ) {
    return make_service_json_request(thisService, "get_lomb_scargle_results", data, fn);
  };

  this.request_fit_lomb_scargle_result  = function ( data, fn ) {
    return make_service_json_request(thisService, "get_fit_lomb_scargle_result", data, fn);
  };

  this.request_pulse_search  = function ( data, fn ) {
    return make_service_json_request(thisService, "get_pulse_search", data, fn);
  };

  this.request_phaseogram  = function ( data, fn ) {
    return make_service_json_request(thisService, "get_phaseogram", data, fn);
  };

  this.subscribe_to_server_messages = function (fn) {
    return make_service_event_source_subscription(thisService.base_url, "subscribe", fn);
  };

  log("Service ready!");
}
