var assert = require('assert');
var fs = require('fs');
var path = require('path');

var Package = require('../package.json');
var Shrinkwrap = require('../npm-shrinkwrap.json');


function walkJavaScriptFiles(directoryPath, files) {
  fs.readdirSync(directoryPath).forEach(function(name) {
    var filePath = path.join(directoryPath, name);
    var stat = fs.statSync(filePath);
    if (stat.isDirectory()) {
      if (name !== 'node_modules') {
        walkJavaScriptFiles(filePath, files);
      }
      return;
    }
    if (/\.js$/.test(name)) {
      files.push(filePath);
    }
  });
}


function testNoDeprecatedRequestDirectDependencies() {
  var dependencies = Package.dependencies || {};
  var devDependencies = Package.devDependencies || {};

  assert.strictEqual(dependencies.request, undefined);
  assert.strictEqual(dependencies['request-promise'], undefined);
  assert.strictEqual(devDependencies.request, undefined);
  assert.strictEqual(devDependencies['request-promise'], undefined);
}


function testFirstPartyCodeDoesNotRequireDeprecatedRequestPackages() {
  var rootDir = path.join(__dirname, '..');
  var files = [];
  walkJavaScriptFiles(rootDir, files);

  files.forEach(function(filePath) {
    var source = fs.readFileSync(filePath, 'utf8');
    assert.strictEqual(
      /require\(['"]request(?:-promise)?['"]\)/.test(source),
      false,
      path.relative(rootDir, filePath) + ' must not require request or request-promise'
    );
  });
}


function testShrinkwrapTracksDirectDependencyVersions() {
  var dependencies = Package.dependencies || {};
  var devDependencies = Package.devDependencies || {};
  var shrinkwrapDependencies = Shrinkwrap.dependencies || {};

  assert.strictEqual(Shrinkwrap.name, Package.name);
  assert.strictEqual(Shrinkwrap.version, Package.version);

  Object.keys(dependencies).forEach(function(name) {
    assert.ok(
      shrinkwrapDependencies[name],
      name + ' must be locked in npm-shrinkwrap.json'
    );
    assert.strictEqual(
      shrinkwrapDependencies[name].version,
      dependencies[name],
      name + ' lockfile version must match package.json dependencies'
    );
  });

  Object.keys(devDependencies).forEach(function(name) {
    assert.ok(
      shrinkwrapDependencies[name],
      name + ' must be locked in npm-shrinkwrap.json'
    );
    assert.strictEqual(
      shrinkwrapDependencies[name].version,
      devDependencies[name],
      name + ' lockfile version must match package.json devDependencies'
    );
    assert.strictEqual(
      shrinkwrapDependencies[name].dev,
      true,
      name + ' must remain marked as a dev dependency in npm-shrinkwrap.json'
    );
  });
}


testNoDeprecatedRequestDirectDependencies();
testFirstPartyCodeDoesNotRequireDeprecatedRequestPackages();
testShrinkwrapTracksDirectDependencyVersions();

console.log('electron_dependency_contract tests passed');
