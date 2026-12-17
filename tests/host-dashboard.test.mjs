import {test} from 'node:test';import assert from 'node:assert/strict';import {spawn} from 'node:child_process';import fs from 'node:fs';import os from 'node:os';import path from 'node:path';import {setTimeout as delay} from 'node:timers/promises';
const bank=JSON.parse(fs.readFileSync(new URL('../bank.json',import.meta.url)));
test('host dashboard catalog, subset creation, safe active room guard, archived summaries and restart',async()=>{
 const dir=fs.mkdtempSync(path.join(os.tmpdir(),'arena-dash-')),port=20500+Math.floor(Math.random()*1000);
 const launch=()=>spawn(process.execPath,['server.mjs'],{cwd:new URL('..',import.meta.url),env:{...process.env,PORT:String(port),HOST:'127.0.0.1',STATE_FILE:path.join(dir,'state.json'),HOST_PASSWORD:'12345678',NODE_ENV:'test'},stdio:'ignore'});
 let child=launch();
 const api=async(action,data={},token='')=>{const r=await fetch('http://127.0.0.1:'+port+'/api',{method:'POST',headers:{'Content-Type':'application/json',Authorization:'Bearer '+token},body:JSON.stringify({action,...data})});return {status:r.status,...await r.json()}};
 const ready=async()=>{for(let i=0;i<60;i++){try{await api('state');return}catch{await delay(50)}}throw Error('server did not start')};
 const stop=async()=>{const done=new Promise(r=>child.once('exit',r));child.kill();await done};
 try{
 await ready();assert.equal((await api('dashboard')).status,403);
 const host=(await api('login',{login:'admin',password:'12345678'})).token;assert.ok(host);
 const d=await api('dashboard',{},host);assert.equal(d.catalog.questionCount,4224);assert.equal(d.catalog.topics.length,130);assert.equal(d.history.length,0);assert.equal(d.catalog.questions,undefined);assert.equal(d.catalog.topics[0].formats.output,9);
 assert.equal((await api('create',{topicIds:[]},host)).status,400);
 const first=await api('create',{count:64,topicIds:[11,12,13],title:'Satrlar',accuracy:true},host);
 assert.equal(first.room.total,12);assert.equal(first.room.title,'Satrlar');const pin=first.room.pin;
 const player=(await api('join',{name:'Ali Valiyev',pin})).token;assert.ok(player);
 assert.equal((await api('dashboard',{},player)).status,403);
 assert.equal((await api('create',{count:32,confirm:true},host)).status,400);
 assert.equal((await api('state',{},player)).room.pin,pin);
 await api('start',{},host);const q=(await api('state',{},player)).room.question;assert.ok([11,12,13].includes(q.topic));assert.equal(q.answer,undefined);
 const correct=bank.questions.find(x=>x.id===q.id).answer;await api('answer',{id:q.id,value:correct},player);await api('finish',{},host);
 const before=await api('dashboard',{},host);assert.equal(before.history.length,1);assert.equal(before.history[0].top[0].score,1000);
 assert.deepEqual([...before.history[0].topicIds].sort((a,b)=>a-b),[11,12,13]);
 assert.equal(before.history[0].top[0].name,'Ali Valiyev');assert.equal(before.history[0].top[0].token,undefined);
 const next=await api('create',{count:32,topicIds:[2],title:'print'},host);assert.equal(next.room.total,2);
 const after=await api('dashboard',{},host);assert.equal(after.history.length,1);assert.equal(after.history[0].pin,pin);
 await stop();child=launch();await ready();const restored=await api('dashboard',{},host);assert.equal(restored.history[0].title,'Satrlar');assert.equal((await api('state',{},host)).room.title,'print');
 }finally{if(child.exitCode===null)await stop();fs.rmSync(dir,{recursive:true,force:true})}
});
