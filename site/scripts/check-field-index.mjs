// Run against a clean build. Ignore any unrelated copies in the output folder.
import { readFileSync, readdirSync } from 'node:fs';
import { parse } from 'parse5';
import assert from 'node:assert/strict';
import { outputDir } from '../base.mjs';
const dir = outputDir + '/topics';
const attr = (e,k) => e.attrs?.find(a => a.name === k)?.value;
const all = e => [e,...(e.childNodes ?? []).flatMap(all)];
const byClass = (e,c) => all(e).filter(n => attr(n,'class')?.split(' ').includes(c));
const label = e => all(e).map(n => n.value ?? '').join('').trim();
let chapters=0, links=0;
for (const topic of readdirSync(dir,{withFileTypes:true})) {
  if (!topic.isDirectory()) continue;
  const page=parse(readFileSync(dir+'/'+topic.name+'/index.html','utf8'));
  const entries=byClass(page,'fs-entry');
  const indices=byClass(page,'fs-index');
  assert.equal(indices.length,Number(entries.length>=4),topic.name);
  if (!indices.length) continue;
  const [index]=indices;
  assert.equal(index.tagName,'details');
  assert.equal(attr(index,'open'),undefined);
  const ids=all(page).map(n=>attr(n,'id'));
  assert.equal(ids.filter(id=>id==='field-index').length,1);
  assert(all(index).some(n=>n.tagName==='summary' && attr(n,'id')==='field-index'));
  const anchors=all(index).filter(n=>n.tagName==='a');
  assert.equal(anchors.length,entries.length);
  entries.forEach((entry,i)=>{
    const id=attr(entry,'id');
    assert.equal(ids.filter(x=>x===id).length,1);
    assert.equal(attr(anchors[i],'href'),'#'+id);
    assert.equal(label(anchors[i]),label(byClass(entry,'fs-label')[0]));
    assert.deepEqual(byClass(entry,'fs-return').map(n=>attr(n,'href')),['#field-index']);
    links++;
  });
  chapters++;
}
assert(chapters>0);
console.log({chapters,links});
