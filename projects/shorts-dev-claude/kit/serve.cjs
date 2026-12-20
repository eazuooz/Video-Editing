// Read-only local server for the comparison page. Serves only the two output folders and the page itself,
// on 127.0.0.1, with byte-range support so the videos can be scrubbed.
const http = require('http'), fs = require('fs'), path = require('path');
const ROOT = 'D:/YamyamProduction', PORT = Number(process.env.PORT || 4317);
const ALLOW = ['/shorts-dev-claude/v1/review/compare/', '/shorts-dev-claude/v1/output/', '/shorts-dev-catalog/v1/output/'];
const TYPES = { '.html': 'text/html; charset=utf-8', '.mp4': 'video/mp4', '.jpg': 'image/jpeg', '.json': 'application/json; charset=utf-8', '.srt': 'text/plain; charset=utf-8', '.txt': 'text/plain; charset=utf-8' };
http.createServer((req, res) => {
  let p; try { p = path.posix.normalize(decodeURIComponent(req.url.split('?')[0])); } catch { res.writeHead(400); return res.end(); }
  if (p === '/') { res.writeHead(302, { Location: '/shorts-dev-claude/v1/review/compare/index.html' }); return res.end(); }
  if ((req.method !== 'GET' && req.method !== 'HEAD') || !ALLOW.some(a => p.startsWith(a))) { res.writeHead(403); return res.end('forbidden'); }
  const f = path.join(ROOT, p);
  fs.stat(f, (e, st) => {
    if (e || !st.isFile()) { res.writeHead(404); return res.end('not found'); }
    const h = { 'Content-Type': TYPES[path.extname(f).toLowerCase()] || 'application/octet-stream', 'Accept-Ranges': 'bytes', 'Cache-Control': 'no-store' };
    const r = /^bytes=(\d*)-(\d*)$/.exec(req.headers.range || '');
    if (r && (r[1] !== '' || r[2] !== '')) {
      let a = r[1] === '' ? Math.max(st.size - Number(r[2]), 0) : Number(r[1]), b = r[1] !== '' && r[2] !== '' ? Math.min(Number(r[2]), st.size - 1) : st.size - 1;
      if (a > b || a >= st.size) { res.writeHead(416, { 'Content-Range': `bytes */${st.size}` }); return res.end(); }
      res.writeHead(206, { ...h, 'Content-Range': `bytes ${a}-${b}/${st.size}`, 'Content-Length': b - a + 1 });
      return req.method === 'HEAD' ? res.end() : fs.createReadStream(f, { start: a, end: b }).pipe(res);
    }
    res.writeHead(200, { ...h, 'Content-Length': st.size });
    return req.method === 'HEAD' ? res.end() : fs.createReadStream(f).pipe(res);
  });
}).listen(PORT, '127.0.0.1', () => console.log(`compare page: http://localhost:${PORT}/`));
