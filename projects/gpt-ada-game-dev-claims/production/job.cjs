// Run one production command with the E-drive job environment (same values as
// scripts/Invoke-ProductionJob.ps1), writing stdout+stderr to production/local/<log>.log.
// Usage: node projects/gpt-ada-game-dev-claims/production/job.cjs <log-name> <command> [args...]
const {execFileSync, spawnSync} = require('child_process');
const fs = require('fs'), path = require('path');
const R = path.resolve(__dirname, '../../..');
const s = JSON.parse(execFileSync('node', ['scripts/production-storage.cjs', '--job', 'gpt-ada-game-dev-claims', 'v1'], {cwd: R, encoding: 'utf8'}));
for (const d of s.directories) fs.mkdirSync(d, {recursive: true});
execFileSync('node', ['scripts/production-storage.cjs', ...s.directories], {cwd: R, stdio: 'ignore'});
const [log, cmd, ...args] = process.argv.slice(2);
const out = fs.openSync(path.join(R, 'projects/gpt-ada-game-dev-claims/production/local', log + '.log'), 'w');
const r = spawnSync(cmd, args, {cwd: R, env: {...process.env, ...s.environment, PYTHONIOENCODING: 'utf-8'}, stdio: ['ignore', out, out]});
process.exit(r.status === null ? 1 : r.status);
