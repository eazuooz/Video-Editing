// New production media paths and the shared D-drive output guard.
const fs = require('node:fs');
const path = require('node:path');
const config = JSON.parse(fs.readFileSync(path.join(__dirname, '../shared/production-storage.json'), 'utf8'));

function assertDDriveOutputs(outputs) {
  if (!Array.isArray(outputs) || !outputs.length) throw Error('Provide explicit output paths.');
  return outputs.map(value => {
    if (typeof value !== 'string' || !/^[dD]:[\\/]/.test(value)) {
      throw Error('Production outputs must use an absolute D-drive path; C-drive fallback is disabled.');
    }
    const resolved = path.win32.normalize(value);
    if (path.win32.parse(resolved).root.toUpperCase() !== config.requiredOutputDrive.toUpperCase() + '\\') {
      throw Error('Unexpected output drive.');
    }
    if (process.platform === 'win32') {
      let ancestor = resolved;
      while (!fs.existsSync(ancestor)) {
        const next = path.win32.dirname(ancestor);
        if (next === ancestor) throw Error('D drive is unavailable; do not fall back to C.');
        ancestor = next;
      }
      const physical = fs.realpathSync.native(ancestor);
      if (!/^[dD]:[\\/]/.test(physical)) throw Error('Output resolves through a link to another drive.');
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
  for (const name of ['work', 'captures', 'audio', 'review', 'output', 'temp']) {
    result[name] = path.win32.join(root, name);
  }
  assertDDriveOutputs(Object.values(result));
  return result;
}

module.exports = {assertDDriveOutputs, projectStoragePaths};
if (require.main === module) {
  const args = process.argv.slice(2);
  const result = args[0] === '--project'
    ? projectStoragePaths(args[1], args[2])
    : assertDDriveOutputs(args);
  console.log(JSON.stringify(result, null, 2));
}
