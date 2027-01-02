import * as T from 'three';
import {FBXLoader} from 'three/addons/loaders/FBXLoader.js';
import {drawPortrait} from './rig.js';
const post=(path,body='')=>fetch('/'+path,{method:'POST',body}).then(r=>{if(!r.ok)throw Error(path)});
const jobs=await (await fetch('/list')).json();
const render=new T.WebGLRenderer({antialias:true,alpha:true,preserveDrawingBuffer:true});
render.setSize(1280,1280,false);
const gl=render.getContext(),info=gl.getExtension('WEBGL_debug_renderer_info');
const card=info?gl.getParameter(info.UNMASKED_RENDERER_WEBGL):'';
await post('log',card);
if (!card.includes('SwiftShader'))throw Error('requires software renderer');
let lofi;
async function hero({angle=0,clay=false,albedo=false,head=false}){
    if(!lofi){
        const reader=new FBXLoader();
        reader.manager=new T.LoadingManager();
        reader.manager.setURLModifier(u=>u.endsWith('hero.fbx')?u:'/diffuse.png');
        const fbx=await reader.loadAsync('/hero.fbx');
        const map=await new T.TextureLoader().loadAsync('/diffuse.png');
        map.colorSpace=T.SRGBColorSpace;
        const pose=new T.AnimationMixer(fbx);
        if(fbx.animations.length)pose.clipAction(fbx.animations[0]).play();
        pose.setTime(.2);
        fbx.updateMatrixWorld(true);
        const box=new T.Box3().setFromObject(fbx,true),ctr=box.getCenter(new T.Vector3());
        const scale=3.15/(box.max.y-box.min.y);
        const group=new T.Group(); group.add(fbx); fbx.position.sub(ctr);group.scale.setScalar(scale);
        lofi={group,map}
        await post('log',JSON.stringify({bounds:box,clips:fbx.animations.length}));
    }
    const scene=new T.Scene(),{group,map}=lofi;
    group.traverse(o=>{if (o.isMesh) o.material=albedo?new T.MeshBasicMaterial({map}):new T.MeshStandardMaterial({map:clay?null:map,color:clay?0xffebd7:0xffffff,roughness:1,side:T.DoubleSide})});
    group.rotation.y=angle*Math.PI/180;
    scene.add(group,new T.HemisphereLight(0xfffcfa,0xffdad8,1.89));
    const light=new T.DirectionalLight(0xfff9eb,2.16);light.position.set(-3,4,4);scene.add(light);
    const m=head?.43:1.66;
    const cam=new T.OrthographicCamera(-m,m,m,-m,.01,50);
    cam.position.set(0,head?1.216:0,7);
    render.render(scene,cam)
}
let i=0
for(const [key,options] of Object.entries(jobs)){
    if(options.hero)await hero(options);
    else drawPortrait(render,options);
    await post(key,await new Promise(resolve=>render.domElement.toBlob(resolve,'image/png')));
    if(++i%50===0)await post('log',String(i)+' / '+key);
}
await post('done');
