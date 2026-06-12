var assert = require('assert');
var fs = require('fs');
var path = require('path');
var vm = require('vm');


var scriptRoot = path.join(__dirname, '../../../resources/static/scripts');
var scriptPaths = [
  path.join(scriptRoot, 'common.js'),
  path.join(scriptRoot, 'historyManager.js'),
  path.join(scriptRoot, 'infoPanel.js'),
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
    target[key] = cloneValue(source[key]);
  });
  return target;
}


function loadInfoHistoryHarness() {
  var source = scriptPaths.map(function(filePath) {
    return fs.readFileSync(filePath, 'utf8');
  }).join('\n') + [
    '',
    'this.HistoryManager = HistoryManager;',
    'this.InfoPanel = InfoPanel;',
  ].join('\n');

  function JQueryElement(markup) {
    this.markup = markup || '';
    this.childrenList = [];
    this.classes = {};
    this.events = {};
    this.visible = true;
    this.htmlValue = '';
  }

  JQueryElement.prototype.find = function(selector) {
    if (!this.findResults) {
      this.findResults = {};
    }
    if (!this.findResults[selector]) {
      this.findResults[selector] = new JQueryElement(selector);
    }
    return this.findResults[selector];
  };
  JQueryElement.prototype.append = function(value) {
    this.childrenList.push(value);
    return this;
  };
  JQueryElement.prototype.click = function(callback) {
    this.events.click = callback;
    return this;
  };
  JQueryElement.prototype.triggerClick = function() {
    if (this.events.click) {
      this.events.click({target: this});
    }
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
  JQueryElement.prototype.html = function(value) {
    if (arguments.length === 0) {
      return this.htmlValue;
    }
    this.htmlValue = value;
    this.childrenList = [];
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

  function jquery(markup) {
    return new JQueryElement(markup);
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

  var logMessages = [];
  var context = {
    $: jquery,
    jQuery: jquery,
    gaTracker: {
      events: [],
      sendEvent: function() {
        this.events.push(Array.prototype.slice.call(arguments));
      },
    },
    logMessages: logMessages,
    log: function(message) {
      logMessages.push(message);
    },
  };

  vm.runInNewContext(source, context, {filename: 'frontend_info_history_runtime'});
  context.JQueryElement = JQueryElement;
  return context;
}


function htmlContains(element, text) {
  if (typeof element === 'string') {
    return element.indexOf(text) !== -1;
  }
  return element.markup.indexOf(text) !== -1 || element.htmlValue.indexOf(text) !== -1;
}


function testHistoryManagerClonesActionsAndAppliesUndo() {
  var harness = loadInfoHistoryHarness();
  var applied = [];
  var manager = new harness.HistoryManager(function(action) {
    applied.push(cloneValue(action));
  });
  var first = {name: 'load', config: {filename: 'a.evt'}};
  var second = {name: 'filter', config: {from: 1, to: 2}};

  manager.addToHistory(first);
  first.config.filename = 'mutated.evt';
  manager.addToHistory(second);
  second.config.from = 99;
  manager.undoHistory();

  assert.strictEqual(applied.length, 1);
  assert.strictEqual(applied[0].name, 'load');
  assert.strictEqual(applied[0].config.filename, 'a.evt');
  assert.strictEqual(manager.prevAction.config.filename, 'a.evt');
}


function testHistoryManagerResetAppliesInitialStateAndRebuildsHistory() {
  var harness = loadInfoHistoryHarness();
  var applied = [];
  var manager = new harness.HistoryManager(function(action) {
    applied.push(cloneValue(action));
  });

  manager.addToHistory({name: 'initial', config: {binSize: 0.1}});
  manager.addToHistory({name: 'filtered', config: {binSize: 1.0}});
  manager.addToHistory({name: 'styled', config: {binSize: 2.0}});
  manager.resetHistory();

  assert.strictEqual(applied.length, 1);
  assert.strictEqual(applied[0].name, 'initial');
  assert.strictEqual(manager.actionsHistory.length, 0);
  assert.strictEqual(manager.prevAction.name, 'initial');
}


function testInfoPanelRendersDefaultHeaderTagsSorted() {
  var harness = loadInfoHistoryHarness();
  var toolbar = new harness.JQueryElement('.toolbar');
  var panel = new harness.InfoPanel(
    'srcInfo',
    'Source',
    {
      TELESCOP: 'NuSTAR',
      OBJECT: 'Crab',
      CUSTOM: 'hidden by default',
      TSTOP: 120,
    },
    {
      TELESCOP: 'Mission',
      OBJECT: 'Target',
      CUSTOM: 'Custom value',
      TSTOP: 'Stop time',
    },
    toolbar
  );

  assert.strictEqual(panel.container.childrenList.length, 3);
  assert.strictEqual(htmlContains(panel.container.childrenList[0], 'OBJECT'), true);
  assert.strictEqual(htmlContains(panel.container.childrenList[1], 'TELESCOP'), true);
  assert.strictEqual(htmlContains(panel.container.childrenList[2], 'TSTOP'), true);
  assert.strictEqual(htmlContains(panel.container.childrenList[0], 'Crab'), true);
  assert.strictEqual(htmlContains(panel.container.childrenList[0], 'Target'), true);
  assert.strictEqual(toolbar.childrenList.length, 1);
  assert.strictEqual(panel.isVisible, true);
}


function testInfoPanelShowHideAndToolbarButtonState() {
  var harness = loadInfoHistoryHarness();
  var toolbar = new harness.JQueryElement('.toolbar');
  var panel = new harness.InfoPanel(
    'srcInfo',
    'Source',
    {OBJECT: 'Crab'},
    {OBJECT: 'Target'},
    toolbar
  );

  panel.hide();
  assert.strictEqual(panel.isVisible, false);
  assert.strictEqual(panel.$html.visible, false);
  assert.strictEqual(panel.btnShow.hasClass('plotHidden'), true);
  assert.strictEqual(panel.btnShow.find('i').classes['fa-eye-slash'], true);

  panel.show();
  assert.strictEqual(panel.isVisible, true);
  assert.strictEqual(panel.$html.visible, true);
  assert.strictEqual(panel.btnShow.hasClass('plotHidden'), false);
  assert.strictEqual(panel.btnShow.find('i').classes['fa-eye'], true);
}


function testInfoPanelShowAllTogglesCustomHeaderRows() {
  var harness = loadInfoHistoryHarness();
  var toolbar = new harness.JQueryElement('.toolbar');
  var panel = new harness.InfoPanel(
    'srcInfo',
    'Source',
    {OBJECT: 'Crab', Z_CUSTOM: 'visible only on show all'},
    {OBJECT: 'Target', Z_CUSTOM: 'Custom value'},
    toolbar
  );

  assert.strictEqual(panel.container.childrenList.length, 1);
  panel.btnShowAll.triggerClick();

  assert.strictEqual(panel.showAll, true);
  assert.strictEqual(panel.btnShowAll.find('i').classes['fa-minus-square-o'], true);
  assert.strictEqual(panel.container.childrenList.length, 2);
  assert.strictEqual(htmlContains(panel.container.childrenList[1], 'Z_CUSTOM'), true);
  assert.strictEqual(harness.gaTracker.events[harness.gaTracker.events.length - 1][1], 'ShowAll');

  panel.btnShowAll.triggerClick();
  assert.strictEqual(panel.showAll, false);
  assert.strictEqual(panel.btnShowAll.find('i').classes['fa-plus-square-o'], true);
  assert.strictEqual(panel.container.childrenList.length, 1);
}


function testInfoPanelWithoutToolbarHidesControlsAndShowsFallback() {
  var harness = loadInfoHistoryHarness();
  var panel = new harness.InfoPanel(
    'emptyInfo',
    'Empty',
    {CUSTOM: 'not default'},
    {CUSTOM: 'Custom value'},
    null
  );

  assert.strictEqual(panel.$html.find('.btnHide').visible, false);
  assert.strictEqual(panel.$html.find('.btnShowAll').visible, false);
  assert.strictEqual(panel.container.childrenList.length, 1);
  assert.strictEqual(htmlContains(panel.container.childrenList[0], 'No default header tags found!'), true);
}


testHistoryManagerClonesActionsAndAppliesUndo();
testHistoryManagerResetAppliesInitialStateAndRebuildsHistory();
testInfoPanelRendersDefaultHeaderTagsSorted();
testInfoPanelShowHideAndToolbarButtonState();
testInfoPanelShowAllTogglesCustomHeaderRows();
testInfoPanelWithoutToolbarHidesControlsAndShowsFallback();

console.log('frontend_info_history_runtime tests passed');
