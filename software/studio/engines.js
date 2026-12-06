const lite=(()=>{ 'use strict'; const tr=(a,b)=>b;const MAG=['field','coarse','fine'];const DEMO=`id,group,coarse,fine,target_Zn,target_Pb,site_code\nA01,A,12,22,1,1,P1\nA02,A,11,19,1,0,P1\nA03,A,8,20,0,1,P2\nA04,A,10,17,0,0,P2\nA05,A,9,17,0,0,P3\nA06,A,7,14,0,0,P3\nB01,B,16,28,0,1,P4\nB02,B,13,31,1,1,P4\nB03,B,12,30,0,1,P5\nB04,B,15,25,0,0,P5\nB05,B,14,21,0,0,P6\nB06,B,11,20,0,0,P6`;const name=r=>({random:tr('العشوائي','Random'),field:tr('الميداني','Field'),coarse:tr('الخشن','Coarse'),fine:tr('الناعم','Fine')}[r]||r);const cmp=(a,b)=>a<b?-1:a>b?1:0;const esc=s=>String(s).replace(/[&<>"']/g,x=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[x]));const num=n=>Number.isInteger(n)?String(n):n.toFixed(2);const range=(l,h)=>l===h?num(l):num(l)+'–'+num(h);function err(a,b){throw Error(tr(a,b))}

function parseCSV(text){let result=[],row=[],v='',q=false,closed=false;let s=text.replace(/^\uFEFF/,'');for(let i=0;i<s.length;i++){let c=s[i];if(q){if(c==='"'){if(s[i+1]==='"'){v+='"';i++}else{q=false;closed=true}}else v+=c;continue}if(c==='"'&&!v&&!closed){q=true;continue}if(c===','||c==='\n'||c==='\r'){row.push(v.trim());v='';closed=false;if(c!==','){if(c==='\r'&&s[i+1]==='\n')i++;if(row.some(x=>x!==''))result.push(row);row=[]}}else{if(closed||c==='"')err('تنسيق CSV غير صالح','Invalid CSV quoting');v+=c}}if(q)err('اقتباس غير مغلق في CSV','Unclosed CSV quote');row.push(v.trim());if(row.some(x=>x!==''))result.push(row);return result}
function ingest(s){let a=parseCSV(s);if(a.length<2)err('أدخل رأس الأعمدة وصفًا واحدًا على الأقل','Include a header and at least one record');let h=a.shift();if(h.length!==new Set(h).size||!h.includes('id'))err('يلزم عمود id وأسماء أعمدة فريدة','Unique headers and id required');let routes=MAG.filter(r=>h.includes(r)),targets=h.filter(x=>/^target_[A-Za-z0-9_-]+$/.test(x));if(!routes.length||a.length>2000||targets.length>30)err('يلزم قياس مغناطيسي واحد على الأقل؛ الحد 2000 سجل و30 هدفًا','At least one magnetic column; max 2,000 records and 30 targets');if(h.some(x=>!['id','group','site_code',...MAG,...targets].includes(x)))err('أسماء الأعمدة غير مطابقة للقالب','Unrecognized column; use the template');let ids=new Set(),rows=a.map(r=>{if(r.length!==h.length)err('عدد أعمدة غير متطابق','Unequal column count');let x=Object.fromEntries(h.map((k,i)=>[k,r[i]]));if(!x.id||ids.has(x.id)||x.id.length>200)err('معرفات فارغة أو مكررة أو طويلة','Blank, duplicate or overlong ID');ids.add(x.id);let o={id:x.id,group:h.includes('group')?x.group:'all',site_code:h.includes('site_code')?x.site_code:null,m:{},t:{}};if(h.includes('site_code')&&!o.site_code)err('رمز موقع فارغ','Missing site_code');if(!o.group)err('فئة نشاط فارغة','Missing group');for(let k of routes){if(!x[k]||!/^[-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?$/.test(x[k])||!Number.isFinite(Number(x[k])))err('قياس مغناطيسي مفقود أو غير صالح','Missing or invalid magnetic score');o.m[k]=Number(x[k])}for(let k of targets){if(!['0','1'].includes(x[k]))err('الأهداف الكيميائية يجب أن تكون 0 أو 1','Target flags must be 0 or 1');o.t[k]=Number(x[k])}return o});return{rows,routes,targets,hasGroup:h.includes('group'),hasSite:h.includes('site_code')}}

function groups(d,design){let g=new Map();for(let r of d.rows){let k=design==='groups'?r.group:'all';if(!g.has(k))g.set(k,[]);g.get(k).push(r)}return[...g].sort((a,b)=>cmp(a[0],b[0]))}
function quotas(g,k){let n=g.reduce((s,a)=>s+a[1].length,0),q=g.map(([key,r])=>({key,r,k:Math.floor(k*r.length/n),rem:k*r.length%n}));let left=k-q.reduce((s,a)=>s+a.k,0);for(let a of [...q].sort((a,b)=>b.rem-a.rem||cmp(a.key,b.key)).slice(0,left))a.k++;return q}
function y(r,goal){if(goal==='none')return 0;let vals=Object.values(r.t);return goal==='sites'?Number(vals.some(Boolean)):goal==='inc'?vals.reduce((s,v)=>s+v,0):r.t[goal]}
function gcd(a,b){while(b){[a,b]=[b,a%b]}return a}function add(a,b){let p=a[0]*b[1]+b[0]*a[1],q=a[1]*b[1],g=gcd(p,q);return[p/g,q/g]}const frac=(n,d)=>[BigInt(n),BigInt(d)];const val=q=>Number(q[0]*1000000000n/q[1])/1e9;const ge=(x,q)=>BigInt(x)*q[1]>=q[0];
function seeded(seed){let x=seed>>>0;return n=>{let z,limit=4294967296-(4294967296%n);do{x=(x+0x6D2B79F5)>>>0;let t=x;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);z=(t^(t>>>14))>>>0}while(z>=limit);return z%n}}
function shuffled(r,rng){let a=[...r].sort((a,b)=>cmp(a.id,b.id));for(let i=a.length-1;i>0;i--){let j=rng(i+1);[a[i],a[j]]=[a[j],a[i]]}return a}
function curves(d,design,goal){let g=groups(d,design),n=d.rows.length;let pre=g.map(([key,r])=>({key,r,orders:Object.fromEntries(d.routes.map(route=>[route,[...r].sort((a,b)=>b.m[route]-a.m[route]||cmp(a.id,b.id))])),tot:r.reduce((s,x)=>s+y(x,goal),0)}));function evaluate(k,seed,withLists=false){let q=quotas(g,k),out={random:{lo:0,hi:0,exp:[0n,1n],list:[]}},rng=seeded(seed);for(let r of d.routes)out[r]={lo:0,hi:0,list:[]};for(let i=0;i<q.length;i++){let b=q[i].k,p=pre[i];out.random.exp=add(out.random.exp,frac(b*p.tot,p.r.length));if(withLists)out.random.list.push(...shuffled(p.r,rng).slice(0,b).map(r=>({r,group:p.key})));for(let route of d.routes){let a=p.orders[route],lo=0,hi=0;if(b){let v=a[b-1].m[route],above=a.filter(r=>r.m[route]>v),equal=a.filter(r=>r.m[route]===v),ys=equal.map(r=>y(r,goal)).sort((x,z)=>x-z),need=b-above.length,s=above.reduce((t,r)=>t+y(r,goal),0);lo=s+ys.slice(0,need).reduce((s,x)=>s+x,0);hi=s+ys.slice(ys.length-need).reduce((s,x)=>s+x,0)}out[route].lo+=lo;out[route].hi+=hi;if(withLists)out[route].list.push(...a.slice(0,b).map(r=>({r,group:p.key})))}}out.random.lo=out.random.hi=val(out.random.exp);return out}return{evaluate,n}}
function headroom(curve,route,k,ref){let h=-1;for(let l=0;l<=k;l++){let row=curve.evaluate(k-l,1)[route];if(!ge(row.lo,ref))break;h=l}return h}
function mul(a,b){let p=a[0]*b[0],q=a[1]*b[1],g=gcd(p,q);return[p/g,q/g]}
function comb(n,k){if(k<0||k>n)return 0n;k=Math.min(k,n-k);let c=1n;for(let j=1;j<=k;j++)c=c*BigInt(n-j+1)/BigInt(j);return c}
// Exact fixed-target subset count distribution. Each stratum is sampled uniformly without replacement.
// Limit computational work rather than approximate a probability silently.
function randomPMF(d,design,k,goal){
 let work=0; const tick=()=>{if(++work>1500000)throw Error('Exact distribution work limit');};
 const qs=quotas(groups(d,design),k); let combined=new Map([[0,1n]]),den=1n;
 for(const a of qs){
  const hist=new Map(); for(const r of a.r){const v=y(r,goal);hist.set(v,(hist.get(v)||0)+1)}
  const counts=[...hist].sort((a,b)=>a[0]-b[0]);
  let dp=Array.from({length:a.k+1},()=>new Map());dp[0].set(0,1n);let processed=0;
  for(const [v,m] of counts){
   const nxt=Array.from({length:a.k+1},()=>new Map());const c=[1n];
   for(let j=1;j<=Math.min(m,a.k);j++)c.push(c[j-1]*BigInt(m-j+1)/BigInt(j));
   const remaining=a.r.length-processed-m;
   for(let taken=0;taken<=Math.min(processed,a.k);taken++)for(const [score,ways] of dp[taken]){
    const low=Math.max(0,a.k-taken-remaining),high=Math.min(m,a.k-taken);
    for(let j=low;j<=high;j++){tick();const z=score+j*v,map=nxt[taken+j];map.set(z,(map.get(z)||0n)+ways*c[j]);}
   }
   dp=nxt;processed+=m;
  }
  const z=new Map(); for(const [x,wx] of combined)for(const [y,wy] of dp[a.k]){tick();z.set(x+y,(z.get(x+y)||0n)+wx*wy)}
  combined=z;den*=comb(a.r.length,a.k);
 }
 if([...combined.values()].reduce((x,y)=>x+y,0n)!==den)throw Error('Subset-count invariant failed');
 return {counts:combined,den};
}
function exactTail(p,s){return [ [...p.counts].reduce((sum,[v,w])=>v>=s?sum+w:sum,0n),p.den]}
function tailRange(p,lo,hi){return [exactTail(p,hi),exactTail(p,lo)]}
function probabilityText(q){if(q[0]===0n)return '0%';if(q[0]===q[1])return '100%';let x=100*val(q);return x<0.01?'<0.01%':x>99.99?'>99.99%':x.toFixed(2)+'%'}
function probabilityRange(a){return esc(probabilityText(a[0]))+(a[0][0]*a[1][1]===a[1][0]*a[0][1]?'':'–'+esc(probabilityText(a[1])))}
function percentRange(lo,hi,total){return total?range(100*lo/total,100*hi/total)+'%':'—'}

function geoCount(list,goal){return {all:new Set(list.map(x=>x.r.site_code)).size,target:goal==='none'?null:new Set(list.filter(x=>y(x.r,goal)>0).map(x=>x.r.site_code)).size}}
function geoExpected(d,design,k,goal){let q=quotas(groups(d,design),k),codes=[...new Set(d.rows.map(r=>r.site_code))],ans=[0n,1n];for(let code of codes){let miss=[1n,1n];for(let a of q){let h=a.r.filter(r=>r.site_code===code&&(goal==='none'||y(r,goal)>0)).length;if(h)miss=mul(miss,[comb(a.r.length-h,a.k),comb(a.r.length,a.k)])}ans=add(ans,[miss[1]-miss[0],miss[1]])}return ans}

return {ingest,groups,quotas,y,curves,headroom,frac,val,ge,randomPMF,tailRange,probabilityText,geoCount,geoExpected,DEMO,comb};})();
const repair=(()=>{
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

return {parseCSV,solve};})();
const coverage=(()=>{
function plan(d){const int=x=>Number.isSafeInteger(x),capInt=x=>int(x)&&x>=0&&x<=1000000;const p=d.target_percent;if(!int(p)||p<1||p>100)throw Error('Recovery must be an integer from 1 to 100.');if(!Array.isArray(d.groups)||!d.groups.length||d.groups.length>1000)throw Error('Use 1–1000 groups.');const names=new Set();let N=0,A=0,Q=0;for(const g of d.groups){if(typeof g.group!=='string'||!g.group.trim()||names.has(g.group)||![g.n,g.cap,g.measured].every(capInt)||g.measured>g.cap||g.cap>g.n)throw Error('Unique group names and 0 ≤ acquired ≤ cap ≤ total are required.');names.add(g.group);N+=g.n;A+=g.measured;Q+=g.cap-g.measured;}if(!N||N>1000000)throw Error('Use 1–1,000,000 records.');const h=d.observed_hits;if(!Array.isArray(h)||!h.length||h.length>1000||!h.every(v=>int(v)&&v>=0&&v<=A))throw Error('All observed hits must be integers between zero and acquired panels.');const c=d.calibration_records;if(!capInt(c))throw Error('Invalid calibration count.');const u=N-A,m=Math.min(...h),best=u===0&&m===0?null:Math.max(0,Math.ceil((p*u-(100-p)*m)/100),Number(m===0)),worst=Math.max(0,u-Math.floor((100-p)*m/p)),passes=h.map(v=>v>0&&100*v>=p*(v+u));return {frame:N,measured:A,unmeasured:u,remaining_capacity:Q,lower_recovery_fractions:h.map(v=>v+u?`${v}/${v+u}`:null),joint_positive_certificate:passes.every(Boolean),best_case_additional_for_joint_positive:best,worst_case_additional_for_each_pass_or_absence:worst,positive_certificate_possible_under_cap:best!==null&&best<=Q,worst_case_resolution_under_cap:worst<=Q,minimum_added_total_cap_slots_best_case:best===null?null:Math.max(0,best-Q),minimum_added_total_cap_slots_worst_case:Math.max(0,worst-Q),all_in_acquired:c+A,all_in_at_best_case:best===null?null:c+A+best,all_in_at_worst_case_resolution:c+A+worst,all_in_at_executed_cap:c+A+Q};}

return {plan};})();
