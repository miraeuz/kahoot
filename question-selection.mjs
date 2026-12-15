import {randomInt} from 'node:crypto';
const kinds=['output','tf','multi','missing'];
function shuffle(items){const a=[...items];for(let i=a.length-1;i>0;i--){const j=randomInt(i+1);[a[i],a[j]]=[a[j],a[i]]}return a}
export function selectQuestions(bank,{count=32,topicIds,sectionId}={}){
 const allowed=bank.topics.filter(t=>sectionId===undefined||t.sectionId===sectionId);
 if(topicIds!==undefined&&(!Array.isArray(topicIds)||!topicIds.length||new Set(topicIds).size!==topicIds.length||topicIds.some(id=>!allowed.some(t=>t.id===id))))throw new Error('Mavzular ro‘yxati yaroqsiz');
 const topics=shuffle(allowed.filter(t=>topicIds===undefined||topicIds.includes(t.id)));
 if(!topics.length)throw new Error('Kamida bitta mavzu tanlang');
 const perTopic=count===64?4:2,pairs=shuffle([['output','multi'],['output','missing'],['tf','multi'],['tf','missing']]),selected=[];
 topics.forEach((t,i)=>{const used=new Set();for(const kind of perTopic===4?shuffle(kinds):pairs[i%4]){
 const q=shuffle(bank.questions.filter(q=>q.topic===t.id&&q.kind===kind)).find(q=>!used.has(q.family||q.id));
 if(!q)throw new Error('Mavzu savollari yetarli emas: '+t.title);used.add(q.family||q.id);selected.push(q);
 }});
 return shuffle(selected)
}
