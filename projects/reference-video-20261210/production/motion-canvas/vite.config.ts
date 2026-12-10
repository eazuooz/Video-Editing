import {defineConfig} from 'vite';
import motionCanvasPlugin from '@motion-canvas/vite-plugin';
import ffmpegPlugin from '@motion-canvas/ffmpeg';
const motionCanvas=(motionCanvasPlugin as any).default??motionCanvasPlugin;
const ffmpeg=(ffmpegPlugin as any).default??ffmpegPlugin;
export default defineConfig({
 server:{fs:{allow:['D:/Github/VideoEditing','D:/YamyamProduction/reference-video-20261210/analysis-v1']}},
 plugins:[ffmpeg(),motionCanvas({project:['./project.ts'],output:'D:/YamyamProduction/reference-video-20261210/analysis-v1/diagrams'})],
});
