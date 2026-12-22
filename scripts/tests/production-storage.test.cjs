const test = require('node:test');
const assert = require('node:assert/strict');
const {assertDDriveOutputs, projectStoragePaths, productionJobSettings} = require('../production-storage.cjs');

test('new media, review and temporary outputs all use the E production root', () => {
  const paths = projectStoragePaths('storage-check', 'v1');
  assert.equal(paths.root, 'E:\\YamyamProduction\\storage-check\\v1');
  assert.equal(Object.keys(paths).length, 8);
  for (const value of Object.values(paths)) assert.match(value, /^E:\\YamyamProduction\\/);
});

test('job cache overrides leave the current process and model/source locations untouched', () => {
  const before = {...process.env};
  const job = productionJobSettings('storage-check', 'v2');
  assert.equal(job.environment.TEMP, job.paths.temp);
  assert.equal(job.environment.TMP, job.paths.temp);
  assert.equal(job.environment.TMPDIR, job.paths.temp);
  assert.equal(job.environment.BEE_CACHE_DIRECTORY, job.paths.cache+'\\unity-bee');
  assert.equal(job.unityGiCache, job.paths.cache+'\\unity-gi');
  assertDDriveOutputs([...Object.values(job.environment), job.unityGiCache]);
  assert.deepEqual({...process.env}, before);
  for (const name of ['USERPROFILE', 'LOCALAPPDATA', 'APPDATA', 'XDG_CACHE_HOME', 'HF_HOME', 'TORCH_HOME']) {
    assert.equal(Object.hasOwn(job.environment, name), false);
  }
  assert.notEqual(job.environment.MPLCONFIGDIR, productionJobSettings('storage-check', 'v3').environment.MPLCONFIGDIR);
});
test('existing repository output roots on D are retained', () => {
  assert.deepEqual(assertDDriveOutputs(['D:/Github/VideoEditing/output']), ['D:\\Github\\VideoEditing\\output']);
});
test('C, relative, drive-relative and network destinations are rejected', () => {
  for (const value of ['C:/Users/1/Videos/out', 'output', 'D:output', '\\\\server\\share\\out']) {
    assert.throws(() => assertDDriveOutputs([value]), /absolute E\/D-drive/);
  }
  assert.throws(() => assertDDriveOutputs([]), /explicit output paths/);
});
test('project names cannot escape the assigned output root', () => {
  for (const value of ['../other', '..', 'x/y', 'C:', '']) {
    assert.throws(() => projectStoragePaths(value, 'v1'), /safe single directory/);
    assert.throws(() => projectStoragePaths('video', value), /safe single directory/);
  }
});
