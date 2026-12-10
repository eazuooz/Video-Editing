const http=require('node:http'),fs=require('node:fs'),path=require('node:path');
const root=path.resolve(__dirname,'local/report-v1/delivery/output/gemini-live2d-wave');
const allowed=new Set(['index.html','gemini-live2d-wave.captioned.mp4','gemini-live2d-wave.clean.mp4','gemini-live2d-wave.ko.srt','gemini-live2d-wave.en.srt']);
http.createServer((req,res)=>{
 try{
  if(!['GET','HEAD'].includes(req.method)){res.writeHead(405);return res.end();}
  const name=decodeURIComponent(new URL(req.url,'http://127.0.0.1').pathname).slice(1)||'index.html';if(!allowed.has(name)){res.writeHead(404);return res.end();}
  const p=path.join(root,name),size=fs.statSync(p).size;let start=0,end=size-1,status=200;
  const headers={'Content-Type':name.endsWith('.mp4')?'video/mp4':name.endsWith('.srt')?'text/plain; charset=utf-8':'text/html; charset=utf-8','Accept-Ranges':'bytes','Cache-Control':'no-cache'};
  if(req.headers.range){const m=/^bytes=(\d*)-(\d*)$/.exec(req.headers.range);if(!m)throw Error('range');start=m[1]?Number(m[1]):Math.max(0,size-Number(m[2]));end=m[1]&&m[2]?Math.min(size-1,Number(m[2])):size-1;if(start>end||start<0||start>=size){res.writeHead(416,{'Content-Range':`bytes */${size}`});return res.end();}status=206;headers['Content-Range']=`bytes ${start}-${end}/${size}`;}
  res.writeHead(status,{...headers,'Content-Length':end-start+1});if(req.method==='HEAD')return res.end();fs.createReadStream(p,{start,end}).pipe(res);
 }catch{if(!res.headersSent)res.writeHead(404);res.end();}
}).listen(9349,'127.0.0.1',()=>console.log('http://127.0.0.1:9349/'));
