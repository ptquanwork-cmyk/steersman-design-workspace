const fs = require('node:fs');
const path = require('node:path');
const { Resvg } = require('./hoppy-render-runtime/node_modules/@resvg/resvg-js');
const dir=path.resolve(__dirname,'../output/Hoppy-Monster-80x170cm-CLEAN-v8-2026-10-20');
const svg=fs.readFileSync(path.join(dir,'02-VECTOR-CUT/Hoppy-ARTWORK-800x1700mm.svg'),'utf8');
for(const [w,h,name] of [[1600,3400,'Hoppy-Front-Preview-1600x3400.png'],[9449,20079,'Hoppy-80x170cm-300dpi-RGBA.png']]){
  const input=svg.replace('width="800mm" height="1700mm"',`width="${w}px" height="${h}px"`);
  const data=new Resvg(input).render().asPng();
  if(data.readUInt32BE(16)!==w||data.readUInt32BE(20)!==h||data[25]!==6)throw new Error('Wrong RGBA export');
  fs.writeFileSync(path.join(dir,'03-PREVIEWS',name),data);
  console.log(name,w,h);
}
