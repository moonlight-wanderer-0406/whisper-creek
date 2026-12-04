import * as T from 'three';
import normalSource from '../assets/textures/water-normal.png';
import contactSource from '../assets/textures/stone-contacts.png';

// Mirror the actual creek plane, including its gentle upstream grade.
const plane = new T.Plane(new T.Vector3(0,1,.012).normalize(),0);
const direction = new T.Vector3(), look = new T.Vector3();
const ndcToUv = new T.Matrix4().set(.5,0,0,.5, 0,.5,0,.5, 0,0,.5,.5, 0,0,0,1);

export async function createRiver(mesh, opaque, mirrorTarget) {
  const loader=new T.TextureLoader();
  const [tile,contacts]=await Promise.all([loader.loadAsync(normalSource),loader.loadAsync(contactSource)]);
  tile.wrapS=tile.wrapT=T.RepeatWrapping; tile.colorSpace=T.NoColorSpace;tile.anisotropy=4;
  const mirror = new T.PerspectiveCamera();
  mirror.layers.set(1);
  const uniforms = {
    clock:{value:0}, ripples:{value:tile},contacts:{value:contacts}, backgroundColor:{value:opaque.texture},
    backgroundDepth:{value:opaque.depthTexture}, reflected:{value:mirrorTarget.texture},
    mirrorMatrix:{value:new T.Matrix4()}, shadowMatrix:{value:new T.Matrix4()},
    forestShadow:{value:null},resolution:{value:new T.Vector2(1,1)},
    lightDir:{value:new T.Vector3()}, lightTint:{value:new T.Color()}, bodyTint:{value:new T.Color()},
    glint:{value:1}, night:{value:0}
  };
  const mat = new T.ShaderMaterial({
    uniforms, depthWrite:false,depthTest:false,side:T.FrontSide,vertexColors:true,
    vertexShader:`
      #include <common>
      #include <morphtarget_pars_vertex>
      varying vec3 world; varying vec4 flow; varying vec4 mirrorUV;
      uniform mat4 mirrorMatrix;
      void main(){
        #include <begin_vertex>
        #include <morphtarget_vertex>
        vec4 p=modelMatrix*vec4(transformed,1.);
        world=p.xyz; flow=color;mirrorUV=mirrorMatrix*p;
        gl_Position=projectionMatrix*viewMatrix*p;
      }`,
    fragmentShader:`
      #include <packing>
      uniform sampler2D ripples,contacts,backgroundColor,backgroundDepth,reflected,forestShadow;
      uniform mat4 shadowMatrix;
      uniform float clock,glint,night; uniform vec3 lightDir,lightTint,bodyTint;uniform vec2 resolution;
      varying vec3 world;varying vec4 flow;varying vec4 mirrorUV;
      vec2 field(vec2 uv){return texture2D(ripples,uv).rg*2.-1.;}
      float canopy(){
        vec4 pos=shadowMatrix*vec4(world,1.);vec3 q=pos.xyz/pos.w;
        if(any(lessThan(q,vec3(0.)))||any(greaterThan(q,vec3(1.))))return 1.;
        float light=0.;
        for(int k=0;k<4;k++){
          vec2 offset=vec2(k%2,k/2)-.5;
          light+=step(q.z-.0005,unpackRGBAToDepth(textureLod(forestShadow,q.xy+offset*.00085,0.)));
        }
        return light*.25;
      }
      void main(){
        vec2 screen=gl_FragCoord.xy/resolution;
        float behind=texture2D(backgroundDepth,screen).r;
        if(gl_FragCoord.z>behind+.000002)discard;
        vec2 p=world.xz;
        vec2 vel=vec2((flow.r-.5)*1.9,.44+flow.g*.55);
        vec3 contact=texture2D(contacts,vec2((p.x+6.)/12.,(-p.y+22.)/38.)).rgb;
        vec2 uv=p*vec2(.50,.68);
        // Two overlapping advected samples reset at zero weight, even after long sessions.
        float phase=clock*.21;float a=fract(phase),b=fract(phase+.5);
        vec2 n=mix(field(uv-vel*a*.49),field(uv-vel*b*.49),abs(a*2.-1.));
        vec2 uv2=mat2(.74,.67,-.67,.74)*p*vec2(1.02,1.63)-vec2(.029,.156)*clock;
        n+=field(uv2)*.81;
        vec2 fine=field(p*vec2(2.39,3.05)-vel*clock*.31);
        n+=fine*(.45+.44*flow.b+.37*contact.g);
        n+=field(mat2(.63,.77,-.77,.63)*p*4.1-vel*clock*.41)*.23;
        vec3 eye=normalize(cameraPosition-world);
        vec3 N=normalize(vec3(n.x*.84,1.,n.y*.87+.012));
        float facing=clamp(dot(N,eye),0.,1.);
        float fres=.045+.65*pow(1.-facing,3.45);
        float depth=flow.a*.80;
        vec2 dist=n*(.0045+.011*depth)*clamp(12./distance(cameraPosition,world),.25,1.0);
        vec2 bend=clamp(screen+dist,vec2(.002),vec2(.998));
        if(texture2D(backgroundDepth,bend).r<gl_FragCoord.z)bend=screen;
        vec3 bed=texture2D(backgroundColor,bend).rgb;
        vec3 trans=exp(-vec3(1.24,.45,.52)*depth/max(.68,eye.y));
        float light=canopy();
        vec3 water=bed*trans*vec3(.88,1.06,.97)+bodyTint*(1.-trans)*mix(.46,1.25,light);
        vec2 reflection=mirrorUV.xy/mirrorUV.w+n*(.016+.018*(1.-facing));
        vec3 sky=texture2D(reflected,clamp(reflection,vec2(.002),vec2(.998))).rgb;
        water=mix(water,sky,fres);
        vec3 H=normalize(eye+lightDir);
        float spec=max(dot(N,H),0.);
        float glitter=(pow(spec,165.)*.57+pow(spec,780.)*2.7)*glint;
        float scatter=smoothstep(.40,.77,length(n)+fine.x*.15)*pow(flow.b,1.59);
        float bubbles=smoothstep(-.14,.20,fine.x+.64*fine.y+field(p*6.5-vel*clock*.41).r*.60);
        float breaks=smoothstep(-.22,.17,field(p*.79-vel*clock*.08).g+.30*field(p*1.8).r);
        float foam=contact.r*(.08+.52*bubbles)*breaks+contact.g*bubbles*.30;
        water=mix(water,mix(vec3(.69,.80,.72),vec3(.14,.22,.27),night)*(.43+.57*light),min(.66,foam));
        water+=lightTint*glitter*(.03+.97*light)+mix(vec3(.47,.60,.49),vec3(.17,.26,.30),night)*scatter*.44;
        gl_FragColor=vec4(water,1.);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }`
  });
  mesh.material=mat;
  const waterScene=new T.Scene();waterScene.add(mesh);
  function reflect(camera) {
    mirror.position.copy(camera.position).addScaledVector(plane.normal,-2*plane.distanceToPoint(camera.position));
    camera.getWorldDirection(direction);direction.reflect(plane.normal);
    mirror.up.set(0,1,0).applyQuaternion(camera.quaternion).reflect(plane.normal);
    mirror.lookAt(look.copy(mirror.position).add(direction));
    mirror.near=camera.near;mirror.far=camera.far;mirror.projectionMatrix.copy(camera.projectionMatrix);
    mirror.updateMatrixWorld();
    uniforms.mirrorMatrix.value.copy(ndcToUv).multiply(mirror.projectionMatrix).multiply(mirror.matrixWorldInverse);
    const clip=plane.clone().applyMatrix4(mirror.matrixWorldInverse);
    const v=new T.Vector4(clip.normal.x,clip.normal.y,clip.normal.z,clip.constant);
    const m=mirror.projectionMatrix.elements;
    const q=new T.Vector4((Math.sign(v.x)+m[8])/m[0],(Math.sign(v.y)+m[9])/m[5],-1,(1+m[10])/m[14]);
    v.multiplyScalar(2/v.dot(q));m[2]=v.x;m[6]=v.y;m[10]=v.z+1-.002;m[14]=v.w;
    return mirror;
  }
  return {uniforms,reflect,scene:waterScene};
}
