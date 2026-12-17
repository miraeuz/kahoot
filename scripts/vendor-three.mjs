import fs from 'node:fs';
import path from 'node:path';
const dest=path.resolve('public/vendor/three');fs.mkdirSync(dest,{recursive:true});
const src=path.resolve('node_modules/three/build');
for(const name of fs.readdirSync(src))if(/^three\..*\.js$/.test(name))fs.copyFileSync(path.join(src,name),path.join(dest,name));
fs.copyFileSync('node_modules/three/LICENSE',path.join(dest,'LICENSE.txt'));
if(!fs.existsSync(path.join(dest,'three.module.js')))throw Error('Three.js module not installed');
