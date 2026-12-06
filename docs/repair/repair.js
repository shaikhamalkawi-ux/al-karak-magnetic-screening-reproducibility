/* SoilScreen Repair: exact finite-archive planning; fixed binary targets only.
 * Deterministic score order (numeric value, ID ascending); no inference of chemistry.
 * The engine is also usable from Node for deterministic testing. */
'use strict';
const DEFAULT_LIMIT=3000000;
function cmpId(a,b){return a.id<b.id?-1:a.id>b.id?1:0;}
function order(a,b){return b.score-a.score||cmpId(a,b);}
function parseCSV(s){
 const rows=[];let row=[],v='',q=false,after=false;
 for(let i=0;i<s.length;i++){
  const c=s[i];if(q){if(c==='"'&&s[i+1]==='"'){v+='"';i++;}else if(c==='"'){q=false;after=true;}else v+=c;continue;}
  if(c==='"'){if(v!==''||after)throw Error('Malformed CSV quote');q=true;continue;}
  if(c===','||c==='\n'||c==='\r'){row.push(v.trim());v='';after=false;if(c!==','){if(c==='\r'&&s[i+1]==='\n')i++;if(row.some(x=>x!==''))rows.push(row);row=[];}}else{if(after&&c.trim()!=='')throw Error('Malformed CSV after quote');v+=c;}
 }
 if(q)throw Error('Unclosed quote');row.push(v.trim());if(row.some(x=>x!==''))rows.push(row);
 if(rows.length<2)throw Error('Need a header and records');const h=rows.shift();h[0]=h[0].replace(/^\uFEFF/,'');if(new Set(h).size!==h.length)throw Error('Duplicate column');
 if(rows.some(r=>r.length!==h.length))throw Error('CSV column count mismatch');
 for(const k of ['id','group','score'])if(!h.includes(k))throw Error('Missing '+k);
 const metals=h.filter(x=>x.startsWith('target_'));if(metals.length>8)throw Error('At most 8 target columns');if(metals.includes('target_D'))throw Error('D is derived automatically; omit target_D');
 const rec=rows.map((r,i)=>{const o=Object.fromEntries(h.map((k,j)=>[k,r[j]]));if(!o.id||!o.group||!o.score||!Number.isFinite(Number(o.score)))throw Error('Invalid ID/group/score at record '+(i+1));
  if(metals.some(k=>!['0','1'].includes(o[k])))throw Error('Every target flag must be 0 or 1; remove all target columns if chemistry is unknown');
  if(h.includes('selected')&&!['0','1'].includes(o.selected))throw Error('selected must be 0 or 1');
  if(h.includes('cap')&&(!/^\d+$/.test(o.cap)||Number(o.cap)<1||!Number.isSafeInteger(Number(o.cap))))throw Error('cap must be a positive integer');
  const t=metals.map(k=>Number(o[k]));if(t.length)t.push(Number(t.some(x=>x)));return {id:o.id,group:o.group,score:Number(o.score),t,i,cap:h.includes('cap')?Number(o.cap):null,selected:h.includes('selected')?Number(o.selected):null};});
 if(new Set(rec.map(r=>r.id)).size!==rec.length)throw Error('IDs must be unique');if(rec.length>2000)throw Error('At most 2,000 records');
 return {rec,labels:metals.length?[...metals.map(x=>x.slice(7)),'D']:[],hasSelected:h.includes('selected')};
}
function prepare(data,c,goal){
 if(!Number.isInteger(c)||c<1||!Number.isInteger(goal)||goal<1||goal>100)throw Error('Invalid cap or percentage');
 const groups=new Map();for(const r of data.rec){if(!groups.has(r.group))groups.set(r.group,[]);groups.get(r.group).push(r);}
 const gs=[...groups].map(([name,rows])=>{if(new Set(rows.map(r=>r.cap)).size!==1)throw Error('cap must agree within each group');return {name,rows:[...rows].sort(order),cap:Math.min(rows.length,rows[0].cap??c)};});
 const totals=data.labels.map((_,j)=>data.rec.reduce((s,r)=>s+r.t[j],0));if(totals.some(t=>t===0))throw Error('Zero-target objectives cannot establish recovery; remove them or define a positive target');
 const quotas=totals.map(t=>Math.ceil(goal*t/100));return {data,gs,totals,quotas,limits:totals.map((t,j)=>t-quotas[j]),n:data.rec.length,m:gs.length};
}
function bits(rows){let b=0n;for(const r of rows)b|=1n<<BigInt(r.i);return b;}
function has(b,i){return Boolean(b&(1n<<BigInt(i)));}
function select(p,caps,B){const capacity=caps.reduce((a,b)=>a+b,0);if(B<p.m||B>capacity)return null;const base=p.gs.map(g=>g.rows[0]);const extra=p.gs.flatMap((g,j)=>g.rows.slice(1,caps[j])).sort(order);return bits([...base,...extra.slice(0,B-p.m)]);}
function counts(p,b){return p.gs.map(g=>g.rows.reduce((s,r)=>s+Number(has(b,r.i)),0));}
function hits(p,b){return p.totals.map((_,j)=>p.data.rec.reduce((s,r)=>s+(has(b,r.i)?r.t[j]:0),0));}
function detail(p,b){const ks=counts(p,b),B=ks.reduce((a,b)=>a+b,0),A=ks.reduce((s,k,j)=>s+Math.max(0,k-p.gs[j].cap),0),E=ks.reduce((s,k,j)=>s+Number(k>p.gs[j].cap),0);return {B,E,A,counts:ks,caps:ks.map((k,j)=>Math.max(k,p.gs[j].cap)),changes:p.gs.flatMap((g,j)=>ks[j]>g.cap?[`${g.name}: ${g.cap} → ${ks[j]}`]:[]),ids:p.data.rec.filter(r=>has(b,r.i)).map(r=>r.id),hits:hits(p,b)};}
function dominates(a,b){return a.B<=b.B&&a.E<=b.E&&a.A<=b.A;}
function nondom(items){const out=[];for(const x of items.sort((a,b)=>a.B-b.B||a.E-b.E||a.A-b.A)){if(!out.some(y=>dominates(y,x)))out.push(x);}return out;}
function solve(data,{cap=2,goal=80,budget,mode='ideal',limit=DEFAULT_LIMIT}={}){
 const p=prepare(data,cap,goal);if(!Number.isInteger(budget)||budget<1||budget>p.n)throw Error('Invalid assay count');
 const caps=p.gs.map(g=>g.cap),baseline=select(p,caps,budget);const common={n:p.n,m:p.m,labels:p.data.labels,totals:p.totals,quotas:p.quotas,budget,capacity:caps.reduce((a,b)=>a+b,0)};
 if(!p.totals.length)return {...common,status:'CANDIDATE_ONLY',candidate:baseline===null?null:detail(p,baseline),reason:'No reference target flags; recovery and cap repair cannot be certified.'};
 if(!['ideal','policy','swap'].includes(mode))throw Error('Unknown mode');
 let ref=baseline;if(mode==='swap'&&data.hasSelected)ref=bits(data.rec.filter(r=>r.selected));
 if(mode==='swap'){
  if(ref===null)return {...common,status:'BASELINE_INFEASIBLE',reason:'Requested exact count cannot cover groups under the baseline caps.'};
  const z=detail(p,ref);if(z.B!==budget||z.counts.some((k,j)=>k<1||k>caps[j]))throw Error('Reference list violates exact count or group limits');
 }
 if(p.n>200||p.gs.some(g=>g.rows.length>12&&mode!=='policy'))return {...common,status:'HOLD',reason:'Exact solver work domain exceeded (200 records; max group size 12 for unrestricted repair).'};
 let work=0,peak=1;function tick(){if(++work>limit)throw Error('WORK_LIMIT');}
 function local(g,j,maxCount=null){const r=g.rows,gm=bits(r),gt=p.totals.map((_,k)=>r.reduce((s,x)=>s+x.t[k],0)),out=new Map();
  const add=(sel)=>{tick();const k=sel.length,sm=bits(sel),mis=gt.map((t,a)=>t-sel.reduce((s,x)=>s+x.t[a],0));if(mis.some((v,a)=>v>p.limits[a]))return;const e=Number(k>g.cap),a=Math.max(0,k-g.cap),loss=mode==='swap'?sel.reduce((s,x)=>s+Number(!has(ref,x.i)),0):0;const key=[...mis,k,e,a,loss].join(',');if(!out.has(key))out.set(key,{mis,k,e,a,loss,sm});};
  if(mode==='policy'){for(let k=Math.min(g.cap,maxCount);k<=maxCount;k++)add(r.slice(0,k));}
  else{const hi=mode==='swap'?g.cap:r.length;for(let mask=1;mask<(1<<r.length);mask++){const sel=[];for(let a=0;a<r.length;a++)if(mask>>a&1)sel.push(r[a]);if(sel.length<=hi)add(sel);}}
  return [...out.values()];}
 function dp(maxCounts=null){const loc=p.gs.map((g,j)=>local(g,j,maxCounts?maxCounts[j]:null)).sort((a,b)=>a.length-b.length);if(loc.some(a=>!a.length))return [];
  const zero=p.totals.map(()=>0);let d=new Map([['0',{mis:zero,B:0,E:0,A:0,loss:0,mask:0n}]]);
  for(const opts of loc){const nd=new Map();for(const s of d.values())for(const o of opts){tick();const mis=s.mis.map((x,j)=>x+o.mis[j]),B=s.B+o.k,E=s.E+o.e,A=s.A+o.a,loss=s.loss+o.loss;if(mis.some((v,j)=>v>p.limits[j])||(mode==='swap'&&B>budget))continue;const key=[...mis,...(mode==='swap'?[B]:[E,A])].join(',');const old=nd.get(key);if(!old||(mode==='swap'?loss<old.loss:B<old.B))nd.set(key,{mis,B,E,A,loss,mask:s.mask|o.sm});}d=nd;peak=Math.max(peak,d.size);if(d.size>100000)throw Error('WORK_LIMIT');if(!d.size)break;}
  return [...d.values()];}
 try{
  if(mode==='swap'){const f=dp().filter(s=>s.B===budget).sort((a,b)=>a.loss-b.loss);if(!f.length)return {...common,status:'INFEASIBLE',reason:'No same-count list can satisfy all fixed targets and baseline caps.',work,peak,reference:detail(p,ref)};const w=f[0];return {...common,status:'EXACT_REFERENCE',work,peak,swaps:w.loss,reference:detail(p,ref),repaired:detail(p,w.mask),remove:p.data.rec.filter(r=>has(ref,r.i)&&!has(w.mask,r.i)).map(r=>r.id),add:p.data.rec.filter(r=>!has(ref,r.i)&&has(w.mask,r.i)).map(r=>r.id)};}
  let all=new Map();const add=(s)=>{const k=[s.B,s.E,s.A].join(',');if(!all.has(k))all.set(k,s);};
  if(mode==='ideal')dp().forEach(add);else{const ex=p.gs.flatMap(g=>g.rows.slice(1)).sort(order),mx=p.gs.map(()=>1),idx=new Map(p.gs.map((g,j)=>[g.name,j]));for(let cut=0;cut<=ex.length;cut++){if(cut)mx[idx.get(ex[cut-1].group)]++;for(const s of dp(mx))add(s);}}
  const frontier=nondom([...all.values()]).map(s=>{const d=detail(p,s.mask);if(d.hits.some((v,j)=>v<p.quotas[j]))throw Error('Internal witness failure');if(mode==='policy'&&select(p,d.caps,d.B)!==s.mask)throw Error('Internal policy witness failure');return d;});
  return {...common,status:'EXACT_REFERENCE',mode,work,peak,frontier,baseline:baseline===null?null:detail(p,baseline),within_budget:frontier.filter(x=>x.B<=budget).length};
 }catch(e){if(e.message==='WORK_LIMIT')return {...common,status:'HOLD',reason:'Exact work limit reached; no partial optimum is reported.'};throw e;}
}
if(typeof module!=='undefined'&&module.exports)module.exports={parseCSV,prepare,solve,detail,select,hits};
