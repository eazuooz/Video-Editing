// Serve the reviewed files on this machine only. Do not expose the working directory.
const fs=require('node:fs'), path=require('node:path'), http=require('node:http');
const {slug,paths}=require('../project.json'), dir=path.dirname(paths.thumbnail);
const files=new Map([['/','index.html'],['/index.html','index.html'],['/cover.jpg','cover.jpg']]);
for (const suffix of ['captioned.mp4','clean.mp4','ko.srt','en.srt']) {
  const name=slug+'.'+suffix;
  files.set('/'+name,name);
}
for (const name of ['script.txt','description.txt','Pixelcore-LICENSE.txt']) files.set('/'+name,name);
const types={'.txt':'text/plain; charset=utf-8','.html':'text/html; charset=utf-8','.jpg':'image/jpeg','.mp4':'video/mp4','.srt':'application/x-subrip'};
const server=http.createServer((req,res)=>{
  const name=files.get(req.url.split('?')[0]);
  if (!name||!['GET','HEAD'].includes(req.method)) return res.writeHead(404).end();
  const file=path.join(dir,name), stat=fs.lstatSync(file,{throwIfNoEntry:false});
  if(!stat?.isFile())return res.writeHead(404).end();
  const size=stat.size, range=req.headers.range;
  let start=0,end=size-1;
  if(range){
    const m=/^bytes=(\d*)-(\d*)$/.exec(range);
    if(!m||!(m[1]||m[2]))return res.writeHead(416,{'Content-Range':'bytes */'+size}).end();
    if(m[1]){start=+m[1];if(m[2]) end=Math.min(end,+m[2]);}
    else start=Math.max(0,size-Number(m[2]));
    if(start>end)return res.writeHead(416,{'Content-Range':'bytes */'+size}).end();
    res.setHeader('Content-Range','bytes '+start+'-'+end+'/'+size);
  }
  res.writeHead(range?206:200,{'Content-Type':types[path.extname(name)],'Content-Length':end-start+1,
    'Accept-Ranges':'bytes','Cache-Control':'no-cache','X-Content-Type-Options':'nosniff'});
  if(req.method==='HEAD')return res.end();
  const stream=fs.createReadStream(file,{start,end});
  stream.on('error',()=>res.destroy()).pipe(res);
  res.on('close',()=>stream.destroy());
});
server.listen(9365,'127.0.0.1');
