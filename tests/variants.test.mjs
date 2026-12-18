import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {buildVariants} from '../scripts/variants.mjs';
const {questions}=JSON.parse(fs.readFileSync(new URL('../bank.json',import.meta.url)));
const variants=buildVariants(questions);
test('three distinct, gradable variants preserve each source family and format',()=>{
 const seen=new Set();
 assert.equal(variants.size,questions.length*3);
 for(const q of questions)for(let v=1;v<=3;v++){
  const row=variants.get(q.id+'~'+v);
  for(const key of ['family','topic','kind','difficulty'])assert.equal(row[key],q[key]);
  const signature=JSON.stringify([row.prompt,row.code,[...row.options].sort()]);
  assert.ok(!seen.has(signature),row.id);seen.add(signature);
  assert.ok(row.prompt&&row.prompt!==q.prompt);
  if(row.options.length){
   const values=[row.answer].flat();
   assert.equal(new Set(values).size,q.kind==='multi'?2:1);
   assert.ok(values.every(a=>row.options.includes(a)));
   assert.equal(new Set(row.options).size,row.options.length);
  }else assert.ok(typeof row.answer==='string'&&row.answer.trim()===row.answer&&row.answer.length);
 }
});
test('inverse logarithm questions ask for exponent, argument and base',()=>{
 const q=questions.find(q=>q.topic===99&&q.kind==='output');
 assert.deepEqual([1,2,3].map(i=>variants.get(q.id+'~'+i).answer),['3','81','5']);
});
