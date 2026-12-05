const http = require('node:http');
const fs = require('node:fs');
const path = require('node:path');
const {deliveryRoot} = JSON.parse(fs.readFileSync(path.join(__dirname, 'revision.json'), 'utf8'));
const root = path.resolve(deliveryRoot);
const port = Number(process.argv[2] || 9306);
const types = {'.html':'text/html; charset=utf-8','.mp4':'video/mp4','.srt':'text/plain; charset=utf-8'};
http.createServer((req,res) => {
  if (!['GET','HEAD'].includes(req.method)) {res.writeHead(405).end();return;}
  let name;
  try { name = decodeURIComponent(new URL(req.url, 'http://localhost').pathname); } catch {res.writeHead(400).end();return;}
  if (name.endsWith('/')) name += 'index.html';
  if (!/^\/(?:index\.html|DS(?:0[1-9]|1[0-8])\/(?:index\.html|DS(?:0[1-9]|1[0-8])\.(?:captioned\.mp4|clean\.mp4|ko\.srt|en\.srt)))$/.test(name)) {res.writeHead(404).end();return;}
  const file = path.resolve(root, '.' + name);
  if (!file.startsWith(root+path.sep) || !fs.existsSync(file)) {res.writeHead(404).end();return;}
  const size = fs.statSync(file).size;
  let start=0,end=size-1,code=200;
  if(req.headers.range) {
    const m=/^bytes=(\d+)-(\d*)$/.exec(req.headers.range);
    if(!m){res.writeHead(416).end();return;}
    start=Number(m[1]);end=m[2]?Math.min(size-1,Number(m[2])):size-1;
    if(start>end){res.writeHead(416,{'Content-Range':`bytes */${size}`}).end();return;}
    code=206;res.setHeader('Content-Range',`bytes ${start}-${end}/${size}`);
  }
  res.writeHead(code,{'Content-Type':types[path.extname(file)],'Content-Length':end-start+1,'Accept-Ranges':'bytes','Cache-Control':'no-store'});
  if(req.method==='HEAD'){res.end();return;}
  fs.createReadStream(file,{start,end}).pipe(res);
}).listen(port,'127.0.0.1',()=>process.stdout.write(`Review: http://127.0.0.1:${port}/\n`));
