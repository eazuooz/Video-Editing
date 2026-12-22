// New production media paths and the shared output-drive guard (E for new media; D kept for legacy/junction paths; never C).
const fs = require('node:fs');
const path = require('node:path');
const config = JSON.parse(fs.readFileSync(path.join(__dirname, '../shared/production-storage.json'), 'utf8'));

const allowedDrives = (config.allowedOutputDrives || [config.requiredOutputDrive]).map(d => d[0].toUpperCase());
const onAllowedDrive = value => /^[A-Za-z]:[\\/]/.test(value) && allowedDrives.includes(value[0].toUpperCase());

function assertDDriveOutputs(outputs) {
  if (!Array.isArray(outputs) || !outputs.length) throw Error('Provide explicit output paths.');
  return outputs.map(value => {
    if (typeof value !== 'string' || !onAllowedDrive(value)) {
      throw Error(`Production outputs must use an absolute ${allowedDrives.join('/')}-drive path; C-drive fallback is disabled.`);
    }
    const resolved = path.win32.normalize(value);
    if (process.platform === 'win32') {
      let ancestor = resolved;
      while (!fs.existsSync(ancestor)) {
        const next = path.win32.dirname(ancestor);
        if (next === ancestor) throw Error('Production drive is unavailable; do not fall back to C.');
        ancestor = next;
      }
      const physical = fs.realpathSync.native(ancestor);
      if (!onAllowedDrive(physical)) throw Error('Output resolves through a link to a drive outside the production drives.');
    }
    return resolved;
  });
}

function projectStoragePaths(slug, version) {
  for (const value of [slug, version]) {
    if (typeof value !== 'string' || !/^[a-z0-9]+(?:[-_][a-z0-9]+)*$/.test(value)) {
      throw Error('Project and version must be safe single directory names.');
    }
  }
  const root = path.win32.join(config.mediaRoot, slug, version);
  const result = {root};
  for (const name of ['work', 'captures', 'audio', 'review', 'output', 'temp', 'cache']) {
    result[name] = path.win32.join(root, name);
  }
  assertDDriveOutputs(Object.values(result));
  return result;
}

// Return explicit overrides only. Never change this process or relocate model/source inputs.
function productionJobSettings(slug, version) {
  const paths = projectStoragePaths(slug, version);
  const environment = {TEMP: paths.temp, TMP: paths.temp, TMPDIR: paths.temp};
  for (const [name, directory] of Object.entries(config.jobCacheDirectories)) {
    environment[name] = path.win32.join(paths.cache, directory);
  }
  const unityGiCache = path.win32.join(paths.cache, 'unity-gi');
  const directories = [...new Set([...Object.values(paths), ...Object.values(environment), unityGiCache])];
  assertDDriveOutputs(directories);
  return {policyId: config.jobEnvironmentPolicyId, paths, environment, unityGiCache, directories};
}

module.exports = {assertDDriveOutputs, assertProductionOutputs: assertDDriveOutputs, projectStoragePaths, productionJobSettings};
if (require.main === module) {
  const args = process.argv.slice(2);
  const result = args[0] === '--job'
    ? productionJobSettings(args[1], args[2])
    : args[0] === '--project'
    ? projectStoragePaths(args[1], args[2])
    : assertDDriveOutputs(args);
  console.log(JSON.stringify(result, null, 2));
}
