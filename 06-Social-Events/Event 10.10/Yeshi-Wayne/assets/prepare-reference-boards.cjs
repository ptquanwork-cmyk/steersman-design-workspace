const sharp=require('C:/Users/quanp/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/sharp');
const fs=require('fs');
const p='C:/Users/quanp/Downloads/CODEX WORKSPACE/Steerman/06-Social-Events/Event 10.10/Yeshi-Wayne/';
(async()=>{
const foods=[['Taiwanese Fried Chicken - Flavor_ Spicy Mala.png','MALA FRIED CHICKEN'],['Taiwanese Fried Chicken - Flavor_ Yeshi Special.png','SPECIAL FRIED CHICKEN'],['(Current) Prawn & pork guo tie.jpg','PRAWN & PORK GUO TIE'],['Lu rou fan.jpg','LU ROU FAN']];
const panels=[];
for(let i=0;i<foods.length;i++){const f=p+'Hình đồ ăn/'+foods[i][0];const m=await sharp(f).metadata();const crop={left:Math.round(m.width*.10),top:Math.round(m.height*.30),width:Math.round(m.width*.82),height:Math.round(m.height*.47)};const b=await sharp(f).extract(crop).resize(1400,1120,{fit:'contain',background:'#fff8e0'}).png().toBuffer();panels.push({input:b,left:(i%2)*1400,top:Math.floor(i/2)*1200+80});const label=Buffer.from(`<svg width="1400" height="80"><rect width="1400" height="80" fill="#fff8e0"/><text x="50" y="53" font-family="Arial" font-size="36" font-weight="bold">${foods[i][1].replaceAll('&','&amp;')}</text></svg>`);panels.push({input:label,left:(i%2)*1400,top:Math.floor(i/2)*1200});}
await sharp({create:{width:2800,height:2400,channels:3,background:'#fff8e0'}}).composite(panels).png().toFile(p+'assets/Food-photo-source-board.png');
const y=await sharp(p+'assets/Yeshi-logo-on-cream.png').resize({height:520}).png().toBuffer();
const s=await sharp(p+'assets/Steersman-logo-on-cream.png').resize({width:2050}).png().toBuffer();
await sharp({create:{width:2200,height:900,channels:3,background:'#fff8e0'}}).composite([{input:y,left:815,top:50},{input:s,left:75,top:680}]).png().toFile(p+'assets/Official-logo-source-board.png');
})();
