"use strict";
// Compare a midpoint traversal of the prefix tree with all permutations
// of 120 short inputs. Each path is a sequence of complete block IDs.
function testTree(rows,check=false) {
  const trie={children:new Map(),a:0,b:0},n=rows.length
  rows.forEach((row,i)=>{
    let v=trie
    for(let label of row.concat('term'+i)){
      if(!v.children.has(label))v.children.set(label,{a:i,b:i,children:new Map()})
      v=v.children.get(label);v.b=i
    }
  })
  let G=0
  function ordered(v){
    if(!v.children.size)return [v.a]
    const nodes=[...v.children.values()].sort((l,r)=>l.a+l.b-r.a-r.b)
    for(let i=0;i<nodes.length;i++)for(let j=i+1;j<nodes.length;j++)G=Math.max(G,Math.min(nodes[i].b-nodes[j].a,nodes[j].b-nodes[i].a));
    return nodes.flatMap(ordered)
  }
  const seq=ordered(trie);const disp=Math.max(...seq.map((j,t)=>Math.abs(j-t)))
  function gap(a){let g=0;for(let i=0;i<n;i++)for(let j=0;j<i;j++)g=Math.max(g,a[j]-a[i]);return g}
  function hits(a){
    let c=0;
    for(let i=1;i<n;i++){
      let p=rows[a[i-1]],q=rows[a[i]],j=0;while(j<p.length&&j<q.length&&p[j]===q[j])j++;
      c+=j
    } return c
  }
  if(gap(seq)!==G||disp>G||G&&2*disp<G+1)throw Error("order invalid");
  if(check){
    let top=-1,h=n,d=n
    function go(a,mask){
      if(a.length===n){
        let s=hits(a);
        if(s>top){top=s;d=n;h=n}
        if(s===top){h=Math.min(h,gap(a));d=Math.min(d,Math.max(...a.map((j,t)=>Math.abs(j-t))))}
        return
      }
      for(let j=0;j<n;j++)if(!(mask&(1<<j)))go(a.concat(j),mask|(1<<j))
    }
    go([],0);
    if(top!==hits(seq)||G!==h||d>G||G&&2*d<G+1)throw Error("exhaustive mismatch")
  }
  return [G,disp]
}
let seed=77;
function randomByte(){
  seed=(Math.imul(1664525,seed)+1013904223)>>>0;
  return seed>>>24;
}
for(let n=1;n<=8;n++){
  for(let trial=0;trial<15;trial++){
    const rows=Array.from({length:n},()=>Array.from({length:randomByte()%5},()=>randomByte()%3));
    testTree(rows,true);
  }
}
// A witness must be a permutation, attain the stated displacement and
// put both members of each repeated one-block prefix next to each other.
function checkWitness(order, pairs, d) {
  const n=2*d+2;
  const positions=new Map(order.map((id,i)=>[id,i]));
  if(order.length!==n || positions.size!==n ||
     order.some(i=>i<0 || i>=n) ||
     Math.max(...order.map((id,i)=>Math.abs(id-i)))!==d)
    throw Error("invalid displacement witness");
  for(const [a,b] of pairs)
    if(Math.abs(positions.get(a)-positions.get(b))!==1) throw Error("separated pair");
}
for(let d=1;d<=40;d++){
  const last=2*d+1;
  const a=Array.from({length:last+1},(_,i)=>[i===last?0:i]);
  const b=Array.from({length:last+1},(_,i)=>[i>=2*d?i-2*d:i]);
  if(testTree(a)[0]!==d || testTree(b)[0]!==2*d-1)throw Error("sharp examples");
  const first=Array.from({length:2*d},(_,i)=>i+1);
  first.splice(d,0,0,last);
  checkWitness(first,[[0,last]],d);
  const second=Array.from({length:2*d-2},(_,i)=>i+2);
  second.splice(d-1,0,0,last-1,1,last);
  checkWitness(second,[[0,last-1],[1,last]],d);
}
console.log("PASS: 120 permutation searches and 80 extremal spans with witnesses");
