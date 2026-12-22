const fs=require('fs'),path=require('path');
const sharp=require('C:/Users/quanp/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/sharp');
const root=path.resolve(__dirname,'..'),dir=path.join(root,'V4'),assets=path.join(dir,'assets');
function solve(A,b){const n=b.length;A=A.map((r,i)=>[...r,b[i]]);for(let c=0;c<n;c++){let k=c;for(let r=c+1;r<n;r++)if(Math.abs(A[r][c])>Math.abs(A[k][c]))k=r;[A[c],A[k]]=[A[k],A[c]];let v=A[c][c];for(let j=c;j<=n;j++)A[c][j]/=v;for(let r=0;r<n;r++)if(r!==c){v=A[r][c];for(let j=c;j<=n;j++)A[r][j]-=v*A[c][j];}}return A.map(r=>r[n]);}
function homography(from,to){const a=[],b=[];for(let i=0;i<4;i++){const[x,y]=from[i],[u,v]=to[i];a.push([x,y,1,0,0,0,-u*x,-u*y]);b.push(u);a.push([0,0,0,x,y,1,-v*x,-v*y]);b.push(v);}return solve(a,b);}
async function source(file,w,h,outline){const input=await sharp(path.join(assets,file)).ensureAlpha().raw().toBuffer();const mask=await sharp(Buffer.from('<svg xmlns="http://www.w3.org/2000/svg" width="'+w+'" height="'+h+'"><path d="'+outline+'" fill="white"/></svg>')).ensureAlpha().raw().toBuffer();for(let p=0;p<w*h;p++)input[p*4+3]=mask[p*4+3];return {data:input,w,h};}
function warp(src,from,to,w,h){const m=homography(to,from),out=Buffer.alloc(w*h*4);let l=Math.max(0,Math.floor(Math.min(...to.map(p=>p[0]))-3)),r=Math.min(w-1,Math.ceil(Math.max(...to.map(p=>p[0]))+3)),t=Math.max(0,Math.floor(Math.min(...to.map(p=>p[1]))-3)),b=Math.min(h-1,Math.ceil(Math.max(...to.map(p=>p[1]))+3));for(let y=t;y<=b;y++)for(let x=l;x<=r;x++){let d=m[6]*x+m[7]*y+1,sx=(m[0]*x+m[1]*y+m[2])/d,sy=(m[3]*x+m[4]*y+m[5])/d;if(sx<0||sx>=src.w-1||sy<0||sy>=src.h-1)continue;const ix=Math.floor(sx),iy=Math.floor(sy),fx=sx-ix,fy=sy-iy;for(let c=0;c<4;c++){const at=(a,b)=>src.data[(b*src.w+a)*4+c];out[(y*w+x)*4+c]=Math.round(at(ix,iy)*(1-fx)*(1-fy)+at(ix+1,iy)*fx*(1-fy)+at(ix,iy+1)*(1-fx)*fy+at(ix+1,iy+1)*fx*fy);}}return out;}
(async()=>{
const flying=await source('source-flying-crop.png',280,650,'M53 280 Q112 284 171 261 Q184 279 183 318 L180 493 Q180 540 158 550 Q111 566 68 552 Q45 546 46 501 L46 345 Q44 309 53 280Z');
const hoppy=await source('source-hoppy-crop.png',420,730,'M145 267 Q203 257 257 244 Q281 273 285 313 L282 519 Q278 608 257 634 Q235 666 176 653 L111 641 Q83 635 89 602 L103 419 Q112 300 145 267Z');
const fquad=[[46,270],[182,255],[182,555],[46,555]];
const hquad=[[108,268],[285,247],[280,655],[89,642]];
const ftgt=[[347,738],[426,716],[480,895],[385,919]];
const htgt=[[681,592],[785,590],[781,818],[668,812]];
const smallf=[[61,418],[91,429],[65,487],[29,471]];
const smallh=[[988,475],[1018,471],[1029,536],[997,537]];
const greenProtected=(x,y)=>(x>=660&&x<=794&&y>=580&&y<=825)||(x>=27&&x<=96&&y>=412&&y<=490)||(x>=983&&x<=1030&&y>=469&&y<=542);
function smooth(a,b,v){const t=Math.max(0,Math.min(1,(v-a)/(b-a)));return t*t*(3-2*t);}
const reports=[];
for(const factor of [1,2]){
 const w=1080*factor,h=1350*factor;
 const original=await sharp(path.join(root,'V3','Wayne-10.10-V3-'+w+'x'+h+'.png')).removeAlpha().raw().toBuffer();
 const edited=await sharp(path.join(assets,'blue-poster-before-bottle-fix.png')).resize(w,h,{fit:'fill'}).removeAlpha().raw().toBuffer();
 const base=Buffer.from(original);let recolored=0;
 for(let p=0;p<w*h;p++){
  const x=(p%w)/factor,y=Math.floor(p/w)/factor,i=p*3;
  if(greenProtected(x,y))continue;
  const r=original[i],g=original[i+1],b=original[i+2],a=smooth(3,18,g-r)*smooth(3,15,g-b);
  if(a===0)continue;
  for(let c=0;c<3;c++)base[i+c]=Math.round(original[i+c]*(1-a)+edited[i+c]*a);
  recolored++;
 }
 const quads=[ftgt,htgt,smallf,smallh].map(q=>q.map(([x,y])=>[x*factor,y*factor]));
 const overlays=[warp(flying,fquad,quads[0],w,h),warp(hoppy,hquad,quads[1],w,h),warp(flying,fquad,quads[2],w,h),warp(hoppy,hquad,quads[3],w,h)];
 const rgba=await sharp(base,{raw:{width:w,height:h,channels:3}}).ensureAlpha().raw().toBuffer();
 let bottlePixels=0;
 for(const layer of overlays)for(let p=0;p<w*h;p++){const a=layer[p*4+3]/255;if(!a)continue;for(let c=0;c<3;c++){const i=p*4+c;rgba[i]=Math.round(rgba[i]*(1-a)+layer[i]*a);}bottlePixels++;}
 const name='Wayne-10.10-V4-Blue-Original-Bottles-'+w+'x'+h;
 await sharp(rgba,{raw:{width:w,height:h,channels:4}}).removeAlpha().withMetadata({density:factor===1?144:300}).png().toFile(path.join(dir,name+'.png'));
 if(factor===1)await sharp(rgba,{raw:{width:w,height:h,channels:4}}).removeAlpha().jpeg({quality:98,chromaSubsampling:'4:4:4'}).toFile(path.join(dir,name+'.jpg'));
 await sharp(path.join(dir,name+'.png')).raw().toBuffer();
 reports.push({file:name+'.png',width:w,height:h,recoloredGraphicPixels:recolored,originalBottleOverlayPixels:bottlePixels,decoded:true});
}
fs.copyFileSync(path.join(dir,'Wayne-10.10-V4-Blue-Original-Bottles-1080x1350.png'),path.join(assets,'bottle-fix-working.png'));
fs.writeFileSync(path.join(dir,'verification.json'),JSON.stringify({basis:'V3 preserved portraits and skin, selective blue graphics',bottleSource:'Wayne Picture/8204864ee33663683a2713.jpg',method:'Original photograph pixels, clipped and perspective-transformed; no generated bottle graphic',files:reports},null,2));
console.log(JSON.stringify(reports,null,2));
})().catch(e=>{console.error(e);process.exit(1)});
