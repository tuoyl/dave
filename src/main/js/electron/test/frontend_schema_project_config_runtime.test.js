var assert = require('assert');
var fs = require('fs');
var path = require('path');
var vm = require('vm');


var scriptRoot = path.join(__dirname, '../../../resources/static/scripts');
var scriptPaths = [
  path.join(scriptRoot, 'common.js'),
  path.join(scriptRoot, 'config.js'),
  path.join(scriptRoot, 'schema.js'),
  path.join(scriptRoot, 'projectConfig.js'),
];


function cloneValue(value) {
  if (value === null || typeof value !== 'object') {
    return value;
  }
  if (Array.isArray(value)) {
    return value.map(cloneValue);
  }
  var result = {};
  Object.keys(value).forEach(function(key) {
    result[key] = cloneValue(value[key]);
  });
  return result;
}


function mergeDeep(target, source) {
  Object.keys(source || {}).forEach(function(key) {
    var value = source[key];
    if (value !== null && typeof value === 'object' && !Array.isArray(value)) {
      target[key] = mergeDeep(target[key] || {}, value);
    } else {
      target[key] = cloneValue(value);
    }
  });
  return target;
}


function loadSchemaProjectConfigHarness() {
  var source = scriptPaths.map(function(filePath) {
    return fs.readFileSync(filePath, 'utf8');
  }).join('\n') + [
    '',
    'this.Schema = Schema;',
    'this.ProjectConfig = ProjectConfig;',
    'this.extractEnergyRangeTextFromHeader = extractEnergyRangeTextFromHeader;',
    'this.extractEnergyRangeTextFromSchema = extractEnergyRangeTextFromSchema;',
    'this.getBackgroundSubstracted = getBackgroundSubstracted;',
    'this.isValidSrcSchema = isValidSrcSchema;',
  ].join('\n');

  var jquery = {
    extend: function() {
      var args = Array.prototype.slice.call(arguments);
      var deep = args[0] === true;
      var target = deep ? args[1] : args[0];
      var sources = deep ? args.slice(2) : args.slice(1);
      sources.forEach(function(sourceObj) {
        if (deep) {
          mergeDeep(target, sourceObj);
        } else {
          Object.keys(sourceObj || {}).forEach(function(key) {
            target[key] = sourceObj[key];
          });
        }
      });
      return target;
    },
    isNumeric: function(value) {
      return !isNaN(parseFloat(value)) && isFinite(value);
    },
  };

  var context = {
    $: jquery,
    jQuery: jquery,
  };

  vm.runInNewContext(source, context, {filename: 'frontend_schema_project_config_runtime'});
  return context;
}


function makeEventsSchema() {
  return {
    EVENTS: {
      HEADER: {
        TIMEUNIT: 's',
        TIMEDEL: '0.125',
        TSTART: '10',
        TSTOP: '22',
        TELESCOP: 'NuSTAR',
      },
      TIME: {
        count: 2400,
        min_value: 10,
        max_value: 22,
      },
      PI: {
        min_value: 1,
        max_value: 120,
      },
    },
    GTI: {
      START: {
        count: 2,
        min_value: 10,
      },
      STOP: {
        min_value: 14,
      },
    },
  };
}


function makeRateSchema() {
  return {
    RATE: {
      HEADER: {
        BACKAPP: 'true',
        TIMEUNIT: 'd',
        TSTARTI: '5',
        TSTARTF: '0.25',
        TSTOPI: '7',
        TSTOPF: '0.75',
        DSTYP1: 'PI',
        DSUNI1: 'eV',
        DSVAL1: '300:1200',
      },
      TIME: {
        count: 20,
        min_value: 5.25,
        max_value: 7.75,
      },
      RATE: {
        count: 20,
        min_value: 1,
        max_value: 3,
      },
    },
  };
}


function testEventsSchemaClassifiesTablesAndTimingMetadata() {
  var harness = loadSchemaProjectConfigHarness();
  var schema = new harness.Schema(makeEventsSchema());

  assert.strictEqual(schema.isEventsFile(), true);
  assert.strictEqual(schema.isLightCurveFile(), false);
  assert.strictEqual(schema.isGTIFile(), true);
  assert.strictEqual(schema.hasTable(), true);
  assert.strictEqual(schema.hasColumn('TIME'), true);
  assert.strictEqual(schema.getTimeUnit(), 's');
  assert.strictEqual(schema.getTimeResolution(), 0.125);
  assert.strictEqual(schema.getTotalDuration(), 12);
  assert.strictEqual(schema.getEventsCount(), 2400);
  assert.strictEqual(schema.getAvgSegmentSize(), 4);
  assert.strictEqual(schema.getMaxSegmentSize(), 12 * harness.CONFIG.TIMERANGE_MULTIPLIER);
  assert.strictEqual(schema.getChannelColumn(), 'PI');
}


function testRateSchemaUsesHeaderFallbacksAndEnergyText() {
  var harness = loadSchemaProjectConfigHarness();
  var schema = new harness.Schema(makeRateSchema());

  assert.strictEqual(schema.isLightCurveFile(), true);
  assert.strictEqual(schema.getBackgroundSubstracted(), true);
  assert.strictEqual(schema.getTotalDuration(), 2.5);
  assert.strictEqual(schema.getTimeResolution(), Math.pow(10, -harness.CONFIG.MAX_TIME_RESOLUTION_DECIMALS));
  assert.strictEqual(harness.extractEnergyRangeTextFromSchema(schema), '0.3 - 1.2 keV');
  assert.strictEqual(
    harness.extractEnergyRangeTextFromHeader({RATE: makeRateSchema().RATE.HEADER}),
    '0.3 - 1.2 keV'
  );
}


function testSchemaSupportsRmfAndSourceValidation() {
  var harness = loadSchemaProjectConfigHarness();
  var rmfSchema = new harness.Schema({
    EBOUNDS: {
      CHANNEL: {
        count: 3,
        min_value: 0,
        max_value: 2,
      },
    },
  });

  assert.strictEqual(rmfSchema.isRMFFile(), true);
  assert.strictEqual(rmfSchema.getTable().CHANNEL.count, 3);
  assert.strictEqual(harness.isValidSrcSchema(makeEventsSchema()), true);
  assert.strictEqual(harness.isValidSrcSchema({EBOUNDS: {}}), false);
}


function testProjectConfigDerivesTimingDefaultsFromSchema() {
  var harness = loadSchemaProjectConfigHarness();
  var projectConfig = new harness.ProjectConfig();

  projectConfig.setSchema(makeEventsSchema());

  assert.strictEqual(projectConfig.hasSchema(), true);
  assert.strictEqual(projectConfig.timeUnit, 's');
  assert.strictEqual(projectConfig.backgroundSubstracted, false);
  assert.strictEqual(projectConfig.totalDuration, 12);
  assert.strictEqual(projectConfig.minBinSize, 0.125);
  assert.strictEqual(projectConfig.maxBinSize, 12 / harness.CONFIG.MIN_PLOT_POINTS);
  assert.strictEqual(projectConfig.binSize, 0.125);
  assert.strictEqual(projectConfig.eventCountRatio, harness.CONFIG.MAX_PLOT_POINTS / 2400);
  assert.strictEqual(projectConfig.avgSegmentSize, 4);
  assert.strictEqual(projectConfig.maxSegmentSize, 12 * harness.CONFIG.TIMERANGE_MULTIPLIER);
  assert.strictEqual(projectConfig.getNumPoints(), 96);
}


function testProjectConfigFilesChannelsAndPlotIdsRemainStable() {
  var harness = loadSchemaProjectConfigHarness();
  var projectConfig = new harness.ProjectConfig();

  projectConfig.setFiles('SRC', ['/obs/a.evt', '/obs/b.evt'], 'legacy.evt');
  projectConfig.updateFile('SRC');
  projectConfig.setFiles('BCK', ['/obs/bck.evt'], 'bck.evt');
  projectConfig.updateFile('BCK');
  projectConfig.setRmfData([0.1, 0.2, 0.4, 0.8]);
  projectConfig.addPlotId('plot-1', 'lc');
  projectConfig.addPlotId('plot-2', 'lc');

  assert.strictEqual(projectConfig.getFilename(), 'a.evt_1');
  assert.strictEqual(projectConfig.getFile('SRC'), 'legacy.evt');
  assert.strictEqual(projectConfig.getFile('BCK'), 'bck.evt');
  assert.strictEqual(projectConfig.getEnergyForChannel(2), 0.4);
  assert.strictEqual(projectConfig.getEnergyForChannel(99), -1);
  assert.strictEqual(projectConfig.getChannelFromEnergy(0.5), 2);
  assert.strictEqual(projectConfig.getPlotsIdsByKey('lc').length, 2);
  assert.strictEqual(projectConfig.getPlotsIdsByKey('lc')[0], 'plot-1');
  assert.strictEqual(projectConfig.getPlotsIdsByKey('lc')[1], 'plot-2');

  projectConfig.cleanPlotsIdsKey('lc');
  assert.strictEqual(projectConfig.getPlotsIdsByKey('lc').length, 0);
}


function testProjectConfigTimeRangeAndSerializableConfig() {
  var harness = loadSchemaProjectConfigHarness();
  var projectConfig = new harness.ProjectConfig();

  projectConfig.setSchema(makeEventsSchema());
  projectConfig.setTimeRange(8);
  projectConfig.setFiles('RMF', [], 'response.rmf');
  projectConfig.updateFile('RMF');

  assert.strictEqual(projectConfig.getTimeRange(), 8);
  assert.strictEqual(projectConfig.maxSegmentSize, 8 * harness.CONFIG.TIMERANGE_MULTIPLIER);
  assert.strictEqual(projectConfig.avgSegmentSize, projectConfig.maxSegmentSize / harness.CONFIG.DEFAULT_SEGMENT_DIVIDER);
  assert.strictEqual(projectConfig.getMaxTimeRange(), projectConfig.totalDuration * projectConfig.binSize * projectConfig.eventCountRatio);
  assert.strictEqual(projectConfig.isMaxTimeRangeRatioFixed(), true);

  var config = projectConfig.getConfig();
  assert.strictEqual(config.rmfFilename, 'response.rmf');
  assert.strictEqual(config.selectorFilenames.RMF, 'response.rmf');
  assert.strictEqual(config.schema, undefined);
  assert.strictEqual(config.plots, undefined);
  assert.strictEqual(config.plotsIdsByKey, undefined);
  assert.strictEqual(config.rmfData, undefined);
  assert.strictEqual(config.setSchema, undefined);
}


function testProjectConfigMergesMultipleProjectDefaults() {
  var harness = loadSchemaProjectConfigHarness();
  var combined = new harness.ProjectConfig();
  var first = new harness.ProjectConfig();
  var second = new harness.ProjectConfig();

  first.filename = '/obs/first.evt';
  first.filenames = ['/obs/first.evt'];
  first.totalDuration = 100;
  first.minBinSize = 0.1;
  first.maxBinSize = 10;
  first.binSize = 0.2;
  first.avgSegmentSize = 20;
  first.maxSegmentSize = 90;

  second.filename = '/obs/second.evt';
  second.filenames = ['/obs/second.evt'];
  second.totalDuration = 80;
  second.minBinSize = 0.2;
  second.maxBinSize = 12;
  second.binSize = 0.1;
  second.avgSegmentSize = 10;
  second.maxSegmentSize = 60;

  combined.updateFromProjectConfigs([first, second]);

  assert.strictEqual(combined.filename, first.filename);
  assert.strictEqual(combined.filenames.length, 1);
  assert.strictEqual(combined.filenames[0], '/obs/first.evt');
  assert.strictEqual(combined.totalDuration, 80);
  assert.strictEqual(combined.minBinSize, 0.2);
  assert.strictEqual(combined.maxBinSize, 12);
  assert.strictEqual(combined.binSize, 0.2);
  assert.strictEqual(combined.avgSegmentSize, 10);
  assert.strictEqual(combined.maxSegmentSize, 57);
}


testEventsSchemaClassifiesTablesAndTimingMetadata();
testRateSchemaUsesHeaderFallbacksAndEnergyText();
testSchemaSupportsRmfAndSourceValidation();
testProjectConfigDerivesTimingDefaultsFromSchema();
testProjectConfigFilesChannelsAndPlotIdsRemainStable();
testProjectConfigTimeRangeAndSerializableConfig();
testProjectConfigMergesMultipleProjectDefaults();

console.log('frontend_schema_project_config_runtime tests passed');
