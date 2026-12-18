import {test} from 'node:test';import assert from 'node:assert/strict';import vm from 'node:vm';import fs from 'node:fs';
const source=fs.readFileSync(new URL('../public/app.js',import.meta.url),'utf8');
function harness(hash=''){
 const store=new Map();class Component{constructor(){}setState(p){this.state={...this.state,...(typeof p==='function'?p(this.state):p)}}}
 const ctx={React:{Component,createElement:(tag,props,...children)=>({tag,props:props||{},children})},ReactDOM:{render:()=>{}},document:{getElementById:()=>({})},location:{hash},localStorage:{getItem:k=>store.get(k),setItem:(k,v)=>store.set(k,v),removeItem:k=>store.delete(k)},console};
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
test('host dashboard pages and question settings render',()=>{const {app}=harness();setScreen(app,'host',null);app.state.dashboardData={catalog:{sections:[{id:2,title:'Python',topicIds:[1],questionCount:36}],topics,questionCount:36,problemCount:20},history:[]};for(const [page,expected] of [['overview','dashmetrics'],['library','topiccard'],['create','rulesstack'],['history','historypanel'],['avatars','rc2-admin-avatar-grid']]){app.state.hostPage=page;assert.ok(classes(app.render()).includes(expected),page)}});
test('highlighted source preserves exact text, escapes markup via React children',()=>{const {preview}=harness();const code='print("<script>") # comment\nprint(123)';const view=preview(code);let pre;walk(view,x=>{if(x.tag==='pre')pre=x});assert.equal(strings(pre),code);assert.ok(classes(view).includes('tok-string'));walk(view,x=>assert.equal(x.props.dangerouslySetInnerHTML,undefined))});

test('restoring session renders recovery screen instead of join form',()=>{const {app}=harness();app.state.token='saved';app.state.snap=null;assert.ok(classes(app.render()).includes('restorepanel'));assert.ok(!classes(app.render()).includes('entry'))});
test('confirmation cancel and accept preserve explicit action semantics',()=>{const {app}=harness();setScreen(app,'host','lobby');const find=(root,pred)=>{let node;walk(root,x=>{if(!node&&pred(x))node=x});return node};let tree=app.render();const end=find(tree,x=>x.tag==='button'&&strings(x)==='Musobaqani yakunlash');assert.ok(end);end.props.onClick();tree=app.render();const modal=find(tree,x=>x.props.role==='alertdialog');assert.ok(modal);const cancel=find(modal,x=>x.props['data-cancel']==='true');assert.ok(cancel);cancel.props.onClick();assert.ok(!classes(app.render()).includes('dialogoverlay'));assert.equal(app.state.snap.room.phase,'lobby')});
test('offline player preserves typed answer and cannot submit until reconnected',()=>{const {app}=harness();setScreen(app,'player','question');app.state.connected=false;app.state.answer='A';let tree=app.render();assert.ok(classes(tree).includes('connectionbanner'));let submit;walk(tree,x=>{if(x.tag==='button'&&strings(x)==='Javobni yuborish →')submit=x});assert.equal(submit.props.disabled,true);assert.equal(app.state.answer,'A')});
test('password visibility control and empty contest search render',()=>{const {app}=harness();app.state.screen='host';let tree=app.render();let toggle;walk(tree,x=>{if(x.tag==='button'&&strings(x)==='Ko‘rsatish')toggle=x});assert.ok(toggle);toggle.props.onClick();assert.equal(app.state.showPassword,true);setScreen(app,'player','contest');app.state.search='zzzz-no-result';assert.ok(strings(app.render()).includes('Mos masala topilmadi.'))});

test('submitted server answer wins over stale local option selection',()=>{const {app}=harness();setScreen(app,'player','question',{question:{...q,kind:'tf',options:['Rost','Yolg‘on']}});app.state.snap.me={...me,answer:{value:'Rost'}};app.state.answer='Yolg‘on';const options=[];walk(app.render(),x=>{if(x.tag==='button'&&x.props.className?.startsWith('option '))options.push(x)});assert.equal(options.length,2);assert.equal(options[0].props['aria-pressed'],true);assert.equal(options[1].props['aria-pressed'],false)});

test('lobby renders separate accessible participant name and decorative initials',()=>{const {app}=harness();setScreen(app,'host','lobby');let participant;walk(app.render(),x=>{if(x.props.className==='personname')participant=x});assert.ok(participant);assert.equal(strings(participant),'Ali')});

test('Universe join modal selects one of 202 avatars, remembers choice and closes',()=>{
 const {app}=harness();const find=(n,pred)=>{let match;walk(n,x=>{if(!match&&pred(x))match=x});return match};const count=(n,pred)=>{let k=0;walk(n,x=>{if(pred(x))k++});return k};
 let tree=app.render();assert.equal(find(tree,x=>x.props.role==='dialog'),undefined);
 const join=find(tree,x=>x.tag==='button'&&strings(x)==='O‘yinga kirish');assert.ok(join);join.props.onClick();
 tree=app.render();assert.ok(find(tree,x=>x.props.role==='dialog'));assert.equal(count(tree,x=>x.tag==='button'&&x.props.className?.startsWith('avatar-choice')),60);
 find(tree,x=>x.tag==='button'&&x.props['aria-label']==='Anime · 16').props.onClick();
 tree=app.render();assert.equal(count(tree,x=>x.tag==='button'&&x.props.className?.startsWith('avatar-choice')),16);
 find(tree,x=>x.props['aria-label']==='Gojo').props.onClick();assert.equal(app.state.avatarId,'anime-01');assert.equal(find(app.render(),x=>x.props['aria-label']==='Gojo').props['aria-pressed'],true);
 find(app.render(),x=>x.props['aria-label']==='Kirish oynasini yopish').props.onClick();assert.equal(app.state.entryOpen,false);
 assert.equal(find(app.render(),x=>x.props.role==='dialog'),undefined);
});
test('Universe avatar appears in lobby and podium and old players retain initials',()=>{
 const {app}=harness();setScreen(app,'player','lobby');assert.ok(classes(app.render()).includes('avatar-initials'));
 const member={...ranking[0],avatar:'heroes-35'};app.state.snap.room.leaderboard=[member];app.state.snap.me={...me,avatar:'heroes-35'};
 let sprite;walk(app.render(),x=>{if(x.props.className==='avatar-art')sprite=x});assert.ok(sprite);assert.equal(sprite.props.style.backgroundImage,'url(/avatars/heroes.webp)');
 setScreen(app,'player','final',{leaderboard:[member]});assert.ok(classes(app.render()).includes('avatar-art'));
});

test('expanded avatar tabs, search, pagination and optional avatars',()=>{
 const {app}=harness();const find=(n,pred)=>{let match;walk(n,x=>{if(!match&&pred(x))match=x});return match};const count=n=>{let k=0;walk(n,x=>{if(x.tag==='button'&&x.props.className?.startsWith('avatar-choice'))k++});return k};
 find(app.render(),x=>x.tag==='button'&&strings(x)==='O‘yinga kirish').props.onClick();
 for(const [label,n] of [['Naruto · 35',35],['DC · 35',35],['Black Clover · 9',9],['My Hero Academia · 20',20],['Jujutsu Kaisen · 16',16],['Kawaii · 16',16],['Hijab · 8',8],['Muslim boys · 12',12]]){find(app.render(),x=>x.tag==='button'&&x.props['aria-label']===label).props.onClick();assert.equal(count(app.render()),n,label)}
 find(app.render(),x=>x.tag==='button'&&x.props['aria-label']==='Barchasi · 202').props.onClick();assert.equal(count(app.render()),60);find(app.render(),x=>x.tag==='button'&&strings(x)==='Yana 60 ta ko‘rsatish').props.onClick();assert.equal(count(app.render()),120);
 find(app.render(),x=>x.tag==='input'&&x.props.type==='search').props.onChange({target:{value:'Noutbuk'}});assert.equal(count(app.render()),1);find(app.render(),x=>x.props['aria-label']==='Noutbuk').props.onClick();assert.equal(app.state.avatarId,'hijab-08');
 find(app.render(),x=>x.tag==='button'&&strings(x)==='Tanlamaslik').props.onClick();assert.equal(app.state.avatarId,'');
});

test('random avatar respects the active collection and search, including no results',()=>{
 const {app}=harness();
 const get=pred=>{let found;walk(app.render(),x=>{if(!found&&pred(x))found=x});return found};
 const button=label=>get(x=>x.tag==='button'&&strings(x)===label);
 const search=value=>get(x=>x.tag==='input'&&x.props.type==='search').props.onChange({target:{value}});
 button('O‘yinga kirish').props.onClick();
 get(x=>x.props['aria-label']==='Anime · 16').props.onClick();
 search('Nobara');
 button('Tasodifiy').props.onClick();
 assert.equal(app.state.avatarId,'anime-04');
 assert.equal(app.state.avatarSearch,'Nobara');
 assert.equal(app.state.avatarGroup,'anime');
 search('no such portrait');
 assert.equal(button('Tasodifiy').props.disabled,true);
 assert.equal(app.state.avatarId,'anime-04');
});

test('expanded picker exposes every avatar and returns to the filled join form',()=>{
 const {app}=harness();
 const get=pred=>{let found;walk(app.render(),x=>{if(!found&&pred(x))found=x});return found};
 const choices=()=>{const rows=[];walk(app.render(),x=>{if(x.props.className?.startsWith('avatar-choice'))rows.push(x)});return rows};
 get(x=>x.tag==='button'&&strings(x)==='O‘yinga kirish').props.onClick();
 app.setState({name:'Ali',pin:'123456'});
 assert.equal(choices().length,60);
 get(x=>x.props.className?.includes('gallery-open')).props.onClick();
 assert.equal(choices().length,202);
 choices().at(-1).props.onClick();
 get(x=>x.props.className?.includes('gallery-done')).props.onClick();
 assert.equal(app.state.galleryOpen,false);
 assert.equal(app.state.name,'Ali');
 assert.equal(app.state.pin,'123456');
 assert.equal(choices().at(-1).props['aria-pressed'],true);
});

test('mobile navigation exposes six real destinations and all icons have paths',()=>{
 const {app}=harness();let toggle;
 walk(app.render(),n=>{if(n.props['aria-controls']==='site-links')toggle=n});
 assert.equal(toggle.props['aria-expanded'],false);
 toggle.props.onClick();
 const ids=new Set(),links=[];
 walk(app.render(),n=>{
  if(n.props.id)ids.add(n.props.id);
  if(n.tag==='a'&&n.props.href?.startsWith('#'))links.push(n.props.href.slice(1));
  if(n.tag==='path')assert.ok(n.props.d?.length);
 });
 assert.equal(new Set(links).size,6);
 for(const target of links)assert.ok(ids.has(target),target);
 assert.equal(app.state.navOpen,true);
});

test('only exact six-digit room links prefill registration without joining',()=>{
 const {app}=harness('#join=012345');
 assert.equal(app.state.pin,'012345');
 assert.equal(app.state.entryOpen,true);
 assert.equal(app.state.screen,'join');
 assert.ok(!app.state.token);
 for(const hash of ['#join=12345','#join=1234567','#join=12abcd','#join=123456&host=true']){
  const {app}=harness(hash);
  assert.equal(app.state.pin,'');assert.equal(app.state.entryOpen,false);
 }
});
