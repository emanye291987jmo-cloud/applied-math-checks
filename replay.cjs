"use strict";
// Each batch starts with an empty cache. Only the immediately preceding
// request's complete 512-token blocks can be reused.
function shared(a,b) {
  let i=0;
  while(i<a.length && i<b.length && a[i]===b[i]) ++i;
  return i;
}

function maximumReuse(w,d) {
  const n=w.length;
  if(!Number.isInteger(d) || d<0 || d>6) throw Error("Choose a displacement from 0 to 6.");
  const width=2*d+1, mask=(1<<width)-1, stride=width+1;
  // The low d initial entries stand for fictitious negative indices.
  let dp=new Map([[((1<<d)-1)*stride+width,0]]);
  for(let pos=0;pos<n;pos++) {
    const next=new Map();
    for(const [state,value] of dp) {
      const occupied=Math.floor(state/stride);
      const last=pos-d-1+(state%stride);
      let free=(~occupied & mask) & ((1<<Math.min(n-pos+d,width))-1);
      // At the left edge of the window, an outstanding item must go now.
      if(!(occupied&1)) free=1;
      while(free) {
        const bit=free & -free;
        free-=bit;
        const j=31-Math.clz32(bit);
        const key=((occupied|bit)>>1)*stride+j;
        const score=value+(pos ? w[last][pos-d+j] : 0);
        if(score>(next.get(key)??-1)) next.set(key,score);
      }
    }
    dp=next;
  }
  let best=-1;
  for (const v of dp.values()) best=Math.max(best,v);
  return best;
}

function replay(source,distances=[0,1,2,3,4]) {
  const groups=new Map();
  let total=0, unlimited=0, requests=0;
  for(const line of source.split(/\r?\n/)) {
    if(!line.trim()) continue;
    const {timestamp,input_length,hash_ids}=JSON.parse(line);
    if(!Number.isInteger(timestamp) || !Number.isInteger(input_length) ||
       input_length<0 || !Array.isArray(hash_ids) || hash_ids.length<Math.floor(input_length/512))
      throw Error("Invalid trace row at request "+(requests+1));
    const blocks=hash_ids.slice(0,Math.floor(input_length/512));
    if(!groups.has(timestamp)) groups.set(timestamp,[]);
    groups.get(timestamp).push(blocks);
    total+=blocks.length;
    requests++;
  }
  const costs=Object.fromEntries(distances.map(d=>[d,0]));
  for(const batch of groups.values()) {
    const trie=new Map();
    let size=0, base=0, prior=[], nodes=0;
    for(const path of batch) {
      size+=path.length;
      base+=shared(prior,path);
      prior=path;
      let at=trie;
      for(const block of path) {
        if(!at.has(block)) { at.set(block,new Map()); ++nodes; }
        at=at.get(block);
      }
    }
    unlimited+=nodes;
    const w=batch.map(x=>batch.map(y=>shared(x,y)));
    for(const d of distances) {
      const reuse=(size-base===nodes)?base:maximumReuse(w,d);
      if(reuse<base || size-reuse<nodes) throw Error("Inconsistent cost");
      costs[d]+=size-reuse;
    }
  }
  return {requests,groups:groups.size,fullBlocks:total,computed:costs,unlimited};
}

// Small independent check by exhaustive permutation search.
function test() {
  let seed=110;
  function rand() { seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed>>>24; }
  for(let n=1;n<=8;n++) for(let t=0;t<12;t++) {
    const paths=Array.from({length:n},()=>Array.from({length:rand()%6},()=>rand()%3));
    const w=paths.map(x=>paths.map(y=>shared(x,y)));
    const best=Array(5).fill(0);
    function brute(mask,pos,prev,d,value) {
      if(pos===n) { for(let k=d;k<=4;k++) best[k]=Math.max(best[k],value);return; }
      for(let i=0;i<n;i++) if(!(mask&(1<<i)) && Math.abs(i-pos)<=4)
        brute(mask|(1<<i),pos+1,i,Math.max(d,Math.abs(i-pos)),value+(pos?w[prev][i]:0));
    }
    brute(0,0,0,0,0);
    for(let d=0;d<=4;d++) if(maximumReuse(w,d)!==best[d]) throw Error("DP mismatch");
  }
}

test();
const fs=require("node:fs");
const files=process.argv.slice(2);
if(!files.length) console.log("480 exhaustive checks PASS. Provide one or more Mooncake trace JSONL paths for replay.");
for(const file of files) {
  const result=JSON.stringify(replay(fs.readFileSync(file==="-" ? 0 : file,"utf8")));
  if(file==="-") console.log(result);
  else console.log(file,result);
}
