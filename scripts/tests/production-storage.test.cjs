const test = require('node:test');
const assert = require('node:assert/strict');
const {assertDDriveOutputs, projectStoragePaths} = require('../production-storage.cjs');

test('new media, review and temporary outputs all use the D production root', () => {
  const paths = projectStoragePaths('storage-check', 'v1');
  assert.equal(paths.root, 'D:\\YamyamProduction\\storage-check\\v1');
  assert.equal(Object.keys(paths).length, 7);
  for (const value of Object.values(paths)) assert.match(value, /^D:\\YamyamProduction\\/);
});
test('existing repository output roots on D are retained', () => {
  assert.deepEqual(assertDDriveOutputs(['D:/Github/VideoEditing/output']), ['D:\\Github\\VideoEditing\\output']);
});
test('C, relative, drive-relative and network destinations are rejected', () => {
  for (const value of ['C:/Users/1/Videos/out', 'output', 'D:output', '\\\\server\\share\\out']) {
    assert.throws(() => assertDDriveOutputs([value]), /absolute D-drive/);
  }
  assert.throws(() => assertDDriveOutputs([]), /explicit output paths/);
});
test('project names cannot escape the assigned output root', () => {
  for (const value of ['../other', '..', 'x/y', 'C:', '']) {
    assert.throws(() => projectStoragePaths(value, 'v1'), /safe single directory/);
    assert.throws(() => projectStoragePaths('video', value), /safe single directory/);
  }
});
