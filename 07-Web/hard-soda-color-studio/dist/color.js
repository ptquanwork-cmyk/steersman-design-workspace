export const palettes = [
  {id:'original',family:'original',name:'Nhãn hiện tại',note:'Bộ màu nguyên bản',colors:['#841525','#182D55','#104424','#D85195']},
  {id:'electric',family:'vivid',name:'Electric shelf',note:'Đậm màu, tăng nhận diện',colors:['#591641','#203C95','#00604B','#E53582']},
  {id:'jewel',family:'deep',name:'Jewel tones',note:'Sâu, rõ, nhiều sắc độ',colors:['#4E1F36','#16436A','#285027','#C53874']},
  {id:'bold',family:'vivid',name:'Bright experiment',note:'Thử nền sáng, kiểm tra chữ',colors:['#E87837','#2783AC','#C88814','#A6B83E']},
];
export const families=[['deep','Deep & rich'],['vivid','Bold & vivid'],['pastel','Soft & pastel'],['earth','Earth & muted'],['neon','Neon & punchy'],['mono','Neutral & monochrome']];
const styles={deep:[65,23],vivid:[83,43],pastel:[58,79],earth:[29,43],neon:[96,59],mono:[32,35]};
const hueNames=['Scarlet','Coral','Tangerine','Amber','Marigold','Lime','Leaf','Fern','Emerald','Lagoon','Turquoise','Glacier','Cobalt','Indigo','Iris','Violet','Orchid','Fuchsia','Berry','Rose'];
for(const[family,label]of families){for(let i=0;i<20;i++){
  const[s,l]=styles[family],angle=i*18;
  const colors=[0,210,115,325].map((offset,j)=>hslToHex(family==='mono'?angle:angle+offset,s+(j-1.5)*3,l+[0,-4,3,7][j]));
  palettes.push({id:`${family}-${i+1}`,family,name:`${label.split(' & ')[0]} / ${hueNames[i]}`,note:label,colors});
}}
export const singleColors=[];
for(const[family,s,l]of [['deep',62,17],['deep',62,27],['vivid',78,39],['vivid',85,50],['pastel',65,76],['pastel',55,86],['earth',30,43],['neon',95,62]]){
  for(let i=0;i<24;i++)singleColors.push({family,hex:hslToHex(i*15,s,l)});
}
for(let i=0;i<24;i++)singleColors.push({family:'mono',hex:hslToHex(0,0,i*100/23)});
export const accents = {peach:['#FAC6C5','#EF485C'],tropical:['#CFDDF1','#0CBDE8'],mango:['#FFF4CA','#FAB917'],guava:['#FAD3E4','#591E59']};
export function normalizeHex(value){const s=value.trim().replace(/^#/,'');if(!/^(?:[0-9a-f]{3}|[0-9a-f]{6})$/i.test(s))return null;return '#'+(s.length===3?s.split('').map(c=>c+c).join(''):s).toUpperCase();}
export function luminance(hex){const rgb=hex.slice(1).match(/../g).map(v=>parseInt(v,16)/255).map(v=>v<=.04045?v/12.92:((v+.055)/1.055)**2.4);return rgb[0]*.2126+rgb[1]*.7152+rgb[2]*.0722;}
export function contrast(a,b){const x=luminance(a),y=luminance(b);return (Math.max(x,y)+.05)/(Math.min(x,y)+.05);}
export function labelSvg(template,color,physical=false,inkColors={}){if(!normalizeHex(color))throw new Error('Invalid background color');const valid=cleanInkColors(template,inkColors);const recolored=Object.keys(valid).length?template.replace(/#[0-9a-f]{6}\b/gi,hex=>valid[hex.toUpperCase()]||hex):template;const svg=recolored.replace('__BACKGROUND__',normalizeHex(color));return physical?svg.replace('width="578.268" height="249.449"','width="204mm" height="88mm"'):svg;}
export function readSavedColors(flavors,storage,hash){const fallback=flavors.map(f=>f.original);try{const link=new URLSearchParams(hash.replace(/^#/,'' )).get('colors');const candidate=link?link.split('-').map(c=>'#'+c):JSON.parse(storage||'null');if(Array.isArray(candidate)&&candidate.length===4&&candidate.every(c=>typeof c==='string'&&normalizeHex(c)))return candidate.map(normalizeHex);}catch{}return fallback;}
export function hslToHex(h,s,l){if(![h,s,l].every(Number.isFinite))throw new Error('Invalid HSL');h=((h%360)+360)%360/360;s=Math.max(0,Math.min(100,s))/100;l=Math.max(0,Math.min(100,l))/100;const a=s*Math.min(l,1-l),channel=n=>{const k=(n+h*12)%12;return Math.round(255*(l-a*Math.max(-1,Math.min(k-3,9-k,1)))).toString(16).padStart(2,'0');};return ('#'+channel(0)+channel(8)+channel(4)).toUpperCase();}
export function hexToHsl(hex){hex=normalizeHex(hex);if(!hex)throw new Error('Invalid HEX');const[r,g,b]=hex.slice(1).match(/../g).map(n=>parseInt(n,16)/255),max=Math.max(r,g,b),min=Math.min(r,g,b),d=max-min,l=(max+min)/2;let h=0,s=0;if(d){s=d/(1-Math.abs(2*l-1));h=max===r?((g-b)/d)%6:max===g?(b-r)/d+2:(r-g)/d+4;h=((h*60)%360+360)%360;}return [h,s*100,l*100];}
export function rgbValues(hex){return normalizeHex(hex).slice(1).match(/../g).map(n=>parseInt(n,16));}
export function adjustTone(hex,h,s,l){const base=hexToHsl(hex);return hslToHex(base[0]+h,base[1]+s,base[2]+l);}
export function sourceInkColors(template){const counts=new Map();for(const match of template.matchAll(/#[0-9a-f]{6}\b/gi)){const hex=match[0].toUpperCase();counts.set(hex,(counts.get(hex)||0)+1);}return [...counts].sort((a,b)=>b[1]-a[1]).map(([hex])=>hex);}
export function cleanInkColors(template,colors){const valid={};if(!colors||typeof colors!=='object'||Array.isArray(colors))return valid;const allowed=new Set(sourceInkColors(template));for(const[original,value]of Object.entries(colors)){const key=normalizeHex(original);const hex=typeof value==='string'?normalizeHex(value):null;if(key&&hex&&allowed.has(key)&&key!==hex)valid[key]=hex;}return valid;}
export function readSavedInkColors(templates,storage,hash){try{const params=new URLSearchParams(hash.replace(/^#/,'' ));const linked=params.get('inks');const raw=linked??(params.has('colors')?null:storage);if(raw&&raw.length<20000){const value=JSON.parse(raw);if(Array.isArray(value)&&value.length===templates.length)return templates.map((t,i)=>cleanInkColors(t,value[i]));}}catch{}return templates.map(()=>({}));}
export function randomPalette(family='all',rng=Math.random){const chosen=styles[family]?family:families[Math.floor(rng()*families.length)][0];const[s,l]=styles[chosen],base=rng()*360;return [0,210,115,325].map((offset,i)=>hslToHex(base+(chosen==='mono'?0:offset)+(rng()-.5)*18,s+(rng()-.5)*12,l+(rng()-.5)*14+(i===3?5:0)));}
