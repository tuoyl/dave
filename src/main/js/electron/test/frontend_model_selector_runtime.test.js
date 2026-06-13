var assert = require('assert');
var fs = require('fs');
var path = require('path');
var vm = require('vm');


var scriptRoot = path.join(__dirname, '../../../resources/static/scripts');
var scriptPaths = [
  path.join(scriptRoot, 'common.js'),
  path.join(scriptRoot, 'htmlControls.js'),
  path.join(scriptRoot, 'historyManager.js'),
  path.join(scriptRoot, 'selectors', 'modelSelector.js'),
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


function loadModelSelectorHarness() {
  var source = scriptPaths.map(function(filePath) {
    return fs.readFileSync(filePath, 'utf8');
  }).join('\n') + [
    '',
    'this.ModelSelector = ModelSelector;',
    'this.Model = Model;',
    'this.ConstModel = ConstModel;',
    'this.GaussianModel = GaussianModel;',
    'this.LorentzModel = LorentzModel;',
    'this.PowerLawModel = PowerLawModel;',
    'this.BrokenPowerLawModel = BrokenPowerLawModel;',
    'this.ModelParameters = ModelParameters;',
  ].join('\n');

  function JQueryElement(markup) {
    this.markup = markup || '';
    this.childrenList = [];
    this.classes = {};
    this.events = {};
    this.attrs = {};
    this.props = {};
    this.visible = true;
    this.htmlValue = '';
    this.value = '';
    this.length = 0;
  }

  JQueryElement.prototype.find = function(selector) {
    if (!this.findResults) {
      this.findResults = {};
    }
    if (!this.findResults[selector]) {
      this.findResults[selector] = new JQueryElement(selector);
      this.findResults[selector].length = 0;
    }
    return this.findResults[selector];
  };
  JQueryElement.prototype.append = function(value) {
    this.childrenList.push(value);
    if (typeof value === 'string') {
      this.htmlValue += value;
      if (value.indexOf('combinedLbl') !== -1) {
        this.find('.combinedLbl').length = 1;
      }
      if (value.indexOf('color-wrapper') !== -1) {
        this.find('.color-wrapper').length = 1;
      }
    }
    return this;
  };
  JQueryElement.prototype.click = function(callback) {
    if (typeof callback === 'function') {
      this.events.click = callback;
    } else if (this.events.click) {
      this.events.click.call(this, {target: this});
    }
    this.clicked = true;
    return this;
  };
  JQueryElement.prototype.triggerClick = function() {
    if (this.events.click) {
      this.events.click.call(this, {target: this});
    }
    return this;
  };
  JQueryElement.prototype.on = function(eventName, callback) {
    this.events[eventName] = callback;
    return this;
  };
  JQueryElement.prototype.show = function() {
    this.visible = true;
    return this;
  };
  JQueryElement.prototype.hide = function() {
    this.visible = false;
    return this;
  };
  JQueryElement.prototype.fadeIn = function() {
    this.visible = true;
    return this;
  };
  JQueryElement.prototype.fadeOut = function() {
    this.visible = false;
    return this;
  };
  JQueryElement.prototype.is = function(selector) {
    return selector === ':visible' ? this.visible : false;
  };
  JQueryElement.prototype.prop = function(name, value) {
    this.props[name] = value;
    return this;
  };
  JQueryElement.prototype.attr = function(name, value) {
    if (arguments.length === 1) {
      return this.attrs[name];
    }
    this.attrs[name] = value;
    return this;
  };
  JQueryElement.prototype.remove = function() {
    this.removed = true;
    return this;
  };
  JQueryElement.prototype.html = function(value) {
    if (arguments.length === 0) {
      return this.htmlValue;
    }
    this.htmlValue = value;
    this.childrenList = [];
    return this;
  };
  JQueryElement.prototype.val = function(value) {
    if (arguments.length === 0) {
      return String(this.value);
    }
    this.value = value;
    return this;
  };
  JQueryElement.prototype.addClass = function(className) {
    this.classes[className] = true;
    return this;
  };
  JQueryElement.prototype.removeClass = function(className) {
    delete this.classes[className];
    return this;
  };
  JQueryElement.prototype.hasClass = function(className) {
    return Boolean(this.classes[className]);
  };
  JQueryElement.prototype.switchClass = function(fromClass, toClass) {
    delete this.classes[fromClass];
    this.classes[toClass] = true;
    return this;
  };
  JQueryElement.prototype.ColorPicker = function(options) {
    this.colorPickerOptions = options;
    return this;
  };

  function jquery(markup) {
    var element = new JQueryElement(markup);
    element.length = 1;
    if (typeof markup === 'string' && markup.indexOf('id="load-input"') !== -1) {
      loadInputs.push(element);
    }
    return element;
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
  jquery.isNumeric = function(value) {
    return !isNaN(parseFloat(value)) && isFinite(value);
  };

  var defaultPlotlyConfig = {
    COMBINED_MDL_COLOR: '#ff0000',
  };
  var gaEvents = [];
  var loadInputs = [];
  var savedFiles = [];
  var copiedText = [];
  var errors = [];
  var messages = [];
  var lastBlob = null;
  function Blob(parts, options) {
    this.parts = parts;
    this.options = options;
    lastBlob = this;
  }
  var context = {
    $: jquery,
    jQuery: jquery,
    Blob: Blob,
    FileReader: function() {
      this.readAsText = function(file) {
        this.result = file.contents;
        if (this.onload) {
          this.onload({target: {result: file.contents}});
        }
      };
    },
    URL: {
      createObjectURL: function(file) {
        return 'blob://' + file.parts.join('');
      },
    },
    document: {
      createElement: function(tagName) {
        return {
          tagName: tagName,
          click: function() {
            savedFiles.push({
              filename: this.download,
              content: lastBlob ? lastBlob.parts.join('') : null,
            });
          },
        };
      },
    },
    gaTracker: {
      events: gaEvents,
      sendEvent: function() {
        gaEvents.push(Array.prototype.slice.call(arguments));
      },
    },
    getColorPicker: function(id, color, callback) {
      var picker = new JQueryElement('colorPicker:' + id);
      picker.length = 1;
      picker.color = color;
      picker.callback = callback;
      return picker;
    },
    getInputFloatValue: function(input, defaultValue) {
      var value = parseFloat(input.val());
      return isNaN(value) ? defaultValue : value;
    },
    getRandomColor: function() {
      return '#123456';
    },
    getTabForSelector: function() {
      return {
        getDefaultPlotlyConfig: function() {
          return defaultPlotlyConfig;
        },
      };
    },
    logMessages: [],
    log: function(message) {
      context.logMessages.push(message);
    },
    navigator: {},
    setVisibility: function(element, visible) {
      if (visible) {
        element.show();
      } else {
        element.hide();
      }
    },
    showError: function(message) {
      errors.push(message);
    },
    showMsg: function(title, text) {
      messages.push({title: title, text: text});
    },
  };
  context.window = {
    daveElectron: {
      copyToClipboard: function(text) {
        copiedText.push(text);
      },
    },
  };

  vm.runInNewContext(source, context, {filename: 'frontend_model_selector_runtime'});
  context.copiedText = copiedText;
  context.defaultPlotlyConfig = defaultPlotlyConfig;
  context.errors = errors;
  context.JQueryElement = JQueryElement;
  context.loadInputs = loadInputs;
  context.messages = messages;
  context.savedFiles = savedFiles;
  return context;
}


function makeSelector(harness, counters) {
  var state = counters || {changed: 0, fit: 0, bootstrap: 0, bayesian: 0};
  var selector = new harness.ModelSelector(
    'fit.selector',
    function() {
      state.changed += 1;
    },
    function() {
      state.fit += 1;
    },
    function() {
      state.bootstrap += 1;
    },
    function() {
      state.bayesian += 1;
    },
    'obs-01.evt'
  );
  selector.__state = state;
  return selector;
}


function assertModel(model, type, color) {
  assert.strictEqual(model.type, type);
  assert.strictEqual(model.color, color);
}


function testModelSelectorCreatesModelsAndExportsVisibleModels() {
  var harness = loadModelSelectorHarness();
  var selector = makeSelector(harness);

  selector.addModel(selector.getModelFromDaveModel({type: 'Const', color: '#111111'}));
  selector.addModel(selector.getModelFromDaveModel({type: 'Gaussian', color: '#222222'}));

  assert.strictEqual(selector.id, 'fitselector');
  assert.strictEqual(selector.filename, 'obs01evt');
  assert.strictEqual(selector.models.length, 2);
  assert.strictEqual(selector.$html.find('.fitBtn').visible, true);
  assertModel(selector.models[0], 'Const', '#111111');
  assertModel(selector.models[1], 'Gaussian', '#222222');

  var models = selector.getModels(false);
  assert.strictEqual(models.length, 2);
  assert.strictEqual(models[0].amplitude, 5.0);
  assert.strictEqual(models[1].mean, 1.0);
  assert.strictEqual(selector.$html.find('.actionsContainer').visible, true);
  assert.strictEqual(selector.$html.find('.btnSave').props.disabled, false);

  selector.models[1].visible = false;
  assert.strictEqual(selector.getModels(false).length, 1);
}


function testModelSelectorLoadsDaveModelsWithFixedParameters() {
  var harness = loadModelSelectorHarness();
  var selector = makeSelector(harness);

  selector.setModels([
    {
      type: 'PowerLaw',
      color: '#abcdef',
      amplitude: 3,
      x_0: 2,
      alpha: 1.5,
      fixed: ['alpha'],
    },
  ]);

  assert.strictEqual(selector.models.length, 1);
  assert.strictEqual(selector.models[0].type, 'PowerLaw');
  assert.strictEqual(selector.models[0].amplitude, 3);
  assert.strictEqual(selector.models[0].isFixedParam('alpha'), true);
  assert.strictEqual(selector.getModels(false)[0].fixed[0], 'alpha');
}


function testModelSelectorEstimationApplyAndConfigRoundTrip() {
  var harness = loadModelSelectorHarness();
  var selector = makeSelector(harness);

  selector.setModels([
    {type: 'Const', color: '#111111', amplitude: 5},
    {type: 'Gaussian', color: '#222222', amplitude: 6, mean: 1, stddev: 0.5},
  ]);
  selector.setEstimation([
    {name: 'amplitude_0', opt: 7, err: 0.1},
    {name: 'amplitude_1', opt: 8, err: 0.2},
    {name: 'mean_1', opt: 2, err: 0.3},
    {name: 'stddev_1', opt: 0.7, err: 0.4},
  ], true);

  assert.strictEqual(selector.$html.find('.applyBtn').visible, true);
  assert.strictEqual(selector.getModels(true).length, 2);
  assert.strictEqual(selector.getModels(true)[0].amplitude, 7);
  selector.applyAllEstimations();
  assert.strictEqual(selector.models[0].amplitude, 7);
  assert.strictEqual(selector.models[1].mean, 2);
  assert.strictEqual(selector.$html.find('.parEstBtn').visible, true);

  var config = selector.getConfig();
  assert.strictEqual(config.models.length, 2);
  assert.strictEqual(config.applyBtnVisible, true);
  assert.strictEqual(config.parEstBtnVisible, true);

  var restored = makeSelector(harness);
  restored.setConfig(config, false);
  assert.strictEqual(restored.models.length, 2);
  assert.strictEqual(restored.$html.find('.applyBtn').visible, true);
  assert.strictEqual(restored.$html.find('.parEstBtn').visible, true);
}


function testModelSelectorClearSaveLoadCopyAndCallbacks() {
  var harness = loadModelSelectorHarness();
  var selector = makeSelector(harness);

  selector.addModel(selector.getModelFromDaveModel({type: 'Lorentz', color: '#333333'}));
  selector.saveModels();
  assert.strictEqual(harness.savedFiles[0].filename, 'obs01evt_models.mdl');
  assert.strictEqual(JSON.parse(harness.savedFiles[0].content)[0].type, 'Lorentz');

  selector.$html.find('.btnCopy').triggerClick();
  assert.strictEqual(harness.copiedText[0].indexOf('\\begin{tabular}'), 0);
  assert.strictEqual(harness.copiedText[0].indexOf('Lorentz 0 amplitude') > -1, true);

  selector.loadModels();
  assert.strictEqual(harness.loadInputs.length, 1);
  assert.strictEqual(harness.loadInputs[0].clicked, true);
  harness.loadInputs[0].events.change({
    target: {
      files: [{
        name: 'models.mdl',
        contents: JSON.stringify([{type: 'BrokenPowerLaw', color: '#444444'}]),
      }],
    },
  });
  assert.strictEqual(selector.models.length, 1);
  assert.strictEqual(selector.models[0].type, 'BrokenPowerLaw');

  selector.$html.find('.fitBtn').triggerClick();
  selector.$html.find('.bayesianParEstBtn').triggerClick();
  selector.$html.find('.bootstrapBtn').triggerClick();
  assert.strictEqual(selector.__state.fit, 1);
  assert.strictEqual(selector.__state.bayesian, 1);
  assert.strictEqual(selector.__state.bootstrap, 1);

  selector.clearModels();
  assert.strictEqual(selector.models.length, 0);
  assert.strictEqual(selector.$html.find('.actionsContainer').visible, false);
}


function testModelSelectorHistoryUndoAndReset() {
  var harness = loadModelSelectorHarness();
  var selector = makeSelector(harness);

  selector.addModel(selector.getModelFromDaveModel({type: 'Const', color: '#111111'}));
  selector.addModel(selector.getModelFromDaveModel({type: 'Gaussian', color: '#222222'}));
  assert.strictEqual(selector.models.length, 2);

  selector.historyManager.undoHistory();
  assert.strictEqual(selector.models.length, 1);
  assert.strictEqual(selector.models[0].type, 'Const');

  selector.addModel(selector.getModelFromDaveModel({type: 'Lorentz', color: '#333333'}));
  selector.historyManager.resetHistory();
  assert.strictEqual(selector.models.length, 0);
  assert.strictEqual(selector.historyManager.prevAction.models.length, 0);
}


function testModelSelectorRejectsUnsupportedLoadedModels() {
  var harness = loadModelSelectorHarness();
  var selector = makeSelector(harness);

  selector.setModels([{type: 'Unknown', color: '#000000'}]);

  assert.strictEqual(harness.errors[0], "Can't import models");
  assert.strictEqual(selector.models.length, 0);
}


testModelSelectorCreatesModelsAndExportsVisibleModels();
testModelSelectorLoadsDaveModelsWithFixedParameters();
testModelSelectorEstimationApplyAndConfigRoundTrip();
testModelSelectorClearSaveLoadCopyAndCallbacks();
testModelSelectorHistoryUndoAndReset();
testModelSelectorRejectsUnsupportedLoadedModels();

console.log('frontend_model_selector_runtime tests passed');
