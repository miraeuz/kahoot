import {test} from 'node:test';import assert from 'node:assert/strict';import {spawn} from 'node:child_process';import fs from 'node:fs';import os from 'node:os';import path from 'node:path';import {setTimeout as delay} from 'node:timers/promises';import {selectQuestions} from '../question-selection.mjs';import {randomInt} from 'node:crypto';
const bank=JSON.parse(fs.readFileSync(new URL('../bank.json',import.meta.url)));
test('extended filters: unique families, format/difficulty, insufficient pool',()=>{for(let i=0;i<50;i++){const q=selectQuestions(bank,{topicIds:[11,12],perTopic:8,formats:['output','tf'],difficulties:['easy','medium','hard']});assert.equal(q.length,16);assert.equal(new Set(q.map(x=>x.family)).size,16);assert.ok(q.every(x=>['output','tf'].includes(x.kind)))}assert.throws(()=>selectQuestions(bank,{topicIds:[11],perTopic:16,formats:['output']}));assert.throws(()=>selectQuestions(bank,{topicIds:[11],perTopic:3}));assert.throws(()=>selectQuestions(bank,{topicIds:[11],formats:[]}))});
test('server settings, countdown, auto-next, practice correctness, bonus disable and stale actions',async()=>{
 const dir=fs.mkdtempSync(path.join(os.tmpdir(),'arena-rules-')),port=randomInt(22000,24000);
 const child=spawn(process.execPath,['server.mjs'],{cwd:new URL('..',import.meta.url),env:{...process.env,PORT:String(port),HOST:'127.0.0.1',STATE_FILE:path.join(dir,'state.json'),HOST_PASSWORD:'12345678',NODE_ENV:'test'},stdio:'ignore'});
 const api=async(action,data={},token='')=>{const r=await fetch('http://127.0.0.1:'+port+'/api',{method:'POST',headers:{'Content-Type':'application/json',Authorization:'Bearer '+token},body:JSON.stringify({action,...data})});return {status:r.status,...await r.json()}};
 const until=async(token,phase)=>{for(let i=0;i<100;i++){const s=await api('state',{},token);if(s.room?.phase===phase)return s;await delay(100)}throw Error('phase not reached: '+phase)};
 try{
 for(let i=0;i<50;i++){try{await api('state');break}catch{await delay(50)}}
 const h=(await api('login',{login:'admin',password:'12345678'})).token;assert.ok(h);
 assert.equal((await api('create',{settings:{questionSeconds:1}},h)).status,400);
 const lobby=await api('create',{topicIds:[11],perTopic:2,formats:['tf'],settings:{scoring:'practice',autoNext:true,revealSeconds:3,countdown:3,questionSeconds:15,wheel:'off',afterQuiz:'final'}},h);
 assert.equal(lobby.room.total,2);
 const p=(await api('join',{name:'Student A',pin:lobby.room.pin})).token;
 const start=await api('start',{},h);assert.equal(start.room.phase,'countdown');assert.equal(start.room.question,null);
 assert.equal((await api('answer',{id:'x',value:'Rost'},p)).status,400);
 let q=(await until(p,'question')).room.question;assert.equal(q.seconds,15);assert.equal(q.answer,undefined);
 let a=await api('answer',{id:q.id,value:bank.questions.find(x=>x.id===q.id).answer},p);assert.equal(a.me.answer.correct,true);assert.equal(a.me.answer.points,0);assert.equal(a.me.streak,1);assert.equal(a.room.phase,'reveal');
 assert.equal((await api('next',{id:'stale'},h)).status,400);
 q=(await until(p,'question')).room.question;
 a=await api('answer',{id:q.id,value:bank.questions.find(x=>x.id===q.id).answer},p);assert.equal(a.me.streak,2);
 const end=await until(p,'final');assert.equal(end.me.quiz,0);assert.equal((await api('spin',{},p)).status,400);
 const second=await api('create',{topicIds:[11],perTopic:4,formats:['tf'],settings:{scoring:'double',streak:true,wheel:'gentle',questionSeconds:30}},h);
 const p2=(await api('join',{name:'Student B',pin:second.room.pin})).token;await api('start',{},h);
 for(let i=0;i<4;i++){const q=(await api('state',{},p2)).room.question;const a=await api('answer',{id:q.id,value:bank.questions.find(x=>x.id===q.id).answer},p2);assert.equal(a.me.answer.correct,true);assert.equal(a.me.answer.streakBonus,i<2?0:(i-1)*100);assert.ok(a.me.answer.points>=1000);await api('next',{},h)}
 const w=await api('state',{},p2);assert.deepEqual(w.room.wheelValues,[0,5,10,15]);const spin=await api('spin',{},p2);assert.ok([0,5,10,15].includes(spin.me.spin));assert.equal((await api('spin',{},p2)).status,400);await api('finish',{},h);
 }finally{const done=new Promise(r=>child.once('exit',r));child.kill();await done;fs.rmSync(dir,{recursive:true,force:true})}
});
