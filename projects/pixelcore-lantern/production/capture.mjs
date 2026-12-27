// Use the pinned Pixelcore project preview renderer. No browser, GPU or external page.
import path from 'node:path';
import fs from 'node:fs';
import {pathToFileURL} from 'node:url';
const root=path.dirname(process.env.TEMP);
const name=process.argv[2], count=Number(process.argv[3]||1);
const pg=path.join(root,'work',name,'main.js');
const mod=path.join(root,'work','px','skills','pixelcore','scripts');
const {drawPage}=await import(pathToFileURL(path.join(mod,'preview.mjs')));
const {encodePNG}=await import(pathToFileURL(path.join(mod,'lib','png.mjs')));
const dst=path.join(root,'captures',name);
fs.mkdirSync(dst,{recursive:true});
const scene=await drawPage(pg,{timeout:3600});
try{
 const start=Date.now();
 for(let f=0;f<count;f++){
   await scene.frame({to:f*2});
   const file=path.join(dst,String(f).padStart(4,'0')+'.png');
   if(!fs.existsSync(file)) fs.writeFileSync(file,encodePNG(scene.view('final')));
   if(f%60===0){
      for(const v of ['depth','albedo','light']) fs.writeFileSync(path.join(dst,v+f+'.png'),encodePNG(scene.view(v)));
      console.log(name,f,Date.now()-start);
   }
 }
}finally{await scene.stop()}
