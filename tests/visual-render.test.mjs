import {test} from 'node:test';import assert from 'node:assert/strict';import vm from 'node:vm';import fs from 'node:fs';
const source=fs.readFileSync(new URL('../public/app.js',import.meta.url),'utf8');
function harness(){
 const store=new Map();class Component{constructor(){}setState(p){this.state={...this.state,...(typeof p==='function'?p(this.state):p)}}}
 const ctx={React:{Component,createElement:(tag,props,...children)=>({tag,props:props||{},children})},ReactDOM:{render:()=>{}},document:{getElementById:()=>({})},location:{hash:''},localStorage:{getItem:k=>store.get(k),setItem:(k,v)=>store.set(k,v),removeItem:k=>store.delete(k)},console};
 vm.createContext(ctx);vm.runInContext(source+'\n globalThis.testApp=App; globalThis.testPreview=pythonPreview;',ctx);
 return {app:new ctx.testApp(),preview:ctx.testPreview};
}
function walk(n,fn){if(n==null)return;if(Array.isArray(n)){n.forEach(x=>walk(x,fn));return}if(typeof n==='object'){fn(n);walk(n.children,fn)}}
function classes(n){const found=[];walk(n,x=>found.push(x.props.className||''));return found.join(' ')}
function strings(n){let result='';function scan(x){if(x==null)return;if(Array.isArray(x))return x.forEach(scan);if(typeof x==='object')return scan(x.children);result+=String(x)}scan(n);return result}
const topics=[{id:1,title:'Sintaksis',source:'2.1',sectionId:2,questionCount:36,formats:{output:9,tf:9,multi:9,missing:9}}];
const ranking=[{id:'p',name:'Ali',quiz:1000,bonus:0,contest:0,score:1000,solved:0,streak:1,answered:true}];
const me={id:'p',name:'Ali',quiz:1000,bonus:0,contest:0,streak:1,rank:1,spin:null,solved:{},answer:null};
const q={id:'Q1',topic:1,kind:'output',prompt:'Natija?',code:'print("A")',options:[],seconds:30};
const p={id:'P01',topic:1,title:'Test',description:'Masala',example:{input:'a',output:'a'},testCount:2,points:1000,difficulty:'Oson'};
function setScreen(app,role,phase,extra={}){const room=phase?{pin:'123456',title:'Python',phase,index:0,total:2,started:Date.now(),deadline:Date.now()+30000,question:q,leaderboard:ranking,count:1,answered:1,spun:0,topics,problems:[p],recent:[],distribution:[],wheelValues:[0,10,20,30],...extra}:null;app.state={...app.state,token:role==='guest'?'':'token',snap:{role,room,me:role==='player'?me:null,now:Date.now()},hostPage:'live',connected:true};}
test('visual render smoke: all existing game screens render without exceptions',()=>{const {app}=harness();for(const [role,phase,expected] of [['guest',null,'quizart'],['host','lobby','pinpanel'],['player','countdown','countnumber'],['player','question','codeframe'],['host','question','rankmeter'],['player','reveal','answerverdict'],['player','wheel','wheelwrap'],['host','contest','hostcontest'],['player','contest','editorbox'],['player','final','finaltrophy']]){setScreen(app,role,phase);if(phase==='reveal')app.state.snap.room.question={...q,answer:'A',why:'Izoh'};assert.ok(classes(app.render()).includes(expected),role+' '+phase+' '+expected)}});
test('host dashboard pages and question settings render',()=>{const {app}=harness();setScreen(app,'host',null);app.state.dashboardData={catalog:{sections:[{id:2,title:'Python',topicIds:[1],questionCount:36}],topics,questionCount:36,problemCount:20},history:[]};for(const [page,expected] of [['overview','dashmetrics'],['library','topiccard'],['create','rulesstack'],['history','historypanel']]){app.state.hostPage=page;assert.ok(classes(app.render()).includes(expected),page)}});
test('highlighted source preserves exact text, escapes markup via React children',()=>{const {preview}=harness();const code='print("<script>") # comment\nprint(123)';const view=preview(code);let pre;walk(view,x=>{if(x.tag==='pre')pre=x});assert.equal(strings(pre),code);assert.ok(classes(view).includes('tok-string'));walk(view,x=>assert.equal(x.props.dangerouslySetInnerHTML,undefined))});
