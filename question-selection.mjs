import {randomInt} from 'node:crypto';
const invalid=message=>Object.assign(new Error(message),{status:400});
const kinds=['output','tf','multi','missing'];
function shuffle(items){const a=[...items];for(let i=a.length-1;i>0;i--){const j=randomInt(i+1);[a[i],a[j]]=[a[j],a[i]]}return a}
export function selectQuestions(bank,{count=32,topicIds,sectionId,perTopic:requested,formats,difficulties}={}){
 const effectiveSection=sectionId??(topicIds===undefined?bank.sections[0].id:undefined);
 const allowed=bank.topics.filter(t=>effectiveSection===undefined||t.sectionId===effectiveSection);
 if(topicIds!==undefined&&(!Array.isArray(topicIds)||!topicIds.length||new Set(topicIds).size!==topicIds.length||topicIds.some(id=>!allowed.some(t=>t.id===id))))throw invalid('Mavzular ro‘yxati yaroqsiz');
 const topics=shuffle(allowed.filter(t=>topicIds===undefined||topicIds.includes(t.id)));
 if(!topics.length)throw invalid('Kamida bitta mavzu tanlang');
 if(requested!==undefined||formats!==undefined||difficulties!==undefined){
 const n=requested??(count===64?4:2), fs=formats??kinds, ds=difficulties??['easy','medium','hard'];
 if(![2,4,8,12,16].includes(n)||!Array.isArray(fs)||!fs.length||new Set(fs).size!==fs.length||fs.some(k=>!kinds.includes(k))||!Array.isArray(ds)||!ds.length||new Set(ds).size!==ds.length||ds.some(d=>!['easy','medium','hard'].includes(d)))throw invalid('Savol filtrlari yaroqsiz');
 const result=[];
 for(const t of topics){
  const pool=shuffle(bank.questions.filter(q=>q.topic===t.id&&fs.includes(q.kind)&&ds.includes(q.difficulty||'easy')));
  const used=new Set(), counts=Object.fromEntries(fs.map(k=>[k,0]));
  for(let i=0;i<n;i++){
   const candidates=pool.filter(q=>!used.has(q.family||q.id));
   if(!candidates.length)throw invalid(t.title+': tanlangan filtrlar uchun '+n+' ta turli savol yetarli emas');
   candidates.sort((a,b)=>counts[a.kind]-counts[b.kind]);
   const q=candidates[0];result.push(q);used.add(q.family||q.id);counts[q.kind]++;
  }
 }
 return shuffle(result)
 }
 const perTopic=count===64?4:2,pairs=shuffle([['output','multi'],['output','missing'],['tf','multi'],['tf','missing']]),selected=[];
 topics.forEach((t,i)=>{const used=new Set();for(const kind of perTopic===4?shuffle(kinds):pairs[i%4]){
 const q=shuffle(bank.questions.filter(q=>q.topic===t.id&&q.kind===kind)).find(q=>!used.has(q.family||q.id));
 if(!q)throw invalid('Mavzu savollari yetarli emas: '+t.title);used.add(q.family||q.id);selected.push(q);
 }});
 return shuffle(selected)
}
