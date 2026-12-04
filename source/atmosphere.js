import * as T from 'three';

export const modes={
  afternoon:{sky:'#71b6d5',horizon:'#d4e4d2',fog:'#bdd0bb',sun:'#fff3cd',fill:'#dcecff',bounce:'#969573',water:'#79ad8d',strength:3.15,ambient:1.65,glint:1.65,dir:[-11,19,-20],window:.10,night:0},
  golden:{sky:'#99b3b4',horizon:'#f8dab1',fog:'#d2c6a1',sun:'#ffdfac',fill:'#f7ecd2',bounce:'#a29066',water:'#87b49a',strength:2.95,ambient:1.65,glint:2.05,dir:[-9,10,-22],window:.29,night:0},
  blue:{sky:'#526a96',horizon:'#ccd0d7',fog:'#929eaf',sun:'#d0daff',fill:'#c8d3eb',bounce:'#647772',water:'#466f78',strength:1.04,ambient:.91,glint:1.4,dir:[-7,11,-22],window:1.85,night:.28},
  night:{sky:'#101c35',horizon:'#40576b',fog:'#263d4a',sun:'#d4e7ff',fill:'#91accb',bounce:'#4b605f',water:'#203f47',strength:.43,ambient:.34,glint:2.85,dir:[-2.5,9,-23],window:3.5,night:1}
};
export function makeSky(){
  const u={top:{value:new T.Color()},horizon:{value:new T.Color()},dir:{value:new T.Vector3()},night:{value:0}};
  const m=new T.ShaderMaterial({uniforms:u,side:T.BackSide,depthWrite:false,depthTest:false,
    vertexShader:`varying vec3 ray;void main(){ray=position;vec4 p=projectionMatrix*viewMatrix*vec4(position+cameraPosition,1.);gl_Position=p.xyww;}`,
    fragmentShader:`varying vec3 ray;uniform vec3 top,horizon,dir;uniform float night;
    float hash(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
    float noise(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);}
    void main(){vec3 d=normalize(ray);float y=max(d.y,0.);vec3 c=mix(horizon,top,pow(y,.53));
      vec2 q=d.xz/max(.12,y)*2.4;float n=noise(q)*.56+noise(q*2.1)*.27+noise(q*4.3)*.12+noise(q*9.1)*.05;
      c=mix(c, mix(vec3(.92,.91,.80),vec3(.23,.29,.38),night),smoothstep(.52,.83,n)*.52*smoothstep(.0,.18,y));
      float disc=dot(d,dir);c+=mix(vec3(1,.83,.58),vec3(.56,.70,.91),night)*(pow(max(disc,0.),95.)*.16+smoothstep(.99977,.99991,disc)*2.1);
      vec2 s=vec2(atan(d.z,d.x),asin(d.y))*570.;float star=step(.997,hash(floor(s)))*(1.-smoothstep(.03,.4,length(fract(s)-.5)));
      c+=vec3(star*night*.55*smoothstep(.12,.4,y));gl_FragColor=vec4(c,1.);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }`});
  const mesh=new T.Mesh(new T.SphereGeometry(1,36,18),m);mesh.frustumCulled=false;mesh.renderOrder=-100;mesh.layers.enable(1);
  return {mesh,u};
}
