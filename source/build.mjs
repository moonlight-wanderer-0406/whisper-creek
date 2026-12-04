import {readFile,writeFile,mkdir} from 'node:fs/promises';
import {fileURLToPath} from 'node:url';
import {build} from 'esbuild';
const root=fileURLToPath(new URL('../',import.meta.url));
const bundle=await build({absWorkingDir:root,entryPoints:['source/scene.js'],bundle:true,
  minify:true,format:'iife',target:['chrome110','firefox115','safari16.4'],write:false,
  loader:{'.glb':'binary','.png':'dataurl'}});
const read=path=>readFile(new URL(path,import.meta.url),'utf8');
const [html,css,license]=await Promise.all([read('index.html'),read('style.css'),read('../node_modules/three/LICENSE')]);
const page=html.replace('<!-- STYLE -->',()=>'<style>'+css+'</style>').replace('<!-- SCRIPT -->',()=>'<script>'+bundle.outputFiles[0].text.replace(/<\/script/gi,'<\\/script')+'</script>');
await mkdir(new URL('../dist/',import.meta.url),{recursive:true});
await writeFile(new URL('../dist/Whisper Creek.html',import.meta.url),'<!-- Three.js\n'+license+'-->\n'+page);
