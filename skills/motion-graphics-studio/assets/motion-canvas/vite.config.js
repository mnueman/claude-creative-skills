import {defineConfig} from 'vite';
import mc from '@motion-canvas/vite-plugin';
import ff from '@motion-canvas/ffmpeg';
export default defineConfig({plugins: [(mc.default ?? mc)(), (ff.default ?? ff)()]});
