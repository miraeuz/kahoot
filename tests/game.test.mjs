import {test} from 'node:test';import assert from 'node:assert/strict';import {spawn} from 'node:child_process';import fs from 'node:fs';import os from 'node:os';import path from 'node:path';import {setTimeout as delay} from 'node:timers/promises';
const bank=JSON.parse(fs.readFileSync(new URL('../bank.json',import.meta.url)));
test('bank: 16 topics, four formats, 20 practical tasks',()=>{assert.equal(bank.questions.length,4224);assert.equal(bank.problems.length,343);for(let i=1;i<=16;i++)assert.equal(new Set(bank.questions.filter(q=>q.topic===i).map(q=>q.kind)).size,4);});
test('full multiplayer lifecycle with two players, score, wheel, judge, report and rejoin',async()=>{const dir=fs.mkdtempSync(path.join(os.tmpdir(),'arena-test-'));const port=18500+Math.floor(Math.random()*1000);const child=spawn(process.execPath,['server.mjs'],{cwd:new URL('..',import.meta.url),env:{...process.env,PORT:String(port),HOST:'127.0.0.1',STATE_FILE:path.join(dir,'state.json'),HOST_PASSWORD:'12345678',NODE_ENV:'test'},stdio:'ignore'});const api=async(action,data={},token='')=>{const r=await fetch('http://127.0.0.1:'+port+'/api',{method:'POST',headers:{'Content-Type':'application/json',Authorization:'Bearer '+token},body:JSON.stringify({action,...data})});return {status:r.status,...await r.json()}};try{for(let i=0;i<50;i++){try{await api('state');break}catch{await delay(50)}}let bad=await api('login',{login:'admin',password:'bad'});assert.equal(bad.status,401);const host=(await api('login',{login:'admin',password:'12345678'})).token;assert.ok(host);const s=await api('create',{count:32,minutes:10,accuracy:true},host);assert.equal(s.room.total,32);const pin=s.room.pin;for(const avatar of ['heroes-36','anime-00','ninja-36','dc-00','clover-10','school-21','sorcerer-17','cute-17','hijab-09','boys-13','constructor-01','../../etc/passwd','https://bad.example/image.webp',{},'heroes-1'])assert.equal((await api('join',{name:'Invalid avatar',pin,avatar})).status,400);const alice=(await api('join',{name:'Ali Valiyev',pin,avatar:'heroes-01'})).token;const bob=(await api('join',{name:'Madina Karimova',pin})).token;assert.ok(alice&&bob);const lobby=await api('state',{},host);assert.equal(lobby.room.leaderboard.find(p=>p.name==='Ali Valiyev').avatar,'heroes-01');assert.equal(lobby.room.leaderboard.find(p=>p.name==='Madina Karimova').avatar,null);assert.equal((await api('state',{},alice)).me.avatar,'heroes-01');assert.equal((await api('start',{},alice)).status,403);await api('start',{},host);let covered=new Map(),formats=new Map();for(let i=0;i<32;i++){const a=await api('state',{},alice);const q=a.room.question;assert.equal(q.answer,undefined);assert.equal(q.why,undefined);const full=bank.questions.find(x=>x.id===q.id);covered.set(q.topic,(covered.get(q.topic)||0)+1);formats.set(q.kind,(formats.get(q.kind)||0)+1);const first=await api('answer',{id:q.id,value:full.answer},alice);assert.equal(first.room.phase,'question');assert.equal(first.me.quiz,1000*i);assert.equal((await api('answer',{id:q.id,value:full.answer},alice)).status,400);const wrong=full.kind==='multi'?[full.options.find(x=>!full.answer.includes(x))]:full.kind==='tf'?full.options.find(x=>x!==full.answer):'wrong';const second=await api('answer',{id:q.id,value:wrong},bob);assert.equal(second.room.phase,'reveal');assert.equal(second.room.distribution,undefined);assert.equal(second.me.quiz,0);assert.equal(second.room.leaderboard[0].score,1000*(i+1));await api('next',{},host)}assert.equal(covered.size,16);assert.equal(formats.size,4);assert.ok([...formats.values()].every(x=>x===8));assert.ok([...covered.values()].every(x=>x===2));const spin=await api('spin',{},alice);assert.ok([0,10,20,30].includes(spin.me.spin));assert.equal(spin.me.bonus,Math.round(32000*spin.me.spin/100));assert.equal((await api('spin',{},alice)).status,400);await api('startContest',{},host);const c=await api('state',{},alice);assert.equal(c.room.problems.length,20);assert.equal(c.room.problems[0].solution,undefined);assert.equal(c.room.problems[0].tests,undefined);const p=bank.problems[0];const run=await api('run',{id:p.id,code:p.solution},alice);assert.ok(run.passed);assert.equal(run.snapshot.me.contest,0);await delay(1050);const sub=await api('submit',{id:p.id,code:p.solution},alice);assert.ok(sub.passed);assert.equal(sub.snapshot.me.contest,p.points);await delay(1050);const repeat=await api('submit',{id:p.id,code:p.solution},alice);assert.equal(repeat.snapshot.me.contest,p.points);await api('finish',{},host);assert.equal((await api('state',{},alice)).room.phase,'final');assert.equal((await api('report',{},alice)).status,403);const report=await api('report',{},host);assert.equal(report.players.length,2);assert.equal(report.players[0].token,undefined);assert.equal(report.players[0].avatar,'heroes-01');assert.ok(report.players[0].solved[p.id]);assert.equal((await fetch('http://127.0.0.1:'+port+'/bank.json')).status,404);assert.ok(fs.existsSync(path.join(dir,'state.json')))}finally{child.kill();await new Promise(r=>child.once('exit',r));fs.rmSync(dir,{recursive:true,force:true})}});

test('host can safely finish in lobby, mid-question and reveal; students cannot end a game',async()=>{
 const dir=fs.mkdtempSync(path.join(os.tmpdir(),'arena-finish-'));
 const port=19500+Math.floor(Math.random()*1000);
 const child=spawn(process.execPath,['server.mjs'],{cwd:new URL('..',import.meta.url),env:{...process.env,PORT:String(port),HOST:'127.0.0.1',STATE_FILE:path.join(dir,'state.json'),HOST_PASSWORD:'12345678',NODE_ENV:'test'},stdio:'ignore'});
 const api=async(action,data={},token='')=>{const r=await fetch('http://127.0.0.1:'+port+'/api',{method:'POST',headers:{'Content-Type':'application/json',Authorization:'Bearer '+token},body:JSON.stringify({action,...data})});return {status:r.status,...await r.json()}};
 try{
  for(let i=0;i<50;i++){try{await api('state');break}catch{await delay(50)}}
  const host=(await api('login',{login:'admin',password:'12345678'})).token;assert.ok(host);
  for(const phase of ['lobby','question','reveal']){
   const s=await api('create',{count:32,accuracy:true,confirm:true},host);
   const a=(await api('join',{name:'Ali Valiyev',pin:s.room.pin})).token;
   const b=(await api('join',{name:'Madina Karimova',pin:s.room.pin})).token;
   assert.equal((await api('finish',{},a)).status,403);
   let q;
   if(phase!=='lobby'){
    await api('start',{},host);q=(await api('state',{},a)).room.question;
    const full=bank.questions.find(x=>x.id===q.id);
    await api('answer',{id:q.id,value:full.answer},a);
    if(phase==='reveal')await api('close',{},host);
   }
   const end=await api('finish',{},host);assert.equal(end.room.phase,'final');assert.equal(end.room.deadline,0);
   const expected=phase==='lobby'?0:1000;assert.equal(end.room.leaderboard[0].score,expected);
   assert.equal((await api('state',{},a)).room.phase,'final');
   assert.equal((await api('state',{},b)).room.phase,'final');
   assert.equal((await api('finish',{},host)).status,400);
   if(q)assert.equal((await api('answer',{id:q.id,value:'late'},b)).status,400);
   const report=await api('report',{},host);assert.equal(report.phase,'final');assert.equal(report.leaderboard[0].score,expected);
  }
 }finally{child.kill();await new Promise(r=>child.once('exit',r));fs.rmSync(dir,{recursive:true,force:true})}
});

test('Universe assets are optimized valid WebP files and final curriculum scope excludes section 14',()=>{
 const expected=[['heroes',560,784],['anime',448,448],['ninja',480,672],['dc',480,672],['clover',288,288],['school',480,384],['sorcerer',384,384],['cute',384,384],['hijab',384,192],['boys',288,384]];
 for(const [group,w,h] of expected){
  const b=fs.readFileSync(new URL('../public/avatars/'+group+'.webp',import.meta.url));
  assert.equal(b.subarray(0,4).toString(),'RIFF');assert.equal(b.subarray(8,12).toString(),'WEBP');assert.equal(b.readUInt32LE(4)+8,b.length);assert.ok(b.length<100000);
  assert.equal(b.subarray(12,16).toString(),'VP8 ');assert.equal(b.readUInt16LE(26)&0x3fff,w);assert.equal(b.readUInt16LE(28)&0x3fff,h);
 }
 assert.deepEqual(bank.sections.map(s=>s.id),Array.from({length:12},(_,i)=>i+2));
 assert.equal(bank.topics.length,130);assert.equal(bank.questions.length,4224);assert.equal(bank.problems.length,343);
});

test('all new avatar groups survive join, host leaderboard and session state',async()=>{
 const dir=fs.mkdtempSync(path.join(os.tmpdir(),'arena-avatars-'));const port=20500+Math.floor(Math.random()*1000);
 const child=spawn(process.execPath,['server.mjs'],{cwd:new URL('..',import.meta.url),env:{...process.env,PORT:String(port),HOST:'127.0.0.1',STATE_FILE:path.join(dir,'state.json'),HOST_PASSWORD:'12345678',NODE_ENV:'test'},stdio:'ignore'});
 const api=async(action,data={},token='')=>{const res=await fetch('http://127.0.0.1:'+port+'/api',{method:'POST',headers:{'Content-Type':'application/json',Authorization:'Bearer '+token},body:JSON.stringify({action,...data})});return {status:res.status,...await res.json()}};
 try{for(let i=0;i<50;i++){try{await api('state');break}catch{await delay(50)}}const host=(await api('login',{login:'admin',password:'12345678'})).token;assert.ok(host);const {room}=await api('create',{count:32},host);
 const ids=['ninja-35','dc-35','clover-09','school-20','sorcerer-16','cute-16','hijab-08','boys-12'];
 for(let i=0;i<ids.length;i++){const avatar=ids[i],p=await api('join',{name:'Avatar Student '+i,pin:room.pin,avatar});assert.equal(p.status,200);assert.equal((await api('state',{},p.token)).me.avatar,avatar)}
 const state=await api('state',{},host);assert.deepEqual(state.room.leaderboard.map(p=>p.avatar).sort(),ids.slice().sort());
 }finally{child.kill();await new Promise(r=>child.once('exit',r));fs.rmSync(dir,{recursive:true,force:true})}
});
