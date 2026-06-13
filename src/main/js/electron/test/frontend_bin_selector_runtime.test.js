var assert = require('assert');
var fs = require('fs');
var path = require('path');
var vm = require('vm');


var scriptRoot = path.join(__dirname, '../../../resources/static/scripts');
var scriptPaths = [
  path.join(scriptRoot, 'common.js'),
  path.join(scriptRoot, 'config.js'),
  path.join(scriptRoot, 'htmlControls.js'),
  path.join(scriptRoot, 'selectors', 'binSelector.js'),
];


function loadBinSelectorHarness() {
  var source = scriptPaths.map(function(filePath) {
    return fs.readFileSync(filePath, 'utf8');
  }).join('\n') + [
    '',
    'this.BinSelector = BinSelector;',
    'this.getBinSelectorConfig = getBinSelectorConfig;',
  ].join('\n');

  function JQueryElement(markup) {
    this.markup = markup || '';
    this.childrenList = [];
    this.classes = {};
    this.events = {};
    this.findResults = {};
    this.removed = false;
    this.sliderState = {values: [], options: {}};
    this.visible = true;
    this.htmlValue = '';
    this.value = '';
    this.length = 1;
  }

  JQueryElement.prototype.find = function(selector) {
    if (!this.findResults[selector]) {
      this.findResults[selector] = new JQueryElement(selector);
      this.findResults[selector].length = 0;
    }
    return this.findResults[selector];
  };
  JQueryElement.prototype.first = function() {
    return this;
  };
  JQueryElement.prototype.parent = function() {
    if (!this.parentElement) {
      this.parentElement = new JQueryElement(this.markup + ':parent');
    }
    return this.parentElement;
  };
  JQueryElement.prototype.append = function(value) {
    this.childrenList.push(value);
    return this;
  };
  JQueryElement.prototype.remove = function() {
    this.removed = true;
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
  JQueryElement.prototype.on = function(eventName, callback) {
    this.events[eventName] = callback;
    return this;
  };
  JQueryElement.prototype.val = function(value) {
    if (arguments.length === 0) {
      return String(this.value);
    }
    this.value = value;
    return this;
  };
  JQueryElement.prototype.html = function(value) {
    if (arguments.length === 0) {
      return this.htmlValue;
    }
    this.htmlValue = value;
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
  JQueryElement.prototype.switchClass = function(fromClass, toClass) {
    delete this.classes[fromClass];
    this.classes[toClass] = true;
    return this;
  };
  JQueryElement.prototype.slider = function(action, optionName, value) {
    if (typeof action === 'object') {
      this.sliderState.config = action;
      this.sliderState.values = action.values.slice();
      this.sliderState.options.step = action.step;
      return this;
    }
    if (action === 'values') {
      this.sliderState.values[optionName] = value;
      return this;
    }
    if (action === 'option') {
      this.sliderState.options[optionName] = value;
      return this;
    }
    throw new Error('Unsupported slider action: ' + action);
  };

  function jquery(markup) {
    return new JQueryElement(markup);
  }
  jquery.isNumeric = function(value) {
    return !isNaN(parseFloat(value)) && isFinite(value);
  };

  var logs = [];
  var tabs = {};
  var context = {
    $: jquery,
    jQuery: jquery,
    getTabForSelector: function(id) {
      return tabs[id] || null;
    },
    log: function(message) {
      logs.push(message);
    },
  };

  vm.runInNewContext(source, context, {filename: 'frontend_bin_selector_runtime'});
  context.JQueryElement = JQueryElement;
  context.logs = logs;
  context.tabs = tabs;
  return context;
}


function findChildContaining(element, text) {
  return element.childrenList.some(function(child) {
    if (typeof child === 'string') {
      return child.indexOf(text) !== -1;
    }
    return child.markup && child.markup.indexOf(text) !== -1;
  });
}


function testGetBinSelectorConfigUsesAutoBinWhenNeeded() {
  var harness = loadBinSelectorHarness();
  var config = harness.getBinSelectorConfig({
    maxBinSize: 8,
    minBinSize: 0.01,
    totalDuration: 100,
  });

  assert.strictEqual(config.minBinSize, 0.01);
  assert.strictEqual(config.maxBinSize, 8);
  assert.strictEqual(config.step, 0.01);
  assert.strictEqual(config.binSize, 0.1);
}


function testGetBinSelectorConfigFallsBackWithoutMinimumResolution() {
  var harness = loadBinSelectorHarness();
  var config = harness.getBinSelectorConfig({
    maxBinSize: 0.5,
    minBinSize: 0,
    totalDuration: 50,
  });

  assert.strictEqual(config.minBinSize, 0.001);
  assert.strictEqual(config.maxBinSize, 0.5);
  assert.strictEqual(config.step, 0.00001);
  assert.strictEqual(config.binSize, 0.00998);
}


function testLinearBinSelectorClampsInputsAndUpdatesSlider() {
  var harness = loadBinSelectorHarness();
  var changes = 0;
  var selector = new harness.BinSelector(
    'bin.selector',
    'Bin Size',
    0.1,
    10,
    0.1,
    1,
    function() {
      changes += 1;
    },
    null,
    2,
    'linear'
  );

  assert.strictEqual(selector.id, 'binselector');
  assert.strictEqual(selector.switchBox.parent().visible, false);
  assert.strictEqual(selector.slider.sliderState.config.min, 0.1);
  assert.strictEqual(selector.slider.sliderState.config.max, 10);
  assert.strictEqual(selector.slider.sliderState.values[0], 1);

  selector.setValues(11.234);
  assert.strictEqual(selector.value, 10);
  assert.strictEqual(selector.fromInput.val(), '10');
  assert.strictEqual(selector.slider.sliderState.values[0], 10);

  selector.fromInput.val('2.349');
  selector.fromInput.events.change();
  assert.strictEqual(selector.value, 2.35);
  assert.strictEqual(changes, 1);
}


function testLogBinSelectorRatioConversionAndSlideCallback() {
  var harness = loadBinSelectorHarness();
  var changes = 0;
  var selector = new harness.BinSelector(
    'logBin',
    'Log Bin',
    0.1,
    10,
    0.1,
    0.1,
    function() {
      changes += 1;
    },
    null,
    4,
    'log'
  );

  harness.tabs.logBin = {
    toolPanel: {binSelector: selector},
    projectConfig: {
      binSize: selector.value,
      binSizeCouldHaveAliasing: function() {
        return false;
      },
    },
  };

  assert.strictEqual(selector.slider.sliderState.config.min, 0);
  assert.strictEqual(selector.slider.sliderState.config.max, harness.CONFIG.BIN_SELECTOR_LOG_SCALE_STEPS);
  selector.onSlideChanged({target: {id: 'slider-logBin'}}, {values: [500]});

  assert.strictEqual(selector.value, 0.7188);
  assert.strictEqual(changes, 1);
  assert.strictEqual(selector.slider.sliderState.values[0], selector.getRatioFromValue(0.1));
}


function testBinSelectorUpdatesProjectConfigAndAliasingWarning() {
  var harness = loadBinSelectorHarness();
  var selector = new harness.BinSelector(
    'aliasBin',
    'Alias Bin',
    0.1,
    10,
    0.1,
    1,
    function() {},
    null,
    3,
    'linear'
  );

  harness.tabs.aliasBin = {
    projectConfig: {
      binSize: selector.value,
      minBinSize: 0.1,
      binSizeCouldHaveAliasing: function() {
        return this.binSize !== this.minBinSize && this.binSize < this.minBinSize * 2;
      },
    },
  };

  selector.setValues(0.15);
  assert.strictEqual(harness.tabs.aliasBin.projectConfig.binSize, 0.15);
  assert.strictEqual(findChildContaining(selector.$html, 'Aliasing/Moir'), true);

  selector.setValues(1);
  assert.strictEqual(selector.$html.find('.btnWarn').removed, true);
}


function testBinSelectorRangeStepTitleAndEnablement() {
  var harness = loadBinSelectorHarness();
  var selector = new harness.BinSelector(
    'rangeBin',
    'Range Bin',
    0.1,
    10,
    0.1,
    1,
    function() {},
    null,
    2,
    'linear'
  );

  selector.setDisableable(true);
  assert.strictEqual(selector.switchBox.parent().visible, true);

  selector.setEnabled(true);
  assert.strictEqual(selector.enabled, true);
  assert.strictEqual(selector.container.visible, true);
  assert.strictEqual(selector.switchBox.classes['fa-minus-square'], true);

  selector.setEnabled(false);
  assert.strictEqual(selector.enabled, false);
  assert.strictEqual(selector.container.visible, false);
  assert.strictEqual(selector.switchBox.classes['fa-plus-square'], true);

  selector.setMinMaxValues(0.2, 5, 0.2, true);
  assert.strictEqual(selector.fromValue, 0.2);
  assert.strictEqual(selector.toValue, 5);
  assert.strictEqual(selector.step, 0.2);
  assert.strictEqual(selector.$html.find('h3').htmlValue.indexOf('0.2 - 5') > -1, true);

  selector.setStep(0.5);
  assert.strictEqual(selector.slider.sliderState.options.step, 0.5);

  selector.setTitle('Updated Bin');
  assert.strictEqual(selector.title, 'Updated Bin');
  assert.strictEqual(selector.$html.find('h3').htmlValue, 'Updated Bin');
}


testGetBinSelectorConfigUsesAutoBinWhenNeeded();
testGetBinSelectorConfigFallsBackWithoutMinimumResolution();
testLinearBinSelectorClampsInputsAndUpdatesSlider();
testLogBinSelectorRatioConversionAndSlideCallback();
testBinSelectorUpdatesProjectConfigAndAliasingWarning();
testBinSelectorRangeStepTitleAndEnablement();

console.log('frontend_bin_selector_runtime tests passed');
