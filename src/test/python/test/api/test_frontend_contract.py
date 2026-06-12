from test.fixture import APP_ROOT

from collections import Counter
import os
import re

from utils.endpoint_contracts import (
    declared_contract_endpoints,
    ENDPOINT_HTTP_METHODS,
    FORM_REQUIRED_FIELDS,
    FRONTEND_SERVICE_METHOD_CONTRACTS,
    JSON_REQUIRED_FIELDS,
    NO_REQUEST_FIELD_ENDPOINTS,
    NO_REQUEST_PAYLOAD_KINDS,
    QUERY_REQUIRED_FIELDS,
    SUCCESS_RESPONSE_CONTRACTS,
)
from utils.request_validation import PLOT_STYLE_TYPES
from server import create_app


SERVICE_JS = os.path.abspath(os.path.join(
    APP_ROOT, "../../../main/resources/static/scripts/service.js"))
PLOT_JS = os.path.abspath(os.path.join(
    APP_ROOT, "../../../main/resources/static/scripts/plots/plot.js"))
PG_PLOT_JS = os.path.abspath(os.path.join(
    APP_ROOT, "../../../main/resources/static/scripts/plots/pgPlot.js"))
FREQ_RANGE_PLOT_JS = os.path.abspath(os.path.join(
    APP_ROOT, "../../../main/resources/static/scripts/plots/freqRangePlot.js"))
WF_OUTPUT_PANEL_JS = os.path.abspath(os.path.join(
    APP_ROOT, "../../../main/resources/static/scripts/outputPanels/wfOutputPanel.js"))
FIT_TAB_PANEL_JS = os.path.abspath(os.path.join(
    APP_ROOT, "../../../main/resources/static/scripts/tabPanels/fitTabpanel.js"))
PH_TAB_PANEL_JS = os.path.abspath(os.path.join(
    APP_ROOT, "../../../main/resources/static/scripts/tabPanels/phTabpanel.js"))
PH_PLOT_JS = os.path.abspath(os.path.join(
    APP_ROOT, "../../../main/resources/static/scripts/plots/phPlot.js"))
PULSE_SEARCH_PLOT_JS = os.path.abspath(os.path.join(
    APP_ROOT, "../../../main/resources/static/scripts/plots/pulseSearchPlot.js"))
AGN_TAB_PANEL_JS = os.path.abspath(os.path.join(
    APP_ROOT, "../../../main/resources/static/scripts/tabPanels/agnTabpanel.js"))
BULK_ANALISYS_JS = os.path.abspath(os.path.join(
    APP_ROOT, "../../../main/resources/static/scripts/bulkAnalisys.js"))
WF_TAB_PANEL_JS = os.path.abspath(os.path.join(
    APP_ROOT, "../../../main/resources/static/scripts/tabPanels/wfTabpanel.js"))
TOOL_PANEL_JS = os.path.abspath(os.path.join(
    APP_ROOT, "../../../main/resources/static/scripts/toolpanel.js"))
FILE_SELECTOR_JS = os.path.abspath(os.path.join(
    APP_ROOT, "../../../main/resources/static/scripts/selectors/fileSelector.js"))
ELECTRON_MAIN_JS = os.path.abspath(os.path.join(
    APP_ROOT, "../../../main/js/electron/main.js"))
ELECTRON_PRELOAD_BRIDGE_JS = os.path.abspath(os.path.join(
    APP_ROOT, "../../../main/js/electron/preload_bridge.js"))
ELECTRON_SERVER_RUNTIME_JS = os.path.abspath(os.path.join(
    APP_ROOT, "../../../main/js/electron/server_runtime.js"))
ELECTRON_WINDOW_OPTIONS_JS = os.path.abspath(os.path.join(
    APP_ROOT, "../../../main/js/electron/electron_window_options.js"))
RESOURCES_ROOT = os.path.abspath(os.path.join(APP_ROOT, "../../../main/resources"))
DOCS_ROOT = os.path.abspath(os.path.join(APP_ROOT, "../../../../docs"))
ACCEPTANCE_RECORDS_ROOT = os.path.join(DOCS_ROOT, "acceptance_records")


EXPECTED_FRONTEND_SERVICE_METHOD_USAGE_COUNTS = Counter({
    "append_file_to_dataset": 1,
    "apply_rmf_file_to_dataset": 1,
    "clear_cache": 1,
    "get_dataset_header": 1,
    "get_dataset_schema": 6,
    "request_bootstrap_results": 1,
    "request_bulk_analisys": 1,
    "request_covariance_spectrum": 1,
    "request_cross_spectrum": 1,
    "request_divided_lightcurve_ds": 1,
    "request_divided_lightcurves_from_colors": 2,
    "request_dynamical_spectrum": 1,
    "request_fit_lomb_scargle_result": 1,
    "request_fit_powerspectrum_result": 1,
    "request_intermediate_files": 1,
    "request_joined_lightcurves": 1,
    "request_lightcurve": 3,
    "request_lomb_scargle_results": 2,
    "request_phase_lag_spectrum": 1,
    "request_phaseogram": 1,
    "request_plot_data": 1,
    "request_plot_data_from_models": 1,
    "request_power_density_spectrum": 3,
    "request_pulse_search": 1,
    "request_rms_spectrum": 1,
    "request_rms_vs_countrate": 1,
    "set_config": 1,
    "subscribe_to_server_messages": 1,
    "upload_form_data": 13,
})

SUPPORTED_FRONTEND_SERVICE_TRANSPORTS = {
    "ajax-form",
    "ajax-json",
    "internal-json-helper",
    "jquery-get",
    "sse",
}

SUPPORTED_FRONTEND_SERVICE_PAYLOAD_KINDS = {
    "form-data-argument",
    "internal-json-helper",
    "json-argument",
    "json-null",
    "json-object-wrapper",
    "query-object",
    "sse-none",
}

FRONTEND_PAYLOAD_ACCEPTANCE_RECORDS = (
    "2026-06-11-phase-3-frontend-fit-panel-payload-contracts.md",
    "2026-06-11-phase-3-frontend-ph-panel-payload-contracts.md",
    "2026-06-11-phase-3-frontend-agn-panel-payload-contracts.md",
    "2026-06-12-phase-3-frontend-service-wrapper-payload-keys.md",
)

EXPECTED_WORKFLOW_PLOT_FACTORY_CONTRACTS = {
    "getLightCurvePlot": {
        "plot_constructor": "new LcPlot(",
        "service_method": "request_lightcurve",
        "payload_tokens": (
            "selectorKey: selectorKey",
            "filename: filename",
            "bck_filename: bck_filename",
            "gti_filename: gti_filename",
            "axis: [ { table: tableName, column:CONFIG.TIME_COLUMN },"
            " { table: tableName, column:\"PHA\" } ]",
            "mandatoryFilters: mandatoryFilters",
        ),
    },
    "getPDSPlot": {
        "plot_constructor": "new PDSPlot(",
        "service_method": "request_power_density_spectrum",
        "payload_tokens": (
            "selectorKey: selectorKey",
            "filename: filename",
            "bck_filename: bck_filename",
            "gti_filename: gti_filename",
            "axis: [ { table: tableName, column:CONFIG.TIME_COLUMN },"
            " { table: tableName, column:columnName } ]",
            "mandatoryFilters: mandatoryFilters",
        ),
    },
    "getDynamicalSpectrumPlot": {
        "plot_constructor": "new DynSpPlot(",
        "service_method": "request_dynamical_spectrum",
        "payload_tokens": (
            "selectorKey: selectorKey",
            "filename: filename",
            "bck_filename: bck_filename",
            "gti_filename: gti_filename",
            "axis: [ { table: tableName, column:CONFIG.TIME_COLUMN },"
            " { table: tableName, column:columnName } ]",
            "mandatoryFilters: mandatoryFilters",
        ),
    },
}

EXPECTED_SPECIALIZED_WORKFLOW_PLOT_FACTORY_CONTRACTS = {
    "getJoinedLightCurvesPlot": {
        "plot_constructor": "new Plot(",
        "service_tokens": ("this.service.request_joined_lightcurves",),
        "payload_tokens": (
            "lc0_filename: lc0_filename",
            "lc1_filename: lc1_filename",
            "lc0_bck_filename: lc0_bck_filename",
            "lc1_bck_filename: lc1_bck_filename",
            "axis: [ { table: \"RATE\", column:CONFIG.TIME_COLUMN },"
            " { table: \"RATE\", column:\"PHA\" } ]",
        ),
    },
    "getJoinedLightCurvesFromColorsPlot": {
        "plot_constructor": "new Plot(",
        "service_tokens": (
            "this.service.request_divided_lightcurves_from_colors",
            "this.getDividedLightCurvesFromColorsDataFromServer",
        ),
        "payload_tokens": (
            "id: id",
            "selectorKey: selectorKey",
            "filename: filename",
            "bck_filename: bck_filename",
            "gti_filename: gti_filename",
            "axis: [ { table: tableName, column:CONFIG.TIME_COLUMN },"
            " { table: tableName, column:\"PHA\" } ]",
            "mandatoryFilters: mandatoryFilters",
            "linkedPlotId: (isNull(linkedPlot)) ? null : linkedPlot.id",
        ),
    },
    "getPhaseLagPlot": {
        "plot_constructor": "new PhaseLagPlot(",
        "service_tokens": ("this.service.request_phase_lag_spectrum",),
        "payload_tokens": (
            "selectorKey: \"SRC\"",
            "filename: filename",
            "bck_filename: bck_filename",
            "gti_filename: gti_filename",
            "axis: [ { table: tableName, column:CONFIG.TIME_COLUMN },"
            " { table: tableName, column:columnName } ]",
            "mandatoryFilters: mandatoryFilters",
        ),
    },
    "getRMSPlot": {
        "plot_constructor": "new RmsPlot(",
        "service_tokens": (
            "this.service.request_rms_spectrum",
            "this.service.request_rms_vs_countrate",
        ),
        "payload_tokens": (
            "selectorKey: \"SRC\"",
            "filename: filename",
            "bck_filename: bck_filename",
            "gti_filename: gti_filename",
            "axis: [ { table: tableName, column:CONFIG.TIME_COLUMN },"
            " { table: tableName, column:columnName } ]",
            "mandatoryFilters: mandatoryFilters",
            "x_axis_type: x_axis_type",
        ),
    },
}

EXPECTED_RMF_WORKFLOW_PLOT_REGISTRATIONS = (
    ("covarianceSpectrumPlot", "covariance"),
    ("rmsEnergyPlot", "rmsEnergy"),
    ("rmsCountRatePlot", "rmsCountRate"),
    ("phaseLagPlot", "phaseLag"),
)

EXPECTED_RMF_WORKFLOW_ORCHESTRATION_TOKENS = (
    "new CovariancePlot(",
    "selectorKey: \"SRC\"",
    "filename: projectConfig.filename",
    "bck_filename: projectConfig.bckFilename",
    "gti_filename: projectConfig.gtiFilename",
    "this.service.request_covariance_spectrum",
    "this.getRMSPlot ( projectConfig, projectConfig.filename, projectConfig.bckFilename,"
    " projectConfig.gtiFilename, \"EVENTS\", \"PHA\", \"fullWidth\","
    " \"RMS vs Energy\", null, \"energy\")",
    "this.getRMSPlot ( projectConfig, projectConfig.filename, projectConfig.bckFilename,"
    " projectConfig.gtiFilename, \"EVENTS\", \"PHA\", \"fullWidth\","
    " \"RMS vs Count Rate\", null, \"countrate\")",
    "this.getPhaseLagPlot ( projectConfig, projectConfig.filename, projectConfig.bckFilename,"
    " projectConfig.gtiFilename, \"EVENTS\", \"PHA\", \"fullWidth\", \"Phase lag vs Energy\")",
    "this.waitingPlotType = null;",
)

EXPECTED_FIT_PAYLOAD_METHOD_CONTRACTS = {
    "onFitClicked": (
        "var paramsData = $.extend(true, {}, currentObj.plot.plotConfig);",
        "paramsData.models = currentObj.modelSelector.getModels(false);",
        "currentObj.modelSelector.clearAllEstimationsAndErrors();",
        "currentObj.fitCallFn(paramsData, function( jsdata )",
    ),
    "applyBootstrap": (
        "var paramsData = $.extend(true, {}, currentObj.plot.plotConfig);",
        "paramsData.models = currentObj.modelSelector.getModels(false);",
        "paramsData.n_iter = 250;",
        "paramsData.mean = 0;",
        "paramsData.red_noise = 1;",
        "paramsData.seed = -1;",
        "var bootstrapMaxIterations = 100000;",
        "currentObj.service.request_bootstrap_results( paramsData, function( jsdata )",
    ),
    "launchBayesianParEst": (
        "var paramsData = $.extend(true, {}, currentObj.plot.plotConfig);",
        "paramsData.models = currentObj.modelSelector.getModels(false);",
        "paramsData.priors = currentObj.getPriors();",
        "paramsData.sampling_params = currentObj.sampleParams;",
        "currentObj.modelSelector.clearAllEstimationsAndErrors();",
        "currentObj.fitCallFn(paramsData, function( jsdata )",
    ),
}

EXPECTED_FIT_RESPONSE_ROUTING_CONTRACTS = {
    "onFitClicked": (
        "var data = JSON.parse(jsdata);",
        "currentObj.modelSelector.setEstimation(data[0].values, true);",
        "data[1].values.count = currentObj.plot.data[0].values.length;",
        "currentObj.addInfoPanel(data[1].values, null);",
    ),
    "applyBootstrap": (
        "var data = JSON.parse(jsdata);",
        "currentObj.modelSelector.setEstimation(data[0].values, false);",
        "currentObj.plot.setErrorData(data[1].values, data[2].values);",
    ),
    "launchBayesianParEst": (
        "var data = JSON.parse(jsdata);",
        "currentObj.modelSelector.setEstimation(data[0].values, true);",
        "data[1].values.count = currentObj.plot.data[0].values.length;",
        "currentObj.addInfoPanel(data[1].values, (data.length > 2) ? data[2].values : null);",
        "currentObj.toolPanel.showPanel(\"loadPanel\");",
    ),
}

EXPECTED_FIT_PLOT_FACTORY_TOKENS = (
    "this.fitCallFn = this.service.request_fit_powerspectrum_result;",
    "var dataCallFn = this.service.request_power_density_spectrum;",
    "if (!isNull(plotConfig.ls_norm))",
    "this.fitCallFn = this.service.request_fit_lomb_scargle_result;",
    "dataCallFn = this.service.request_lomb_scargle_results;",
    "new FitPlot(",
    "$.extend(true, {}, plotConfig)",
    "dataCallFn",
    "this.service.request_plot_data_from_models",
    "this.addPlot(this.plot, !isNull(plotConfig.autoRefresh) ? plotConfig.autoRefresh : true);",
)

EXPECTED_FIT_INFO_PANEL_SAMPLE_TOKENS = (
    "this.infoPanel = new InfoPanel(\"infoPanel\", \"Fitting statistics\", statsData, sampleData, null);",
    "if (!isNull(this.headerComments) && !isNull(this.headerComments.acceptance))",
    "this.$html.addClass(\"fullScreen\");",
    "for (var i=0; i<this.headerComments.mean.length; i++){",
    "var splitStr = currentObj.paramNames[i].split(\"-\");",
    "this.headerComments.ci[0][i].toFixed(5)",
    "this.headerComments.img",
)

EXPECTED_PH_PLOT_FACTORY_TOKENS = (
    "new FreqRangePlot(",
    "this.service.request_power_density_spectrum",
    "this.addPlot(this.freqRangePlot, false);",
    "new PulseSearchPlot(",
    "this.service.request_pulse_search",
    "this.psPlot.hide();",
    "this.addPlot(this.psPlot, false);",
    "new ProfilePlot(",
    "this.prPlot.hide();",
    "this.addPlot(this.prPlot, false);",
    "new PhPlot(",
    "this.phPlot.hide();",
    "this.addPlot(this.phPlot, false);",
    "this.freqRangePlot.onDatasetValuesChanged(this.outputPanel.getFilters());",
)

EXPECTED_PULSE_SEARCH_PAYLOAD_TOKENS = (
    "currentObj.psPlot.plotConfig.freq_range ="
    " [currentObj.freqRangeSelector.fromValue, currentObj.freqRangeSelector.toValue];",
    "currentObj.psPlot.plotConfig.oversampling = getInputIntValueCropped("
    "currentObj.toolPanel.$html.find(\".inputOS\"), currentObj.psPlot.ps_opts.oversampling.default,"
    " currentObj.psPlot.ps_opts.oversampling.min, currentObj.psPlot.ps_opts.oversampling.max);",
    "currentObj.psPlot.plotConfig.nharm = getInputIntValueCropped("
    "currentObj.toolPanel.$html.find(\".inputNH\"), currentObj.psPlot.ps_opts.nharm.default,"
    " currentObj.psPlot.ps_opts.nharm.min, currentObj.psPlot.ps_opts.nharm.max);",
    "currentObj.psPlot.plotConfig.nbin = getInputIntValueCropped("
    "currentObj.toolPanel.$html.find(\".inputNB\"), currentObj.psPlot.ps_opts.nbin.default,"
    " currentObj.psPlot.ps_opts.nbin.min, currentObj.psPlot.ps_opts.nbin.max);",
    "currentObj.psPlot.plotConfig.segment_size = getInputFloatValueCropped("
    "currentObj.toolPanel.$html.find(\".inputLS\"), currentObj.psPlot.ps_opts.segment_size.default,"
    " currentObj.psPlot.ps_opts.segment_size.min, currentObj.psPlot.ps_opts.segment_size.max);",
    "currentObj.psPlot.show();",
)

EXPECTED_PULSE_SEARCH_CONTROL_BOUNDS = {
    "oversampling": {"default": 15, "min": 1, "max": 100},
    "nharm": {"default": 1, "min": 1, "max": 100},
    "nbin": {"default": 128, "min": 1, "max": 2048},
    "segment_size": {"default": 5000, "min": 1, "max": 100000},
}

EXPECTED_LOMB_SCARGLE_CONTROL_BOUNDS = {
    "samples_per_peak": {"default": 5, "min": 1, "max": 100},
    "nyquist_factor": {"default": 1, "min": 1, "max": 100},
}

EXPECTED_PHASEOGRAM_CONTROL_BOUNDS = {
    "nph": {"default": 64, "min": 1, "max": 256},
    "nt": {"default": 128, "min": 1, "max": 512},
}

EXPECTED_PHASEOGRAM_REQUEST_TOKENS = (
    "currentObj.currentRequest.abort();",
    "currentObj.outputPanel.setPlotsReadyState(false);",
    "currentObj.currentRequest = currentObj.service.request_phaseogram("
    "currentObj.phPlot.plotConfig, function( jsdata )",
)

EXPECTED_PHASEOGRAM_CONTROL_PAYLOAD_METHODS = {
    "onFreqSelectorValuesChanged": (
        "currentObj.phPlot.plotConfig.f = currentObj.freqSelector.value;",
        "currentObj.getPhaseogramFromServer();",
    ),
    "onPHTexboxesChanged": (
        "currentObj.phPlot.plotConfig.nph = getInputIntValueCropped(",
        "currentObj.phPlot.plotConfig.nt = getInputIntValueCropped(",
        "currentObj.getPhaseogramFromServer();",
    ),
    "onDfSelectorValuesChanged": (
        "currentObj.phPlot.plotConfig.tmp_df = currentObj.dfSelector.value *"
        " Math.pow(10, currentObj.dfdot_order_of_mag);",
    ),
    "onFdotSelectorValuesChanged": (
        "currentObj.phPlot.plotConfig.tmp_fdot = currentObj.fdotSelector.value *"
        " Math.pow(10, currentObj.df_order_of_mag);",
    ),
    "onFddotSelectorValuesChanged": (
        "currentObj.phPlot.plotConfig.tmp_fddot = currentObj.fddotSelector.value *"
        " Math.pow(10, currentObj.dfdot_order_of_mag);",
    ),
}

EXPECTED_PHASEOGRAM_CANDIDATE_FLOW_TOKENS = (
    "if (!isNull(currentObj.psPlot.candidateFreqs) && currentObj.psPlot.candidateFreqs.length > 0)",
    "currentObj.candFreqChooser.html(\"\");",
    "var candFreq = currentObj.psPlot.candidateFreqs[i];",
    "currentObj.candFreqChooser.append(option);",
    "currentObj.candFreqChooser.selectmenu({",
    "currentObj.onCandFreqChooserChanged();",
    "var freqRange = currentObj.psPlot.plotConfig.freq_range;",
    "currentObj.freqSelector.setMinMaxValues(freqRange[0],",
    "setSectionState (currentObj.pulseSearchSection, false);",
    "setVisibility(currentObj.toolPanel.$html.find(\".phaseogram\"), true);",
    "currentObj.prPlot.show();",
    "currentObj.phPlot.show();",
    "currentObj.prPlot.hide();",
    "currentObj.phPlot.hide();",
    "setVisibility(currentObj.toolPanel.$html.find(\".phaseogram\"), false);",
)

EXPECTED_PHASEOGRAM_CANDIDATE_SELECTION_TOKENS = (
    "var candFreqIdx = parseInt(currentObj.candFreqChooser.val());",
    "var candFreq = currentObj.psPlot.candidateFreqs[candFreqIdx];",
    "currentObj.candidateFrequency = candFreq.freq;",
    "currentObj.freqSelector.setValues(currentObj.candidateFrequency);",
    "currentObj.onFreqSelectorValuesChanged();",
)

EXPECTED_PHASEOGRAM_RESPONSE_ROUTING_TOKENS = (
    "currentObj.phPlot.setData([ data[0], data[1], data[2] ]);",
    "currentObj.prPlot.setData([ data[3], data[4], data[5] ]);",
    "currentObj.outputPanel.setPlotsReadyState(true);",
)

EXPECTED_AGN_PLOT_FACTORY_TOKENS = (
    "this.agnPlot = new AgnPlot(",
    "$.extend(true, {}, plotConfig)",
    "this.getAGNDataFromServer",
    "this.addPlot(this.agnPlot, false);",
    "this.exVarConfPlot = new ConfidencePlot(",
    "this.addPlot(this.exVarConfPlot, false);",
    "this.fvarConfPlot = new ConfidencePlot(",
    "this.addPlot(this.fvarConfPlot, false);",
    "this.absRMSPlot = new Plot(",
    "this.addPlot(this.absRMSPlot, false);",
    "this.fracRMSPlot = new Plot(",
    "this.addPlot(this.fracRMSPlot, false);",
    "this.onVarianceValuesChanged();",
)

EXPECTED_AGN_DATA_REQUEST_TOKENS = (
    "currentObj.currentRequest.abort();",
    "currentObj.outputPanel.setPlotsReadyState(false);",
    "currentObj.currentRequest = currentObj.service.request_lightcurve(paramsData, function( jsdata )",
    "currentObj.agnPlot.setData(data);",
    "currentObj.exVarConfPlot.setData([ data[7],",
    "currentObj.fvarConfPlot.setData([ data[7],",
    "currentObj.absRMSPlot.setData([ { values: data[9].values, error_values: data[10].values },",
    "currentObj.fracRMSPlot.setData([ { values: data[9].values, error_values: data[10].values },",
)

EXPECTED_AGN_VARIANCE_PAYLOAD_TOKENS = (
    "currentObj.agnPlot.plotConfig.variance_opts.min_counts = getInputIntValueCropped("
    "currentObj.toolPanel.$html.find(\".inputMinPhotons\"),"
    " currentObj.agnPlot.plotConfig.variance_opts.min_counts,"
    " currentObj.variance_opts.min_counts.min, currentObj.variance_opts.min_counts.max);",
    "currentObj.agnPlot.plotConfig.variance_opts.min_bins = getInputIntValueCropped("
    "currentObj.toolPanel.$html.find(\".inputMinBins\"),"
    " currentObj.agnPlot.plotConfig.variance_opts.min_bins,"
    " currentObj.variance_opts.min_bins.min, currentObj.variance_opts.min_bins.max);",
    "currentObj.agnPlot.plotConfig.variance_opts.mean_count = getInputIntValueCropped("
    "currentObj.toolPanel.$html.find(\".inputMeanCount\"),"
    " currentObj.agnPlot.plotConfig.variance_opts.mean_count,"
    " currentObj.variance_opts.mean_count.min, currentObj.variance_opts.mean_count.max);",
    "currentObj.agnPlot.onDatasetValuesChanged(currentObj.outputPanel.getFilters());",
)

EXPECTED_AGN_VARIANCE_SELECTOR_TOKENS = (
    "'<div class=\"variance\">'",
    "'Long-Term variability parameters:'",
    "class=\"inputMinPhotons\"",
    "' + this.variance_opts.min_counts.default + '",
    "' + this.variance_opts.min_counts.min + '-' + this.variance_opts.min_counts.max + '",
    "class=\"inputMinBins\"",
    "' + this.variance_opts.min_bins.default + '",
    "' + this.variance_opts.min_bins.min + '-' + this.variance_opts.min_bins.max + '",
    "class=\"inputMeanCount\"",
    "' + this.variance_opts.mean_count.default + '",
    "' + this.variance_opts.mean_count.min + '-' + this.variance_opts.mean_count.max + '",
    "$variance.find(\"input\").on('change', this.onVarianceValuesChanged);",
)

EXPECTED_AGN_VARIANCE_RESTORE_TOKENS = (
    "var val = Math.floor(Math.sqrt((projectConfig.totalDuration / projectConfig.binSize) / 10));",
    "this.toolPanel.$html.find(\".inputMinPhotons\").val(val);",
    "this.toolPanel.$html.find(\".inputMinBins\").val(val);",
    "this.toolPanel.$html.find(\".inputMeanCount\").val(val);",
    "this.updateDefaultsFromProjectConfig(this.projectConfig);",
    "this.projectConfig.updateFromProjectConfigs([projectConfig]);",
)

EXPECTED_BULK_UPLOAD_FLOW_TOKENS = (
    "var lines = contents.split(\"\\n\");",
    "!path.startsWith(\"#\")",
    "tabPanel.service.request_intermediate_files(filesToRead, function(res)",
    "var intermediateFiles = JSON.parse(res);",
    "tabPanel.projectConfig.setFiles(\"BULK\", intermediateFiles, file.name);",
    "showBulkAnalisysStep2Dialog(tabPanel);",
    "showError(\"Can't create any intermediate file\");",
)

EXPECTED_BULK_REQUEST_PAYLOAD_TOKENS = (
    "var visiblePlots = tabPanel.outputPanel.plots.filter(function(plot) { return plot.isVisible && !plot.isBulkPlot(); });",
    "var plotId = $( this ).attr(\"plotId\");",
    "var plot = tabPanel.outputPanel.getPlotById(plotId);",
    "plotConfigs.push(plot.getConfig());",
    "var bulkAnalisysData = { filenames: tabPanel.projectConfig.bulkFilenames,",
    "plotConfigs: plotConfigs,",
    "outdir: outdir",
    "tabPanel.service.request_bulk_analisys(bulkAnalisysData, function(res)",
)

EXPECTED_BULK_RESULT_RENDERING_TOKENS = (
    "result = JSON.parse(res);",
    "tabPanel.outputPanel.removePlotsById(tabPanel.projectConfig.getPlotsIdsByKey(\"BULK\"));",
    "tabPanel.projectConfig.cleanPlotsIdsKey(\"BULK\");",
    "tabPanel.toolPanel.clearBulkAnalisysPlotResults();",
    "for (i in result.plot_configs)",
    "var plotConfigResults = result.plot_configs[i];",
    "var dirpath = outdir + \"/\" + plotConfigResults.plotId;",
    "var plotConfigsFlt = plotConfigs.filter(function(plotConfigs) { return plotConfigs.id == plotConfigResults.plotId; });",
    "tabPanel.toolPanel.addBulkAnalisysPlotResults(plotConfigResults.plotId,",
    "for (i in plotConfigResults.filenames)",
    "filename: dirpath + \"/\" + filename,",
    "bulkPlot: true",
    "new LcPlot(",
    "tabPanel.outputPanel.service.request_lightcurve",
    "tabPanel.outputPanel.appendPlot(lcPlot, false);",
    "tabPanel.projectConfig.addPlotId(lcPlot.id, \"BULK\");",
    "lcPlot.hide();",
)

EXPECTED_FILE_SELECTOR_UPLOAD_TOKENS = (
    "var formData = new FormData(currentObj.$html.find('form')[0]);",
    "currentObj.uploadFn(function (response) {",
    "var jsonRes = JSON.parse(response);",
    "currentObj.onUploadSuccess(jsonRes);",
    "currentObj.onFileChangedFn(jsonRes, currentObj.selectorKey);",
    "currentObj.onUploadProgress,",
    "currentObj.onUploadError,",
    "formData);",
    "return file.path;",
    "currentObj.onFileChangedFn(filenames, currentObj.selectorKey);",
    "var reader = new FileReader();",
    "var lines = contents.split(\"\\n\");",
    "!path.startsWith(\"#\")",
    "currentObj.onFileChangedFn(filesToRead, currentObj.selectorKey);",
)

EXPECTED_TOOL_PANEL_FILE_SELECTOR_TOKENS = (
    "this.srcFileSelector = new fileSelector(\"theSrcFileSelector_\" + this.id,"
    " \"Load File:\", \"SRC\", service.upload_form_data, this.onDatasetChangedFn);",
    "this.bckFileSelector = new fileSelector(\"theBckFileSelector_\" + this.id,"
    " \"Background Event File:\", \"BCK\", service.upload_form_data, this.onDatasetChangedFn);",
    "this.gtiFileSelector = new fileSelector(\"theGtiFileSelector_\" + this.id,"
    " \"GTI File:\", \"GTI\", service.upload_form_data, this.onDatasetChangedFn);",
    "this.rmfFileSelector = new fileSelector(\"theRmfFileSelector_\" + this.id,"
    " \"RMF File:\", \"RMF\", service.upload_form_data, this.onDatasetChangedFn);",
    "this.lcAFileSelector = new fileSelector(\"lcAFileSelector_\" + this.id,"
    " \"Light curve in energy range A:\", \"LCA\", service.upload_form_data,"
    " this.onLcDatasetChangedFn);",
    "this.lcBFileSelector = new fileSelector(\"lcBFileSelector_\" + this.id,"
    " \"Light curve in energy range B:\", \"LCB\", service.upload_form_data,"
    " this.onLcDatasetChangedFn);",
    "this.lcCFileSelector = new fileSelector(\"lcCFileSelector_\" + this.id,"
    " \"Light curve in energy range C:\", \"LCC\", service.upload_form_data,"
    " this.onLcDatasetChangedFn);",
    "this.lcDFileSelector = new fileSelector(\"lcDFileSelector_\" + this.id,"
    " \"Light curve in energy range D:\", \"LCD\", service.upload_form_data,"
    " this.onLcDatasetChangedFn);",
    "this.lcBckFileSelector = new fileSelector(\"lcBckFileSelector_\" + this.id,"
    " \"Total background light curve:\", \"BCK\", service.upload_form_data,"
    " this.onDatasetChangedFn);",
    "this.lcABckFileSelector = new fileSelector(\"lcABckFileSelector_\" + this.id,"
    " \"Background LC energy range A:\", \"LCA_BCK\", service.upload_form_data,"
    " this.onLcDatasetChangedFn);",
    "this.lcBBckFileSelector = new fileSelector(\"lcBBckFileSelector_\" + this.id,"
    " \"Background LC energy range B:\", \"LCB_BCK\", service.upload_form_data,"
    " this.onLcDatasetChangedFn);",
    "this.lcCBckFileSelector = new fileSelector(\"lcCBckFileSelector_\" + this.id,"
    " \"Background LC energy range C:\", \"LCC_BCK\", service.upload_form_data,"
    " this.onLcDatasetChangedFn);",
    "this.lcDBckFileSelector = new fileSelector(\"lcDBckFileSelector_\" + this.id,"
    " \"Background LC energy range D:\", \"LCD_BCK\", service.upload_form_data,"
    " this.onLcDatasetChangedFn);",
)

EXPECTED_WF_DATASET_CHANGE_TOKENS = (
    "currentObj.projectConfig.setFiles(selectorKey, [], filenames[0]);",
    "currentObj.service.get_dataset_schema(currentObj.projectConfig.filename,"
    " currentObj.onSrcSchemaChanged, currentObj.onSchemaError,"
    " !isNull(callback) ? { callback: callback } : null );",
    "currentObj.service.get_dataset_schema(currentObj.projectConfig.bckFilename,"
    " currentObj.onBckSchemaChanged, currentObj.onSchemaError,"
    " !isNull(callback) ? { callback: callback } : null );",
    "currentObj.service.get_dataset_schema(currentObj.projectConfig.gtiFilename,"
    " currentObj.onGtiSchemaChanged, currentObj.onSchemaError,"
    " !isNull(callback) ? { callback: callback } : null );",
    "currentObj.service.apply_rmf_file_to_dataset(currentObj.projectConfig.filename,"
    " currentObj.projectConfig.rmfFilename, currentObj.projectConfig.getChannelColumn(),"
    " function (res) { currentObj.onRmfApplied(res, callback); } );",
    "params = { filename: currentObj.projectConfig.filename,"
    " filenames: currentObj.projectConfig.filenames, currentFile: 1,"
    " onSchemaChanged:currentObj.onSrcSchemaChanged };",
    "currentObj.onSchemaChangedMultipleFiles(null, params);",
)

EXPECTED_WF_LC_DATASET_CHANGE_TOKENS = (
    "currentObj.service.get_dataset_header(filenames[0], function( jsonHeader )",
    "currentObj.onLcHeaderReceived(selectorKey, filenames[0], header);",
    "currentObj.outputPanel.addLightcurveAndPdsPlots(selectorKey,"
    " currentObj.projectConfig.getFile(selectorKey),"
    " currentObj.projectConfig.getFile(selectorKey + \"_BCK\"),"
    " \"\", \"RATE\", \"RATE\", currentObj.projectConfig, \"\", true);",
    "currentObj.outputPanel.tryAddDividedLightCurve(\"LCB\", \"LCA\", \"B/A\", currentObj.projectConfig);",
    "currentObj.outputPanel.tryAddDividedLightCurve(\"LCD\", \"LCC\", \"D/C\", currentObj.projectConfig);",
)

EXPECTED_WF_MULTIFILE_AND_RMF_TOKENS = (
    "currentObj.service.append_file_to_dataset(params.filename, nextfile,"
    " currentObj.onSchemaChangedMultipleFiles, currentObj.onSchemaError, params);",
    "params.currentFile++;",
    "currentObj.service.get_dataset_schema(params.filename, params.onSchemaChanged,"
    " currentObj.onSchemaError, params);",
    "currentObj.projectConfig.setRmfData(result);",
    "currentObj.service.get_dataset_schema(currentObj.projectConfig.filename,"
    " function( jsonSchema, params )",
    "currentObj.projectConfig.updateFile(\"RMF\");",
    "currentObj.projectConfig.updateSchema(schema);",
    "currentObj.toolPanel.onRmfDatasetUploaded(currentObj.projectConfig.schema);",
    "currentObj.removeRMFPlots();",
    "currentObj.outputPanel.addRmfPlots(currentObj.projectConfig);",
    "currentObj.setRMFButtonsVisibility(false);",
    "currentObj.addInfoPanel(currentObj.projectConfig.getFile(\"RMF\"));",
)

EXPECTED_RENDERER_NODE_API_USAGES = []


def get_service_source():
    with open(SERVICE_JS) as service_file:
        return service_file.read()


def get_plot_source():
    with open(PLOT_JS) as plot_file:
        return plot_file.read()


def get_pg_plot_source():
    with open(PG_PLOT_JS) as pg_plot_file:
        return pg_plot_file.read()


def get_freq_range_plot_source():
    with open(FREQ_RANGE_PLOT_JS) as freq_range_plot_file:
        return freq_range_plot_file.read()


def get_wf_output_panel_source():
    with open(WF_OUTPUT_PANEL_JS) as wf_output_panel_file:
        return wf_output_panel_file.read()


def get_fit_tab_panel_source():
    with open(FIT_TAB_PANEL_JS) as fit_tab_panel_file:
        return fit_tab_panel_file.read()


def get_ph_tab_panel_source():
    with open(PH_TAB_PANEL_JS) as ph_tab_panel_file:
        return ph_tab_panel_file.read()


def get_ph_plot_source():
    with open(PH_PLOT_JS) as ph_plot_file:
        return ph_plot_file.read()


def get_pulse_search_plot_source():
    with open(PULSE_SEARCH_PLOT_JS) as pulse_search_plot_file:
        return pulse_search_plot_file.read()


def get_agn_tab_panel_source():
    with open(AGN_TAB_PANEL_JS) as agn_tab_panel_file:
        return agn_tab_panel_file.read()


def get_bulk_analisys_source():
    with open(BULK_ANALISYS_JS) as bulk_analisys_file:
        return bulk_analisys_file.read()


def get_wf_tab_panel_source():
    with open(WF_TAB_PANEL_JS) as wf_tab_panel_file:
        return wf_tab_panel_file.read()


def get_tool_panel_source():
    with open(TOOL_PANEL_JS) as tool_panel_file:
        return tool_panel_file.read()


def get_file_selector_source():
    with open(FILE_SELECTOR_JS) as file_selector_file:
        return file_selector_file.read()


def get_plot_method_body(method):
    plot_source = get_plot_source()
    method_pattern = (
        r'this\.%s\s*=\s*function[\s\S]*?'
        r'(?=\n\s*this\.[A-Za-z0-9_]+\s*=\s*function)'
    ) % re.escape(method)
    match = re.search(method_pattern, plot_source)

    assert match, "Plot method not found: %s" % method
    return match.group(0)


def get_wf_output_panel_method_body(method):
    wf_output_panel_source = get_wf_output_panel_source()
    method_pattern = (
        r'this\.%s\s*=\s*function[\s\S]*?'
        r'(?=\n\s*this\.[A-Za-z0-9_]+\s*=\s*function|\n\s*log \("Workflow Output panel ready!!"\);)'
    ) % re.escape(method)
    match = re.search(method_pattern, wf_output_panel_source)

    assert match, "WfOutputPanel method not found: %s" % method
    return match.group(0)


def get_fit_tab_panel_method_body(method):
    fit_tab_panel_source = get_fit_tab_panel_source()
    method_pattern = (
        r'this\.%s\s*=\s*function[\s\S]*?'
        r'(?=\n\s*this\.[A-Za-z0-9_]+\s*=\s*function|\n\s*log \("Fit Tab Panel ready!!"\);)'
    ) % re.escape(method)
    match = re.search(method_pattern, fit_tab_panel_source)

    assert match, "FitTabPanel method not found: %s" % method
    return match.group(0)


def get_ph_tab_panel_method_body(method):
    ph_tab_panel_source = get_ph_tab_panel_source()
    method_pattern = (
        r'this\.%s\s*=\s*function[\s\S]*?'
        r'(?=\n\s*this\.[A-Za-z0-9_]+\s*=\s*function|\n\s*log \("PH Tab Panel ready!!"\);)'
    ) % re.escape(method)
    match = re.search(method_pattern, ph_tab_panel_source)

    assert match, "PHTabPanel method not found: %s" % method
    return match.group(0)


def get_agn_tab_panel_method_body(method):
    agn_tab_panel_source = get_agn_tab_panel_source()
    method_pattern = (
        r'this\.%s\s*=\s*function[\s\S]*?'
        r'(?=\n\s*this\.[A-Za-z0-9_]+\s*=\s*function|\n\s*log\("AGNTabPanel ready! id: ")'
    ) % re.escape(method)
    match = re.search(method_pattern, agn_tab_panel_source)

    assert match, "AGNTabPanel method not found: %s" % method
    return match.group(0)


def get_wf_tab_panel_method_body(method):
    wf_tab_panel_source = get_wf_tab_panel_source()
    method_pattern = (
        r'this\.%s\s*=\s*function[\s\S]*?'
        r'(?=\n\s*this\.[A-Za-z0-9_]+\s*=\s*function|\n\s*log\("Workflow Tab Panel ready!!"\);)'
    ) % re.escape(method)
    match = re.search(method_pattern, wf_tab_panel_source)

    assert match, "WfTabPanel method not found: %s" % method
    return match.group(0)


def compact_js(source):
    return re.sub(r"\s+", "", source)


def assert_js_contains(source, token):
    assert compact_js(token) in compact_js(source)


def extract_pulse_search_control_bounds(source):
    bounds = {}
    pattern = (
        r'this\.ps_opts\.([A-Za-z0-9_]+)\s*=\s*\{\s*'
        r'default\s*:\s*([0-9.]+)\s*,\s*'
        r'min\s*:\s*([0-9.]+)\s*,\s*'
        r'max\s*:\s*([0-9.]+)\s*\}'
    )

    for name, default, min_value, max_value in re.findall(pattern, source):
        bounds[name] = {
            "default": int(default),
            "min": int(min_value),
            "max": int(max_value),
        }

    return bounds


def get_frontend_service_endpoints():
    frontend_endpoints = set()
    service_source = get_service_source()

    frontend_endpoints.update(re.findall(r'make_ajax_call\("([^"]+)"', service_source))
    frontend_endpoints.update(re.findall(r'make_service_json_request\([^,]+,\s*"([^"]+)"', service_source))
    frontend_endpoints.update(re.findall(r'make_service_get_call\([^,]+,\s*"([^"]+)"', service_source))
    frontend_endpoints.update(re.findall(r'make_service_form_upload\([^,]+,\s*"([^"]+)"', service_source))
    frontend_endpoints.update(re.findall(r'make_service_event_source_subscription\([^,]+,\s*"([^"]+)"', service_source))
    frontend_endpoints.update(re.findall(
        r'build_service_url\(\s*thisService\.base_url\s*,\s*"([^"]+)"',
        service_source))
    return frontend_endpoints


def get_frontend_service_methods():
    service_source = get_service_source()
    return re.findall(r'this\.([A-Za-z0-9_]+)\s*=\s*function', service_source)


def get_service_method_body(service_source, method):
    method_pattern = (
        r'this\.%s\s*=\s*function[\s\S]*?'
        r'(?=\n\s*this\.[A-Za-z0-9_]+\s*=\s*function|\n\s*log\("Service ready!"\);)'
    ) % re.escape(method)
    match = re.search(method_pattern, service_source)

    assert match, "Service method not found: %s" % method
    return match.group(0)


def iter_first_party_frontend_sources(include_service=True):
    roots = [
        os.path.join(RESOURCES_ROOT, "templates"),
        os.path.join(RESOURCES_ROOT, "static/scripts"),
    ]

    for root in roots:
        for directory, dirnames, filenames in os.walk(root):
            dirnames.sort()
            if os.path.relpath(directory, RESOURCES_ROOT).startswith("static/scripts/external"):
                continue
            for filename in sorted(filenames):
                if not filename.endswith((".html", ".js")):
                    continue
                path = os.path.join(directory, filename)
                relpath = os.path.relpath(path, RESOURCES_ROOT)
                if not include_service and relpath == "static/scripts/service.js":
                    continue
                with open(path) as source_file:
                    yield relpath, source_file.read()


def get_raw_server_transport_usages_outside_service():
    usages = []
    raw_transport_pattern = re.compile(
        r"\$\.(?:ajax|get)\s*\(|new\s+EventSource\s*\(|make_ajax_call\s*\("
    )

    for relpath, source in iter_first_party_frontend_sources(include_service=False):
        for line_number, line in enumerate(source.splitlines(), start=1):
            if raw_transport_pattern.search(line):
                usages.append((relpath, line_number, line.strip()))
    return usages


def get_frontend_service_method_usages():
    usages = []
    service_method_pattern = re.compile(
        r"(?:\btheService|\bservice|[A-Za-z_$][\w$]*(?:\.[A-Za-z_$][\w$]*)*\.service)"
        r"\.([A-Za-z_$][\w$]*)"
    )

    for relpath, source in iter_first_party_frontend_sources(include_service=False):
        if not relpath.endswith(".js"):
            continue
        for line_number, line in enumerate(source.splitlines(), start=1):
            for match in service_method_pattern.finditer(line):
                usages.append((relpath, line_number, match.group(1), line.strip()))
    return usages


def get_renderer_node_api_usages():
    usages = []
    for relpath, source in iter_first_party_frontend_sources():
        for line in source.splitlines():
            line = line.strip()
            if re.search(r"require\(['\"]electron['\"]\)|\bipcRenderer\b|\belectron\.", line):
                usages.append((relpath, line))
    return usages


def get_renderer_electron_event_names():
    event_names = set()
    event_patterns = (
        r"sendEventToElectron\(\s*['\"]([^'\"]+)['\"]\s*\)",
        r"window\.daveElectron\.send\(\s*['\"]([^'\"]+)['\"]\s*\)",
    )

    for _, source in iter_first_party_frontend_sources():
        for pattern in event_patterns:
            event_names.update(re.findall(pattern, source))
    return event_names


def get_preload_allowed_ipc_event_names():
    with open(ELECTRON_PRELOAD_BRIDGE_JS) as preload_bridge_file:
        source = preload_bridge_file.read()

    match = re.search(r"ALLOWED_IPC_EVENTS\s*=\s*\[([\s\S]*?)\];", source)
    assert match
    return set(re.findall(r"['\"]([^'\"]+)['\"]", match.group(1)))


def get_main_renderer_function_names():
    with open(ELECTRON_MAIN_JS) as main_file:
        source = main_file.read()

    return set(re.findall(r"executeRendererFunction\(\s*['\"]([^'\"]+)['\"]", source))


def get_allowed_renderer_function_names():
    with open(ELECTRON_SERVER_RUNTIME_JS) as server_runtime_file:
        source = server_runtime_file.read()

    match = re.search(r"ALLOWED_RENDERER_FUNCTIONS\s*=\s*\[([\s\S]*?)\];", source)
    assert match
    return set(re.findall(r"['\"]([^'\"]+)['\"]", match.group(1)))


def get_flask_routes():
    app = create_app(testing=True)
    return {rule.rule.lstrip("/") for rule in app.url_map.iter_rules()}


def get_flask_route_methods():
    app = create_app(testing=True)
    return {
        rule.rule.lstrip("/"): rule.methods - {"HEAD", "OPTIONS"}
        for rule in app.url_map.iter_rules()
    }


def expected_http_method_for_service_transport(transport):
    assert transport in SUPPORTED_FRONTEND_SERVICE_TRANSPORTS
    if transport in {"ajax-form", "ajax-json"}:
        return "POST"
    if transport in {"jquery-get", "sse"}:
        return "GET"
    if transport == "internal-json-helper":
        return None
    raise AssertionError("Unsupported service transport: %s" % transport)


def assert_service_method_transport(service_source, method, endpoint, transport):
    method_prefix = r'this\.%s\s*=\s*function' % re.escape(method)

    if transport == "internal-json-helper":
        assert re.search(method_prefix, service_source)
    elif transport == "ajax-json":
        pattern = (
            method_prefix
            + r'[\s\S]*?(?:make_ajax_call\("%s"|make_service_json_request\(\s*thisService\s*,\s*"%s")'
            % (re.escape(endpoint), re.escape(endpoint))
        )
        assert re.search(pattern, service_source)
    elif transport == "jquery-get":
        pattern = (
            method_prefix
            + r'[\s\S]*?make_service_get_call\(\s*thisService\.base_url\s*,\s*"%s"'
            % re.escape(endpoint)
        )
        assert re.search(pattern, service_source)
    elif transport == "ajax-form":
        pattern = (
            method_prefix
            + r'[\s\S]*?make_service_form_upload\(\s*thisService\.base_url\s*,\s*"%s"'
            % re.escape(endpoint)
        )
        assert re.search(pattern, service_source)
    elif transport == "sse":
        pattern = (
            method_prefix
            + r'[\s\S]*?make_service_event_source_subscription\(\s*thisService\.base_url\s*,\s*"%s"'
            % re.escape(endpoint)
        )
        assert re.search(pattern, service_source)
    else:
        raise AssertionError("Unsupported service transport: %s" % transport)


def assert_object_fields_are_forwarded(method_body, fields):
    for field in fields:
        assert re.search(r'\b%s\s*:\s*%s\b' % (re.escape(field), re.escape(field)), method_body)


def assert_exact_object_fields_are_forwarded(method_body, fields):
    forwarded_pairs = re.findall(r'\b([A-Za-z_]\w*)\s*:\s*([A-Za-z_]\w*)\b', method_body)
    expected_pairs = [(field, field) for field in fields]

    assert Counter(forwarded_pairs) == Counter(expected_pairs)


def assert_service_method_request_payload(service_source, method, endpoint, payload_contract):
    method_body = get_service_method_body(service_source, method)
    payload_kind = payload_contract["kind"]

    if payload_kind == "form-data-argument":
        argument = payload_contract["argument"]
        assert re.search(r'make_service_form_upload\([\s\S]*\b%s\s*\)' % re.escape(argument), method_body)
        assert re.search(r'\bdata\s*:\s*%s\b' % re.escape(argument), service_source)
        assert re.search(r'\bcontentType\s*:\s*false\b', service_source)
        assert re.search(r'\bprocessData\s*:\s*false\b', service_source)
    elif payload_kind == "query-object":
        assert_exact_object_fields_are_forwarded(method_body, payload_contract["fields"])
    elif payload_kind == "json-object-wrapper":
        assert re.search(r'make_ajax_call\("%s"' % re.escape(endpoint), method_body)
        if "build_intermediate_files_payload" in method_body:
            assert len(payload_contract["fields"]) == 1
            assert re.search(
                r'build_intermediate_files_payload\(\s*%s\s*\)'
                % re.escape(payload_contract["fields"][0]),
                method_body,
            )
            assert '{ filepaths: filepaths }' in service_source
        else:
            assert_exact_object_fields_are_forwarded(method_body, payload_contract["fields"])
    elif payload_kind == "json-argument":
        argument = payload_contract["argument"]
        pattern = (
            r'(?:make_ajax_call\("%s",\s*%s\s*,|make_service_json_request\(\s*thisService\s*,\s*"%s",\s*%s\s*,)'
            % (
                re.escape(endpoint),
                re.escape(argument),
                re.escape(endpoint),
                re.escape(argument),
            )
        )
        assert re.search(pattern, method_body)
    elif payload_kind == "json-null":
        assert re.search(
            r'make_ajax_call\("%s",\s*(?:null|empty_service_payload\(\))\s*,'
            % re.escape(endpoint),
            method_body,
        )
        if "empty_service_payload()" in method_body:
            assert re.search(r'function\s+empty_service_payload\(\)\s*\{[\s\S]*?return\s+null\s*;', service_source)
    elif payload_kind == "internal-json-helper":
        argument = payload_contract["argument"]
        assert re.search(
            r'build_service_json_ajax_options\([^)]*\b%s\b' % re.escape(argument),
            method_body,
        )
        assert re.search(r'\bdata\s*:\s*JSON\.stringify\(%s\b' % re.escape(argument), service_source)
        assert "application/json" in service_source
    elif payload_kind == "sse-none":
        assert re.search(
            r'make_service_event_source_subscription\(\s*thisService\.base_url\s*,\s*"%s"'
            % re.escape(endpoint),
            method_body,
        )
    else:
        raise AssertionError("Unsupported service request payload kind: %s" % payload_kind)


def test_frontend_service_method_names_are_unique():
    method_counts = Counter(get_frontend_service_methods())
    duplicates = sorted(method for method, count in method_counts.items() if count > 1)

    assert not duplicates


def test_first_party_frontend_uses_service_boundary_for_server_transport():
    assert get_raw_server_transport_usages_outside_service() == []


def test_first_party_frontend_service_method_usages_are_declared():
    declared_methods = set(FRONTEND_SERVICE_METHOD_CONTRACTS)
    undeclared_usages = [
        usage
        for usage in get_frontend_service_method_usages()
        if usage[2] not in declared_methods
    ]

    assert not undeclared_usages


def test_expected_frontend_service_method_usage_inventory_is_declared_and_positive():
    declared_methods = set(FRONTEND_SERVICE_METHOD_CONTRACTS)

    assert set(EXPECTED_FRONTEND_SERVICE_METHOD_USAGE_COUNTS).issubset(declared_methods)
    for method, count in EXPECTED_FRONTEND_SERVICE_METHOD_USAGE_COUNTS.items():
        assert isinstance(method, str)
        assert method.strip()
        assert isinstance(count, int)
        assert count > 0


def test_frontend_payload_acceptance_records_are_present():
    missing_records = [
        record
        for record in FRONTEND_PAYLOAD_ACCEPTANCE_RECORDS
        if not os.path.exists(os.path.join(ACCEPTANCE_RECORDS_ROOT, record))
    ]

    assert missing_records == []


def test_first_party_frontend_service_method_usage_inventory_is_current():
    usage_counts = Counter(method for _, _, method, _ in get_frontend_service_method_usages())

    assert usage_counts == EXPECTED_FRONTEND_SERVICE_METHOD_USAGE_COUNTS


def test_plot_refresh_forwards_current_plot_config_to_service_function():
    method_body = get_plot_method_body("refreshData")
    update_call = "this.updatePlotConfig();"
    abort_call = "this.currentRequest.abort();"
    request_call = (
        "this.currentRequest = this.getDataFromServerFn( "
        "this.plotConfig, this.onPlotDataReceived );"
    )

    assert update_call in method_body
    assert abort_call in method_body
    assert request_call in method_body
    assert method_body.index(update_call) < method_body.index(request_call)
    assert method_body.index(abort_call) < method_body.index(request_call)


def test_plot_update_plot_config_writes_bin_size_to_request_payload():
    method_body = get_plot_method_body("updatePlotConfig")

    assert "var binSize = this.getBinSize();" in method_body
    assert "this.plotConfig.dt = binSize;" in method_body


def test_workflow_plot_factories_bind_service_methods_to_payload_configs():
    for method, contract in EXPECTED_WORKFLOW_PLOT_FACTORY_CONTRACTS.items():
        method_body = get_wf_output_panel_method_body(method)

        assert contract["plot_constructor"] in method_body
        assert "this.service.%s" % contract["service_method"] in method_body

        for token in contract["payload_tokens"]:
            assert_js_contains(method_body, token)


def test_specialized_workflow_plot_factories_bind_service_methods_to_payload_configs():
    for method, contract in EXPECTED_SPECIALIZED_WORKFLOW_PLOT_FACTORY_CONTRACTS.items():
        method_body = get_wf_output_panel_method_body(method)

        assert contract["plot_constructor"] in method_body

        for service_token in contract["service_tokens"]:
            assert service_token in method_body

        for token in contract["payload_tokens"]:
            assert_js_contains(method_body, token)


def test_rmf_workflow_orchestration_registers_expected_plots():
    method_body = get_wf_output_panel_method_body("addRmfPlots")

    for token in EXPECTED_RMF_WORKFLOW_ORCHESTRATION_TOKENS:
        assert_js_contains(method_body, token)

    for plot_variable, waiting_plot_type in EXPECTED_RMF_WORKFLOW_PLOT_REGISTRATIONS:
        assert_js_contains(method_body, "this.plots.push(%s);" % plot_variable)
        assert_js_contains(method_body, 'projectConfig.addPlotId(%s.id, "RMF");' % plot_variable)
        assert_js_contains(method_body, 'if (this.waitingPlotType != "%s") { %s.hide(); }' % (
            waiting_plot_type,
            plot_variable,
        ))
        assert_js_contains(method_body, "this.appendPlot(%s, true);" % plot_variable)


def test_fit_panel_payload_methods_extend_plot_config_before_service_calls():
    for method, tokens in EXPECTED_FIT_PAYLOAD_METHOD_CONTRACTS.items():
        method_body = get_fit_tab_panel_method_body(method)

        for token in tokens:
            assert_js_contains(method_body, token)


def test_fit_panel_bootstrap_iteration_input_is_cropped_to_positive_integer():
    method_body = get_fit_tab_panel_method_body("applyBootstrap")

    assert_js_contains(method_body, '(paramName == "n_iter") ?')
    assert_js_contains(
        method_body,
        "getInputIntValueCropped($input, paramsData[paramName], 1, bootstrapMaxIterations)",
    )


def test_fit_panel_sampling_defaults_match_backend_relationship_contracts():
    fit_source = get_fit_tab_panel_source()
    sampling_defaults = {}

    for param_name in ("nwalkers", "niter", "burnin", "threads", "nsamples"):
        match = re.search(
            r"this\.sampleOpts\.%s = \{ default:(\d+), min:(\d+), max: (\d+)\};"
            % param_name,
            fit_source,
        )
        assert match
        default_value, min_value, max_value = [int(value) for value in match.groups()]
        assert min_value <= default_value <= max_value
        sampling_defaults[param_name] = default_value

    assert sampling_defaults["burnin"] < sampling_defaults["niter"]


def test_fit_panel_response_handlers_route_estimations_statistics_and_errors():
    for method, tokens in EXPECTED_FIT_RESPONSE_ROUTING_CONTRACTS.items():
        method_body = get_fit_tab_panel_method_body(method)

        for token in tokens:
            assert_js_contains(method_body, token)


def test_fit_plot_factory_selects_service_methods_by_plot_type():
    method_body = get_fit_tab_panel_method_body("createFitPlot")

    for token in EXPECTED_FIT_PLOT_FACTORY_TOKENS:
        assert_js_contains(method_body, token)


def test_fit_info_panel_renders_mcmc_sample_summary_from_response_comments():
    method_body = get_fit_tab_panel_method_body("addInfoPanel")

    for token in EXPECTED_FIT_INFO_PANEL_SAMPLE_TOKENS:
        assert_js_contains(method_body, token)


def test_lomb_scargle_plot_control_bounds_match_backend_contracts():
    for source in (get_pg_plot_source(), get_freq_range_plot_source()):
        for field, bounds in EXPECTED_LOMB_SCARGLE_CONTROL_BOUNDS.items():
            assert_js_contains(
                source,
                "this.ls_opts.%s = { default:%s, min:%s, max: %s};" % (
                    field,
                    bounds["default"],
                    bounds["min"],
                    bounds["max"],
                ),
            )
            assert_js_contains(
                source,
                "this.plotConfig.%s = this.ls_opts.%s.default;" % (field, field),
            )


def test_ph_panel_plot_factories_bind_service_methods_to_payload_configs():
    method_body = get_ph_tab_panel_method_body("createPlots")

    for token in EXPECTED_PH_PLOT_FACTORY_TOKENS:
        assert_js_contains(method_body, token)


def test_ph_panel_pulse_search_click_updates_request_payload():
    method_body = get_ph_tab_panel_method_body("onPulseSearchClick")

    for token in EXPECTED_PULSE_SEARCH_PAYLOAD_TOKENS:
        assert_js_contains(method_body, token)


def test_pulse_search_frontend_control_bounds_match_contract():
    source = get_pulse_search_plot_source()

    assert extract_pulse_search_control_bounds(source) == EXPECTED_PULSE_SEARCH_CONTROL_BOUNDS


def test_pulse_search_frontend_control_defaults_initialize_payload():
    source = get_pulse_search_plot_source()

    for field, bounds in EXPECTED_PULSE_SEARCH_CONTROL_BOUNDS.items():
        assert_js_contains(source, "plotConfig.%s = %s;" % (field, bounds["default"]))


def test_ph_panel_phaseogram_request_uses_current_plot_config():
    method_body = get_ph_tab_panel_method_body("getPhaseogramFromServer")

    for token in EXPECTED_PHASEOGRAM_REQUEST_TOKENS:
        assert_js_contains(method_body, token)


def test_ph_panel_controls_update_phaseogram_payload_fields():
    for method, tokens in EXPECTED_PHASEOGRAM_CONTROL_PAYLOAD_METHODS.items():
        method_body = get_ph_tab_panel_method_body(method)

        for token in tokens:
            assert_js_contains(method_body, token)


def test_phaseogram_plot_control_bounds_match_backend_contracts():
    source = get_ph_plot_source()

    for field, bounds in EXPECTED_PHASEOGRAM_CONTROL_BOUNDS.items():
        assert_js_contains(
            source,
            "this.ph_opts.%s = { default:%s, min:%s, max: %s};" % (
                field,
                bounds["default"],
                bounds["min"],
                bounds["max"],
            ),
        )
        assert_js_contains(source, "this.plotConfig.%s = this.ph_opts.%s.default;" % (
            field,
            field,
        ))


def test_ph_panel_candidate_frequency_flow_updates_phaseogram_payload():
    candidate_flow_body = get_ph_tab_panel_method_body("onCandidateFrequenciesFound")
    selection_body = get_ph_tab_panel_method_body("onCandFreqChooserChanged")

    for token in EXPECTED_PHASEOGRAM_CANDIDATE_FLOW_TOKENS:
        assert_js_contains(candidate_flow_body, token)

    for token in EXPECTED_PHASEOGRAM_CANDIDATE_SELECTION_TOKENS:
        assert_js_contains(selection_body, token)


def test_ph_panel_phaseogram_response_routes_profile_and_phaseogram_series():
    method_body = get_ph_tab_panel_method_body("getPhaseogramFromServer")

    for token in EXPECTED_PHASEOGRAM_RESPONSE_ROUTING_TOKENS:
        assert_js_contains(method_body, token)


def test_agn_panel_plot_factories_bind_lightcurve_payload_source():
    method_body = get_agn_tab_panel_method_body("createPlots")

    for token in EXPECTED_AGN_PLOT_FACTORY_TOKENS:
        assert_js_contains(method_body, token)


def test_agn_panel_data_request_uses_current_payload_and_populates_derived_plots():
    method_body = get_agn_tab_panel_method_body("getAGNDataFromServer")

    for token in EXPECTED_AGN_DATA_REQUEST_TOKENS:
        assert_js_contains(method_body, token)


def test_agn_panel_variance_controls_update_request_payload():
    method_body = get_agn_tab_panel_method_body("onVarianceValuesChanged")

    for token in EXPECTED_AGN_VARIANCE_PAYLOAD_TOKENS:
        assert_js_contains(method_body, token)


def test_agn_panel_variance_selector_preserves_payload_control_inputs():
    method_body = get_agn_tab_panel_method_body("getVarianceSelector")

    for token in EXPECTED_AGN_VARIANCE_SELECTOR_TOKENS:
        assert_js_contains(method_body, token)


def test_agn_panel_restores_variance_defaults_from_project_duration():
    update_defaults_body = get_agn_tab_panel_method_body("updateDefaultsFromProjectConfig")
    constructor_body = get_agn_tab_panel_source()

    for token in EXPECTED_AGN_VARIANCE_RESTORE_TOKENS:
        assert_js_contains(update_defaults_body + constructor_body, token)


def test_bulk_analysis_upload_flow_uses_intermediate_file_contract():
    source = get_bulk_analisys_source()

    for token in EXPECTED_BULK_UPLOAD_FLOW_TOKENS:
        assert_js_contains(source, token)


def test_bulk_analysis_request_payload_uses_selected_plot_configs():
    source = get_bulk_analisys_source()

    for token in EXPECTED_BULK_REQUEST_PAYLOAD_TOKENS:
        assert_js_contains(source, token)


def test_bulk_analysis_result_renders_bulk_lightcurve_plots():
    source = get_bulk_analisys_source()

    for token in EXPECTED_BULK_RESULT_RENDERING_TOKENS:
        assert_js_contains(source, token)


def test_file_selector_preserves_upload_and_local_file_payload_paths():
    source = get_file_selector_source()

    for token in EXPECTED_FILE_SELECTOR_UPLOAD_TOKENS:
        assert_js_contains(source, token)


def test_tool_panel_file_selectors_use_service_upload_boundary():
    source = get_tool_panel_source()

    for token in EXPECTED_TOOL_PANEL_FILE_SELECTOR_TOKENS:
        assert_js_contains(source, token)


def test_workflow_dataset_change_routes_upload_results_to_schema_requests():
    method_body = get_wf_tab_panel_method_body("onDatasetChanged")
    lc_method_body = get_wf_tab_panel_method_body("onLcDatasetChanged")
    header_method_body = get_wf_tab_panel_method_body("onLcHeaderReceived")

    for token in EXPECTED_WF_DATASET_CHANGE_TOKENS:
        assert_js_contains(method_body, token)

    for token in EXPECTED_WF_LC_DATASET_CHANGE_TOKENS:
        assert_js_contains(lc_method_body + header_method_body, token)


def test_workflow_multifile_and_rmf_followup_requests_are_preserved():
    multifile_body = get_wf_tab_panel_method_body("onSchemaChangedMultipleFiles")
    rmf_body = get_wf_tab_panel_method_body("onRmfApplied")

    for token in EXPECTED_WF_MULTIFILE_AND_RMF_TOKENS:
        assert_js_contains(multifile_body + rmf_body, token)


def test_frontend_service_methods_match_declared_contracts():
    assert set(get_frontend_service_methods()) == set(FRONTEND_SERVICE_METHOD_CONTRACTS)


def test_frontend_service_constructor_normalizes_base_url():
    service_source = get_service_source()

    assert 'function normalize_service_base_url(base_url)' in service_source
    assert 'function build_service_url(base_url, endpoint)' in service_source
    assert 'function format_service_log_payload(data)' in service_source
    assert 'function make_service_get_call(base_url, callName, data, fn, errorFn)' in service_source
    assert 'function make_service_form_upload(base_url, callName, successFn, progressFn, errorFn, formData)' in service_source
    assert 'function make_service_event_source_subscription(base_url, callName, fn)' in service_source
    assert 'function resolve_service_error_handler(fn, errorFn)' in service_source
    assert 'function notify_service_ajax_exception(e, fn, errorFn)' in service_source
    assert 'function build_service_json_ajax_options(base_url, callName, data, fn, errorFn)' in service_source
    assert 'function forward_service_response_with_params(fn, params)' in service_source
    assert 'function make_service_json_request(service, callName, data, fn)' in service_source
    assert 'function build_intermediate_files_payload(filepaths)' in service_source
    assert 'function empty_service_payload()' in service_source
    assert 'this.base_url = normalize_service_base_url(base_url);' in service_source


def test_frontend_service_method_endpoints_have_request_contracts():
    declared_endpoints = declared_contract_endpoints()

    for method, contract in FRONTEND_SERVICE_METHOD_CONTRACTS.items():
        endpoint = contract["endpoint"]
        if endpoint is None:
            continue
        assert endpoint in declared_endpoints, method


def test_frontend_service_method_endpoints_have_success_response_contracts():
    for method, contract in FRONTEND_SERVICE_METHOD_CONTRACTS.items():
        endpoint = contract["endpoint"]
        if endpoint is None:
            continue
        assert endpoint in SUCCESS_RESPONSE_CONTRACTS, method


def test_frontend_service_method_payload_contracts_are_supported_and_consistent():
    for method, contract in FRONTEND_SERVICE_METHOD_CONTRACTS.items():
        endpoint = contract["endpoint"]
        payload_contract = contract["request_payload"]
        payload_kind = payload_contract["kind"]

        assert payload_kind in SUPPORTED_FRONTEND_SERVICE_PAYLOAD_KINDS, method

        if payload_kind == "form-data-argument":
            assert tuple(payload_contract.get("fields", FORM_REQUIRED_FIELDS[endpoint])) == FORM_REQUIRED_FIELDS[endpoint]
        elif payload_kind == "query-object":
            assert tuple(payload_contract["fields"]) == QUERY_REQUIRED_FIELDS[endpoint]
        elif payload_kind == "json-object-wrapper":
            assert set(payload_contract["fields"]).issubset(JSON_REQUIRED_FIELDS[endpoint])
        elif payload_kind == "json-argument":
            assert endpoint in JSON_REQUIRED_FIELDS
        elif payload_kind in {"json-null", "sse-none"}:
            assert endpoint in NO_REQUEST_FIELD_ENDPOINTS
            assert NO_REQUEST_PAYLOAD_KINDS[endpoint] == payload_kind
        elif payload_kind == "internal-json-helper":
            assert endpoint is None


def test_frontend_service_contract_metadata_is_nonblank():
    for method, contract in FRONTEND_SERVICE_METHOD_CONTRACTS.items():
        assert isinstance(method, str)
        assert method.strip()
        assert isinstance(contract["transport"], str), method
        assert contract["transport"].strip(), method
        assert contract["transport"] in SUPPORTED_FRONTEND_SERVICE_TRANSPORTS, method

        payload_contract = contract["request_payload"]
        assert isinstance(payload_contract["kind"], str), method
        assert payload_contract["kind"].strip(), method
        assert payload_contract["kind"] in SUPPORTED_FRONTEND_SERVICE_PAYLOAD_KINDS, method

        if "argument" in payload_contract:
            assert isinstance(payload_contract["argument"], str), method
            assert payload_contract["argument"].strip(), method
        if "fields" in payload_contract:
            assert payload_contract["fields"], method
            for field in payload_contract["fields"]:
                assert isinstance(field, str), method
                assert field.strip(), method


def test_frontend_service_methods_route_to_declared_endpoints():
    service_source = get_service_source()

    for method, contract in FRONTEND_SERVICE_METHOD_CONTRACTS.items():
        assert_service_method_transport(
            service_source,
            method,
            contract["endpoint"],
            contract["transport"],
        )


def test_frontend_service_transports_match_flask_route_methods():
    route_methods = get_flask_route_methods()

    for method, contract in FRONTEND_SERVICE_METHOD_CONTRACTS.items():
        endpoint = contract["endpoint"]
        expected_method = expected_http_method_for_service_transport(contract["transport"])
        if endpoint is None:
            assert expected_method is None, method
            continue

        assert endpoint in route_methods, method
        assert endpoint in ENDPOINT_HTTP_METHODS, method
        assert expected_method in ENDPOINT_HTTP_METHODS[endpoint], method
        assert expected_method in route_methods[endpoint], method


def test_frontend_service_methods_forward_declared_request_payloads():
    service_source = get_service_source()

    for method, contract in FRONTEND_SERVICE_METHOD_CONTRACTS.items():
        assert_service_method_request_payload(
            service_source,
            method,
            contract["endpoint"],
            contract["request_payload"],
        )


def test_plot_style_type_contract_matches_generic_frontend_plot_branches():
    method_body = get_plot_method_body("getPlotlyConfig")
    frontend_plot_style_types = set(re.findall(
        r'plotConfig\.styles\.type\s*==\s*"([^"]+)"',
        method_body,
    ))

    assert frontend_plot_style_types
    assert frontend_plot_style_types == set(PLOT_STYLE_TYPES)


def test_make_ajax_call_response_callbacks_are_preserved():
    service_source = get_service_source()
    method_body = get_service_method_body(service_source, "make_ajax_call")

    assert 'JSON.stringify(format_service_log_payload(data))' in method_body
    assert 'build_service_json_ajax_options(thisService.base_url, callName, data, fn, errorFn)' in method_body
    assert 'url : build_service_url(base_url, callName)' in service_source
    assert re.search(r'\bsuccess\s*:\s*fn\b', service_source)
    assert re.search(r'\berror\s*:\s*resolve_service_error_handler\(fn,\s*errorFn\)', service_source)
    assert "contentType: 'application/json;charset=UTF-8'" in service_source
    assert "data: JSON.stringify(data, null, '\\t')" in service_source
    assert 'return isNull(errorFn) ? fn : errorFn;' in service_source
    assert 'notify_service_ajax_exception(e, fn, errorFn);' in method_body
    assert 'resolve_service_error_handler(fn, errorFn)({ "error" : e });' in service_source
    assert re.search(r'return\s+null\s*;', method_body)


def test_direct_service_methods_preserve_response_handlers():
    service_source = get_service_source()
    upload_body = get_service_method_body(service_source, "upload_form_data")
    schema_body = get_service_method_body(service_source, "get_dataset_schema")
    header_body = get_service_method_body(service_source, "get_dataset_header")
    append_body = get_service_method_body(service_source, "append_file_to_dataset")
    rmf_body = get_service_method_body(service_source, "apply_rmf_file_to_dataset")

    assert re.search(r'make_service_form_upload\([\s\S]*successFn[\s\S]*progressFn[\s\S]*errorFn[\s\S]*formData\)', upload_body)
    assert re.search(r'\bsuccess\s*:\s*successFn\b', service_source)
    assert re.search(r'\berror\s*:\s*errorFn\b', service_source)
    assert re.search(r'addEventListener\(\s*[\'"]progress[\'"]\s*,\s*progressFn\s*,\s*false\s*\)', service_source)
    assert_js_contains(schema_body, 'make_service_get_call(thisService.base_url, "get_dataset_schema",')
    assert 'forward_service_response_with_params(fn, params)' in schema_body
    assert 'function(res){fn(res, params);}' in service_source
    assert re.search(r'make_service_get_call\([\s\S]*errorFn\)', schema_body)
    assert_js_contains(header_body, 'make_service_get_call(thisService.base_url, "get_dataset_header",')
    assert re.search(r'make_service_get_call\([\s\S]*fn,\s*fn\)', header_body)
    assert 'forward_service_response_with_params(fn, params)' in append_body
    assert re.search(r'make_ajax_call\("append_file_to_dataset"[\s\S]*errorFn\)', append_body)
    assert_js_contains(rmf_body, 'make_service_get_call(thisService.base_url, "apply_rmf_file_to_dataset",')
    assert re.search(r'make_service_get_call\([\s\S]*fn,\s*fn\)', rmf_body)


def test_subscribe_service_method_preserves_message_handler():
    service_source = get_service_source()
    method_body = get_service_method_body(service_source, "subscribe_to_server_messages")

    assert 'return make_service_event_source_subscription(thisService.base_url, "subscribe", fn);' in method_body
    assert 'new EventSource(build_service_url(base_url, callName))' in service_source
    assert 'evtSrc.onmessage = function(e)' in service_source
    assert 'fn(e.data);' in service_source
    assert 'catch (ex)' in service_source
    assert 'log("SERVER MSG ERROR: "' in service_source
    assert 'return evtSrc;' in service_source


def test_renderer_node_api_usage_is_explicitly_inventoried():
    assert get_renderer_node_api_usages() == EXPECTED_RENDERER_NODE_API_USAGES


def test_renderer_electron_events_are_allowed_by_preload_bridge():
    renderer_events = get_renderer_electron_event_names()
    allowed_events = get_preload_allowed_ipc_event_names()

    assert renderer_events
    assert not sorted(renderer_events - allowed_events)


def test_main_process_renderer_function_calls_are_allowed():
    renderer_functions = get_main_renderer_function_names()
    allowed_functions = get_allowed_renderer_function_names()

    assert renderer_functions
    assert not sorted(renderer_functions - allowed_functions)


def test_electron_browser_window_uses_preload_bridge():
    with open(ELECTRON_MAIN_JS) as main_file:
        main_source = main_file.read()
    with open(ELECTRON_WINDOW_OPTIONS_JS) as options_file:
        options_source = options_file.read()

    assert "ElectronWindowOptions.buildWindowOptions(__dirname, process.env)" in main_source
    assert "nodeIntegration: false" in options_source
    assert "preload: path.join(baseDir, 'preload.js')" in options_source


def test_frontend_service_endpoints_are_registered_flask_routes():
    frontend_endpoints = get_frontend_service_endpoints()
    flask_routes = get_flask_routes()

    assert frontend_endpoints
    assert not sorted(frontend_endpoints - flask_routes)


def test_frontend_service_endpoints_have_declared_request_contracts():
    frontend_endpoints = get_frontend_service_endpoints()
    declared_endpoints = declared_contract_endpoints()

    assert not sorted(frontend_endpoints - declared_endpoints)


def test_declared_contract_endpoints_are_registered_flask_routes():
    declared_endpoints = declared_contract_endpoints()
    flask_routes = get_flask_routes()

    assert not sorted(declared_endpoints - flask_routes)


def test_declared_endpoint_http_methods_match_flask_routes():
    declared_endpoints = declared_contract_endpoints()
    route_methods = get_flask_route_methods()

    assert set(ENDPOINT_HTTP_METHODS) == declared_endpoints
    for endpoint, expected_methods in ENDPOINT_HTTP_METHODS.items():
        assert endpoint in route_methods
        assert set(expected_methods).issubset(route_methods[endpoint])


def test_contract_groups_do_not_overlap():
    contract_groups = [
        set(FORM_REQUIRED_FIELDS),
        set(JSON_REQUIRED_FIELDS),
        NO_REQUEST_FIELD_ENDPOINTS,
        set(QUERY_REQUIRED_FIELDS),
    ]
    seen = set()

    for group in contract_groups:
        assert not seen.intersection(group)
        seen.update(group)
