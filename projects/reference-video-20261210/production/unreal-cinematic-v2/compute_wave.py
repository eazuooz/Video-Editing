"""Real GPU compute readback, then loss-bounded playback on the UE water mesh."""
import json, hashlib, math
from pathlib import Path
import numpy as np
from PIL import Image
import wgpu
from prepare import WORK,HERE,save
from render_film import lease

def main():
    release=lease()
    try:
        adapter=wgpu.gpu.request_adapter_sync(power_preference='high-performance');device=adapter.request_device_sync()
        code=(HERE/'wave.wgsl').read_text();module=device.create_shader_module(code=code)
        layouts=[{'binding':i,'visibility':wgpu.ShaderStage.COMPUTE,'buffer':{'type':'storage' if i==2 else 'read-only-storage'}} for i in range(3)]
        layout=device.create_bind_group_layout(entries=layouts);pl=device.create_pipeline_layout(bind_group_layouts=[layout])
        pipelines={entry:device.create_compute_pipeline(layout=pl,compute={'module':module,'entry_point':entry}) for entry in ['impulse','step']}
        n=128;frames=720;size=n*n*4;usage=wgpu.BufferUsage.STORAGE|wgpu.BufferUsage.COPY_SRC|wgpu.BufferUsage.COPY_DST
        buffers=[device.create_buffer_with_data(data=np.zeros((n,n),np.float32),usage=usage) for _ in range(3)]
        history=device.create_buffer(size=size*frames,usage=wgpu.BufferUsage.COPY_DST|wgpu.BufferUsage.COPY_SRC)
        def group(indices):return device.create_bind_group(layout=layout,entries=[{'binding':j,'resource':{'buffer':buffers[i],'offset':0,'size':size}} for j,i in enumerate(indices)])
        encoder=device.create_command_encoder();p=encoder.begin_compute_pass();p.set_pipeline(pipelines['impulse']);p.set_bind_group(0,group([0,1,2]));p.dispatch_workgroups(16,16,1);p.end()
        previous,current,next=0,2,1;encoder.copy_buffer_to_buffer(buffers[current],0,history,0,size)
        groups={tuple(row):group(row) for row in [(0,2,1),(2,1,0),(1,0,2)]}
        for frame in range(1,frames):
            p=encoder.begin_compute_pass();p.set_pipeline(pipelines['step']);p.set_bind_group(0,groups[(previous,current,next)]);p.dispatch_workgroups(16,16,1);p.end()
            previous,current,next=current,next,previous;encoder.copy_buffer_to_buffer(buffers[current],0,history,size*frame,size)
        device.queue.submit([encoder.finish()]);height=np.frombuffer(device.queue.read_buffer(history),np.float32).copy().reshape(frames,n,n)
        # Cross-check the earlier, independent Unity compute readbacks used in the diagram.
        comparisons=[];source=Path('D:/YamyamProduction/reference-video-20261210/analysis-v1/unity-review-v2')
        for frame in [0,1,2,30,60]:
            d=json.loads((source/f'water-frame-{frame:03}.json').read_text());s=d['windowSize'];expected=np.array(d['heights']).reshape(s,s);actual=height[frame,d['windowY']:d['windowY']+s,d['windowX']:d['windowX']+s]
            error=float(np.max(abs(actual-expected)));assert error<.0001,(frame,error);comparisons.append({'frame':frame,'maximumAbsoluteError':error})
        full_range=float(2**math.ceil(math.log2(max(abs(height.min()),abs(height.max()))*2)))
        packed=np.rint((height/full_range+.5)*65535).astype(np.uint16);decoded=(packed.astype(np.float32)/65535-.5)*full_range
        atlas=np.zeros((23*128,32*128,3),np.uint8)
        for f in range(frames):
            tile=np.stack([(packed[f]>>8).astype(np.uint8),(packed[f]&255).astype(np.uint8),np.zeros((128,128),np.uint8)],axis=-1)
            atlas[(f//32)*128:(f//32+1)*128,(f%32)*128:(f%32+1)*128]=tile
        dest=WORK/'textures/compute-height-atlas.png';Image.fromarray(atlas).save(dest);np.save(WORK/'textures/compute-heights.npy',height)
        save(WORK/'wave-compute.json',{'adapter':dict(adapter.info),'runtime':'wgpu-py '+wgpu.__version__,'shader':'wave.wgsl','shaderSha256':hashlib.sha256(code.encode()).hexdigest(),'frames':frames,'grid':[128,128],'lambdaSquared':.22,'damping':.997,'fixedBoundaries':True,'pingPongBuffers':3,'shaderDispatches':frames,'range':full_range,'atlasTiles':[32,23],'quantizationMaximumError':float(abs(height-decoded).max()),'unityReadbackComparisons':comparisons,'playback':'UE samples the recorded GPU height table; UE does not execute the compute dispatch in this capture','atlasSha256':hashlib.sha256(dest.read_bytes()).hexdigest()})
        print('COMPUTE_WAVE_READY',frames,'adapter',adapter.info,flush=True)
    finally:release()
if __name__=='__main__':main()
