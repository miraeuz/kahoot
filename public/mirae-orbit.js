import * as THREE from '/vendor/three/three.module.js';
export function mountOrbit(node){
 let renderer;try{renderer=new THREE.WebGLRenderer({alpha:true,antialias:true,powerPreference:'low-power'});}catch{return ()=>{}}
 const scene=new THREE.Scene(),camera=new THREE.PerspectiveCamera(38,1,.1,100);camera.position.set(0,0,9);
 const group=new THREE.Group();scene.add(group);
 const canvas=document.createElement('canvas');canvas.width=1024;canvas.height=352;const ctx=canvas.getContext('2d');
 if(!ctx){renderer.dispose();return ()=>{}}
 ctx.font='italic 900 270px system-ui, sans-serif';ctx.textAlign='center';ctx.textBaseline='middle';ctx.lineJoin='round';ctx.lineWidth=12;ctx.strokeStyle='#dbd0ff';ctx.strokeText('mirae',512,180);
 const gradient=ctx.createLinearGradient(0,30,1024,320);gradient.addColorStop(0,'#ffffff');gradient.addColorStop(.25,'#8feaff');gradient.addColorStop(.48,'#7759d8');gradient.addColorStop(.61,'#e8bbff');gradient.addColorStop(.82,'#ae5be8');gradient.addColorStop(1,'#70e8f4');ctx.fillStyle=gradient;ctx.fillText('mirae',512,180);
 const texture=new THREE.CanvasTexture(canvas);texture.colorSpace=THREE.SRGBColorSpace;const geo=new THREE.PlaneGeometry(5.8,1.994);
 for(let i=0;i<13;i++){const mat=new THREE.MeshBasicMaterial({map:texture,color:i===12?0xffffff:0x6356b7,transparent:true,alphaTest:.12,side:THREE.DoubleSide});const mesh=new THREE.Mesh(geo,mat);mesh.position.z=(i-6)*.032;group.add(mesh);}
 const ring=new THREE.Group();scene.add(ring);const rings=[];
 for(let i=0;i<2;i++){const mesh=new THREE.Mesh(new THREE.TorusGeometry(3.05+i*.38,.022,8,100),new THREE.MeshBasicMaterial({color:i?0x8e75e8:0x6ce0e9,transparent:true,opacity:.84}));mesh.rotation.set(1.03+i*.2,.24-i*.5,-.35);ring.add(mesh);rings.push(mesh)}
 const points=[];for(let i=0;i<64;i++){const a=i*2.399963,r=3.1+(i%9)*.16;points.push(Math.cos(a)*r,Math.sin(a)*r*.7,((i*17)%19-9)*.1)}const starsGeo=new THREE.BufferGeometry();starsGeo.setAttribute('position',new THREE.Float32BufferAttribute(points,3));const stars=new THREE.Points(starsGeo,new THREE.PointsMaterial({color:0xb8c4ff,size:.037,transparent:true,opacity:.7}));scene.add(stars);
 renderer.setClearColor(0x000000,0);renderer.setPixelRatio(Math.min(devicePixelRatio||1,1.5));renderer.domElement.setAttribute('aria-hidden','true');node.appendChild(renderer.domElement);
 let stopped=false,frame=0,visible=true,start=performance.now();function resize(){const w=Math.max(1,node.clientWidth),h=Math.max(1,node.clientHeight);camera.aspect=w/h;camera.position.z=w/h<1.6?12:9;camera.updateProjectionMatrix();renderer.setSize(w,h,false)}resize();
 const ro=new ResizeObserver(resize);ro.observe(node);const io=new IntersectionObserver(e=>{visible=e[0]?.isIntersecting!==false;wake()});io.observe(node);
 function tick(now){frame=0;if(stopped||!visible||document.hidden)return;const t=(now-start)/1000;group.rotation.y=Math.sin(t*.57)*.46;group.rotation.x=Math.sin(t*.38)*.13;group.rotation.z=-.14+Math.sin(t*.43)*.05;group.position.y=Math.sin(t*.9)*.08;ring.rotation.z=t*.12;stars.rotation.z=-t*.035;renderer.render(scene,camera);node.dataset.webgl='ready';frame=requestAnimationFrame(tick)}
 function wake(){if(!stopped&&visible&&!document.hidden&&!frame)frame=requestAnimationFrame(tick)}document.addEventListener('visibilitychange',wake);wake();
 function dispose(){if(stopped)return;stopped=true;if(frame)cancelAnimationFrame(frame);ro.disconnect();io.disconnect();document.removeEventListener('visibilitychange',wake);scene.traverse(o=>{o.geometry?.dispose();if(o.material)o.material.dispose()});texture.dispose();renderer.dispose();renderer.domElement.remove();delete node.dataset.webgl}
 renderer.domElement.addEventListener('webglcontextlost',e=>{e.preventDefault();dispose()},{once:true});return dispose;
}
