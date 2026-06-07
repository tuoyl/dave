function buildElectronEnv(baseEnv) {
  var source = baseEnv || process.env;
  var env = {};
  Object.keys(source).forEach(function(key) {
    env[key] = source[key];
  });
  delete env.ELECTRON_RUN_AS_NODE;
  return env;
}


module.exports = {
  buildElectronEnv: buildElectronEnv
};
