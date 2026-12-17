import * as THREE from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {QUALITY,layoutGraph} from './graph.js';

const vproject=new THREE.Vector3();
const dummy=new THREE.Object3D();
const color=new THREE.Color();
function disposeObject(obj){
  obj.traverse(o=>{if(o.geometry)o.geometry.dispose();if(o.material){const m=Array.isArray(o.material)?o.material:[o.material];for(const x of m)x.dispose();}if(o.isInstancedMesh)o.dispose();});
}
function forgeAnvil(){
  // Original asymmetric horn, chamfered face and broad stepped base. No external artwork.
  const shape=new THREE.Shape();
  [[-18,8],[-13,11],[7,11],[8,8],[21,7],[17,3],[9,1],[6,-4],[9,-7],[12,-8],[12,-11],[-12,-11],[-12,-8],[-7,-6],[-5,-2],[-8,2],[-16,4]].forEach(([x,y],i)=>i?shape.lineTo(x,y):shape.moveTo(x,y));
  shape.closePath();
  const geo=new THREE.ExtrudeGeometry(shape,{depth:10,bevelEnabled:true,bevelSize:.75,bevelThickness:.7,bevelSegments:1,steps:1});
  geo.translate(0,0,-5);
  const anvil=new THREE.Mesh(geo,[new THREE.MeshStandardMaterial({color:0x737780,metalness:.28,roughness:.48}),new THREE.MeshStandardMaterial({color:0x51555d,metalness:.36,roughness:.52})]);
  const group=new THREE.Group();group.add(anvil);anvil.rotation.y=-.25;
  const face=new THREE.Mesh(new THREE.BoxGeometry(22,.7,10.4),new THREE.MeshStandardMaterial({color:0xb1b5b9,metalness:.43,roughness:.32}));
  face.position.set(-2.2,11.55,0);face.rotation.y=-.25;group.add(face);
  const base=new THREE.Mesh(new THREE.CylinderGeometry(21,23,3.8,12),new THREE.MeshStandardMaterial({color:0x272b30,metalness:.25,roughness:.85}));base.position.y=-13.6;group.add(base);
  const ring=new THREE.Mesh(new THREE.TorusGeometry(21.3,.28,5,48),new THREE.MeshBasicMaterial({color:0xe89349}));ring.rotation.x=Math.PI/2;ring.position.y=-12;group.add(ring);
  const floor=new THREE.GridHelper(180,18,0x68462c,0x333139);floor.position.y=-16.1;floor.material.transparent=true;floor.material.opacity=.29;group.add(floor);
  return group;
}
function makeGlow(nodes){
  const pos=new Float32Array(nodes.length*3),rgb=new Float32Array(nodes.length*3);
  nodes.forEach((n,i)=>{pos.set(n.position,i*3);color.set(n.color);rgb.set([color.r,color.g,color.b],i*3)});
  const geo=new THREE.BufferGeometry();geo.setAttribute('position',new THREE.BufferAttribute(pos,3));geo.setAttribute('tint',new THREE.BufferAttribute(rgb,3));
  const mat=new THREE.ShaderMaterial({transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,uniforms:{pixel:{value:1}},
    vertexShader:'attribute vec3 tint; varying vec3 vTint; uniform float pixel; void main(){vTint=tint;vec4 p=modelViewMatrix*vec4(position,1.0);gl_Position=projectionMatrix*p;gl_PointSize=clamp(1700.0/max(10.0,-p.z)*pixel,7.0,28.0);}',
    fragmentShader:'varying vec3 vTint;void main(){float d=length(gl_PointCoord-vec2(.5));float a=pow(max(0.0,1.0-d*2.0),2.3)*.52;gl_FragColor=vec4(vTint,a);}'});
  return new THREE.Points(geo,mat);
}
export class ForgeEngine{
  constructor(host,{quality='balanced',onOpen=()=>{},onHover=()=>{}}={}){
    this.host=host;this.onOpen=onOpen;this.onHover=onHover;this.quality=quality;this.visible=true;this.orbit=false;this.frame=0;this.closed=false;this.graph=null;this.hoverIndex=-1;
    this.win=host.ownerDocument.defaultView;
    this.scene=new THREE.Scene();
    this.camera=new THREE.PerspectiveCamera(42,1,.1,1800);this.camera.position.set(123,103,156);
    this.renderer=new THREE.WebGLRenderer({alpha:true,antialias:QUALITY[quality].antialias,powerPreference:'default'});
    this.renderer.setClearColor(0x000000,0);this.renderer.outputColorSpace=THREE.SRGBColorSpace;this.renderer.toneMapping=THREE.ACESFilmicToneMapping;this.renderer.toneMappingExposure=1.18;
    this.canvas=this.renderer.domElement;this.canvas.className='ef-canvas';this.canvas.setAttribute('aria-label','3D vault graph. Drag to rotate; scroll to zoom; click ore to open note.');host.appendChild(this.canvas);
    this.controls=new OrbitControls(this.camera,this.canvas);this.controls.enableDamping=false;this.controls.enablePan=true;this.controls.minDistance=22;this.controls.maxDistance=700;this.controls.target.set(0,0,0);this.controls.autoRotateSpeed=.35;this.controls.update();
    this.scene.add(new THREE.HemisphereLight(0xffe6cc,0x2d3747,2.1));
    const key=new THREE.DirectionalLight(0xffbf81,3.1);key.position.set(35,65,35);this.scene.add(key);
    const rim=new THREE.DirectionalLight(0x9dbaff,1.65);rim.position.set(-45,20,-40);this.scene.add(rim);
    const fill=new THREE.DirectionalLight(0xceb49f,.65);fill.position.set(45,10,75);this.scene.add(fill);
    this.anvil=forgeAnvil();this.scene.add(this.anvil);
    this.content=new THREE.Group();this.scene.add(this.content);
    this.labelLayer=host.ownerDocument.createElement('div');this.labelLayer.className='ef-labels';host.appendChild(this.labelLayer);
    this.tooltip=host.ownerDocument.createElement('div');this.tooltip.className='ef-tooltip';this.tooltip.hidden=true;host.appendChild(this.tooltip);
    this.ray=new THREE.Raycaster();this.pointer=new THREE.Vector2();this.labels=[];this.hoverTime=0;
    this.onControl=()=>{this.hideHover();this.requestRender()};this.controls.addEventListener('change',this.onControl);
    this.onPointerDown=e=>{this.startPointer=[e.clientX,e.clientY];};
    this.onPointerUp=e=>{if(e.button!==0||!this.startPointer||Math.hypot(e.clientX-this.startPointer[0],e.clientY-this.startPointer[1])>5)return;const idx=this.pick(e);if(idx>=0)this.onOpen(this.graph.nodes[idx]);};
    this.onMove=e=>{const now=performance.now();if(now-this.hoverTime<90||e.buttons||this.graph?.nodes.length>4500)return;this.hoverTime=now;const i=this.pick(e);if(i===this.hoverIndex&&i<0)return;this.hoverIndex=i;if(i<0){this.hideHover();return}const n=this.graph.nodes[i];this.tooltip.textContent=n.label+' · '+n.folder;this.tooltip.hidden=false;this.tooltip.style.left=Math.min(e.clientX-host.getBoundingClientRect().left+12,host.clientWidth-180)+'px';this.tooltip.style.top=Math.max(8,e.clientY-host.getBoundingClientRect().top-35)+'px';this.canvas.style.cursor='pointer';this.onHover(n);};
    this.onLeave=()=>this.hideHover();
    this.canvas.addEventListener('pointerdown',this.onPointerDown);this.canvas.addEventListener('pointerup',this.onPointerUp);this.canvas.addEventListener('pointermove',this.onMove);this.canvas.addEventListener('pointerleave',this.onLeave);
    this.resizeObserver=new this.win.ResizeObserver(()=>this.resize());this.resizeObserver.observe(host);
    this.intersectionObserver=new this.win.IntersectionObserver(entries=>{this.visible=entries[0]?.isIntersecting??true;if(this.visible)this.requestRender();});this.intersectionObserver.observe(host);
    this.visibilityHandler=()=>{if(!host.ownerDocument.hidden)this.requestRender();};host.ownerDocument.addEventListener('visibilitychange',this.visibilityHandler);
    this.motion=this.win.matchMedia('(prefers-reduced-motion: reduce)');this.onMotion=()=>{if(this.motion.matches)this.setOrbit(false);};this.motion.addEventListener?.('change',this.onMotion);
    this.resize();this.requestRender();
  }
  hideHover(){this.tooltip.hidden=true;this.canvas.style.cursor='grab';this.hoverIndex=-1}
  pick(e){if(!this.mesh||!this.graph?.nodes.length)return -1;const r=this.canvas.getBoundingClientRect();if(!r.width||!r.height)return -1;this.pointer.set((e.clientX-r.left)/r.width*2-1,-(e.clientY-r.top)/r.height*2+1);this.ray.setFromCamera(this.pointer,this.camera);return this.ray.intersectObject(this.mesh,false)[0]?.instanceId??-1;}
  resize(){if(this.closed)return;const w=Math.max(1,this.host.clientWidth),h=Math.max(1,this.host.clientHeight);this.renderer.setPixelRatio(Math.min(this.win.devicePixelRatio||1,QUALITY[this.quality].pixelRatio));this.renderer.setSize(w,h,false);this.camera.aspect=w/h;this.camera.updateProjectionMatrix();if(this.glow)this.glow.material.uniforms.pixel.value=this.renderer.getPixelRatio();this.requestRender();}
  requestRender(){if(this.closed||!this.visible||this.host.ownerDocument.hidden||this.frame)return;this.frame=this.win.requestAnimationFrame(()=>{this.frame=0;if(!this.visible||this.closed||this.host.ownerDocument.hidden)return;this.controls.update();this.renderer.render(this.scene,this.camera);this.updateLabels();if(this.orbit)this.requestRender();});}
  setOrbit(enabled){this.orbit=!!enabled&&!this.motion.matches;this.controls.autoRotate=this.orbit;this.requestRender();return this.orbit;}
  reset(){const r=(this.radius||85)*Math.max(1,1/Math.max(.5,this.camera.aspect));this.controls.target.set(0,0,0);this.camera.position.set(r*1.35,r*1.05,r*1.57);this.controls.maxDistance=Math.max(500,r*6);this.controls.update();this.requestRender();}
  setQuality(quality){this.quality=quality;this.resize();}
  setGraph(graph,fit=false){
    this.graph=graph;this.hideHover();disposeObject(this.content);this.content.clear();this.mesh=null;this.glow=null;this.labelLayer.replaceChildren();this.labels=[];
    const {clusters,maxRadius}=layoutGraph(graph);this.radius=maxRadius;
    if(graph.nodes.length){
      const geo=new THREE.IcosahedronGeometry(1,0);const mat=new THREE.MeshStandardMaterial({roughness:.47,metalness:.35,emissive:0x252229,emissiveIntensity:.23,flatShading:true});
      const mesh=new THREE.InstancedMesh(geo,mat,graph.nodes.length);mesh.instanceMatrix.setUsage(THREE.StaticDrawUsage);graph.nodes.forEach((n,i)=>{dummy.position.set(...n.position);dummy.scale.set(n.scale*1.18,n.scale*1.55,n.scale*1.05);dummy.rotation.set(i*.29,i*.71,i*.33);dummy.updateMatrix();mesh.setMatrixAt(i,dummy.matrix);mesh.setColorAt(i,color.set(n.color))});mesh.instanceMatrix.needsUpdate=true;if(mesh.instanceColor)mesh.instanceColor.needsUpdate=true;mesh.computeBoundingSphere();this.mesh=mesh;this.content.add(mesh);
      if(QUALITY[this.quality].glow){this.glow=makeGlow(graph.nodes);this.glow.material.uniforms.pixel.value=this.renderer.getPixelRatio();this.content.add(this.glow);}
      if(graph.links.length){const positions=new Float32Array(graph.links.length*6),colors=new Float32Array(graph.links.length*6);graph.links.forEach(([a,b],i)=>{const u=graph.nodes[a],v=graph.nodes[b];positions.set([...u.position,...v.position],i*6);color.set(u.color);colors.set([color.r,color.g,color.b],i*6);color.set(v.color);colors.set([color.r,color.g,color.b],i*6+3);});const lg=new THREE.BufferGeometry();lg.setAttribute('position',new THREE.BufferAttribute(positions,3));lg.setAttribute('color',new THREE.BufferAttribute(colors,3));this.content.add(new THREE.LineSegments(lg,new THREE.LineBasicMaterial({vertexColors:true,transparent:true,opacity:Math.max(.075,Math.min(.24,65/Math.max(1,graph.links.length))),depthWrite:false}))); }
      for(const c of clusters.slice(0,16)){const btn=this.host.ownerDocument.createElement('button');btn.className='ef-cluster-label';btn.textContent=c.name+' · '+c.count;btn.style.setProperty('--ore',c.color);btn.addEventListener('click',()=>{this.controls.target.set(...c.center);const distance=Math.max(24,c.spread*3.4);this.camera.position.set(c.center[0]+distance*.8,c.center[1]+distance*.65,c.center[2]+distance);this.controls.update();this.requestRender();});this.labelLayer.appendChild(btn);this.labels.push({el:btn,pos:new THREE.Vector3(c.center[0],c.center[1]+c.spread+3,c.center[2])});}
    }
    if(fit)this.reset();this.requestRender();
  }
  updateLabels(){const w=this.host.clientWidth,h=this.host.clientHeight;for(const label of this.labels){vproject.copy(label.pos).project(this.camera);const show=vproject.z>-1&&vproject.z<1&&Math.abs(vproject.x)<.96&&Math.abs(vproject.y)<.9;label.el.hidden=!show;if(show){label.el.style.transform='translate('+((vproject.x*.5+.5)*w).toFixed(0)+'px,'+((-vproject.y*.5+.5)*h).toFixed(0)+'px) translate(-50%,-50%)';}}}
  destroy(){if(this.closed)return;this.closed=true;if(this.frame)this.win.cancelAnimationFrame(this.frame);this.resizeObserver.disconnect();this.intersectionObserver.disconnect();this.host.ownerDocument.removeEventListener('visibilitychange',this.visibilityHandler);this.motion.removeEventListener?.('change',this.onMotion);this.controls.removeEventListener('change',this.onControl);this.controls.dispose();this.canvas.removeEventListener('pointerdown',this.onPointerDown);this.canvas.removeEventListener('pointerup',this.onPointerUp);this.canvas.removeEventListener('pointermove',this.onMove);this.canvas.removeEventListener('pointerleave',this.onLeave);disposeObject(this.scene);this.renderer.dispose();this.renderer.forceContextLoss();this.canvas.remove();this.labelLayer.remove();this.tooltip.remove();}
}
