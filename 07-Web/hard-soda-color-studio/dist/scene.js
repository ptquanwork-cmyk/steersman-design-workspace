import * as THREE from 'three';
import {OrbitControls} from './assets/vendor/OrbitControls.js';
import {RoomEnvironment} from './assets/vendor/RoomEnvironment.js';

// Labels are 204 x 88 mm. A 204 mm circumference gives a 64.94 mm model diameter.
const radius=2.04/(Math.PI*2);
export class CanScene {
  constructor(host,flavors,textures,originals){
    this.host=host;this.flavors=flavors;this.textures=textures;this.originals=originals;this.mode='can';this.renderPending=false;
    this.renderer=new THREE.WebGLRenderer({antialias:true,alpha:false,preserveDrawingBuffer:true});
    this.renderer.setPixelRatio(Math.min(window.devicePixelRatio||1,2));
    this.renderer.outputColorSpace=THREE.SRGBColorSpace;
    this.renderer.toneMapping=THREE.NeutralToneMapping;
    this.renderer.toneMappingExposure=.9;
    host.append(this.renderer.domElement);
    this.renderer.domElement.setAttribute('aria-label','Lon hard soda 3D. Dùng thanh xoay để điều chỉnh bằng bàn phím.');
    this.scene=new THREE.Scene();this.scene.background=new THREE.Color('#E7EBE4');
    this.camera=new THREE.PerspectiveCamera(32,1,.01,100);
    this.controls=new OrbitControls(this.camera,this.renderer.domElement);this.controls.enablePan=false;this.controls.enableDamping=false;
    this.controls.addEventListener('change',()=>this.requestRender());
    const pmrem=new THREE.PMREMGenerator(this.renderer);const room=new RoomEnvironment();this.envTarget=pmrem.fromScene(room,.04);this.scene.environment=this.envTarget.texture;room.dispose();pmrem.dispose();
    this.ambient=new THREE.AmbientLight(0xffffff,.55);this.scene.add(this.ambient);
    this.key=new THREE.DirectionalLight(0xffffff,1.1);this.key.position.set(-3,4,5);this.scene.add(this.key);
    this.fill=new THREE.DirectionalLight(0xffffff,.3);this.fill.position.set(4,2,-1);this.scene.add(this.fill);
    this.content=new THREE.Group();this.scene.add(this.content);
    this.silver=new THREE.MeshStandardMaterial({color:0xcbd0d2,metalness:.85,roughness:.46,envMapIntensity:.48});
    this.darkMetal=new THREE.MeshStandardMaterial({color:0x727b80,metalness:.9,roughness:.35});
    this.bodyGeometry=new THREE.LatheGeometry([new THREE.Vector2(0,-.565),new THREE.Vector2(.25,-.565),new THREE.Vector2(.276,-.558),new THREE.Vector2(.301,-.53),new THREE.Vector2(radius,-.47),new THREE.Vector2(radius,.425),new THREE.Vector2(.321,.455),new THREE.Vector2(.286,.506),new THREE.Vector2(.267,.538),new THREE.Vector2(.267,.556)],96);
    this.labelGeometry=new THREE.CylinderGeometry(radius+.0008,radius+.0008,.88,128,1,true);
    this.lidGeometry=new THREE.CylinderGeometry(.264,.264,.012,72);
    this.rimGeometry=new THREE.TorusGeometry(.269,.009,10,72);
    this.lowerRim=new THREE.TorusGeometry(.265,.008,10,72);
    this.tabGeometry=new THREE.TorusGeometry(.043,.012,10,32);
    this.shadowTexture=this.makeShadow();
    this.labelMaterials=textures.map(t=>new THREE.MeshStandardMaterial({map:t,roughness:.86,metalness:0,envMapIntensity:.07}));
    this.originalMaterials=originals.map(t=>new THREE.MeshStandardMaterial({map:t,roughness:.86,metalness:0,envMapIntensity:.07}));
    this.resizeObserver=new ResizeObserver(()=>this.resize());this.resizeObserver.observe(host);
    this.host.addEventListener('webglcontextlost',event=>{event.preventDefault();host.dispatchEvent(new CustomEvent('rendererror'));});
    this.resize();
  }
  makeShadow(){const c=document.createElement('canvas');c.width=c.height=128;const x=c.getContext('2d');const g=x.createRadialGradient(64,64,8,64,64,62);g.addColorStop(0,'rgba(34,48,26,.25)');g.addColorStop(.5,'rgba(34,48,26,.10)');g.addColorStop(1,'rgba(34,48,26,0)');x.fillStyle=g;x.fillRect(0,0,128,128);return new THREE.CanvasTexture(c);}
  can(index,original=false){
    const g=new THREE.Group();
    const body=new THREE.Mesh(this.bodyGeometry,this.silver);g.add(body);
    const label=new THREE.Mesh(this.labelGeometry,(original?this.originalMaterials:this.labelMaterials)[index]);label.position.y=-.015;
    // Cylinder UV 0.5 faces -Z; rotate PI to place the center of the original label at +Z.
    label.rotation.y=Math.PI;g.add(label);
    const lid=new THREE.Mesh(this.lidGeometry,this.silver);lid.position.y=.552;g.add(lid);
    const topRim=new THREE.Mesh(this.rimGeometry,this.silver);topRim.rotation.x=Math.PI/2;topRim.position.y=.558;g.add(topRim);
    const bottom=new THREE.Mesh(this.lowerRim,this.silver);bottom.rotation.x=Math.PI/2;bottom.position.y=-.558;g.add(bottom);
    const inset=new THREE.Mesh(new THREE.TorusGeometry(.235,.002,5,64),this.darkMetal);inset.rotation.x=Math.PI/2;inset.position.y=.56;g.add(inset);
    const opening=new THREE.Mesh(new THREE.CircleGeometry(.051,32),this.darkMetal);opening.rotation.x=-Math.PI/2;opening.scale.set(.75,1.3,1);opening.position.set(0,.5605,.093);g.add(opening);
    const tab=new THREE.Mesh(this.tabGeometry,this.silver);tab.rotation.x=Math.PI/2;tab.scale.y=1.5;tab.position.set(0,.571,-.009);g.add(tab);
    const rivet=new THREE.Mesh(new THREE.SphereGeometry(.012,12,8),this.silver);rivet.scale.y=.3;rivet.position.set(0,.566,.028);g.add(rivet);
    return g;
  }
  addShadow(x,z,y=-.574){const m=new THREE.Mesh(new THREE.PlaneGeometry(1.2,1.0),new THREE.MeshBasicMaterial({map:this.shadowTexture,transparent:true,depthWrite:false}));m.rotation.x=-Math.PI/2;m.position.set(x,y,z);this.content.add(m);}
  clear(){this.content.traverse(o=>{if(!o.isMesh)return;const geometry=o.geometry;if(![this.bodyGeometry,this.labelGeometry,this.lidGeometry,this.rimGeometry,this.lowerRim,this.tabGeometry].includes(geometry))geometry.dispose();const mats=Array.isArray(o.material)?o.material:[o.material];for(const mat of mats)if(![this.silver,this.darkMetal,...this.labelMaterials,...this.originalMaterials].includes(mat)){if(mat.map!==this.shadowTexture)mat.map?.dispose();mat.dispose();}});this.content.clear();}
  set(state){
    this.state={...state};this.mode=state.view;this.clear();
    this.scene.background.set(state.dark?'#232B25':'#E7EBE4');this.scene.fog=null;this.ambient.intensity=.55;this.key.intensity=1.1;this.key.color.set(0xffffff);this.fill.intensity=.3;
    this.controls.enableRotate=true;this.controls.minDistance=1.4;this.controls.maxDistance=9;this.controls.minPolarAngle=.24;this.controls.maxPolarAngle=1.85;this.controls.minAzimuthAngle=-Infinity;this.controls.maxAzimuthAngle=Infinity;
    if(state.view==='fridge'){this.buildFridge(state);}else{
      const indices=state.view==='compare'?[state.selected,state.selected]:(state.lineup?[0,1,2,3]:[state.selected]);
      const spacing=state.view==='compare'?.98:.79;
      indices.forEach((index,n)=>{const can=this.can(index,state.view==='compare'&&n===0);const x=(n-(indices.length-1)/2)*spacing;can.position.set(x,0,0);this.content.add(can);this.addShadow(x,.02);});
      this.defaultPosition=state.view==='compare'?new THREE.Vector3(0,.40,3.65):state.lineup?new THREE.Vector3(0,.5,5.5):new THREE.Vector3(.12,.32,2.85);
      this.defaultTarget=new THREE.Vector3(0,-.015,0);this.resetCamera();
    }
    this.resize();this.requestRender();
  }
  box(w,h,d,x,y,z,material){const b=new THREE.Mesh(new THREE.BoxGeometry(w,h,d),material);b.position.set(x,y,z);this.content.add(b);return b;}
  buildFridge(state){
    const crowded=state.fridgeScene==='crowded';const retail=state.fridgeScene==='retail';const cols=state.canCount===24?8:6;const rows=state.canCount===24?3:2;
    const slots=cols+(crowded?2:0),spacing=.71;const width=slots*spacing+.35;const floor=-.63;const rowGap=1.35;const height=(rows-1)*rowGap+1.60;
    const backColor=retail?'#B6C1C5':'#283038';const frame=new THREE.MeshStandardMaterial({color:retail?'#626E74':'#141B21',metalness:.65,roughness:.35});const back=new THREE.MeshStandardMaterial({color:backColor,roughness:.75,metalness:.15});const shelf=new THREE.MeshStandardMaterial({color:retail?'#D1D8DB':'#65727C',metalness:.55,roughness:.4});
    this.scene.background.set(retail?'#D8DFE2':'#121B23');
    this.box(width+.25,height+.2,.15,0,floor+height/2,-.52,back);
    this.box(.12,height+.25,1.45,-width/2,floor+height/2,.05,frame);this.box(.12,height+.25,1.45,width/2,floor+height/2,.05,frame);
    this.box(width,.12,1.45,0,floor+height,.05,frame);
    const glowColor=state.fridgeLight==='warm'?'#FFF0C4':state.fridgeLight==='neutral'?'#FFFFFF':'#C5E6FF';
    const led=new THREE.MeshBasicMaterial({color:glowColor});
    [-1,1].forEach(side=>{this.box(.025,height-.08,.035,side*(width/2-.14),floor+height/2,.4,led);const light=new THREE.PointLight(glowColor,.7,width*1.8,1);light.position.set(side*(width/2-.1),floor+height/2,.9);this.content.add(light);});
    for(let row=0;row<rows;row++){
      const y=row*rowGap;
      this.box(width,.045,1.4,0,y-.595,.08,shelf);this.box(width,.075,.055,0,y-.61,.79,frame);
      for(let wire=0;wire<Math.floor(width/.14);wire++)this.box(.012,.012,1.26,-width/2+.1+wire*.14,y-.565,.04,shelf);
      for(let col=0;col<cols;col++){
        const index=state.arrangement==='single'?state.selected:(col+row*cols)%4;
        const can=this.can(index,state.fridgeOriginal);can.position.set((col-(cols-1)/2)*spacing,y,.09);can.rotation.y=(col%3-1)*.035;this.content.add(can);this.addShadow(can.position.x,.1,y-.569);
      }
      if(crowded){
        for(const side of [-1,1]){const mat=new THREE.MeshStandardMaterial({color:side===1?'#b9b4a1':'#39758a',roughness:.65});const bottle=new THREE.Group();const b=new THREE.Mesh(new THREE.CylinderGeometry(.28,.28,.95,40),mat);b.position.y=-.05;bottle.add(b);const neck=new THREE.Mesh(new THREE.CylinderGeometry(.12,.28,.25,32),mat);neck.position.y=.54;bottle.add(neck);const cap=new THREE.Mesh(new THREE.CylinderGeometry(.13,.13,.07,24),this.silver);cap.position.y=.7;bottle.add(cap);bottle.position.set(side*(width/2-.48),y,0);this.content.add(bottle);}
      }
    }
    this.ambient.intensity=retail?.55:.42;this.key.intensity=state.fridgeLight==='warm'?.9:1.1;this.key.color.set(glowColor);this.fill.intensity=.18;
    const targetY=(rows-1)*rowGap/2;
    this.defaultTarget=new THREE.Vector3(0,targetY,0);this.defaultPosition=new THREE.Vector3(width*.025,targetY+.28,width*1.55);
    this.controls.minDistance=width*.75;this.controls.maxDistance=width*2.5;this.controls.minAzimuthAngle=-.38;this.controls.maxAzimuthAngle=.38;this.controls.minPolarAngle=1.2;this.controls.maxPolarAngle=1.75;this.resetCamera();
  }
  resetCamera(){if(!this.defaultPosition)return;this.camera.position.copy(this.defaultPosition);this.controls.target.copy(this.defaultTarget);this.controls.update();this.requestRender();}
  setTheme(dark){if(this.state)this.state.dark=dark;if(this.mode!=='fridge')this.scene.background.set(dark?'#232B25':'#E7EBE4');this.requestRender();}
  rotate(degrees){if(this.mode==='fridge')return;this.content.rotation.y=degrees*Math.PI/180;this.requestRender();}
  resize(){const w=this.host.clientWidth,h=this.host.clientHeight;if(!w||!h)return;this.renderer.setSize(w,h,false);this.camera.aspect=w/h;this.camera.fov=w/h<1?42:32;this.camera.updateProjectionMatrix();this.requestRender();}
  requestRender(){if(this.renderPending)return;this.renderPending=true;requestAnimationFrame(()=>{this.renderPending=false;this.renderer.render(this.scene,this.camera);if(this.mode==='compare'&&this.onPositions)this.onPositions([-.49,.49].map(x=>{const p=new THREE.Vector3(x,-.56,0).applyMatrix4(this.content.matrixWorld).project(this.camera);return (p.x+1)*50;}));});}
  capture(){this.renderer.render(this.scene,this.camera);return new Promise(resolve=>this.renderer.domElement.toBlob(resolve,'image/png'));}
}
