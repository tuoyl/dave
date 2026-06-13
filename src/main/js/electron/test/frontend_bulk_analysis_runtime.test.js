var assert = require('assert');
var fs = require('fs');
var path = require('path');
var vm = require('vm');


var bulkAnalysisPath = path.join(__dirname, '../../../resources/static/scripts/bulkAnalisys.js');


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


function loadBulkAnalysisHarness() {
  var source = fs.readFileSync(bulkAnalysisPath, 'utf8') + [
    '',
    'this.showBulkAnalisysDialog = showBulkAnalisysDialog;',
    'this.showBulkAnalisysStep2Dialog = showBulkAnalisysStep2Dialog;',
  ].join('\n');

  var registry = {};
  var dialogs = [];
  var errors = [];
  var loadFileCallbacks = [];
  var logs = [];
  var createdLcPlots = [];

  function JQueryElement(markup) {
    this.markup = markup || '';
    this.attrs = {};
    this.childrenList = [];
    this.classes = {};
    this.events = {};
    this.findResults = {};
    this.htmlValue = '';
    this.length = 1;
    this.props = {};
    this.removed = false;
    this.textValue = '';
  }

  JQueryElement.prototype.append = function(value) {
    this.childrenList.push(value);
    return this;
  };
  JQueryElement.prototype.dialog = function(config) {
    this.dialogConfig = config;
    dialogs.push(this);
    return this;
  };
  JQueryElement.prototype.parent = function() {
    if (!this.parentElement) {
      this.parentElement = new JQueryElement(this.markup + ':parent');
    }
    return this.parentElement;
  };
  JQueryElement.prototype.find = function(selector) {
    if (selector === '.plotSelected') {
      return this.selectedCollection || new JQueryCollection([]);
    }
    if (!this.findResults[selector]) {
      this.findResults[selector] = new JQueryElement(selector);
    }
    return this.findResults[selector];
  };
  JQueryElement.prototype.click = function(callback) {
    this.events.click = callback;
    return this;
  };
  JQueryElement.prototype.triggerClick = function() {
    if (this.events.click) {
      this.events.click.call(this, {target: this});
    }
    return this;
  };
  JQueryElement.prototype.each = function(callback) {
    callback.call(this, 0);
    return this;
  };
  JQueryElement.prototype.toggleClass = function(className) {
    this.classes[className] = !this.classes[className];
    return this;
  };
  JQueryElement.prototype.attr = function(name, value) {
    if (arguments.length === 1) {
      return this.attrs[name];
    }
    this.attrs[name] = value;
    return this;
  };
  JQueryElement.prototype.html = function(value) {
    if (arguments.length === 0) {
      return this.htmlValue;
    }
    this.htmlValue = value;
    return this;
  };
  JQueryElement.prototype.prop = function(name, value) {
    this.props[name] = value;
    return this;
  };
  JQueryElement.prototype.remove = function() {
    this.removed = true;
    return this;
  };
  JQueryElement.prototype.text = function(value) {
    if (arguments.length === 0) {
      return this.textValue;
    }
    this.textValue = value;
    return this;
  };

  function JQueryCollection(items) {
    this.items = items || [];
    this.length = this.items.length;
  }
  JQueryCollection.prototype.each = function(callback) {
    this.items.forEach(function(item, index) {
      callback.call(item, index);
    });
    return this;
  };
  JQueryCollection.prototype.click = function(callback) {
    this.items.forEach(function(item) {
      item.click(callback);
    });
    return this;
  };

  function jquery(selector) {
    if (selector instanceof JQueryElement || selector instanceof JQueryCollection) {
      return selector;
    }
    if (typeof selector === 'string' && selector.charAt(0) === '#') {
      if (!registry[selector]) {
        registry[selector] = new JQueryElement(selector);
      }
      return registry[selector];
    }
    return new JQueryElement(selector);
  }
  jquery.extend = function() {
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
  };

  function LcPlot(id, plotConfig, requestFn, onFiltersChangedFn, onPlotReadyFn, toolbar, cssClass, switchable) {
    this.id = id;
    this.plotConfig = plotConfig;
    this.requestFn = requestFn;
    this.onPlotReadyFn = onPlotReadyFn;
    this.toolbar = toolbar;
    this.cssClass = cssClass;
    this.switchable = switchable;
    this.hidden = false;
    this.hide = function() {
      this.hidden = true;
    };
    createdLcPlots.push(this);
    return this;
  }

  var context = {
    $: jquery,
    LcPlot: LcPlot,
    cleanPlotConfig: function(config) {
      var copy = cloneValue(config);
      delete copy.runtimeOnly;
      return copy;
    },
    isNull: function(value) {
      return value === null || value === undefined;
    },
    log: function(message) {
      logs.push(message);
    },
    showError: function(message) {
      errors.push(message);
    },
    showLoadFile: function(callback) {
      loadFileCallbacks.push(callback);
    },
  };

  vm.runInNewContext(source, context, {filename: bulkAnalysisPath});
  context.createdLcPlots = createdLcPlots;
  context.dialogs = dialogs;
  context.errors = errors;
  context.JQueryCollection = JQueryCollection;
  context.JQueryElement = JQueryElement;
  context.loadFileCallbacks = loadFileCallbacks;
  context.logs = logs;
  context.registry = registry;
  return context;
}


function makePlot(id, title, visible, bulk) {
  return {
    id: id,
    isVisible: visible,
    plotConfig: {
      axis: [
        {table: 'EVENTS', column: 'TIME'},
        {table: 'EVENTS', column: 'PI'},
      ],
      class: 'LcPlot',
      filters: [{column: 'PI', from: 1, to: 2}],
      fullWidth: true,
      id: id,
      runtimeOnly: 'drop-me',
      styles: {title: title},
    },
    getConfig: function() {
      return cloneValue(this.plotConfig);
    },
    isBulkPlot: function() {
      return bulk;
    },
  };
}


function assertArrayValues(actual, expected) {
  assert.strictEqual(actual.length, expected.length);
  expected.forEach(function(value, index) {
    assert.strictEqual(actual[index], value);
  });
}


function makeTabPanel(harness, options) {
  var opts = options || {};
  var intermediateRequests = [];
  var bulkRequests = [];
  var appendedPlots = [];
  var cleanedKeys = [];
  var removedPlotIds = [];
  var setFilesCalls = [];
  var resultButtons = [];
  var plotA = makePlot('plotA', 'Source Lightcurve', true, false);
  var plotB = makePlot('plotB', 'Hidden', false, false);
  var plotBulk = makePlot('plotBulk', 'Old Bulk', true, true);

  return {
    $html: new harness.JQueryElement('.tab'),
    id: 'tab1',
    outputPanel: {
      onPlotReady: function() {},
      plots: opts.plots || [plotA, plotB, plotBulk],
      service: {
        request_lightcurve: function() {},
      },
      appendPlot: function(plot, refresh) {
        appendedPlots.push({plot: plot, refresh: refresh});
      },
      generatePlotId: function(prefix) {
        return prefix.replace(/[^\w]/g, '');
      },
      getPlotById: function(plotId) {
        return [plotA, plotB, plotBulk].filter(function(plot) {
          return plot.id === plotId;
        })[0] || null;
      },
      removePlotsById: function(ids) {
        removedPlotIds.push(ids);
      },
    },
    projectConfig: {
      bulkFilenames: opts.bulkFilenames || [],
      addPlotId: function(plotId, key) {
        if (!this.addedPlotIds) {
          this.addedPlotIds = [];
        }
        this.addedPlotIds.push({plotId: plotId, key: key});
      },
      cleanPlotsIdsKey: function(key) {
        cleanedKeys.push(key);
      },
      getPlotsIdsByKey: function(key) {
        return key === 'BULK' ? ['oldBulkPlot'] : [];
      },
      setFiles: function(selectorKey, filenames, filename) {
        this.bulkFilenames = filenames;
        setFilesCalls.push({selectorKey: selectorKey, filenames: filenames, filename: filename});
      },
    },
    service: {
      request_bulk_analisys: function(payload, callback) {
        bulkRequests.push(payload);
        callback(JSON.stringify(Object.prototype.hasOwnProperty.call(opts, 'bulkResponse') ? opts.bulkResponse : {
          plot_configs: [{
            plotId: 'plotA',
            filenames: ['lc_a.fits', 'lc_b.fits'],
          }],
        }));
      },
      request_intermediate_files: function(files, callback) {
        intermediateRequests.push(files);
        callback(JSON.stringify(Object.prototype.hasOwnProperty.call(opts, 'intermediateResponse') ? opts.intermediateResponse : ['int_a.evt', 'int_b.evt']));
      },
    },
    toolPanel: {
      addBulkAnalisysPlotResults: function(plotId, title) {
        var buttonContainer = new harness.JQueryElement('.bulk-result-' + plotId);
        resultButtons.push({plotId: plotId, title: title, container: buttonContainer});
        return buttonContainer;
      },
      clearBulkAnalisysPlotResults: function() {
        this.clearedBulkResults = true;
      },
    },
    __appendedPlots: appendedPlots,
    __bulkRequests: bulkRequests,
    __cleanedKeys: cleanedKeys,
    __intermediateRequests: intermediateRequests,
    __removedPlotIds: removedPlotIds,
    __resultButtons: resultButtons,
    __setFilesCalls: setFilesCalls,
  };
}


function testBulkDialogParsesTextFileAndRequestsIntermediateFiles() {
  var harness = loadBulkAnalysisHarness();
  var tabPanel = makeTabPanel(harness);

  harness.showBulkAnalisysDialog(tabPanel);
  assert.strictEqual(harness.dialogs.length, 1);
  harness.dialogs[0].dialogConfig.buttons[0].click();
  assert.strictEqual(harness.loadFileCallbacks.length, 1);

  harness.loadFileCallbacks[0](
    {target: {result: '# ignore\n/a.evt\n\n/b.evt\n'}},
    {name: 'bulk.txt', type: 'text/plain'}
  );

  assertArrayValues(tabPanel.__intermediateRequests[0], ['/a.evt', '/b.evt']);
  assert.strictEqual(tabPanel.__setFilesCalls[0].selectorKey, 'BULK');
  assertArrayValues(tabPanel.__setFilesCalls[0].filenames, ['int_a.evt', 'int_b.evt']);
  assert.strictEqual(tabPanel.__setFilesCalls[0].filename, 'bulk.txt');
  assert.strictEqual(harness.dialogs[0].removed, true);
  assert.strictEqual(harness.dialogs.length, 2);
}


function testBulkDialogReportsInvalidUploadInputs() {
  var harness = loadBulkAnalysisHarness();
  var tabPanel = makeTabPanel(harness);

  harness.showBulkAnalisysDialog(tabPanel);
  harness.dialogs[0].dialogConfig.buttons[0].click();
  harness.loadFileCallbacks[0](
    {target: {result: ''}},
    {name: 'empty.txt', type: 'text/plain'}
  );
  assert.strictEqual(harness.errors[0], 'Empty Bulk File');

  harness.showBulkAnalisysDialog(tabPanel);
  harness.dialogs[1].dialogConfig.buttons[0].click();
  harness.loadFileCallbacks[1](
    {target: {result: 'content'}},
    {name: 'bulk.fits', type: 'application/fits'}
  );
  assert.strictEqual(harness.errors[1], 'Wrong Bulk File format, requiered text/plain');
}


function testBulkStep2RequiresVisibleNonBulkPlots() {
  var harness = loadBulkAnalysisHarness();
  var tabPanel = makeTabPanel(harness, {
    plots: [makePlot('bulkOnly', 'Bulk Only', true, true)],
  });

  harness.showBulkAnalisysStep2Dialog(tabPanel);

  assert.strictEqual(harness.errors[0], 'At least one plot must be visible');
  assert.strictEqual(harness.dialogs.length, 0);
}


function testBulkStep2SubmitsSelectedPlotAndCreatesBulkLightcurves() {
  var harness = loadBulkAnalysisHarness();
  var tabPanel = makeTabPanel(harness, {
    bulkFilenames: ['int_a.evt', 'int_b.evt'],
  });

  harness.showBulkAnalisysStep2Dialog(tabPanel);
  var dialog = harness.dialogs[0];
  var selected = new harness.JQueryElement('.plotSelected');
  selected.attrs.plotId = 'plotA';
  dialog.selectedCollection = new harness.JQueryCollection([selected]);

  dialog.dialogConfig.buttons[0].click();

  assert.strictEqual(tabPanel.__bulkRequests.length, 1);
  assertArrayValues(tabPanel.__bulkRequests[0].filenames, ['int_a.evt', 'int_b.evt']);
  assert.strictEqual(tabPanel.__bulkRequests[0].plotConfigs.length, 1);
  assert.strictEqual(tabPanel.__bulkRequests[0].plotConfigs[0].id, 'plotA');
  assert.strictEqual(tabPanel.__removedPlotIds[0][0], 'oldBulkPlot');
  assert.strictEqual(tabPanel.__cleanedKeys[0], 'BULK');
  assert.strictEqual(tabPanel.toolPanel.clearedBulkResults, true);
  assert.strictEqual(tabPanel.__resultButtons[0].title, 'Source Lightcurve');
  assert.strictEqual(harness.createdLcPlots.length, 2);
  assert.strictEqual(harness.createdLcPlots[0].plotConfig.filename.indexOf('BULK_'), 0);
  assert.strictEqual(harness.createdLcPlots[0].plotConfig.filename.indexOf('/plotA/lc_a.fits') > 0, true);
  assert.strictEqual(harness.createdLcPlots[0].plotConfig.bck_filename, '');
  assert.strictEqual(harness.createdLcPlots[0].plotConfig.gti_filename, '');
  assert.strictEqual(harness.createdLcPlots[0].plotConfig.axis[0].table, 'RATE');
  assert.strictEqual(harness.createdLcPlots[0].plotConfig.axis[1].table, 'RATE');
  assert.strictEqual(harness.createdLcPlots[0].plotConfig.filters.length, 0);
  assert.strictEqual(harness.createdLcPlots[0].plotConfig.styles.bulkPlot, true);
  assert.strictEqual(harness.createdLcPlots[0].hidden, true);
  assert.strictEqual(tabPanel.__appendedPlots[0].refresh, false);
  assert.strictEqual(tabPanel.projectConfig.addedPlotIds[0].key, 'BULK');
  assert.strictEqual(dialog.removed, true);
}


function testBulkStep2ReportsBulkResponseErrors() {
  var harness = loadBulkAnalysisHarness();
  var tabPanel = makeTabPanel(harness, {
    bulkFilenames: ['int_a.evt'],
    bulkResponse: null,
  });

  harness.showBulkAnalisysStep2Dialog(tabPanel);
  var dialog = harness.dialogs[0];
  var selected = new harness.JQueryElement('.plotSelected');
  selected.attrs.plotId = 'plotA';
  dialog.selectedCollection = new harness.JQueryCollection([selected]);
  dialog.dialogConfig.buttons[0].click();

  assert.strictEqual(harness.errors[0], 'Error on bulk analisys process');
  assert.strictEqual(dialog.removed, true);
}


testBulkDialogParsesTextFileAndRequestsIntermediateFiles();
testBulkDialogReportsInvalidUploadInputs();
testBulkStep2RequiresVisibleNonBulkPlots();
testBulkStep2SubmitsSelectedPlotAndCreatesBulkLightcurves();
testBulkStep2ReportsBulkResponseErrors();

console.log('frontend_bulk_analysis_runtime tests passed');
