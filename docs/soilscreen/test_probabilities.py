from pathlib import Path
from itertools import combinations, product
from collections import Counter
from fractions import Fraction
import random,json,math,csv
from playwright.sync_api import sync_playwright
P=Path(__file__).resolve().parent
rng=random.Random(9013); cases=[]; expected=[]
for _ in range(40):
 n=rng.randint(3,9)
 rows=[dict(id=str(i),group=rng.choice('ABC'),m={'fine':rng.randint(1,4)},t={'target_Zn':rng.randrange(2),'target_Pb':rng.randrange(2),'target_Cu':rng.randrange(2)}) for i in range(n)]
 d=dict(rows=rows,routes=['fine'],targets=list(rows[0]['t']),hasGroup=True)
 for mode in ['all','groups']:
  groups={}
  for r in rows:groups.setdefault(r['group'] if mode=='groups' else 'all',[]).append(r)
  for k in range(n+1):
   q={g:k*len(a)//n for g,a in groups.items()}
   for g in sorted(groups,key=lambda g:(-(k*len(groups[g])%n),g))[:k-sum(q.values())]:q[g]+=1
   ss=[sum(map(list,x),[]) for x in product(*(list(combinations(a,q[g])) for g,a in groups.items()))]
   for goal in ['sites','inc','target_Zn']:
    def yy(r):return int(any(r['t'].values())) if goal=='sites' else sum(r['t'].values()) if goal=='inc' else r['t'][goal]
    hist=Counter(sum(map(yy,s)) for s in ss)
    cases.append(dict(d=d,mode=mode,k=k,goal=goal));expected.append(hist)
checks=0
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox']);page=b.new_page(viewport={'width':1100,'height':900},accept_downloads=True);errs=[];net=[]
 page.on('pageerror',lambda e:errs.append(str(e)));page.on('request',lambda r:net.append(r.url) if r.url.startswith(('http:','https:')) else None)
 page.set_content((P/'index.html').read_text());assert page.locator('#results').is_visible()
 res=page.evaluate('''xs=>xs.map(x=>{let z=randomPMF(x.d,x.mode,x.k,x.goal);return {den:String(z.den),counts:[...z.counts].map(([v,w])=>[v,String(w)]),tails:Array.from({length:x.k*3+2},(_,i)=>exactTail(z,i).map(String))}})''',cases)
 for h,a in zip(expected,res):
  assert {v:int(w) for v,w in a['counts']}==dict(h); checks+=1
  assert int(a['den'])==sum(h.values());checks+=1
  for i,(num,den) in enumerate(a['tails']):assert Fraction(int(num),int(den))==Fraction(sum(w for v,w in h.items() if v>=i),sum(h.values()));checks+=1
 # Both languages, synthetic example, output files and no-chemistry gate.
 page.locator('#lang').click();assert 'Absolute recovery and random-reference risk' in page.locator('#assessment').inner_text();checks+=1
 page.select_option('#goal','inc');page.locator('#run').click();assert page.evaluate('last.total')==8;checks+=1
 assert page.evaluate('last.out.fine.lo')==6;checks+=1
 assert page.evaluate('last.heads.fine.coarse')==2;checks+=1
 with page.expect_download() as dl:page.locator('#exportEval').click()
 rows=list(csv.DictReader(Path(dl.value.path()).open()));f=next(x for x in rows if x['route']=='fine');assert f['absolute_recovery_min_pct']=='75';assert Fraction(f['random_ge_route_tail_min_exact'])==Fraction(f['random_ge_route_tail_max_exact']);checks+=2
 with page.expect_download() as dl:page.locator('#exportCurves').click()
 rows=list(csv.DictReader(Path(dl.value.path()).open()));assert len(rows)==15 and next(x for x in rows if x['route']=='fine' and x['assay_count']=='4')['recovery_min']=='6';checks+=1
 page.evaluate('loadText("id,fine\\na,1\\nb,2")');assert page.locator('#exportCurves').is_hidden();assert page.locator('#exportEval').is_hidden();assert 'Absolute recovery' not in page.locator('#assessment').inner_text();checks+=3
 page.evaluate('loadText("id,fine,target_Zn\\na,1,0\\nb,2,0")');assert page.evaluate('last.pmf===null');assert page.evaluate('Object.keys(last.heads).length===0');checks+=2
 assert not errs,errs;assert not net,net;checks+=2
 b.close()
report=dict(status='PASS',checks=checks,exhaustive_distributions=len(cases),browser_errors=errs,external_requests=net)
(P/'QA_probabilities.json').write_text(json.dumps(report,indent=2));print(report)
