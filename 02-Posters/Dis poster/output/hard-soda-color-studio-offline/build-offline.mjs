import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
const here=path.dirname(fileURLToPath(import.meta.url));
const dist=path.resolve(here,'../../../../07-Web/hard-soda-color-studio/dist');
const read=f=>fs.readFileSync(path.join(dist,f),'utf8');
const data=(text,type='text/javascript')=>`data:${type};base64,${Buffer.from(text).toString('base64')}`;
const source=JSON.parse(read('assets/source.json'));
const templates=source.flavors.map(f=>read(`assets/${f.id}.template.svg`));
const imports={
  'three-core':data(read('assets/vendor/three.core.js')),
  three:data(read('assets/vendor/three.module.js').replaceAll('./three.core.js','three-core')),
  orbit:data(read('assets/vendor/OrbitControls.js')),
  room:data(read('assets/vendor/RoomEnvironment.js')),
  color:data(read('color.js')),
  locale:data(read('locale.js')),
  scene:data(read('scene.js').replace('./assets/vendor/OrbitControls.js','orbit').replace('./assets/vendor/RoomEnvironment.js','room'))
};
let app=read('app.js').replace("from './scene.js'","from 'scene'").replace("from './color.js'","from 'color'").replace("from './locale.js'","from 'locale'");
app=app.replace(/^    const response=await fetch\('\.\/assets\/source\.json'\);.*$/m,`    const source=${JSON.stringify(source)};flavors=source.flavors;`);
app=app.replace(/^    templates=await Promise\.all.*$/m,`    templates=${JSON.stringify(templates)};`);
app=app.replace('const url=new URL(location.href);',"const url=new URL('https://steersman-hard-soda-color-studio.vercel.app');");
if(app.includes("await fetch('./assets/source.json')")||app.includes('templates=await Promise.all'))throw new Error('Offline data was not embedded');
let html=read('index.html');
html=html.replace('<link rel="stylesheet" href="./style.css">',`<style>${read('style.css')}</style>`);
html=html.replace(/<script type="importmap">[\s\S]*?<\/script>/,`<script type="importmap">${JSON.stringify({imports})}</script>`);
html=html.replace('src="./assets/wordmark.png"',`src="data:image/png;base64,${fs.readFileSync(path.join(dist,'assets/wordmark.png')).toString('base64')}"`);
html=html.replaceAll('src="./assets/peach.svg"',`src="${data(read('assets/peach.svg'),'image/svg+xml')}"`);
html=html.replace('href="./assets/original-labels.pdf" target="_blank"',`href="data:application/pdf;base64,${fs.readFileSync(path.join(dist,'assets/original-labels.pdf')).toString('base64')}" download="Steersman-Original-Labels.pdf"`);
html=html.replace('<script type="module" src="./app.js"></script>',`<script type="module">${app.replaceAll('</script','<\\/script')}</script>`);
html=html.replace('Nhãn gốc · 4 hương vị','Nhãn gốc · Bản offline');
const out=path.join(here,'Steersman-Hard-Soda-Color-Studio.html');
fs.writeFileSync(out,html);console.log(JSON.stringify({path:out,bytes:fs.statSync(out).size}));
