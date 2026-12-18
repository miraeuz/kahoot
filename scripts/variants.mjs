// Keep the question family and format selected by the quiz planner.
// Generate stable IDs so a saved room can resume after a server restart.
const legacy={
 Q04:'7',Q08:'AB',Q12:'A',Q16:'Mirae',Q20:'7 3',Q24:'1',Q28:"<class 'int'>",Q32:'Yosh: 17',
 Q36:'9.0',Q40:'None',Q44:'5',Q48:'molas',Q52:'python',Q56:'*****',Q60:'Ball: 5',Q64:'A\nB'
};
function context(prompt){
 if(!/^(Model:|Mashqdagi |Kod arena_demo|Kod bevosita )/.test(prompt))return '';
 return prompt.split(/(?<=\. )(?=Konsol|Ikki |[A-Z][^ ]* uchun)/)[0]===prompt
  ? prompt.slice(0,prompt.lastIndexOf('. ')+2) : prompt.split(/(?<=\. )(?=Konsol|Ikki |[A-Z][^ ]* uchun)/)[0];
}
function logarithm(v){
 const [a,c]=[[3,2],[4,3],[3,5]][v],b=c**a;
 const name='abc'[v],known=[['b',b],['c',c],['a',a]].filter(([k])=>k!==name);
 return {code:'import math\n'+known.map(([k,n])=>k+' = '+n).join('\n')+'\n# a = math.log(b, c)',
 prompt:'a = log(b, c). '+name+' ning butun qiymatini toping (c > 1).',
 answer:String([a,b,c][v]),why:'c ** a = b, ya’ni '+c+' ** '+a+' = '+b+'.'};
}
function trace(q,v,outputs,shift=0){
 const blank=q.kind==='missing';
 let code=blank?q.code.replace('___',()=>q.answer):q.code;
 const source=blank?outputs.get(q.topic+'|'+code):q;
 const result=source?.answer??legacy[q.id];
 if(result===undefined)throw Error('Unknown trace '+q.id);
 if(q.id==='Q16')code+='\nprint(ism)';
 if(q.id==='Q24')code+='\nf()\nprint(x)';
 if(q.id==='Q40')code+='\nprint(natija)';
 const prefix=q.id==='Q16'?'Kirish qiymati Mirae. ':context(source?.prompt||'');
 const lines=result.split('\n'),i=v%lines.length,line=lines[i],chars=Array.from(line);
 const label=lines.length===1?'Natija':(i+1)+'-qator';
 let task,answer;
 if(/^-?\d+$/.test(line)&&Number.isSafeInteger(Number(line)*10)){
  const n=Number(line),m=2+[...q.id].reduce((a,c)=>a+c.charCodeAt(0),0)%7;
  if(blank){
   const expressions=['x + ___ = '+(n+m),'___ - x = '+m,'___ + '+m+' = 2 * x'];
   task=label+' qiymatini x deb oling. '+expressions[v]+'. Bo‘sh joydagi sonni toping.';
   answer=[m,n+m,2*n-m][v];
  }else{
   task=label+' qiymatini x deb oling. '+['x + '+m,'x * '+m,m+' - x'][v]+' nechaga teng?';
   answer=[n+m,n*m,m-n][v];
  }
 }else{
  

  const pos=chars.findLastIndex(c=>c.trim());
  if(blank){
   task=label+' matnini s deb oling. '+['s['+pos+'] o‘rnidagi belgini qo‘shtirnoqsiz yozing.','len(s) + 2 = ___ . Sonni yozing.','s[::-1] = ___ . Natijani qo‘shtirnoqsiz yozing.'][v];
   answer=[chars[pos],chars.length+2,chars.slice().reverse().join('')][v];
  }else{
   task=label+' matnini s deb oling. '+['len(s)','s[::-1]','s + s'][v]+' natijasini qo‘shtirnoqsiz yozing.';
   answer=[chars.length,chars.slice().reverse().join(''),line+line][v];
  }
 }
 if(shift){
  const n=shift*3+v;
  const numeric=/^-?\d+$/.test(line)&&Number.isSafeInteger(Number(line));
  const value=numeric?Number(line):chars.length;
  task=label+(numeric?' qiymatini':' matnining uzunligini')+' x deb oling. '+
   (blank?'___ + x = '+n+'. Bo‘sh joydagi sonni toping.':'x - '+n+' nechaga teng?');
  answer=blank?n-value:value-n;
 }
 return {code,prompt:prefix+task,answer:String(answer),why:label+' = '+JSON.stringify(line)+'. Javob: '+answer};
}
function choices(q,v,shift=0){
 if(shift){
  const move=s=>s.replace(/^(\d+)-qator/,(_,n)=>(Number(n)+shift)+'-qator');
  q={...q,code:'print(*range('+shift+'), sep="\\n")\n'+q.code,options:q.options.map(move),answer:q.answer.map(move)};
 }
 const good=q.answer,bad=q.options.filter(o=>!good.includes(o));
 const prefix=context(q.prompt);
 if(v===0)return {code:q.code,options:q.options,prompt:prefix+'Ikki noto‘g‘ri variantni belgilang.',answer:bad,why:'To‘g‘ri variantlar: '+good.join(' · ')};
 const groupA=[good[v-1],bad[0]];
 const options=q.options.map(o=>(groupA.includes(o)?'A · ':'B · ')+o);
 const answer=options.filter((o,i)=>groupA.includes(q.options[i])===good.includes(q.options[i]));
 return {code:q.code,prompt:prefix+'A dan to‘g‘ri, B dan noto‘g‘ri variantni tanlang.',options,answer,why:'To‘g‘ri fikrlar: '+good.join(' · ')+'. '+q.why};
}
function claims(q,v,peers,shift=0){
 const pool=peers.get(q.topic).filter(p=>p.prompt!==q.prompt&&(!q.code||!p.code));
 let other=pool[v%pool.length];
 if(shift){
  const n=2+shift+v,truth=(n%2===0),value=truth?n*n:n*n+1;
  other={code:'',prompt:'Oxirgi qo‘shimcha qator '+value+' ni chiqaradi.',answer:truth?'Rost':'Yolg‘on',why:n+' ** 2 = '+n*n};
  q={...q,code:q.code+'\nprint('+n+' ** 2)',prompt:'Oxirgi print buyrug‘isiz: '+q.prompt};
 }
 const a=q.answer==='Rost',b=other.answer==='Rost';
 const condition=['Ikkala fikr ham to‘g‘rimi?','Faqat bitta fikr to‘g‘rimi?','Kamida bitta fikr to‘g‘rimi?'][v];
 return {code:q.code||other.code,prompt:'A) '+q.prompt.replace(/ Rostmi\?$/,'')+'  B) '+other.prompt.replace(/ Rostmi\?$/,'')+'  '+condition,
  answer:[a&&b,a!==b,a||b][v]?'Rost':'Yolg‘on',why:'A — '+q.answer+'. '+q.why+' B — '+other.answer+'. '+other.why};
}
export function buildVariants(questions){
 const seen=new Set();
 const outputs=new Map(),peers=new Map(),variants=new Map();
 for(const q of questions){
  if(q.kind==='output')outputs.set(q.topic+'|'+q.code,q);
  if(q.kind==='tf'){if(!peers.has(q.topic))peers.set(q.topic,[]);peers.get(q.topic).push(q)}
 }
 for(const q of questions){
  for(let v=0;v<3;v++){
   let diff,key;
   for(let shift=0;shift<=20;shift++){
    diff=q.topic===99&&q.kind==='output'?logarithm(v):
     q.kind==='multi'?choices(q,v,shift):q.kind==='tf'?claims(q,v,peers,shift):trace(q,v,outputs,shift);
    key=JSON.stringify([diff.prompt,diff.code,[...(diff.options||q.options)].sort()]);
    if(!seen.has(key))break;
    if(shift===20)throw Error('Repeated variant '+q.id);
   }
   seen.add(key);
   const id=q.id+'~'+(v+1);
   variants.set(id,{...q,...diff,id,seconds:Math.max(40,q.seconds)});
  }
 }
 return variants;
}
