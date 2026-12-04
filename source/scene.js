import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import creekBytes from '../assets/creek.glb';
import {createRiver} from './water.js';
import {makeSky,modes} from './atmosphere.js';

const $=id=>document.getElementById(id);
const home={p:[.30,1.83,8.9],t:[-.32,.38,-6.8],f:49};
const views={
  creek:home,stones:{p:[.80,2.48,4.65],t:[.13,.10,-.25],f:49},
  arch:{p:[.62,1.23,-3.1],t:[-.43,1.83,-13],f:48},
  cabin:{p:[.73,5.40,-7.95],t:[-4.85,5.39,-15.5],f:49},
  above:{p:[1.4,15.8,3.7],t:[-.35,1.0,-4.3],f:52}
};
const clock={value:0};
let currentTime='afternoon',touring=false,tourStart=0,transition,focus=false;
const v=a=>new T.Vector3(...a);
const route=[
  [home.p,home.t],[[1.43,1.69,6.77],[.08,.70,-3.5]],[[.14,1.38,3.08],[-.40,1.6,-10.9]],
  [[-.11,1.32,-1.8],[-.55,1.78,-11.9]],[[1.25,2.75,-5.1],[-2.47,3.59,-13.7]],
  [views.cabin.p,views.cabin.t],[[.25,10.2,-5.2],[-1.2,1.19,-8]],
  [views.above.p,views.above.t],[[.20,5.60,6.50],[-.70,.73,-4.5]],[home.p,home.t]
];
const routePos=new T.CatmullRomCurve3(route.map(k=>v(k[0])));
const routeTarget=new T.CatmullRomCurve3(route.map(k=>v(k[1])));

async function start(){
  const canvas=$('creek');
  const renderer=new T.WebGLRenderer({canvas,antialias:true,powerPreference:'high-performance',alpha:false});
  renderer.outputColorSpace=T.SRGBColorSpace;renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.0;
  renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap;renderer.shadowMap.autoUpdate=false;
  const world=new T.Scene();
  world.fog=new T.FogExp2(0xc8d6be,.017);
  const sky=makeSky();world.add(sky.mesh);
  const camera=new T.PerspectiveCamera(home.f,1,.075,165);
  camera.position.fromArray(home.p);
  const controls=new OrbitControls(camera,canvas);
  controls.target.fromArray(home.t);controls.minDistance=1.5;controls.maxDistance=33;
  controls.minPolarAngle=.12;controls.maxPolarAngle=Math.PI*.521;controls.enableDamping=true;
  controls.dampingFactor=.115;controls.rotateSpeed=.52;controls.panSpeed=.61;controls.zoomSpeed=.72;
  controls.listenToKeyEvents(canvas);controls.update();
  const sun=new T.DirectionalLight(0xfff4d2,2.7);sun.castShadow=true;
  Object.assign(sun.shadow.camera,{left:-20,right:20,top:21,bottom:-20,near:.1,far:87});
  sun.shadow.mapSize.set(2048,2048);sun.shadow.bias=-.00023;sun.shadow.normalBias=.025;
  sun.target.position.set(0,1,-3);world.add(sun,sun.target);
  const hemi=new T.HemisphereLight(0xdfe8ff,0x76744c,1.5);world.add(hemi);
  const porchLight=new T.PointLight(0xffb968,0,8,1.75);porchLight.position.set(-4.74,5.54,-13.63);world.add(porchLight);
  const targetType=renderer.extensions.has('EXT_color_buffer_float')?T.HalfFloatType:T.UnsignedByteType;
  const opaque=new T.WebGLRenderTarget(2,2,{type:targetType,samples:2});
  opaque.depthTexture=new T.DepthTexture(2,2,T.UnsignedIntType);
  const reflected=new T.WebGLRenderTarget(512,384,{type:targetType});
  const gltf=await new GLTFLoader().parseAsync(creekBytes.buffer,'');
  gltf.scene.updateMatrixWorld(true);
  let waterMesh,windowMat;const groups=new Map(),materials=new Set(),solids=[];
  gltf.scene.traverse(mesh=>{
    if(!mesh.isMesh)return;
    if(mesh.material.name==='Clear creek water'){waterMesh=mesh;return;}
    solids.push(mesh);materials.add(mesh.material);
  });
  for(const mat of materials){
    const name=mat.name;
    mat.metalness=0;
    if(mat.map){mat.map.anisotropy=Math.min(8,renderer.capabilities.getMaxAnisotropy());}
    if(name==='Alder leaves'){
      mat.transparent=false;mat.alphaTest=.37;mat.depthWrite=true;mat.side=T.DoubleSide;mat.forceSinglePass=true;
    }
    if(['Sedge','Fern','Foxglove','Meadowsweet','Alder leaves'].includes(name)){
      mat.side=T.DoubleSide;
      mat.onBeforeCompile=shader=>{
        shader.uniforms.creekTime=clock;
        shader.vertexShader='uniform float creekTime;\n'+shader.vertexShader;
        shader.vertexShader=shader.vertexShader.replace('#include <begin_vertex>',`
          #include <begin_vertex>
          #ifdef USE_INSTANCING
          vec3 base=instanceMatrix[3].xyz;
          float sway=sin(creekTime*1.18+base.x*.73+base.z*.42+position.y*1.67);
          transformed.x+=sway*min(.038,position.y*.023);
          transformed.z+=sin(creekTime*.72+base.z*.75+position.x)*min(.021,position.y*.013);
          #endif`);
        if(name==='Alder leaves'){
          shader.fragmentShader=shader.fragmentShader.replace('#include <color_fragment>','#include <color_fragment>\n diffuseColor.rgb*=vec3(.89,1.04,.88);');
          shader.fragmentShader=shader.fragmentShader.replace('#include <normal_fragment_maps>','#include <normal_fragment_maps>\n normal=normalize(mix(normal,mat3(viewMatrix)*vec3(0.,1.,0.),.51));');
        }
      };
      mat.customProgramCacheKey=()=>name==='Alder leaves'?'alder-wind':'herb-wind';
    }
    if(name==='River gravel'||name==='Pebble'){
      mat.color.multiplyScalar(name==='Pebble'?.68:.76);
      mat.onBeforeCompile=s=>{
        s.uniforms.creekTime=clock;
        s.vertexShader='varying vec3 bedPos;\n'+s.vertexShader.replace('#include <project_vertex>',`#include <project_vertex>
          vec4 bed=vec4(transformed,1.);
          #ifdef USE_INSTANCING
          bed=instanceMatrix*bed;
          #endif
          bedPos=(modelMatrix*bed).xyz;`);
        s.fragmentShader='uniform float creekTime;varying vec3 bedPos;\n'+s.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
          float sub=clamp((-bedPos.z*.012-bedPos.y)*4.,0.,1.);
          vec2 p=bedPos.xz*9.;p+=vec2(sin(p.y*.55+creekTime*.75),cos(p.x*.45-creekTime*.65));
          float line=1.-smoothstep(.015,.15,abs(sin(p.x+sin(p.y))+cos(p.y*.85)));
          diffuseColor.rgb*=1.+sub*line*.37;`);
      };
    }
    if(name==='Stream granite'){
      mat.roughness=.71;
      mat.onBeforeCompile=s=>{
        s.vertexShader='varying vec3 stoneWorld;\n'+s.vertexShader.replace('#include <project_vertex>',`#include <project_vertex>
          vec4 w=vec4(transformed,1.);
          #ifdef USE_INSTANCING
          w=instanceMatrix*w;
          #endif
          stoneWorld=(modelMatrix*w).xyz;`);
        s.fragmentShader='varying vec3 stoneWorld;\n'+s.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
          float wet=1.-smoothstep(-.035,.13,stoneWorld.y+stoneWorld.z*.012);
          diffuseColor.rgb*=mix(vec3(1.),vec3(.45,.50,.46),wet);`);
      };
    }
    if(name==='Honey siding')mat.color.setRGB(1.23,1.04,.82);
    if(name==='Tunnel shade'){mat.color.setRGB(.002,.004,.003);mat.fog=false;}
    if(name==='Moss and sward')mat.color.setRGB(1.20,1.38,.96);
    if(name==='Lamplit window')windowMat=mat;
  }
  const grass=[...materials].find(m=>m.name==='Moss and sward'),gravel=[...materials].find(m=>m.name==='River gravel');
  for(const bank of [grass,gravel]){
    const original=bank.onBeforeCompile.bind(bank);bank.color.setRGB(1,1,1);
    bank.onBeforeCompile=(shader,renderer)=>{
      original(shader,renderer);
      shader.uniforms.swardMap={value:grass.map};shader.uniforms.stoneMap={value:gravel.map};
      shader.vertexShader='varying vec3 bankPos;\n'+shader.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n bankPos=(modelMatrix*vec4(transformed,1.)).xyz;');
      shader.fragmentShader='varying vec3 bankPos;uniform sampler2D swardMap,stoneMap;\n'+shader.fragmentShader.replace('#include <map_fragment>',`
        vec2 groundUV=vec2(bankPos.x,bankPos.z);
        vec3 moss=texture2D(swardMap,groundUV*.385).rgb*vec3(1.20,1.38,.96);
        vec3 pebbles=texture2D(stoneMap,groundUV*.62).rgb*.83;
        float elevation=bankPos.y+.012*bankPos.z;
        float edge=elevation+.058*sin(bankPos.x*6.2+bankPos.z*.8)+.04*sin(bankPos.z*8.1);
        diffuseColor.rgb*=mix(pebbles,moss,smoothstep(.10,.47,edge));`);
    };
    bank.customProgramCacheKey=()=>bank.name;
  }
  // Combine shared Blender forms into GPU batches and keep patches spatially cullable.
  for(const mesh of solids){
    const pos=new T.Vector3().setFromMatrixPosition(mesh.matrixWorld);
    const cell=Math.floor(pos.x/15)+'/'+Math.floor(pos.z/15);
    const key=mesh.geometry.uuid+'|'+mesh.material.uuid+'|'+cell;
    if(!groups.has(key))groups.set(key,[]);
    groups.get(key).push(mesh);
  }
  const terrainMeshes=[];
  for(const batch of groups.values()){
    const first=batch[0],name=first.material.name;
    let obj;
    if(batch.length===1){
      obj=new T.Mesh(first.geometry,first.material);
      obj.applyMatrix4(first.matrixWorld);
    }else{
      obj=new T.InstancedMesh(first.geometry,first.material,batch.length);
      batch.forEach((mesh,i)=>obj.setMatrixAt(i,mesh.matrixWorld));
      obj.computeBoundingSphere();
    }
    obj.name=first.name;world.add(obj);
    const tiny=['Pebble','Sedge','Fern','Foxglove','Meadowsweet'].includes(name);
    if(!tiny)obj.layers.enable(1);
    obj.castShadow=!['Distant ridge','River gravel','Moss and sward','Pebble','Sedge','Fern'].includes(name);
    obj.receiveShadow=name!=='Distant ridge';
    if(name==='Moss and sward'||name==='River gravel')terrainMeshes.push(obj);
  }
  const col=waterMesh.geometry.getAttribute('color');
  if(col.itemSize!==4)throw Error('溪水缺少深度通道');
  waterMesh.removeFromParent();
  const river=await createRiver(waterMesh,opaque,reflected);
  const mixer=new T.AnimationMixer(waterMesh);
  if(gltf.animations.length){
    const cycle=gltf.animations[0].clone();
    for(const track of cycle.tracks)track.name='.morphTargetInfluences';
    mixer.clipAction(cycle).play();
  }
  const quadCamera=new T.OrthographicCamera(-1,1,1,-1,0,1),quadScene=new T.Scene();
  const post=new T.ShaderMaterial({depthTest:false,depthWrite:false,uniforms:{
    image:{value:opaque.texture},depth:{value:opaque.depthTexture},pixel:{value:new T.Vector2()},
    lens:{value:0},focal:{value:9},near:{value:camera.near},far:{value:camera.far}
  },vertexShader:`varying vec2 q;void main(){q=uv;gl_Position=vec4(position.xy,0.,1.);}`,
    fragmentShader:`uniform sampler2D image,depth;uniform vec2 pixel;uniform float lens,focal,near,far;varying vec2 q;
      void main(){vec3 c=texture2D(image,q).rgb;if(lens>.5){float z=texture2D(depth,q).r;
        float dist=near*far/(far-z*(far-near));float blur=clamp(abs(dist-focal)/max(dist,.35)*3.8,0.,4.8);
        for(int i=0;i<10;i++){float a=float(i)*2.39996;vec2 d=vec2(cos(a),sin(a))*sqrt((float(i)+.5)/10.);c+=textureLod(image,q+d*pixel*blur,0.).rgb;}c/=11.;}
        gl_FragColor=vec4(c,1.);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }`});
  quadScene.add(new T.Mesh(new T.PlaneGeometry(2,2),post));
  let reflectionDirty=true;
  let baseFov=home.f;
  function updateLens(){
    camera.fov=baseFov+T.MathUtils.clamp((.90-camera.aspect)*43,0,24);
    camera.updateProjectionMatrix();
  }
  const size=new T.Vector2();
  function resize(){
    const w=canvas.clientWidth,h=canvas.clientHeight;
    renderer.setPixelRatio(Math.min(window.devicePixelRatio||1,1.55,Math.sqrt(1850000/(w*h))));
    renderer.setSize(w,h,false);renderer.getDrawingBufferSize(size);
    opaque.setSize(size.x,size.y);reflected.setSize(Math.min(750,Math.round(size.x*.54)),Math.min(560,Math.round(size.y*.54)));
    river.uniforms.resolution.value.copy(size);post.uniforms.pixel.value.set(1/size.x,1/size.y);
    camera.aspect=w/h;updateLens();reflectionDirty=true;
  }
  function timeMode(name){
    const mode=modes[name];currentTime=name;
    const dir=v(mode.dir).normalize();
    sun.position.copy(sun.target.position).addScaledVector(dir,42);sun.color.set(mode.sun);sun.intensity=mode.strength;
    hemi.color.set(mode.fill);hemi.groundColor.set(mode.bounce);hemi.intensity=mode.ambient;
    world.fog.color.set(mode.fog);world.fog.density=.0103+mode.night*.0045;
    sky.u.top.value.set(mode.sky);sky.u.horizon.value.set(mode.horizon);sky.u.dir.value.copy(dir);sky.u.night.value=mode.night;
    river.uniforms.lightDir.value.copy(dir);river.uniforms.lightTint.value.set(mode.sun);
    river.uniforms.glint.value=mode.glint;river.uniforms.bodyTint.value.set(mode.water);river.uniforms.night.value=mode.night;
    windowMat.emissive.set('#ffb956');windowMat.emissiveIntensity=mode.window;windowMat.color.set(mode.night>.5?'#6e4828':'#5b6151');
    porchLight.intensity=mode.window*3;
    renderer.shadowMap.needsUpdate=true;reflectionDirty=true;
    document.querySelectorAll('[data-time]').forEach(el=>el.setAttribute('aria-pressed',String(el.dataset.time===name)));
  }
  function tour(on){
    touring=on;tourStart=performance.now();transition=null;
    $('tour').setAttribute('aria-pressed',String(on));$('tour').textContent=on?'停止':'漫游';
    if(on){camera.position.fromArray(home.p);controls.target.fromArray(home.t);}
  }
  function setView(key,instant=false){
    tour(false);$('view').value=key;
    const preset=views[key];
    transition={start:performance.now(),p:camera.position.clone(),t:controls.target.clone(),toP:v(preset.p),toT:v(preset.t)};
    if(instant){camera.position.copy(transition.toP);controls.target.copy(transition.toT);transition=null;}
    baseFov=preset.f;updateLens();controls.update();
  }
  function hide(){
    const value=$('stage').classList.toggle('clean');$('hide').setAttribute('aria-pressed',String(value));$('hide').setAttribute('aria-label',value?'显示控件':'隐藏控件');
  }
  document.querySelectorAll('[data-time]').forEach(b=>b.onclick=()=>timeMode(b.dataset.time));
  $('view').onchange=e=>{setView(e.target.value);if(e.target.value==='stones')timeMode('golden');};
  $('home').onclick=()=>setView('creek');$('tour').onclick=()=>tour(!touring);
  $('dof').onclick=()=>{focus=!focus;post.uniforms.lens.value=Number(focus);$('dof').setAttribute('aria-pressed',String(focus));};
  $('hide').onclick=hide;
  window.addEventListener('keydown',e=>{
    if(e.altKey||e.ctrlKey||e.metaKey||e.target.tagName==='SELECT')return;
    if(e.key.toLowerCase()==='h')hide();if(e.key.toLowerCase()==='r')setView('creek');
    if(e.key==='Escape'&&touring)tour(false);
  });
  controls.addEventListener('start',()=>{tour(false);$('hint').style.opacity='0';});
  controls.addEventListener('change',()=>{reflectionDirty=true;});
  const ray=new T.Raycaster(),origin=new T.Vector3(),down=new T.Vector3(0,-1,0);
  let lastGroundCheck=0,groundHeight=-99,lastReflection=-1;
  const lastGroundPos=new T.Vector3(999,999,999),targetMin=new T.Vector3(-12,.18,-21),targetMax=new T.Vector3(12,7,13);
  function constrain(now){
    controls.target.clamp(targetMin,targetMax);
    const moved=camera.position.distanceToSquared(lastGroundPos);
    if(moved>1||(Math.abs(now-lastGroundCheck)>.08&&moved>.014)){
      origin.copy(camera.position);origin.y=25;ray.set(origin,down);
      const hit=ray.intersectObjects(terrainMeshes,false)[0];
      groundHeight=hit?Math.max(hit.point.y,-camera.position.z*.012):0;lastGroundCheck=now;lastGroundPos.copy(camera.position);
    }
    camera.position.y=Math.max(camera.position.y,groundHeight+.27);
  }
  function animateCamera(now){
    if(touring){
      const t=Math.min(1,(performance.now()-tourStart)/54000);routePos.getPoint(t,camera.position);routeTarget.getPoint(t,controls.target);
      if(t===1){tour(false);$('view').value='creek';}
    }
    if(transition){
      const t=Math.min(1,(performance.now()-transition.start)/780),k=t*t*(3-2*t);
      camera.position.lerpVectors(transition.p,transition.toP,k);controls.target.lerpVectors(transition.t,transition.toT,k);
      if(t===1)transition=null;
    }
    constrain(now);controls.update();camera.updateMatrixWorld();
  }
  function draw(seconds){
    clock.value=seconds;river.uniforms.clock.value=seconds;mixer.setTime(seconds);
    animateCamera(seconds);
    post.uniforms.focal.value=Math.max(2.2,camera.position.distanceTo(controls.target)*.60);
    renderer.autoClear=true;
    if(reflectionDirty||seconds-lastReflection>.46){
      renderer.setRenderTarget(reflected);renderer.render(world,river.reflect(camera));
      reflectionDirty=false;lastReflection=seconds;
    }
    renderer.setRenderTarget(opaque);renderer.render(world,camera);
    river.uniforms.forestShadow.value=sun.shadow.map.texture;
    river.uniforms.shadowMatrix.value.copy(sun.shadow.matrix);
    renderer.setRenderTarget(null);renderer.render(quadScene,quadCamera);
    renderer.autoClear=false;renderer.render(river.scene,camera);
  }
  resize();timeMode('afternoon');setView('creek',true);
  window.addEventListener('resize',resize);
  new ResizeObserver(resize).observe(canvas);
  let frame=0,last=performance.now(),elapsed=0;
  function play(now){
    elapsed+=Math.min((now-last)*.001,.16);last=now;draw(elapsed);frame=requestAnimationFrame(play);
  }
  draw(0);$('load').hidden=true;document.documentElement.dataset.ready='true';
  setTimeout(()=>$('hint').style.opacity='0',7000);
  frame=requestAnimationFrame(play);
  window.creekStudio={
    setView:key=>setView(key,true),timeMode,
    seek:t=>{cancelAnimationFrame(frame);draw(t);},
    play:()=>{cancelAnimationFrame(frame);last=performance.now();frame=requestAnimationFrame(play);},
    inspect:()=>({time:currentTime,touring,focus,position:camera.position.toArray(),target:controls.target.toArray(),
      size:size.toArray(),batches:groups.size,renderer:renderer.getContext().getParameter(renderer.getContext().RENDERER)})
  };
}
start().catch(e=>{console.error(e);$('load').textContent='场景加载失败：'+e.message;});
