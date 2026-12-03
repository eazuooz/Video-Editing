import {defineConfig} from 'vite';
import motionCanvasPlugin from '@motion-canvas/vite-plugin';
import ffmpegPlugin from '@motion-canvas/ffmpeg';
const motionCanvas=(motionCanvasPlugin as any).default??motionCanvasPlugin;
const ffmpeg=(ffmpegPlugin as any).default??ffmpegPlugin;
export default defineConfig({server:{host:'127.0.0.1',fs:{allow:['D:/Github/VideoEditing']}},plugins:[ffmpeg(),motionCanvas({project:'./src/projects/indie-publishing-trap/*-project.ts',output:'../projects/indie-publishing-trap/production/local/graphics'})]});
