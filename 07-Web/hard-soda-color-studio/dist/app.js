import * as THREE from 'three';
import {CanScene} from './scene.js';
import {palettes,singleColors,families,accents,normalizeHex,contrast,labelSvg,readSavedColors,hslToHex,hexToHsl,rgbValues,adjustTone,sourceInkColors,readSavedInkColors,randomPalette} from './color.js';
import {getLanguage,setLanguage,translatePage} from './locale.js';

const $=id=>document.getElementById(id);
const storageKey='steersman-hard-soda-colors-v1';
let flavors=[],templates=[],colors=[],canScene,selected=0,view='can',lineup=false,fridgeOriginal=false;
let currentUrls=[],canvases=[],textures=[],originals=[],versions=[0,0,0,0],refreshPromise=Promise.resolve(),toastTimer,storageAvailable=true;
let inkColors=[{},{},{},{}],inkSources=[],selectedInk='background',wholeBaseline,libraryMode='palettes';
const shareParams=new URLSearchParams(location.hash.slice(1));
let theme='light';try{theme=localStorage.getItem('steersman-studio-theme')||(matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light');}catch{}
function applyTheme(){document.documentElement.dataset.theme=theme;document.querySelector('meta[name="theme-color"]').content=theme==='dark'?'#151b17':'#f4f5f2';const label=theme==='dark'?(getLanguage()==='en'?'Switch to light mode':'Chuyển sang giao diện sáng'):(getLanguage()==='en'?'Switch to dark mode':'Chuyển sang giao diện tối');$('themeButton').setAttribute('aria-label',label);$('themeButton').title=label;$('themeButton').setAttribute('aria-pressed',String(theme==='dark'));$('themeButton').innerHTML=theme==='dark'?'<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.5 1.5m11 11L19 19M5 19l1.5-1.5m11-11L19 5"/></svg>':'<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M20.5 14.4A8.6 8.6 0 0 1 9.6 3.5 8.6 8.6 0 1 0 20.5 14.4Z"/></svg>';canScene?.setTheme(theme==='dark');}
applyTheme();
function toast(message){$('toast').textContent=message;translatePage();$('toast').classList.add('show');clearTimeout(toastTimer);toastTimer=setTimeout(()=>$('toast').classList.remove('show'),3500);}
function fail(error){console.error(error);toast('Không thể hoàn tất thao tác. Vui lòng thử lại.');}
function svgImage(svg){return new Promise((resolve,reject)=>{const url=URL.createObjectURL(new Blob([svg],{type:'image/svg+xml;charset=utf-8'}));const img=new Image();img.onload=()=>resolve({img,url});img.onerror=()=>{URL.revokeObjectURL(url);reject(new Error('Không tải được nhãn vector'));};img.src=url;});}
function canvas(){const c=document.createElement('canvas');c.width=2400;c.height=Math.round(2400*249.449/578.268);return c;}
async function refreshLabel(index){
  const version=++versions[index];const color=colors[index];const {img,url}=await svgImage(labelSvg(templates[index],color,false,inkColors[index]));
  if(version!==versions[index]){URL.revokeObjectURL(url);return;}
  const old=currentUrls[index];currentUrls[index]=url;
  const ctx=canvases[index].getContext('2d');ctx.clearRect(0,0,canvases[index].width,canvases[index].height);ctx.drawImage(img,0,0,canvases[index].width,canvases[index].height);textures[index].needsUpdate=true;
  document.querySelectorAll(`[data-label="${index}"]`).forEach(el=>el.src=url);
  if(index===selected){$('flatImage').src=url;$('libraryPreview').src=url;$('artworkPreview').src=url;}
  if(old)URL.revokeObjectURL(old);canScene?.requestRender();
}
function persist(){try{localStorage.setItem(storageKey,JSON.stringify(colors));localStorage.setItem('steersman-hard-soda-inks-v1',JSON.stringify(inkColors));}catch{storageAvailable=false;}$('saveStatus').textContent=storageAvailable?'Đã lưu màu trên trình duyệt này':'Chế độ riêng tư · dùng link để lưu màu';translatePage();}
function selectedPalette(){return palettes.find(p=>p.colors.every((c,i)=>c===colors[i]))?.id;}
function updateUI(){
  const f=flavors[selected],color=colors[selected];document.documentElement.style.setProperty('--current',color);
  $('colorPicker').value=color;$('hexInput').value=color;$('colorError').textContent='';$('hexInput').removeAttribute('aria-invalid');
  $('flavors').innerHTML=flavors.map((f,i)=>`<button class="flavor-button" data-flavor="${i}" aria-pressed="${i===selected}"><i class="flavor-dot" style="background:${colors[i]}"></i><span>${f.name}</span></button>`).join('');
  const hue=hexToHsl(f.original)[0];const choices=[...new Set([f.original,...palettes.slice(1,4).map(p=>p.colors[selected]),hslToHex(hue+65,72,38),hslToHex(hue+165,68,64),'#211F24','#F2E5CF'])];
  $('quickColors').innerHTML=choices.map(c=>`<button class="swatch-code" data-color="${c}" aria-label="Đổi nền thành ${c}" aria-pressed="${c===color}"><i style="background:${c}"></i><code>${c}</code></button>`).join('');
  $('palettes').innerHTML=palettes.slice(0,4).map(p=>`<button class="palette palette-with-codes" data-palette="${p.id}" aria-pressed="${selectedPalette()===p.id}"><span class="palette-name">${p.name}<small>${p.note}</small></span><span class="palette-code-row">${p.colors.map(c=>`<span><i style="background:${c}"></i><code>${c}</code></span>`).join('')}</span></button>`).join('');
  $('collection').innerHTML=flavors.map((f,i)=>`<button class="collection-item" data-flavor="${i}" aria-pressed="${selected===i}" aria-label="Chọn ${f.name}"><div class="collection-art"><img data-label="${i}" src="${currentUrls[i]||`./assets/${f.id}.svg`}" alt="Artwork ${f.name}"></div><div class="collection-meta"><span><strong>${f.name}</strong><small>${colors[i]}</small></span><i style="background:${colors[i]}"></i></div></button>`).join('');
  if(currentUrls[selected])$('flatImage').src=currentUrls[selected];
  $('flatImage').alt=`Nhãn ${f.name} trải phẳng, nền ${color}`;
  $('stageLabel').textContent=view==='fridge'?(fridgeOriginal?'BỘ NHÃN GỐC / 330 ML':'BỘ MÀU ĐANG THỬ / 330 ML'):view==='compare'?`${f.name.toUpperCase()} / SO SÁNH`:(lineup&&view==='can'?'CẢ BỘ / 330 ML':`${f.name.toUpperCase()} / 330 ML`);
  $('originalHex').textContent=f.original;$('newHex').textContent=color;
  const actualAccents=accents[f.id].map(hex=>inkColors[selected][hex]||hex);
  const main=contrast(color,actualAccents[0]),accent=contrast(color,actualAccents[1]),weak=main<3||accent<2;
  $('contrastTitle').textContent=weak?'Có chi tiết cần kiểm tra độ rõ':'Chữ chính tương đối rõ trên nền';
  $('contrastSignal').style.background=weak?'#B78538':'#5D8355';
  $('contrastText').textContent=weak?'Một số chữ hoặc nét màu có thể chìm. Hãy xem nhãn 2D ở kích thước thật và thử bản in.':'Tiếp tục đối chiếu trong tủ lạnh. Tỷ lệ này chỉ tham khảo cho màu RGB, không đo khả năng nổi bật trên kệ.';
  $('contrastValues').textContent=`Chữ sáng ${main.toFixed(1)}:1  ·  Chữ màu ${accent.toFixed(1)}:1`;
  $('lineupButton').hidden=view==='flat'||view==='compare';
  $('lineupButton').innerHTML=view==='fridge'?(fridgeOriginal?'Trở lại màu đang thử <span>↶</span>':'Xem bộ nhãn gốc <span>↔</span>'):(lineup?'Xem riêng một vị <span>↙</span>':'Xem cả 4 vị <span>↗</span>');
  $('lineupButton').setAttribute('aria-pressed',String(view==='fridge'?fridgeOriginal:lineup));
  syncHSL('background',color);$('backgroundRGB').textContent=`RGB ${rgbValues(color).join(', ')}`;$('backgroundHSL').textContent=`HSL ${hexToHsl(color).map(v=>Math.round(v)).join(', ')}`;
  if($('libraryDialog').open)renderLibrary();
  if($('artworkDialog').open)updateInkEditor();
  translatePage();
}
function sceneState(){return {view,selected,lineup,fridgeOriginal,dark:theme==='dark',fridgeScene:$('fridgeScene').value,fridgeLight:$('fridgeLight').value,canCount:Number($('canCount').value),arrangement:$('arrangement').value};}
function updateScene(){
  $('stage').classList.toggle('is-fridge',view==='fridge');$('stage').classList.toggle('is-retail',view==='fridge'&&$('fridgeScene').value==='retail');$('canvasHost').hidden=view==='flat';$('flatView').hidden=view!=='flat';$('sceneSettings').hidden=view!=='fridge';$('compareCaptions').hidden=view!=='compare';$('rotationControl').hidden=view==='fridge'||view==='flat'||!canScene;
  document.querySelectorAll('[data-view]').forEach(b=>{b.setAttribute('aria-selected',String(b.dataset.view===view));b.tabIndex=b.dataset.view===view?0:-1;});
  $('stageLight').textContent=view==='flat'?'Màu RGB · Không thêm ánh sáng':view==='fridge'?`${$('fridgeLight').selectedOptions[0].textContent} · ${$('canCount').value} lon`:'Ánh sáng studio';
  $('stageHint').textContent=view==='flat'?'SVG vector gốc · Tỷ lệ 204 × 88 mm':view==='fridge'?'Kéo để đổi góc kệ · Cuộn để phóng to':'Kéo để xoay 360° · Cuộn để phóng to';
  $('resetCamera').disabled=view==='flat'||!canScene;
  if(canScene&&view!=='flat'){canScene.content.rotation.y=0;$('rotation').value=0;$('rotationValue').value='0°';canScene.set(sceneState());}
  updateUI();
}
function changeView(next){view=next;updateScene();}
function setColors(next,indices=[0,1,2,3]){colors=next;fridgeOriginal=false;persist();updateUI();if(view==='fridge')canScene?.set(sceneState());const jobs=indices.map(refreshLabel);refreshPromise=Promise.all([refreshPromise,...jobs]).catch(fail);return refreshPromise;}
function setColor(color){const clean=normalizeHex(color);if(!clean)return false;const next=[...colors];next[selected]=clean;setColors(next,[selected]);if($('artworkDialog').open)rebaseWhole();return true;}
function chooseFlavor(index){selected=index;selectedInk='background';updateScene();}
function syncHSL(prefix,hex){const values=hexToHsl(hex);['Hue','Saturation','Lightness'].forEach((name,i)=>{const input=$(prefix+name);if(document.activeElement!==input)input.value=Math.round(values[i]);$(prefix+name+'Value').value=Math.round(values[i])+(i===0?'°':'%');});}
function readHSL(prefix){return ['Hue','Saturation','Lightness'].map(name=>Number($(prefix+name).value));}
function renderLibrary(){
  const focus=document.activeElement?.closest('#libraryResults [data-palette],#libraryResults [data-color]');const focusSelector=focus?(focus.dataset.palette?`[data-palette="${focus.dataset.palette}"]`:`[data-color="${focus.dataset.color}"]`):null;
  const family=$('libraryFamily').value;const items=(libraryMode==='palettes'?palettes:singleColors).filter(p=>family==='all'||p.family===family);
  document.querySelectorAll('[data-library-mode]').forEach(b=>{b.setAttribute('aria-selected',String(b.dataset.libraryMode===libraryMode));b.tabIndex=b.dataset.libraryMode===libraryMode?0:-1;});
  $('libraryCount').textContent=getLanguage()==='en'?`${items.length} ${libraryMode==='palettes'?'palettes':'colors'}`:`${items.length} ${libraryMode==='palettes'?'bộ màu':'màu'}`;
  $('libraryFlavor').textContent=flavors[selected].name;$('libraryCurrentHex').textContent=colors[selected];if(currentUrls[selected])$('libraryPreview').src=currentUrls[selected];
  $('libraryResults').className='library-results '+(libraryMode==='colors'?'single-color-grid':'palette-library-grid');
  $('libraryResults').innerHTML=libraryMode==='palettes'?items.map(p=>`<button class="library-palette" data-palette="${p.id}" aria-pressed="${selectedPalette()===p.id}"><span class="library-color-band">${p.colors.map(c=>`<i style="background:${c}"></i>`).join('')}</span><strong>${p.name}</strong><span class="library-palette-codes">${p.colors.map(c=>`<code>${c}</code>`).join('')}</span></button>`).join(''):items.map(c=>`<button class="library-color" data-color="${c.hex}" aria-pressed="${c.hex===colors[selected]}"><i style="background:${c.hex}"></i><code>${c.hex}</code><small>RGB ${rgbValues(c.hex).join(', ')}</small></button>`).join('');
  if(focusSelector)$('libraryResults').querySelector(focusSelector)?.focus({preventScroll:true});
  translatePage();
}
function openLibrary(mode){libraryMode=mode;renderLibrary();$('libraryDialog').showModal();}
function rebaseWhole(){wholeBaseline={background:colors[selected],inks:Object.fromEntries(inkSources[selected].map(c=>[c,inkColors[selected][c]||c]))};['Hue','Saturation','Lightness'].forEach((name,i)=>{$('whole'+name).value=0;$('whole'+name+'Value').value=i===0?'0°':'0%';});}
function updateInkEditor(){
  if(!inkSources[selected].includes(selectedInk)&&selectedInk!=='background')selectedInk='background';
  const sources=['background',...inkSources[selected]];
  if($('inkList').dataset.flavor!==flavors[selected].id){
    $('inkList').innerHTML=sources.map((source,i)=>`<div class="ink-row" data-ink-row="${source}"><button class="ink-target" data-ink-target="${source}" aria-pressed="false"><strong>${source==='background'?'Background':`Color ${String(i).padStart(2,'0')}`}</strong><small>${source==='background'?flavors[selected].original:source}</small></button><input type="color" data-ink-color="${source}" aria-label="${source==='background'?'Background':'Color '+i} color picker"><input class="ink-hex" data-ink-hex="${source}" maxlength="7" spellcheck="false" aria-label="${source==='background'?'Background':'Color '+i} HEX"></div>`).join('');
    $('inkList').dataset.flavor=flavors[selected].id;
  }
  for(const source of sources){const row=$('inkList').querySelector(`[data-ink-row="${source}"]`);const value=source==='background'?colors[selected]:(inkColors[selected][source]||source);row.classList.toggle('is-selected',source===selectedInk);row.querySelector('button').setAttribute('aria-pressed',String(source===selectedInk));for(const input of row.querySelectorAll('input'))if(document.activeElement!==input)input.value=value;}
  const active=selectedInk==='background'?colors[selected]:(inkColors[selected][selectedInk]||selectedInk);syncHSL('ink',active);
  $('inkSelectedCode').innerHTML=`<strong>${active}</strong><span>RGB ${rgbValues(active).join(', ')}<br>HSL ${hexToHsl(active).map(v=>v.toFixed(1)).join(', ')}</span>`;
  $('inkCount').textContent=String(sources.length);if(currentUrls[selected])$('artworkPreview').src=currentUrls[selected];translatePage();
}
function setInkColor(source,value){
  const clean=normalizeHex(value);if(!clean)return false;
  if(source==='background')return setColor(clean);
  if(!inkSources[selected].includes(source))return false;
  if(clean===source)delete inkColors[selected][source];else inkColors[selected][source]=clean;
  setColors([...colors],[selected]);rebaseWhole();return true;
}
function shuffleBackgrounds(){setColors(randomPalette($('libraryFamily').value));toast('New background palette generated.');}
function download(blob,name){if(!blob)throw new Error('Không xuất được hình');const url=URL.createObjectURL(blob);const a=document.createElement('a');a.href=url;a.download=name;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),15000);}
async function pngBlob(c){return new Promise((resolve,reject)=>c.toBlob(b=>b?resolve(b):reject(new Error('PNG export failed')),'image/png'));}
async function exportBoard(){
  const board=document.createElement('canvas');board.width=2400;board.height=1590;const x=board.getContext('2d');x.fillStyle='#F4F5F2';x.fillRect(0,0,2400,1590);
  x.fillStyle='#252B28';x.font='600 48px Segoe UI, sans-serif';x.fillText('STEERSMAN / HARD SODA COLOR STUDY',70,100);x.fillStyle='#69706B';x.font='24px Segoe UI, sans-serif';x.fillText('Original vector artwork · Custom color study',72,149);
  for(let i=0;i<4;i++){const col=i%2,row=Math.floor(i/2),left=70+col*1165,top=210+row*650;x.fillStyle='#252B28';x.font='600 31px Segoe UI, sans-serif';x.fillText(flavors[i].name,left,top+34);x.font='26px Consolas, monospace';x.fillStyle=colors[i];x.fillRect(left+790,top+4,30,30);x.fillStyle='#69706B';x.fillText(colors[i],left+840,top+30);x.drawImage(canvases[i],left,top+64,1095,1095*249.449/578.268);x.fillStyle='#69706B';x.font='21px Segoe UI, sans-serif';x.fillText(`Original ${flavors[i].original}  /  Proposed ${colors[i]}`,left,top+574);}
  x.font='21px Segoe UI, sans-serif';x.fillStyle='#69706B';x.fillText('RGB concept preview. Validate a printed sample on actual label material before production.',70,1540);return pngBlob(board);
}
async function exportDesign(type){
  await refreshPromise;const flavor=flavors[selected];const filename=`Steersman-${flavor.name.replaceAll(' ','-')}-${colors[selected].slice(1)}`;
  if(type==='svg')download(new Blob([labelSvg(templates[selected],colors[selected],true,inkColors[selected])],{type:'image/svg+xml;charset=utf-8'}),filename+'.svg');
  else if(type==='png')download(await pngBlob(canvases[selected]),filename+'.png');
  else if(type==='scene'){if(view==='flat'){download(await pngBlob(canvases[selected]),filename+'-2D.png');}else if(canScene){download(await canScene.capture(),filename+`-${view}.png`);}else{toast('Chuyển sang Nhãn 2D để xuất ảnh trên trình duyệt này.');return;}}
  else if(type==='board')download(await exportBoard(),'Steersman-Hard-Soda-Color-Study.png');
  else if(type==='codes'){const rows=[['Flavor','Part','Original HEX','Current HEX','R','G','B','Hue','Saturation percent','Lightness percent']];flavors.forEach((f,i)=>{[['Background',f.original,colors[i]],...inkSources[i].map((source,n)=>['Color '+(n+1),source,inkColors[i][source]||source])].forEach(([part,source,current])=>rows.push([f.name,part,source,current,...rgbValues(current),...hexToHsl(current).map(v=>v.toFixed(2))]));});download(new Blob(['\uFEFF'+rows.map(row=>row.join(',')).join('\r\n')],{type:'text/csv;charset=utf-8'}),'Steersman-All-Color-Codes.csv');}
  else if(type==='link'){
    const url=new URL(location.href);const params=new URLSearchParams({colors:colors.map(c=>c.slice(1)).join('-'),flavor:String(selected),view});if(inkColors.some(c=>Object.keys(c).length))params.set('inks',JSON.stringify(inkColors));url.hash=params.toString();
    try{await navigator.clipboard.writeText(url.href);toast('Đã sao chép link chứa bộ màu hiện tại.');}catch{const old=$('shareLink');old?.remove();const input=document.createElement('input');input.id='shareLink';input.readOnly=true;input.value=url.href;input.style.cssText='width:100%;margin-top:16px;padding:10px;font-size:11px';$('exportDialog').append(input);input.focus();input.select();toast('Chọn và sao chép đường link ở cuối hộp xuất file.');}return;
  }
  toast('Đã xuất phương án màu.');
}
function bind(){
  document.addEventListener('click',e=>{const mode=e.target.closest('[data-library-mode]');if(mode){libraryMode=mode.dataset.libraryMode;renderLibrary();return;}const ink=e.target.closest('[data-ink-target]');if(ink){selectedInk=ink.dataset.inkTarget;updateInkEditor();return;}const f=e.target.closest('[data-flavor]');if(f){chooseFlavor(Number(f.dataset.flavor));return;}const c=e.target.closest('[data-color]');if(c){setColor(c.dataset.color);return;}const p=e.target.closest('[data-palette]');if(p){setColors([...palettes.find(v=>v.id===p.dataset.palette).colors]);toast('Đã áp dụng bộ màu cho cả 4 vị.');return;}const v=e.target.closest('[data-view]');if(v){changeView(v.dataset.view);return;}const exp=e.target.closest('[data-export]');if(exp){exportDesign(exp.dataset.export).catch(fail);}});
  $('colorPicker').addEventListener('input',e=>setColor(e.target.value));
  function commitHex(){if(!setColor($('hexInput').value)){$('colorError').textContent='Nhập mã HEX hợp lệ, ví dụ #591641.';$('hexInput').setAttribute('aria-invalid','true');translatePage();}}
  $('hexInput').addEventListener('change',commitHex);$('hexInput').addEventListener('keydown',e=>{if(e.key==='Enter')commitHex();});
  $('randomButton').addEventListener('click',()=>setColor(randomPalette()[selected]));
  $('resetFlavor').addEventListener('click',()=>setColor(flavors[selected].original));$('resetAll').addEventListener('click',()=>{inkColors=[{},{},{},{}];setColors(flavors.map(f=>f.original));toast('Đã khôi phục bộ nhãn gốc.');});
  $('openColorLibrary').addEventListener('click',()=>openLibrary('colors'));$('openPaletteLibrary').addEventListener('click',()=>openLibrary('palettes'));$('libraryFamily').addEventListener('change',renderLibrary);
  document.querySelector('.library-tabs').addEventListener('keydown',e=>{if(!['ArrowLeft','ArrowRight','Home','End'].includes(e.key))return;e.preventDefault();libraryMode=e.key==='Home'?'palettes':e.key==='End'?'colors':libraryMode==='palettes'?'colors':'palettes';renderLibrary();document.querySelector(`[data-library-mode="${libraryMode}"]`).focus();});
  $('shufflePalette').addEventListener('click',shuffleBackgrounds);$('libraryShuffle').addEventListener('click',shuffleBackgrounds);
  $('openArtworkEditor').addEventListener('click',()=>{selectedInk='background';updateInkEditor();rebaseWhole();$('artworkDialog').showModal();});
  ['Hue','Saturation','Lightness'].forEach(name=>{
    $('background'+name).addEventListener('input',()=>setColor(hslToHex(...readHSL('background'))));
    $('ink'+name).addEventListener('input',()=>setInkColor(selectedInk,hslToHex(...readHSL('ink'))));
    $('whole'+name).addEventListener('input',()=>{const tone=readHSL('whole');inkColors[selected]=Object.fromEntries(Object.entries(wholeBaseline.inks).map(([source,current])=>[source,adjustTone(current,...tone)]).filter(([source,current])=>source!==current));const next=[...colors];next[selected]=adjustTone(wholeBaseline.background,...tone);setColors(next,[selected]);['Hue','Saturation','Lightness'].forEach((n,i)=>$('whole'+n+'Value').value=(tone[i]>0?'+':'')+tone[i]+(i===0?'°':'%'));});
  });
  $('inkList').addEventListener('input',e=>{if(e.target.matches('[data-ink-color]')){selectedInk=e.target.dataset.inkColor;setInkColor(selectedInk,e.target.value);}});
  function commitInk(input){selectedInk=input.dataset.inkHex;if(!setInkColor(selectedInk,input.value)){input.setAttribute('aria-invalid','true');toast('Nhập mã HEX hợp lệ, ví dụ #591641.');}else{input.removeAttribute('aria-invalid');input.value=normalizeHex(input.value);}}
  $('inkList').addEventListener('change',e=>{if(e.target.matches('[data-ink-hex]'))commitInk(e.target);});$('inkList').addEventListener('keydown',e=>{if(e.key==='Enter'&&e.target.matches('[data-ink-hex]')){e.preventDefault();commitInk(e.target);}});
  $('resetInk').addEventListener('click',()=>setInkColor(selectedInk,selectedInk==='background'?flavors[selected].original:selectedInk));
  $('resetArtwork').addEventListener('click',()=>{inkColors[selected]={};setColor(flavors[selected].original);rebaseWhole();updateInkEditor();});
  $('lineupButton').addEventListener('click',()=>{if(view==='fridge')fridgeOriginal=!fridgeOriginal;else lineup=!lineup;updateScene();});
  $('resetCamera').addEventListener('click',()=>{if(canScene){canScene.content.rotation.y=0;canScene.resetCamera();$('rotation').value=0;$('rotationValue').value='0°';}});
  $('rotation').addEventListener('input',e=>{$('rotationValue').value=e.target.value+'°';canScene?.rotate(Number(e.target.value));});
  ['fridgeScene','fridgeLight','canCount','arrangement'].forEach(id=>$(id).addEventListener('change',updateScene));
  $('infoButton').addEventListener('click',()=>$('infoDialog').showModal());$('sourceButton').addEventListener('click',()=>$('infoDialog').showModal());$('exportButton').addEventListener('click',()=>$('exportDialog').showModal());
  $('themeButton').addEventListener('click',()=>{theme=theme==='dark'?'light':'dark';try{localStorage.setItem('steersman-studio-theme',theme);}catch{}applyTheme();});
  $('languageSelect').addEventListener('change',e=>{setLanguage(e.target.value);applyTheme();if($('libraryDialog').open)renderLibrary();});
  document.querySelectorAll('.close-dialog').forEach(b=>b.addEventListener('click',()=>b.closest('dialog').close()));
  document.querySelectorAll('dialog').forEach(d=>d.addEventListener('click',e=>{if(e.target===d){const r=d.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)d.close();}}));
  document.querySelector('.view-tabs').addEventListener('keydown',e=>{if(!['ArrowRight','ArrowLeft','Home','End'].includes(e.key))return;e.preventDefault();const vs=['can','flat','fridge','compare'];const i=vs.indexOf(view);const next=e.key==='Home'?0:e.key==='End'?3:(i+(e.key==='ArrowRight'?1:3))%4;changeView(vs[next]);document.querySelector(`[data-view="${vs[next]}"]`).focus();});
  $('fallbackFlat').addEventListener('click',()=>{$('webglError').hidden=true;changeView('flat');});
  $('canvasHost').addEventListener('rendererror',()=>{$('webglError').hidden=false;toast('Mô phỏng 3D đã tạm dừng. Hãy dùng Nhãn 2D hoặc tải lại trang.');});
}
async function start(){
  try{
    const response=await fetch('./assets/source.json');if(!response.ok)throw new Error('Missing source manifest');const source=await response.json();flavors=source.flavors;
    templates=await Promise.all(flavors.map(async f=>{const r=await fetch(`./assets/${f.id}.template.svg`);if(!r.ok)throw new Error('Missing label');return r.text();}));
    inkSources=templates.map(sourceInkColors);let savedInks=null;try{savedInks=localStorage.getItem('steersman-hard-soda-inks-v1');}catch{}inkColors=readSavedInkColors(templates,savedInks,location.hash);
    let saved=null;try{saved=localStorage.getItem(storageKey);}catch{storageAvailable=false;}colors=readSavedColors(flavors,saved,location.hash);
    const requested=Number(shareParams.get('flavor'));selected=Number.isInteger(requested)&&requested>=0&&requested<4?requested:0;
    if(['can','flat','fridge','compare'].includes(shareParams.get('view')))view=shareParams.get('view');
    canvases=flavors.map(canvas);textures=canvases.map(c=>{const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;return t;});
    originals=await Promise.all(flavors.map(async(f,i)=>{const c=canvas();const {img,url}=await svgImage(labelSvg(templates[i],f.original));c.getContext('2d').drawImage(img,0,0,c.width,c.height);URL.revokeObjectURL(url);const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;return t;}));
    refreshPromise=Promise.all(flavors.map((_,i)=>refreshLabel(i)));await refreshPromise;
    try{canScene=new CanScene($('canvasHost'),flavors,textures,originals);}catch(error){console.warn('WebGL unavailable',error);view='flat';toast('Thiết bị chưa hỗ trợ WebGL 2. Chế độ Nhãn 2D vẫn dùng được.');}
    if(canScene)canScene.onPositions=positions=>{[...$('compareCaptions').children].forEach((el,i)=>el.style.left=positions[i]+'%');};
    bind();updateScene();persist();$('loading').hidden=true;document.body.dataset.ready='true';
  }catch(error){console.error(error);$('loading').textContent='Không tải được nhãn gốc. Kiểm tra kết nối rồi tải lại trang.';translatePage();}
}
start();
